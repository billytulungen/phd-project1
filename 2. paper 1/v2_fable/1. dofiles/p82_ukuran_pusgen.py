"""
p82_ukuran_pusgen.py  (v2_fable; deviations D113 and D113a, logged BEFORE this code; MEASUREMENT ONLY, NO conflict data,
                       no outcome, no regression on conflict)
--------------------
PuSGeN 2024 measurement package for the earthquake-shaking exposure of Paper 1.
 (1) Mw homogenisation of the wide ComCat catalogue with the PuSGeN 2024 section 3.3 equations, Mw >= 5 applied AFTER the
     conversion; the Mw catalogue is passed through the same p73_umum.kernel_katalog chain (p12 zone/regime, p14
     Gardner-Knopoff sequences, now on Mw).
 (2) Candidate P: equal-weight mean of ln PGA from the PuSGeN Table 8.8 GMPEs by regime (hazardlib), planar ruptures from
     point sources (Strasser 2010 / Wells-Coppersmith 1994), orientation from GCMT (GEM globcat v2026, local), Slab2 or
     defaults (D113a), Vs30 USGS at the unit; distances through hazardlib ContextMaker.
 (3) PGA -> MMI with Worden et al. (2012), version without the M and R terms (the full version is reported at the
     observation points only, as P-MR).
 (4) Index: max(0, MMI - 5), half-life 6, G, N, L, K and mu S3 (2,000 draws, seed 20261210), schedule v2, 17,505 units,
     for A (p74 chain, must reproduce p74), A-Mw (Allen with Mw) and P.
 (5) Validation against the D104 main set (p73c source segment executed), locked D113a rule; PGA comparison; correlations
     with the old index; shares of G from M > 7.9 and by regime.
Input : 00. input/{usgs_comcat_m45_lebar, usgs_intensitas_teramati, usgs_vs30, usgs_slab2, gem_globcat_v2026,
        gmpe_sumber}; 4. cleandata/{p17 kernel + flags, p74_indeks_lebar.parquet}; 4. cleandata/p04_ide3_krb_B11.dta
        (column prov ONLY, for the FE demeaning, as p74).
Output: 4. cleandata/p82_indeks_pusgen.parquet, p82_pasangan_P.parquet (internal);
        5. output/tables/p82_*.csv (aggregates); 2. log/p82_ukuran_pusgen.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p82_ukuran_pusgen.py"   (smoke: P82_SMOKE=1 P82_OUT=dir)
"""
import csv  # noqa: F401  (used by the executed p73c segment)
import glob
import gzip
import io  # noqa: F401
import json
import os
import re
import sys
import tempfile
import time
import warnings
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy import sparse

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import p73_umum as U  # noqa: E402

import openquake.baselib as OQB  # noqa: E402
from openquake.hazardlib import const  # noqa: E402
from openquake.hazardlib.calc.filters import magdepdist  # noqa: E402
from openquake.hazardlib.contexts import RuptureContext, get_mean_stds, simple_cmaker  # noqa: E402
from openquake.hazardlib.geo import Mesh, Point  # noqa: E402
from openquake.hazardlib.geo.surface.planar import PlanarSurface  # noqa: E402
from openquake.hazardlib.gsim.abrahamson_gulerce_2020 import AbrahamsonGulerce2020SInter, AbrahamsonGulerce2020SSlab  # noqa: E402
from openquake.hazardlib.gsim.boore_2014 import BooreEtAl2014  # noqa: E402
from openquake.hazardlib.gsim.campbell_bozorgnia_2014 import CampbellBozorgnia2014  # noqa: E402
from openquake.hazardlib.gsim.chiou_youngs_2014 import ChiouYoungs2014  # noqa: E402
from openquake.hazardlib.gsim.kuehn_2020 import KuehnEtAl2020SInter, KuehnEtAl2020SSlab  # noqa: E402
from openquake.hazardlib.gsim.zhao_2006 import ZhaoEtAl2006SInter, ZhaoEtAl2006SSlab  # noqa: E402
from openquake.hazardlib.imt import PGA  # noqa: E402
from openquake.hazardlib.scalerel import WC1994  # noqa: E402
from openquake.hazardlib.scalerel.strasser2010 import StrasserInterface, StrasserIntraslab  # noqa: E402
from openquake.hazardlib.site import SiteCollection  # noqa: E402
from openquake.hazardlib.source.rupture import BaseRupture  # noqa: E402

K = U.K
SMOKE = os.environ.get("P82_SMOKE", "0") == "1"
log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))
NMU, SEED_MU = (10 if SMOKE else 2000), 20261210
OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB
OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN
EN, cB, cP, DEC, HALF, NW5, B11, T0, THR = U.EN, U.cB, U.cP, U.DEC, U.HALF, U.NW5, U.B11, U.T0, U.THR
MAXD = 700.0
CAND = ("A", "AMw", "P")
REZ = {0: "kerak", 1: "antarmuka", 2: "intraslab"}
CEK = []
T_START = time.time()
log.info(f"openquake.engine {OQB.__version__} (hazardlib from it); smoke={SMOKE}; NO conflict data are read by this script")


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT_TAB / "p82_cek.csv", index=False)
    assert lolos, nama


def save(name: str, df: pd.DataFrame) -> None:
    df.to_csv(OUT_TAB / f"p82_{name}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 60, "display.max_colwidth", 90, "display.max_rows", 400):
        log.info(f"table p82_{name}.csv:\n" + df.round(4).to_string(index=False))


# ═════ (1) Mw homogenisation ═══════════════════════════════════════════════════════════════════════════════════
def ke_mw(mag: np.ndarray, mt: np.ndarray) -> np.ndarray:
    """PuSGeN 2024 eqs 3.1-3.4; Mw-family and md unchanged (D113a)."""
    mt = pd.Series(mt).astype(str).str.lower().to_numpy()
    out = mag.astype(float).copy()
    mb, ms, ml = mt == "mb", mt == "ms", mt == "ml"
    out[mb] = np.where(mag[mb] <= 6.2, 0.933 * mag[mb] + 0.52, 1.273 * mag[mb] - 1.2)
    out[ms] = 0.1 * mag[ms] ** 2 - 0.431 * mag[ms] + 5.086
    out[ml] = 0.756 * mag[ml] + 1.060
    return out


E_all = U.katalog(K.INPUT / "usgs_comcat_m45_lebar")
E_all["mt"] = E_all.magType.astype(str).str.lower()
E_all["Mw"] = ke_mw(E_all.mag.to_numpy(), E_all.mt.to_numpy())
known = {"mb", "ms", "ml", "mw", "mwc", "mww", "mwb", "mwr", "md"}
cek("M0 every magType of the wide catalogue is covered by the D113a mapping", str(sorted(E_all.mt.unique())), set(E_all.mt.unique()) <= known)
cek("M1 PuSGeN conversion spot values (mb 5.0, mb 6.3, Ms 6.0, ML 5.0)",
    np.round(ke_mw(np.array([5.0, 6.3, 6.0, 5.0]), np.array(["mb", "mb", "ms", "ml"])), 4).tolist(),
    np.allclose(ke_mw(np.array([5.0, 6.3, 6.0, 5.0]), np.array(["mb", "mb", "ms", "ml"])),
                [0.933 * 5 + 0.52, 1.273 * 6.3 - 1.2, 3.6 - 2.586 + 5.086, 3.78 + 1.06]))
EL = U.kernel_katalog(E_all.drop(columns=["Mw"]))                          # candidate A: p74 chain as it is
EL["Mw"] = ke_mw(EL.mag.to_numpy(), EL.mt.to_numpy())
EM = U.kernel_katalog(E_all.assign(mag_asli=E_all.mag, mag=E_all.Mw))      # A-Mw and P: Mw catalogue, GK on Mw
idL, idM = set(EL.id), set(EM.id)
i00L, i00M = EL.tq.to_numpy() >= U.T_MULAI, EM.tq.to_numpy() >= U.T_MULAI
MW1 = []
for nm, d in (("semua 1990 s.d. awal pencacahan 2024", None), ("sejak 2000", True)):
    eL = EL if d is None else EL[i00L]
    eM = EM if d is None else EM[i00M]
    masuk, keluar = eM[~eM.id.isin(idL)], eL[~eL.id.isin(idM)]
    MW1.append(dict(periode=nm, n_katalog_A=len(eL), n_katalog_Mw=len(eM), n_masuk=len(masuk), n_keluar=len(keluar),
                    masuk_per_magType=str(masuk.mt.value_counts().to_dict()), keluar_per_magType=str(keluar.mt.value_counts().to_dict()),
                    masuk_rentang_mag_asli=f"{masuk.mag_asli.min():.2f}-{masuk.mag_asli.max():.2f}" if len(masuk) else "",
                    keluar_rentang_mag_asli=f"{keluar.mag.min():.2f}-{keluar.mag.max():.2f}" if len(keluar) else "",
                    n_rangkaian_A=int(np.unique(eL.seq).size), n_rangkaian_Mw=int(np.unique(eM.seq).size),
                    rata_Mw_minus_mag_semua=float((eM.mag - eM.mag_asli).mean()),
                    n_M_gt_7_9_A=int((eL.mag > 7.9).sum()), n_M_gt_7_9_Mw=int((eM.mag > 7.9).sum())))
for mt_, g in EM[i00M].groupby("mt"):
    MW1.append(dict(periode=f"sejak 2000, magType {mt_}", n_katalog_Mw=len(g), rata_Mw_minus_mag_semua=float((g.mag - g.mag_asli).mean()),
                    n_masuk=int((~g.id.isin(idL)).sum())))
save("1_mw", pd.DataFrame(MW1))
log.info(f"catalogues: A {len(EL):,} quakes ({int(i00L.sum()):,} since 2000), {np.unique(EL.seq).size:,} sequences; Mw {len(EM):,} "
         f"({int(i00M.sum()):,} since 2000), {np.unique(EM.seq).size:,} sequences; regimes Mw catalogue {EM.regime.map(REZ).value_counts().to_dict()}")

# ═════ (2a) rupture parameters: GCMT (GEM globcat), Slab2, defaults ═══════════════════════════════════════════
RP = pd.concat([EM.assign(Mw=EM.mag), EL[~EL.id.isin(idM)].assign(mag_asli=EL.mag)], ignore_index=True)   # every quake that needs a rupture
RP = RP[["id", "time", "latitude", "longitude", "depth", "Mw", "mag_asli", "mt", "regime", "slab_zone"]].reset_index(drop=True)
with zipfile.ZipFile(K.INPUT / "gem_globcat_v2026/GEM_globcat26.zip") as z:
    GC = pd.read_csv(z.open("GEM_globcat26/gem_globcat26.csv"), low_memory=False,
                     usecols=["year", "month", "day", "hour", "minute", "second", "latitude", "longitude", "str1", "dip1", "rake1",
                              "str2", "dip2", "rake2", "Agency"])
GC = GC[GC.str1.notna() & GC.dip1.notna() & GC.latitude.between(-20, 15) & GC.longitude.between(85, 150) & (GC.year >= 1989)].copy()
GC["t"] = pd.to_datetime(dict(year=GC.year, month=GC.month, day=GC.day, hour=GC.hour, minute=GC.minute)) + pd.to_timedelta(GC.second, unit="s")
GC = GC.sort_values("t").reset_index(drop=True)
gt = GC.t.to_numpy().astype("datetime64[ms]").astype(np.int64) / 1000.0
qt = RP.time.to_numpy().astype("datetime64[ms]").astype(np.int64) / 1000.0


def hav_km(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


gi = np.full(len(RP), -1)
lo_, hi_ = np.searchsorted(gt, qt - 30.0), np.searchsorted(gt, qt + 30.0, side="right")
for j in range(len(RP)):
    if hi_[j] > lo_[j]:
        c = np.arange(lo_[j], hi_[j])
        d = hav_km(RP.latitude[j], RP.longitude[j], GC.latitude.to_numpy()[c], GC.longitude.to_numpy()[c])
        c, dt = c[d <= 100.0], np.abs(gt[c[d <= 100.0]] - qt[j])
        if len(c):
            gi[j] = c[np.argmin(dt)]
# Slab2 strike and dip at the epicentre, from the zone grid chosen by p12
SLABS = ["sum", "sul", "hal", "sol", "png", "phi", "cot", "man"]
RP["s2_str"], RP["s2_dip"] = np.nan, np.nan
with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(K.INPUT / "usgs_slab2/slab2.zip") as z:
    for nm in z.namelist():
        if any(nm.split("/")[-1].startswith(f"{s}_slab2_{v}") for s in SLABS for v in ("str", "dip")):
            z.extract(nm, td)
    for s in SLABS:
        m = (RP.slab_zone.astype(str) == s).to_numpy()
        if not m.any():
            continue
        for v, col in (("str", "s2_str"), ("dip", "s2_dip")):
            f = glob.glob(str(Path(td) / "**" / f"{s}_slab2_{v}*.grd"), recursive=True)[0]
            with rasterio.open(f) as rr:
                lon = RP.longitude.to_numpy()[m] % 360 if rr.bounds.left > 180 else RP.longitude.to_numpy()[m]
                vals = np.array([x[0] for x in rr.sample(zip(lon, RP.latitude.to_numpy()[m]))], float)
            RP.loc[m, col] = np.where(np.isfinite(vals), vals, np.nan)


def normal(stk, dp):
    s, d = np.radians(stk), np.radians(dp)
    return np.stack([-np.sin(d) * np.sin(s), np.sin(d) * np.cos(s), -np.cos(d)], -1)


ORI = []
for j in range(len(RP)):
    r = RP.iloc[j]
    reg, has_s2 = int(r.regime), np.isfinite(r.s2_str) and np.isfinite(r.s2_dip) and r.s2_dip > 0
    g = GC.iloc[gi[j]] if gi[j] >= 0 else None
    if reg in (1, 2) and has_s2 and (r.Mw >= 7.5 or g is None):
        o = (r.s2_str, r.s2_dip, 90.0 if reg == 1 else -90.0, "slab2_Mw>=7,5" if r.Mw >= 7.5 else "slab2")
    elif g is not None:
        if reg in (1, 2) and has_s2:
            n0 = normal(r.s2_str, r.s2_dip)
            k = 1 if abs(normal(g.str1, g.dip1) @ n0) >= abs(normal(g.str2, g.dip2) @ n0) else 2
        else:
            k = 1
        o = (float(g[f"str{k}"]), float(g[f"dip{k}"]), float(g[f"rake{k}"]), f"gcmt_bidang{k}")
    else:
        o = (0.0, 90.0, 0.0, "baku_kerak") if reg == 0 else (0.0, 45.0, -90.0, "baku_intraslab_tanpa_slab2")
    ORI.append(o)
RP["strike"], RP["dip"], RP["rake"], RP["sumber_orientasi"] = zip(*ORI)
RP["dip"] = RP.dip.clip(1.0, 90.0)
RP["strike"] = RP.strike % 360.0
RP["rake"] = np.where(RP.rake <= -180.0, RP.rake + 360.0, RP.rake)    # -180 and 180 are the same slip; hazardlib wants (-180, 180]
RP["tq"] = ((RP.time.to_numpy() - np.datetime64(T0)) / np.timedelta64(1, "D")).astype(float)
RP["gset"] = np.where((RP.regime == 0) & (RP.depth > 50.0), 2, RP.regime).astype(int)   # D113b: deep "crustal" quakes use the intraslab set
RP = RP.set_index("id", drop=False)
log.info(f"D113b: regime-0 quakes deeper than 50 km given the intraslab GMPE set: {int(((RP.regime == 0) & (RP.depth > 50)).sum()):,} "
         f"(Mw catalogue {int(((RP.regime == 0) & (RP.depth > 50) & RP.id.isin(idM)).sum()):,}; since 2000 {int(((RP.regime == 0) & (RP.depth > 50) & RP.id.isin(idM) & (RP.tq >= U.T_MULAI)).sum()):,})")
OR = (RP.loc[list(idM)].assign(rezim=lambda d: d.regime.map(REZ), sejak2000=lambda d: d.tq >= U.T_MULAI)
      .groupby(["sejak2000", "rezim", "gset", "sumber_orientasi"]).size().rename("n_gempa").reset_index())
save("2_orientasi", OR)
log.info(f"GCMT (GEM globcat v2026) matched: {int((gi >= 0).sum()):,} of {len(RP):,} quakes needing a rupture "
         f"(mechanism rows in region {len(GC):,}); M >= 7.5 since 2000 in the Mw catalogue: "
         + "; ".join(f"M{r.Mw:.1f} {r.time:%Y-%m-%d} {REZ[int(r.regime)]} {r.sumber_orientasi} str {r.strike:.0f} dip {r.dip:.0f}"
                     for r in RP.loc[list(idM)].query("Mw >= 7.5 and tq >= @U.T_MULAI").sort_values("time").itertuples()))

# ═════ (2b) GMPEs, ruptures, Worden ═══════════════════════════════════════════════════════════════════════════
GSIMS = {0: [BooreEtAl2014(), CampbellBozorgnia2014(), ChiouYoungs2014()],
         1: [AbrahamsonGulerce2020SInter(region="GLO"), KuehnEtAl2020SInter(region="GLO"), ZhaoEtAl2006SInter()],
         2: [AbrahamsonGulerce2020SSlab(region="GLO"), KuehnEtAl2020SSlab(region="GLO"), ZhaoEtAl2006SSlab()]}
TRT = {0: const.TRT.ACTIVE_SHALLOW_CRUST, 1: const.TRT.SUBDUCTION_INTERFACE, 2: const.TRT.SUBDUCTION_INTRASLAB}
MSR = {0: WC1994(), 1: StrasserInterface(), 2: StrasserIntraslab()}
AR = {0: (-2.44 + 1.01, 0.59 - 0.32), 1: (-2.477 + 0.882, 0.585 - 0.351), 2: (-2.350 + 1.058, 0.562 - 0.356)}   # log10(L/W) = a + b M
CM = {}
for reg, gs in GSIMS.items():
    CM[reg] = simple_cmaker(gs, ["PGA"])
    CM[reg].maximum_distance = magdepdist(((1.0, MAXD), (10.0, MAXD)))
log.info("GMPEs: " + "; ".join(f"{REZ[r]}: {[type(g).__name__ for g in gs]}" for r, gs in GSIMS.items()))


def rupture(r) -> BaseRupture:
    reg = int(r.gset)
    hyp = Point(float(r.longitude), float(r.latitude), max(float(r.depth), 0.0))
    ar = max(1.0, 10 ** (AR[reg][0] + AR[reg][1] * r.Mw))
    msr = MSR[reg]
    area = msr.get_median_area(r.Mw, r.rake)
    width = (area / ar) ** 0.5
    top = hyp.depth - width * np.sin(np.radians(r.dip)) / 2
    surf = PlanarSurface.from_hypocenter(hyp, msr, r.Mw, ar, r.strike, r.dip, r.rake, ztor=0.0 if top < 0 else None)
    return BaseRupture(round(float(r.Mw), 3), float(r.rake), TRT[reg], hyp, surf)


def worden(lnpga, rrup=None, mag=None):
    """Worden et al. (2012) PGA -> MMI as shakelib getMIfromGM (ln g in; x981 to cm/s2); optional M/R term."""
    lam = np.log10(981.0) + np.asarray(lnpga) * np.log10(np.e)
    mmi = np.where(lam < 0.14, 1.71 + 2.08 * lam, np.where(lam < 1.57, 1.78 + 1.55 * lam, -1.60 + 3.70 * lam))
    if rrup is not None:
        mmi = mmi - 0.91 + 1.02 * np.log10(np.clip(rrup, 10, 300)) - 0.17 * np.clip(mag, 3.0, 7.3)
    return np.clip(mmi, 1.0, 10.0)


def worden_inv(mmi):
    """ln PGA (g) from MMI, inverse of the three segments of worden() without M/R."""
    lam = np.where(mmi < 1.71 + 2.08 * 0.14, (mmi - 1.71) / 2.08, np.where(mmi < 1.78 + 1.55 * 1.57, (mmi - 1.78) / 1.55, (mmi + 1.60) / 3.70))
    return (lam - np.log10(981.0)) / np.log10(np.e)


def sitecol(lon, lat, vs30) -> SiteCollection:
    sm = np.zeros(len(lon), dtype=[("lon", float), ("lat", float), ("vs30", float), ("vs30measured", bool), ("z1pt0", float), ("z2pt5", float)])
    sm["lon"], sm["lat"], sm["vs30"], sm["z1pt0"], sm["z2pt5"] = lon, lat, vs30, -999.0, -999.0
    return SiteCollection.from_points(lon, lat, sitemodel=sm, req_site_params=("vs30", "vs30measured", "z1pt0", "z2pt5"))


def gmpe(r, sc):
    """(sids, rrup, ln PGA per GMPE [3 x n]) for the sites of sc within MAXD km rrup."""
    reg = int(r.gset)
    ctxs = list(CM[reg].genctxs([rupture(r)], sc, -1))
    if not ctxs or len(ctxs[0]) == 0:
        return np.zeros(0, int), np.zeros(0), np.zeros((3, 0))
    ms = CM[reg].get_mean_stds(ctxs)
    return ctxs[0].sids.astype(int), np.asarray(ctxs[0].rrup, float), ms[0, :, 0, :]


def uniq_sites(lon, lat, vs30):
    """hazardlib refuses duplicate sites (rounded to 5 decimals): one site per distinct point, plus the map back."""
    _, first, inv = np.unique(np.c_[np.round(lon, 5), np.round(lat, 5)], axis=0, return_index=True, return_inverse=True)
    inv = np.ravel(inv)
    return sitecol(lon[first], lat[first], vs30[first]), inv, len(first)


def gmpe_all(r, sc_inv):
    """gmpe() on the distinct sites, expanded to every input point: (point indices, rrup, ln PGA [3 x n])."""
    sc, inv, nu = sc_inv
    sids, rr_, lp = gmpe(r, sc)
    if not len(sids):
        return sids, rr_, lp
    pos = np.full(nu, -1)
    pos[sids] = np.arange(len(sids))
    p = pos[inv]
    mem = np.flatnonzero(p >= 0)
    return mem, rr_[p[mem]], lp[:, p[mem]]


VS30_TIF = K.INPUT / "usgs_vs30/vs30_usgs_global_idn_window.tif"


def vs30_at(lon, lat):
    with rasterio.open(VS30_TIF) as rr:
        v = np.array([x[0] for x in rr.sample(zip(lon, lat))], float)
    return np.where(np.isfinite(v) & (v > 0), v, np.nan)


# ═════ (2c) unit x quake kernel for P ═════════════════════════════════════════════════════════════════════════
S = U.satuan()
if SMOKE:
    keep = np.arange(0, len(S["uid"]), 30)
    S = {k: v[keep] for k, v in S.items()}
N = len(S["uid"])
ulon, ulat = np.degrees(S["lon_r"]), np.degrees(S["lat_r"])
UV = vs30_at(ulon, ulat)
cek("V0 Vs30 USGS available at every sample unit point", f"missing {int(np.isnan(UV).sum())}; median {np.nanmedian(UV):.0f} m/s", not np.isnan(UV).any())
SC = uniq_sites(ulon, ulat, UV)
log.info(f"unit points: {N:,}; distinct points for hazardlib {SC[2]:,} (units sharing a point get the same prediction; "
         f"units whose own Vs30 differs from the Vs30 of the shared site: {int((SC[0].vs30[SC[1]] != UV).sum())})")
NQ = len(EM)
pi_, pj_, pm_, pr_, pg_ = [], [], [], [], []
QS = np.zeros((NQ, 3))                                              # n sites within MAXD, max MMI, max rrup of MMI > 5
t0 = time.time()
for j in range(NQ):
    r = RP.loc[EM.id.iloc[j]]
    sids, rr_, lp = gmpe_all(r, SC)
    if len(sids):
        mmi = worden(lp.mean(0))
        ok = mmi > THR
        QS[j] = len(sids), mmi.max(), rr_[ok].max() if ok.any() else np.nan
        if ok.any():
            pi_.append(sids[ok]), pj_.append(np.full(ok.sum(), j)), pm_.append(mmi[ok]), pr_.append(rr_[ok]), pg_.append(lp[:, ok].T)
    else:
        QS[j] = 0, np.nan, np.nan
    if (j + 1) % 1000 == 0:
        log.info(f"  P kernel: {j + 1:,}/{NQ:,} quakes, {sum(len(a) for a in pi_):,} pairs MMI > 5, {time.time() - t0:.0f} s")
PI, PJ, PMMI, PRR, PLG = (np.concatenate(pi_), np.concatenate(pj_), np.concatenate(pm_), np.concatenate(pr_), np.vstack(pg_))
KP = sparse.csr_matrix((PMMI - THR, (PI, PJ)), shape=(N, NQ))
cek("P1 maximum rrup of unit x quake pairs with MMI_P > 5 is well inside the 700 km integration distance", f"{np.nanmax(QS[:, 2]):.1f} km",
    np.nanmax(QS[:, 2]) < 0.8 * MAXD)
PP = pd.DataFrame({"uid": S["uid"][PI], "id": EM.id.to_numpy()[PJ], "mmi_P": PMMI.astype(np.float32), "rrup": PRR.astype(np.float32),
                   "lnpga_g1": PLG[:, 0].astype(np.float32), "lnpga_g2": PLG[:, 1].astype(np.float32), "lnpga_g3": PLG[:, 2].astype(np.float32)})
PP.to_parquet(OUT_CLEAN / "p82_pasangan_P.parquet", index=False)
log.info(f"P kernel done in {time.time() - t0:.0f} s: {KP.nnz:,} unit x quake pairs with MMI_P > 5 ({int(i00M[PJ].sum()):,} quakes since 2000); "
         f"max MMI_P {PMMI.max():.2f}; SD between the three GMPEs of ln PGA on these pairs: median {np.median(PLG.std(1)):.3f}")

# ═════ (4) index for A, A-Mw, P ═══════════════════════════════════════════════════════════════════════════════
ipe = U.allen_ipe()
KER = {"A": U.kernel_allen(S["lat_r"], S["lon_r"], EL, ipe), "AMw": U.kernel_allen(S["lat_r"], S["lon_r"], EM, ipe), "P": KP}
ME = {"A": U.mesin(EL), "AMw": None, "P": None}
ME["AMw"] = ME["P"] = U.mesin(EM)
CAT = {"A": EL, "AMw": EM, "P": EM}
P74 = (Path(__file__).resolve().parent / "p74_indeks_lebar.py").read_text()
NSG = dict(np=np, DEC=DEC, cB=cB)
exec(compile(P74[P74.index("def gnl(KK"):P74.index("OLD = gnl(")], "p74_gnl", "exec"), NSG)
gnl = NSG["gnl"]
FREK = {}
for c in CAND:
    coo = KER[c].tocoo()
    kern = ME[c]["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
    ns = dict(np=np, N=N, NW5=NW5, cB=cB, kern=kern, GST=np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0]))
    exec(compile(P74[P74.index("def frek(Wg"):P74.index("def ukur(t")], "p74_frek", "exec"), ns)
    FREK[c] = ns["frek"]
    log.info(f"kernel {c}: {KER[c].nnz:,} unit x quake pairs with MMI > 5; {kern.G:,} unit x sequence groups")


def ukur(c: str, t: np.ndarray) -> dict:
    Wg, Wn = ME[c]["w_gmpe"](t, HALF), ME[c]["w_new"](t)
    d = gnl(KER[c], Wg, Wn)
    d["NL"], d["K"] = d["N"] * d["L"], FREK[c](Wg)
    return d


OBS = {c: ukur(c, ME[c]["tq"]) for c in CAND}
cek("I1 G = N + L for A, A-Mw and P (max |diff|)", "; ".join(f"{c} {np.abs(OBS[c]['G'] - OBS[c]['N'] - OBS[c]['L']).max():.1e}" for c in CAND),
    all(np.abs(OBS[c]["G"] - OBS[c]["N"] - OBS[c]["L"]).max() < 1e-12 for c in CAND))
MS = ("G", "N", "L", "NL", "K")
MU = {c: {k: np.zeros((N, NW5)) for k in MS} for c in CAND}
for grp, cs in (("A", ["A"]), ("Mw", ["AMw", "P"])):
    rng = np.random.default_rng(SEED_MU)
    for b in range(NMU):
        t = ME[cs[0]]["draw"](rng)
        for c in cs:
            D = ukur(c, t)
            for k in MS:
                MU[c][k] += D[k]
        if (b + 1) % 250 == 0:
            log.info(f"  mu {grp}: {b + 1}/{NMU}")
for c in CAND:
    for k in MS:
        MU[c][k] /= NMU
# check against p74 (candidate A)
Q74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet")
uix = pd.Series(np.arange(N), index=S["uid"])
Q74 = Q74[Q74.uid.isin(uix.index)]
dmax = {}
for k in ("G", "N", "L", "K"):
    for pre, arr in (("", OBS["A"][k]), ("mu_", MU["A"][k])):
        if SMOKE and pre:
            continue
        x = np.full((N, NW5), np.nan)
        for j, w in enumerate(B11):
            q = Q74[Q74.wave == w]
            x[uix[q.uid].to_numpy(), j] = q[pre + k].to_numpy()
        dmax[pre + k] = float(np.nanmax(np.abs(x - arr)))
cek("I2 candidate A rebuilt here = p74_indeks_lebar.parquet (G, N, L, K and mu; max |diff|)" + (" [smoke: unit subset, no mu]" if SMOKE else ""),
    str({k: f"{v:.1e}" for k, v in dmax.items()}), max(dmax.values()) < 1e-10)
frames = []
for j, w in enumerate(B11):
    df = pd.DataFrame({"uid": S["uid"], "wave": w})
    for c in CAND:
        for k in ("G", "N", "L", "K"):
            df[f"{k}_{c}"] = OBS[c][k][:, j]
        for k in MS:
            df[f"mu_{k}_{c}"] = MU[c][k][:, j]
    frames.append(df)
PQ = pd.concat(frames, ignore_index=True)
assert PQ.notna().all().all()
PQ.to_parquet(OUT_CLEAN / "p82_indeks_pusgen.parquet", index=False)
log.info(f"written p82_indeks_pusgen.parquet: {len(PQ):,} unit-waves x {PQ.shape[1]} columns")

# descriptives, shares by magnitude and regime
DS, SH = [], []
for c in CAND:
    for k in ("G", "N", "L", "K"):
        x, m = OBS[c][k], MU[c][k]
        pos = x[x > 0]
        DS.append(dict(kandidat=c, ukuran=k, pangsa_positif=(x > 0).mean(), rata=x.mean(), rata_mu=m.mean(), sd=x.std(ddof=1),
                       p50_pos=np.median(pos) if len(pos) else np.nan, p99_pos=np.quantile(pos, .99) if len(pos) else np.nan, maks=x.max(),
                       kor_dengan_mu=np.corrcoef(x.ravel(), m.ravel())[0, 1]))
    E_ = CAT[c]
    Wg = ME[c]["w_gmpe"](ME[c]["tq"], HALF)[:, cB]
    colsum = np.asarray(KER[c].sum(0)).ravel()
    contr = colsum[:, None] * Wg                                    # quake x wave contribution to sum of G
    tot = contr.sum(0)
    mg = E_.mag.to_numpy()
    for nm, msk in ([("M > 7,9", mg > 7.9), ("M 7-7,9", (mg >= 7) & (mg <= 7.9)), ("M < 7", mg < 7)]
                    + [(f"rezim {v}", E_.regime.to_numpy() == r_) for r_, v in REZ.items()]
                    + [("kerak > 50 km (GMPE intraslab, D113b)", (E_.regime.to_numpy() == 0) & (E_.depth.to_numpy() > 50))]):
        SH.append(dict(kandidat=c, kelompok=nm, n_gempa_menyumbang=int(((colsum > 0) & msk & (ME[c]["tq"] >= U.T_MULAI)).sum()),
                       pangsa_G_gabungan=contr[msk].sum() / tot.sum(), **{f"pangsa_G_{w}": contr[msk, j].sum() / tot[j] for j, w in enumerate(B11)}))
    o = np.argsort(-contr.sum(1))[:5]
    SH.append(dict(kandidat=c, kelompok="lima gempa penyumbang terbesar (gabungan)",
                   lima_terbesar="; ".join(f"M{mg[q]:.1f} {E_.time.iloc[q]:%Y-%m-%d} {REZ[int(E_.regime.iloc[q])]} {100 * contr[q].sum() / tot.sum():.1f}%" for q in o)))
save("4_deskripsi", pd.DataFrame(DS))
save("4_pangsa", pd.DataFrame(SH))

# correlations with the old index (candidate A = p74)
PR = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "prov"]).drop_duplicates("uid").set_index("uid").prov.reindex(S["uid"])
assert PR.notna().all()
pv = np.unique(PR.to_numpy(), return_inverse=True)[1]
G63 = dict(np=np, prov_i=pv, prov_n=np.bincount(pv).astype(float))
p63 = (Path(__file__).resolve().parent / "p63_twfe_allen.py").read_text()
exec(compile(p63[p63.index("def demean(A"):p63.index("def cl_se(A")], "p63_demean", "exec"), G63)
demean = G63["demean"]
wu = lambda A_: (A_ - A_.mean(1, keepdims=True)).ravel()            # noqa: E731
cc = lambda a, b: float(np.corrcoef(np.ravel(a), np.ravel(b))[0, 1])  # noqa: E731
KR = []
for c in ("AMw", "P"):
    for k in ("G", "N", "L", "K"):
        a_, b_ = OBS[c][k], OBS["A"][k]
        KR.append(dict(pasangan=f"{k} {c} ~ {k} A (p74)", tingkat=cc(a_, b_), dalam_satuan=cc(wu(a_), wu(b_)),
                       dalam_spek1=cc(demean(a_, "N"), demean(b_, "N")), dalam_spek2=cc(demean(a_, "P"), demean(b_, "P")),
                       terekentering=cc(a_ - MU[c][k], b_ - MU["A"][k]),
                       terekentering_spek2=cc(demean(a_ - MU[c][k], "P"), demean(b_ - MU["A"][k], "P")),
                       rasio_rata=a_.mean() / b_.mean(), pangsa_satuan_gelombang_positif_baru=(a_ > 0).mean(), pangsa_positif_lama=(b_ > 0).mean()))
KR.append(dict(pasangan="G P ~ G AMw", tingkat=cc(OBS["P"]["G"], OBS["AMw"]["G"]), dalam_satuan=cc(wu(OBS["P"]["G"]), wu(OBS["AMw"]["G"])),
               dalam_spek1=cc(demean(OBS["P"]["G"], "N"), demean(OBS["AMw"]["G"], "N")),
               dalam_spek2=cc(demean(OBS["P"]["G"], "P"), demean(OBS["AMw"]["G"], "P"))))
save("4_korelasi", pd.DataFrame(KR))
log.info(f"index part done, {time.time() - T_START:.0f} s since start")

# ═════ (5) validation at observation points (D104 main set, p73c segment) ════════════════════════════════════
P73C = (Path(__file__).resolve().parent / "p73c_validasi.py").read_text()
NV = dict(K=K, U=U, np=np, pd=pd, json=json, gzip=gzip, csv=csv, io=io, EL=EL.drop(columns=["Mw"]), ipe=ipe, log=log)
exec(compile(P73C[P73C.index('CACHE = K.INPUT / "usgs_intensitas_teramati"'):P73C.index('save("unduhan", UN)')], "p73c_sets", "exec"), NV)
SETS = NV["SETS"]
main = SETS["utama: makroseismik gabungan tanpa ganda"]
main = main[(main.R <= 300) & (main.I >= 3)].copy()
inst = SETS["kedua: stationlist instrumen (intensitas turunan)"]
inst = inst[(inst.R <= 300) & (inst.I >= 3)].copy()
V73 = pd.read_csv(K.TAB / "p73_validasi_titik.csv")
v0 = V73[V73.himpunan.str.startswith("utama") & (V73.dimensi == "semua")].iloc[0]
cek("V1 D104 main set rebuilt from the p73c source = p73_validasi_titik.csv (pairs, quakes, MAE A)",
    f"{len(main):,} pairs, {main.id.nunique()} quakes, MAE A {(main.A - main.I).abs().mean():.6f} (p73: {int(v0.n_pasangan)}, {int(v0.n_gempa)}, {v0.mae_A:.6f})",
    len(main) == int(v0.n_pasangan) and main.id.nunique() == int(v0.n_gempa) and abs((main.A - main.I).abs().mean() - v0.mae_A) < 1e-9)
# observed PGA at seismic stations (stationlist), for the PGA comparison
MAN = NV["MAN"]
pr = []
for r in MAN[MAN.kind == "stationlist"].itertuples():
    J = json.loads(gzip.decompress((K.INPUT / "usgs_intensitas_teramati" / r.file).read_bytes()))
    for ft in J.get("features", []):
        p, g = ft["properties"], ft["geometry"]["coordinates"]
        if p.get("station_type") != "seismic":
            continue
        try:
            pga = float(p.get("pga"))
        except (TypeError, ValueError):
            continue
        pm = next((q.get("value") for q in (p.get("predictions") or []) if q.get("name") == "pga"), None)
        pr.append(dict(id=r.id, lat=g[1], lon=g[0], pga_obs=pga, pga_shakemap=np.nan if pm is None else float(pm)))
PG = pd.DataFrame(pr)
cat = EL.set_index("id")
PG = PG[PG.id.isin(cat.index) & PG.id.map(cat.tq).ge(U.T_MULAI) & (PG.pga_obs > 0)].copy()
c_ = cat.loc[PG.id]
PG["R"] = np.sqrt(np.maximum(hav_km(PG.lat.to_numpy(), PG.lon.to_numpy(), c_.latitude.to_numpy(), c_.longitude.to_numpy()), 0.1) ** 2 + c_.depth.to_numpy() ** 2)
PG["M"], PG["rezim"] = c_.mag.to_numpy(), c_.regime.map(REZ).to_numpy()
PG = PG[PG.R <= 300].drop_duplicates(["id", "lat", "lon"]).copy()
PG["A"] = ipe(PG.M.to_numpy(), PG.R.to_numpy())
# P (and P-MR) at every observation point: one site collection per quake
PTS = pd.concat([main[["id", "lat", "lon"]], inst[["id", "lat", "lon"]], PG[["id", "lat", "lon"]]]).drop_duplicates(["id", "lat", "lon"]).reset_index(drop=True)
PTS["vs30"] = vs30_at(PTS.lon.to_numpy(), PTS.lat.to_numpy())
vmed = float(np.nanmedian(PTS.vs30))
PTS["vs30_isi"] = PTS.vs30.isna()
PTS["vs30"] = PTS.vs30.fillna(vmed)
log.info(f"observation points needing P: {len(PTS):,} on {PTS.id.nunique():,} quakes; Vs30 outside the raster window: {int(PTS.vs30_isi.sum()):,} "
         f"(filled with the median of the others, {vmed:.0f} m/s, flagged; D113a)")
PTS["lnpga"], PTS["rrup"], PTS["lnpga_sd"] = np.nan, np.nan, np.nan
for qid, g in PTS.groupby("id"):
    sids, rr_, lp = gmpe_all(RP.loc[qid], uniq_sites(g.lon.to_numpy(), g.lat.to_numpy(), g.vs30.to_numpy()))
    ix = g.index.to_numpy()[sids]
    PTS.loc[ix, "lnpga"], PTS.loc[ix, "rrup"], PTS.loc[ix, "lnpga_sd"] = lp.mean(0), rr_, lp.std(0)
cek("V2 every observation point (R hypocentral <= 300 km) has a P prediction (rrup <= 700 km)", f"missing {int(PTS.lnpga.isna().sum())}",
    PTS.lnpga.notna().all())
key = ["id", "lat", "lon"]


def add_pred(d: pd.DataFrame) -> pd.DataFrame:
    d = d.merge(PTS, on=key, how="left", validate="m:1")
    d["Mw"] = RP.loc[d.id, "Mw"].to_numpy()
    d["AMw"] = ipe(d.Mw.to_numpy(), d.R.to_numpy())
    d["P"] = worden(d.lnpga.to_numpy())
    d["PMR"] = worden(d.lnpga.to_numpy(), d.rrup.to_numpy(), d.Mw.to_numpy())
    return d


main, inst, PG = add_pred(main), add_pred(inst), add_pred(PG.drop(columns=[]))
VC = ("A", "AMw", "P", "PMR")


def stat(d: pd.DataFrame) -> dict:
    out = dict(n_pasangan=len(d), n_gempa=d.id.nunique())
    for c in VC:
        e = d[c] - d.I
        out.update({f"mae_{c}": e.abs().mean(), f"bias_{c}": e.mean(), f"rmse_{c}": np.sqrt((e ** 2).mean())})
    out["selisih_mae_P_A"], out["selisih_mae_AMw_A"] = out["mae_P"] - out["mae_A"], out["mae_AMw"] - out["mae_A"]
    return out


main["kelasMw"] = pd.cut(main.Mw, [0, 5.95, 6.95, 7.95, 10], labels=["Mw<6", "Mw6-6,9", "Mw7-7,9", "Mw>=8"]).astype(str)
VT = []
for nm, d in (("utama (D104)", main), ("utama, titik ber-Vs30 sendiri", main[~main.vs30_isi]), ("kedua: instrumen (intensitas turunan)", inst)):
    VT.append(dict(himpunan=nm, dimensi="semua", kelompok="semua", **stat(d)))
    dims = (("kelas magnitudo (katalog)", "kelasM"), ("rezim", "rezim"), ("jarak", "kelasR"))
    if nm == "utama (D104)":
        dims += (("kelas Mw", "kelasMw"),)
    for dim, col in dims:
        for a_, dd in d.groupby(col):
            VT.append(dict(himpunan=nm, dimensi=dim, kelompok=a_, **stat(dd)))
    if nm == "utama (D104)":
        VT.append(dict(himpunan=nm, dimensi="kelas magnitudo (katalog)", kelompok="M>=7 gabungan", **stat(d[d.M >= 6.95])))
        for (a_, b_), dd in d.groupby(["rezim", "kelasM"]):
            VT.append(dict(himpunan=nm, dimensi="rezim x kelas magnitudo", kelompok=f"{a_} | {b_}", **stat(dd)))
VTdf = pd.DataFrame(VT)
save("5_validasi_titik", VTdf)

# the locked D113a rule
m0 = VTdf[(VTdf.himpunan == "utama (D104)") & (VTdf.dimensi == "semua")].iloc[0]
m7 = VTdf[(VTdf.himpunan == "utama (D104)") & (VTdf.kelompok == "M7-7,9")].iloc[0]
m8 = VTdf[(VTdf.himpunan == "utama (D104)") & (VTdf.kelompok == "M>=8")].iloc[0]
m7g = VTdf[(VTdf.himpunan == "utama (D104)") & (VTdf.kelompok == "M>=7 gabungan")].iloc[0]
amw_ok = m0.mae_AMw <= m0.mae_A - 0.1
p_gain = m0.mae_P <= m0.mae_A - 0.1
p_m7 = m7.mae_P <= m7.mae_A + 0.1
p_ok = p_gain and p_m7
if amw_ok and p_ok:
    pilih = "P" if m0.mae_P <= m0.mae_AMw else "AMw"
elif p_ok:
    pilih = "P"
elif amw_ok:
    pilih = "AMw"
else:
    pilih = "A"
alasan = (f"MAE keseluruhan A {m0.mae_A:.4f}, A-Mw {m0.mae_AMw:.4f} (selisih {m0.mae_AMw - m0.mae_A:+.4f}), P {m0.mae_P:.4f} (selisih {m0.mae_P - m0.mae_A:+.4f}); "
          f"syarat P: perbaikan >= 0,1 {'terpenuhi' if p_gain else 'TIDAK terpenuhi'}; kelas M7-7,9 P {m7.mae_P:.4f} lawan A {m7.mae_A:.4f} "
          f"({'tidak lebih buruk 0,1' if p_m7 else 'lebih buruk > 0,1'}); syarat A-Mw: {'terpenuhi' if amw_ok else 'tidak terpenuhi'}")
domain = (f"M >= 8 (2 gempa, {int(m8.n_pasangan)} pasangan) tidak masuk kriteria data: MAE A {m8.mae_A:.3f}, A-Mw {m8.mae_AMw:.3f}, P {m8.mae_P:.3f}. "
          "Argumen domain (D113): Allen et al. (2012) dikalibrasi Mw 5-7,9, sedangkan AG20 antarmuka dikalibrasi sampai M9,2 "
          "(PuSGeN 2024 §7); untuk M >= 8 P lebih dapat dipertahankan secara domain, tetapi argumen ini tidak mengubah pemilihan "
          "yang ditentukan oleh kriteria data keseluruhan.")
PL = pd.DataFrame([dict(kandidat_terpilih=pilih, alasan=alasan, argumen_domain_M8=domain, n_pasangan=int(m0.n_pasangan), n_gempa=int(m0.n_gempa),
                        mae_A=m0.mae_A, mae_AMw=m0.mae_AMw, mae_P=m0.mae_P, mae_PMR_deskriptif=m0.mae_PMR, bias_A=m0.bias_A, bias_AMw=m0.bias_AMw,
                        bias_P=m0.bias_P, mae_M7_7_9_A=m7.mae_A, mae_M7_7_9_P=m7.mae_P, mae_M7_7_9_AMw=m7.mae_AMw,
                        mae_M_ge_7_gabungan_A=m7g.mae_A, mae_M_ge_7_gabungan_P=m7g.mae_P,
                        catatan="aturan D113a: himpunan utama D104 (R hiposentral <= 300 km, I >= III); kelas magnitudo menurut magnitudo katalog asli")])
save("5_pemilihan", PL)
log.info(f"SELECTION (D113a rule): {pilih}. {alasan}. {domain}")

# PGA comparison
PG["lnobs"] = np.log(PG.pga_obs / 100.0)
PG["lnA"] = worden_inv(PG.A.to_numpy())
PG["lnP"] = PG.lnpga
PG["lnSM"] = np.log(PG.pga_shakemap / 100.0)
PG["kelasM"] = pd.cut(PG.M, [4.99, 5.95, 6.95, 7.95, 10], labels=["M5-5,9", "M6-6,9", "M7-7,9", "M>=8"]).astype(str)
VP = []


def pstat(d):
    out = dict(n_stasiun_gempa=len(d), n_gempa=d.id.nunique(), median_pga_obs_g=float(np.exp(d.lnobs.median())))
    for c in ("A", "P", "SM"):
        e = (d[f"ln{c}"] - d.lnobs).dropna()
        out.update({f"n_{c}": len(e), f"mae_ln_{c}": e.abs().mean(), f"bias_ln_{c}": e.mean()})
    return out


VP.append(dict(kelompok="semua (R <= 300 km)", **pstat(PG)))
for col in ("rezim", "kelasM"):
    for a_, dd in PG.groupby(col):
        VP.append(dict(kelompok=f"{col}: {a_}", **pstat(dd)))
VP.append(dict(kelompok="pga teramati >= 0,02 g", **pstat(PG[PG.pga_obs >= 2.0])))
save("5_pga", pd.DataFrame(VP))
log.info("PGA note: A has no PGA of its own; lnA is the inverse Worden (no M/R) of the Allen MMI. ShakeMap's pga prediction (SM) is "
         "descriptive. Observed pga is the stationlist value (%g), predictions are RotD50 medians; no component conversion applied.")

# ═════ hand checks of GMPE values ═════════════════════════════════════════════════════════════════════════════
HC, picks = [], []
regs = RP.loc[EM.id, "gset"].to_numpy()[PJ]
for reg in (0, 1, 2):
    ix = np.flatnonzero(regs == reg)
    if len(ix):
        picks += [ix[np.argmax(PMMI[ix])], ix[len(ix) // 2]]
for p_ in picks:
    r = RP.loc[EM.id.iloc[PJ[p_]]]
    reg, rup = int(r.gset), rupture(r)
    mesh = Mesh(np.array([ulon[PI[p_]]]), np.array([ulat[PI[p_]]]))
    ctx = RuptureContext()
    ctx.mag, ctx.rake, ctx.dip = rup.mag, rup.rake, rup.surface.get_dip()
    ctx.ztor, ctx.width, ctx.hypo_depth = rup.surface.get_top_edge_depth(), rup.surface.get_width(), rup.hypocenter.depth
    ctx.rrup, ctx.rjb, ctx.rx = rup.surface.get_min_distance(mesh), rup.surface.get_joyner_boore_distance(mesh), rup.surface.get_rx_distance(mesh)
    ctx.vs30, ctx.vs30measured, ctx.z1pt0, ctx.z2pt5, ctx.sids = np.array([UV[PI[p_]]]), np.array([False]), np.array([-999.0]), np.array([-999.0]), np.array([0])
    direct = np.array([get_mean_stds(g, ctx, [PGA()])[0, 0, 0] for g in GSIMS[reg]])
    row = dict(rezim=REZ[int(r.regime)], set_gmpe=REZ[reg], gempa=f"M{r.Mw:.2f} {r.time:%Y-%m-%d}", rrup_kernel=PRR[p_], rrup_langsung=float(ctx.rrup[0]), vs30=UV[PI[p_]],
               **{f"lnpga_{type(g).__name__}_kernel": PLG[p_, k] for k, g in enumerate(GSIMS[reg])},
               **{f"lnpga_{type(g).__name__}_langsung": direct[k] for k, g in enumerate(GSIMS[reg])},
               maks_selisih=float(np.abs(direct - PLG[p_]).max()), mmi_kernel=PMMI[p_], mmi_langsung=float(worden(direct.mean())))
    if reg == 1:                                                     # Zhao 2006 SInter PGA by hand, local coefficient file
        src = (K.INPUT / "gmpe_sumber/zhao_2006_openquake.py").read_text()
        hdr = re.search(r"IMT\s+a\s+b\s+c\s+d\s+e\s+FR.*", src).group(0).split()
        C = dict(zip(hdr, re.search(r"COEFFS_ASC = .*?\n\s*IMT.*?\n\s*(pga\s+[^\n]+)", src, re.S).group(1).split()))
        Ci = dict(zip(["IMT", "SI", "QI", "WI", "tauI"], re.search(r"COEFFS_SINTER = .*?\n\s*IMT.*?\n\s*(pga\s+[^\n]+)", src, re.S).group(1).split()))
        C = {k: float(v) for k, v in C.items() if k != "IMT"}
        M_, R_, h_, v_ = rup.mag, float(ctx.rrup[0]), rup.hypocenter.depth, UV[PI[p_]]
        site = C["CH"] if v_ > 1100 else C["C1"] if v_ > 600 else C["C2"] if v_ > 300 else C["C3"] if v_ > 200 else C["C4"]
        lny = (C["a"] * M_ + C["b"] * R_ - np.log(R_ + C["c"] * np.exp(C["d"] * M_)) + (min(h_, 125) >= 15) * C["e"] * (min(h_, 125) - 15)
               + site + float(Ci["QI"]) * (M_ - 6.3) ** 2 + float(Ci["WI"]) + float(Ci["SI"]) + np.log(0.01 / 9.80665))   # scipy.constants.g, as imported by the source file
        row["zhao_sinter_tangan"], row["selisih_zhao_tangan"] = lny, abs(lny - PLG[p_, 2])
    HC.append(row)
HCdf = pd.DataFrame(HC)
save("6_cek_tangan", HCdf)
cek("H1 GMPE values of the kernel = direct gsim.compute with distances from the surface methods (max |diff| ln PGA, all picks)",
    f"{HCdf.maks_selisih.max():.2e}", HCdf.maks_selisih.max() < 1e-6)
if "selisih_zhao_tangan" in HCdf:
    cek("H2 Zhao 2006 SInter PGA by hand (local coefficient file) = hazardlib", f"{HCdf.selisih_zhao_tangan.max():.2e}", HCdf.selisih_zhao_tangan.max() < 1e-4)
wt = (K.INPUT / "gmpe_sumber/wgrw12_shakelib.txt").read_text()
cw = re.search(r"__pga: \{'C1':\s*([-\d.]+), 'C2':\s*([-\d.]+), 'C3':\s*([-\d.]+), 'C4':\s*([-\d.]+),\s*'C5':\s*([-\d.]+), 'C6':\s*([-\d.]+), 'C7':\s*([-\d.]+), 'T1':\s*([-\d.]+)", wt).groups()
c2 = re.search(r"__constants2 = \{\s*__pga: \{'C1':\s*([-\d.]+), 'C2':\s*([-\d.]+), 'T1':\s*([-\d.]+)", wt).groups()
cek("H3 Worden constants used here = local shakelib text (PGA)", f"{cw} / {c2}",
    np.allclose([float(x) for x in cw], [1.78, 1.55, -1.60, 3.70, -0.91, 1.02, -0.17, 1.57]) and np.allclose([float(x) for x in c2], [1.71, 2.08, 0.14]))
tv = np.array([np.log(0.01), np.log(0.05), np.log(0.2), np.log(0.5)])
cek("H4 Worden round trip (MMI -> PGA -> MMI) and values at 0.01/0.05/0.2/0.5 g", np.round(worden(tv), 3).tolist(),
    np.allclose(worden(worden_inv(worden(tv))), worden(tv)))
cek("H5 magnitude-area: Strasser interface/intraslab and WC94 areas at M8 / M7 / M6.5 (km2)",
    [round(StrasserInterface().get_median_area(8.0, 90), 1), round(StrasserIntraslab().get_median_area(7.0, -90), 1), round(WC1994().get_median_area(6.5, 0), 1)],
    np.allclose([StrasserInterface().get_median_area(8.0, 90), StrasserIntraslab().get_median_area(7.0, -90), WC1994().get_median_area(6.5, 0)],
                [10 ** (-3.476 + 0.952 * 8), 10 ** (-3.225 + 0.890 * 7), 10 ** (-3.42 + 0.90 * 6.5)]))
pd.DataFrame(CEK).to_csv(OUT_TAB / "p82_cek.csv", index=False)
for f in [OUT_CLEAN / "p82_indeks_pusgen.parquet", OUT_CLEAN / "p82_pasangan_P.parquet"] + sorted(OUT_TAB.glob("p82_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info(f"# done in {time.time() - T_START:.0f} s; no conflict data were opened")
