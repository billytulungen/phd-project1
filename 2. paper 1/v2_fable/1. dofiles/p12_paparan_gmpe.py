"""
p12_paparan_gmpe.py  (v2_fable; deviation D51)
-----------------------------------------------
Earthquake exposure "v4": ShakeMap-style ground motion from the catalogue only.
 1. Tectonic regime per quake (crustal / interface / intraslab), USGS STREC rules (strec.ini: DDEPTH_INTERF 20 km,
    DDEPTH_INTRA 10 km; zone-specific maximum interface depth) on Slab2 depth grids at the epicentre. Without a
    slab model: crustal if depth <= 40 km, otherwise intraslab.
 2. Distance: crustal and interface = rupture distance from the ps2ff ratio table (Thompson & Worden 2018; WC94,
    unknown mechanism, aspect ratio 1.7, seismogenic 0-20 km) x epicentral distance; interface adds the depth
    below 20 km: sqrt(Rrup^2 + max(0, h - 20)^2); intraslab = hypocentral distance.
 3. Median PGA from Zhao et al. (2006), PGA coefficients from OpenQuake (ZhaoEtAl2006Asc / SInter / SSlab), site
    class from USGS Vs30 at the unit point (Zhao Table 2 mapping as in OpenQuake), rake unknown -> FR term 0,
    focal depth capped at 125 km, hc = 15 km.
 4. MMI from PGA with Worden et al. (2012) (ShakeMap wgrw12 constants, no distance/magnitude residual term);
    validation against ShakeMap MMI for unit x quake pairs, compared with the v3 kernel (p08) and Allen 2012.
 5. Dose: PGA (g) summed over pairs with predicted MMI >= 5. C_it = cumulative since 2000 (for dCdH); MA_it =
    2^(-age/6) discounted, 15-year window (for TWFE); N_it = number of pairs with predicted MMI >= 6 in the window.
    Borusyak-Hull expectations from 2,000 permutations of quake dates (seed as p08).
Input (read only): ../00. input/{usgs_comcat_m45, gmpe_sumber, ps2ff, usgs_vs30, usgs_slab2, usgs_strec_config},
  4. cleandata/{c11_mmi_satuan_gempa_CAS26.parquet, c11_units_titik_CAS26.parquet, d10_panel_paparan_v3_vi.dta,
  p04_ide3_krb_B*.dta}
Output: 4. cleandata/p12_gempa_rezim.csv (no unit codes), p12_paparan_gmpe.parquet, p12_dosis_krb_B{05,08,11}.dta;
        5. output/tables/p12_validasi.csv; 2. log/p12_paparan_gmpe.log
"""
import glob
import hashlib
import logging
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy import sparse, stats
from scipy.interpolate import RegularGridInterpolator

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
INP = V2.parent / "00. input"
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SCR = Path("/private/tmp/claude-501/-Users-billytulungen/dcbbca04-14e3-49e9-a913-2bbcf2310897/scratchpad/slab2")
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
START = pd.Timestamp("2000-01-01")
SLABS = ["sum", "sul", "hal", "sol", "png", "phi", "cot", "man"]
DD_INTERF, DD_INTRA, NOSLAB_CRUST = 20.0, 10.0, 40.0
G_ACC = 9.80665
MMI_FLOOR, MMI_STRONG, HALF, M_YEARS, R_EARTH = 5.0, 6.0, 6.0, 15.0, 6371.0088
NDRAW, SEED = 2000, 20261116
BASES = {"B05": 2005, "B08": 2008, "B11": 2011}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p12_paparan_gmpe.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p12")
log.info(f"# p12 started; python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__}")

# ── coefficients, read from the stored sources (not retyped) ─────────────────────────────────────────────────
src = (INP / "gmpe_sumber/zhao_2006_openquake.py").read_text()


def coef_table(name: str) -> dict:
    """PGA row of a CoeffsTable in the OpenQuake Zhao 2006 source."""
    i = src.index(f"{name} = CoeffsTable")
    block = src[i:src.index('"""', src.index('"""', i) + 3)]
    lines = [l.split() for l in block.splitlines() if l.strip() and not l.strip().startswith(name)]
    head = next(l for l in lines if l[0] == "IMT")
    row = next(l for l in lines if l[0] == "pga")
    return dict(zip(head[1:], map(float, row[1:])))


CA, CI, CS = coef_table("COEFFS_ASC"), coef_table("COEFFS_SINTER"), coef_table("COEFFS_SSLAB")
log.info(f"Zhao 2006 PGA: ASC {CA}; SInter {CI}; SSlab {CS}")
assert abs(CA["a"] - 1.101) < 1e-9 and abs(CS["SS"] - 2.607) < 1e-9
import html as _html
w = _html.unescape(re.sub(r"<[^>]+>", "", (INP / "gmpe_sumber/wgrw12_shakelib.html").read_text()))
m = re.search(r"__pga: \{'C1':\s*([-\d.]+), 'C2':\s*([-\d.]+), 'C3':\s*([-\d.]+), 'C4':\s*([-\d.]+),", w)
GM = dict(zip(["C1", "C2", "C3", "C4"], map(float, m.groups())))
GM["T1"] = float(re.search(r"__pga: \{[^}]*'T1':\s*([-\d.]+)", w).group(1))
m3 = re.search(r"__constants2 = \{\s*__pga: \{'C1':\s*([-\d.]+), 'C2':\s*([-\d.]+), 'T1':\s*([-\d.]+)", w)
GM2 = dict(zip(["C1", "C2", "T1"], map(float, m3.groups())))
log.info(f"Worden 2012 PGA GMICE: {GM}; low segment {GM2}")
assert GM == {"C1": 1.78, "C2": 1.55, "C3": -1.60, "C4": 3.70, "T1": 1.57}


def mmi_from_pga(pga_g: np.ndarray) -> np.ndarray:
    """Worden et al. (2012) MMI from PGA in g (ShakeMap wgrw12, without the residual term)."""
    la = np.log10(G_ACC * 100 * np.maximum(pga_g, 1e-12))       # log10 cm/s^2
    out = np.where(la < GM2["T1"], GM2["C1"] + GM2["C2"] * la,
                   np.where(la < GM["T1"], GM["C1"] + GM["C2"] * la, GM["C3"] + GM["C4"] * la))
    return np.clip(out, 1.0, 10.0)


def site_term(vs30: np.ndarray) -> np.ndarray:
    """Zhao 2006 site-class term (OpenQuake mapping of Vs30 to classes)."""
    return np.select([vs30 > 1100, vs30 > 600, vs30 > 300, vs30 > 200], [CA["CH"], CA["C1"], CA["C2"], CA["C3"]],
                     default=CA["C4"])


def zhao_ln_pga_cms2(mag, r, h, regime, site):
    """ln median PGA (cm/s^2), Zhao et al. (2006); regime 0 crustal, 1 interface, 2 intraslab."""
    hcap = np.clip(h, 0, 125.0)
    base = (CA["a"] * mag + CA["b"] * r - np.log(r + CA["c"] * np.exp(CA["d"] * mag))
            + (hcap >= 15.0) * CA["e"] * (hcap - 15.0) + site)
    crust = CA["WC"] + CA["QC"] * (mag - 6.3) ** 2                        # FR = 0 (rake unknown)
    inter = CI["SI"] + CI["QI"] * (mag - 6.3) ** 2 + CI["WI"]
    slab = (CS["SS"] + CS["SSL"] * np.log(np.where(r == 0, 0.1, r)) + CS["PS"] * (mag - 6.5)
            + CS["QS"] * (mag - 6.5) ** 2 + CS["WS"])
    return base + np.select([regime == 0, regime == 1], [crust, inter], default=slab)


# ── catalogue and tectonic regime ───────────────────────────────────────────────────────────────────────────
CAT = INP / "usgs_comcat_m45"
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= 5.0) & (E.time >= START) & (E.time < ENUM[2024])]
E = E.sort_values("time").reset_index(drop=True)
SCR.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(INP / "usgs_slab2/slab2.zip") as z:
    for nm in z.namelist():
        if any(nm.split("/")[-1].startswith(f"{s}_slab2_dep") for s in SLABS):
            z.extract(nm, SCR)
maxint = pd.read_csv(INP / "usgs_strec_config/maximum_interface_depths.csv", skipinitialspace=True)
maxint = dict(zip(maxint.zone.str.strip(), maxint.interface_max_depth))
zs = np.full((len(E), len(SLABS)), np.nan)
for k, s in enumerate(SLABS):
    f = glob.glob(str(SCR / "**" / f"{s}_slab2_dep*.grd"), recursive=True)[0]
    with rasterio.open(f) as rr:
        lon = E.longitude.to_numpy() % 360 if rr.bounds.left > 180 else E.longitude.to_numpy()
        vals = np.array([v[0] for v in rr.sample(zip(lon, E.latitude.to_numpy()))], float)
    zs[:, k] = -vals                                                   # Slab2 depths are negative km
dep = E.depth.to_numpy()
diff = np.abs(dep[:, None] - zs)
kbest = np.where(np.isfinite(zs).any(1), np.nanargmin(np.where(np.isfinite(diff), diff, np.inf), axis=1), -1)
zslab = np.where(kbest >= 0, zs[np.arange(len(E)), np.maximum(kbest, 0)], np.nan)
zone = np.array([SLABS[k] if k >= 0 else "" for k in kbest])
mx = np.array([maxint.get(z, np.nan) for z in zone])
has = np.isfinite(zslab)
interf = has & (np.abs(dep - zslab) <= DD_INTERF) & (dep <= mx)
intra = has & ~interf & (dep >= zslab - DD_INTRA)
regime = np.where(interf, 1, np.where(intra, 2, 0))
regime = np.where(~has, np.where(dep <= NOSLAB_CRUST, 0, 2), regime)
E["regime"] = regime
E["slab_zone"], E["slab_depth"] = zone, zslab
log.info(f"quakes {len(E):,}: with a slab model {int(has.sum()):,}; regime counts "
         + str(pd.Series(regime).map({0: "kerak", 1: "antarmuka", 2: "intraslab"}).value_counts().to_dict())
         + "; M >= 7 by regime " + str(E[E.mag >= 7].regime.map({0: "kerak", 1: "antarmuka", 2: "intraslab"})
                                       .value_counts().to_dict()))
E[["id", "time", "latitude", "longitude", "depth", "mag", "regime", "slab_zone", "slab_depth"]].to_csv(
    CLEAN / "p12_gempa_rezim.csv", index=False)

# ── ps2ff ratio table ────────────────────────────────────────────────────────────────────────────────────────
pt = pd.read_csv(INP / "ps2ff/Rrup_WC94_mechA_ar1p7_seis0_20_Ratios.csv", comment="#")
rep_grid = np.log(pt.Repi_km.to_numpy())
mag_grid = np.array([float(c[1:]) for c in pt.columns[1:]])
ratio_f = RegularGridInterpolator((rep_grid, mag_grid), pt.iloc[:, 1:].to_numpy(), bounds_error=False, fill_value=None)
log.info(f"ps2ff table: Repi {pt.Repi_km.min():.1f}-{pt.Repi_km.max():.0f} km, M {mag_grid.min()}-{mag_grid.max()}")

# ── units, Vs30 ──────────────────────────────────────────────────────────────────────────────────────────────
P04 = pd.read_stata(CLEAN / "p04_ide3_krb_B05.dta", columns=["uid"])
ID = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
U = pd.DataFrame({"uid": np.sort(P04.uid.unique())}).merge(ID, on="uid", how="left", validate="1:1")
U = U.merge(pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"]),
            on="unit_id", how="left", validate="1:1")
with rasterio.open(INP / "usgs_vs30/vs30_usgs_global_idn_window.tif") as rr:
    U["vs30"] = np.array([v[0] for v in rr.sample(zip(U.lon, U.lat))], float)
nmiss = int(U.vs30.isna().sum() + (U.vs30 <= 0).sum())
U["vs30"] = U.vs30.where(U.vs30 > 0, 760.0).fillna(760.0)
log.info(f"units {len(U):,}; Vs30 missing/invalid set to 760 m/s: {nmiss}; Vs30 quartiles "
         f"{U.vs30.quantile([.25, .5, .75]).round(0).tolist()}; site classes "
         + str(pd.cut(U.vs30, [0, 200, 300, 600, 1100, 9e9]).value_counts().sort_index().to_dict()))
ulat, ulon = np.radians(U.lat.to_numpy()), np.radians(U.lon.to_numpy())
SITE = site_term(U.vs30.to_numpy())


def ground(ii: np.ndarray, jj: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Median PGA (g) and MMI for unit indices ii and quake indices jj."""
    la2, lo2 = np.radians(E.latitude.to_numpy()[jj]), np.radians(E.longitude.to_numpy()[jj])
    h = np.sin((la2 - ulat[ii]) / 2) ** 2 + np.cos(ulat[ii]) * np.cos(la2) * np.sin((lo2 - ulon[ii]) / 2) ** 2
    repi = np.maximum(2 * R_EARTH * np.arcsin(np.sqrt(np.clip(h, 0, 1))), 0.1)
    mg, hd, rg = E.mag.to_numpy()[jj], E.depth.to_numpy()[jj], E.regime.to_numpy()[jj]
    rr_ = repi * ratio_f(np.column_stack([np.log(np.minimum(repi, pt.Repi_km.max())), np.clip(mg, 4, 9)]))
    r = np.select([rg == 0, rg == 1], [rr_, np.sqrt(rr_ ** 2 + np.maximum(0, hd - 20) ** 2)],
                  default=np.sqrt(repi ** 2 + hd ** 2))
    pga = np.exp(zhao_ln_pga_cms2(mg, r, hd, rg, SITE[ii])) * 0.01 / G_ACC
    return pga, mmi_from_pga(pga)


# ── validation against ShakeMap ─────────────────────────────────────────────────────────────────────────────
A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
evx, ux = pd.Series(np.arange(len(E)), index=E.id), pd.Series(np.arange(len(U)), index=U.unit_id)
A = A[A.event_id.isin(evx.index) & A.unit_id.isin(ux.index)].copy()
A["j"], A["i"] = evx[A.event_id].to_numpy(), ux[A.unit_id].to_numpy()
_, A["mmi_v4"] = ground(A.i.to_numpy(), A.j.to_numpy())
ns: dict = {"__name__": "p08_part"}
p08 = (V2 / "1. dofiles/p08_paparan_ma_bh.py").read_text()
cut = p08.index("# ── 2. sparse kernels")
exec(compile(p08[:cut].replace('mode="w"', 'mode="a"').replace("p08_paparan_ma_bh.log", "p12_paparan_gmpe.log"),
             "p08_part", "exec"), ns)
assert len(ns["E"]) == len(E) and (ns["E"].id.to_numpy() == E.id.to_numpy()).all()
Xv = ns["design"](E.mag.to_numpy()[A.j], ns["rhypo"](A.i.to_numpy(), A.j.to_numpy()))
A["mmi_v3"] = Xv @ ns["coef"]
A["mmi_allen"] = Xv @ ns["ALLEN_B"]
A["regime"] = E.regime.to_numpy()[A.j]
A["test"] = E.time.dt.year.to_numpy()[A.j] >= 2012
rows = []
for nm in ("mmi_v4", "mmi_v3", "mmi_allen"):
    for part, msk in (("semua", np.ones(len(A), bool)), ("gempa >= 2012", A.test.to_numpy())):
        for rg, rl in ((None, "semua rezim"), (0, "kerak"), (1, "antarmuka"), (2, "intraslab")):
            mm = msk & (np.ones(len(A), bool) if rg is None else (A.regime.to_numpy() == rg))
            if mm.sum() == 0:
                continue
            pr, ob = A[nm].to_numpy()[mm], A.mmi_mean.to_numpy()[mm]
            rel = (ob >= 5) | (pr >= 5)
            tp, fp, fn = ((pr >= 6) & (ob >= 6)).sum(), ((pr >= 6) & (ob < 6)).sum(), ((pr < 6) & (ob >= 6)).sum()
            rows.append(dict(model=nm, sampel=part, rezim=rl, n=int(mm.sum()), mae=float(np.abs(pr - ob).mean()),
                             mae_relevan=float(np.abs(pr - ob)[rel].mean()) if rel.any() else np.nan,
                             bias_relevan=float((pr - ob)[rel].mean()) if rel.any() else np.nan,
                             spearman=float(stats.spearmanr(pr, ob).statistic), vi_benar=int(tp), vi_palsu=int(fp),
                             vi_terlewat=int(fn), f1_vi=float(2 * tp / (2 * tp + fp + fn)) if tp else 0.0))
VAL = pd.DataFrame(rows)
VAL.to_csv(TAB / "p12_validasi.csv", index=False)
log.info("validation against ShakeMap MMI (v4 = Zhao 2006 + ps2ff + Vs30 + regime; v3 = calibrated kernel):\n"
         + VAL.round(3).to_string(index=False))

# ── kernel for all unit x quake pairs ───────────────────────────────────────────────────────────────────────
ri, rj, rp, rs = [], [], [], []
for j0 in range(0, len(E), 300):
    j = np.arange(j0, min(j0 + 300, len(E)))
    ii, jj = np.meshgrid(np.arange(len(U)), j, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    pga, mmi = ground(ii, jj)
    k = mmi >= MMI_FLOOR
    ri.append(ii[k]), rj.append(jj[k]), rp.append(pga[k]), rs.append((mmi[k] >= MMI_STRONG).astype(float))
ri, rj = np.concatenate(ri), np.concatenate(rj)
KP = sparse.csr_matrix((np.concatenate(rp), (ri, rj)), shape=(len(U), len(E)))
KS = sparse.csr_matrix((np.concatenate(rs), (ri, rj)), shape=(len(U), len(E)))
log.info(f"pairs with predicted MMI >= 5: {KP.nnz:,} ({int((KP.getnnz(0) > 0).sum()):,} quakes); >= 6: "
         f"{int(KS.sum()):,}; PGA of those pairs: median {np.median(KP.data):.3f} g, p90 {np.quantile(KP.data, .9):.3f} g")


def wmat(times: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Quake x wave weights: cumulative indicator, discounted 15-year window, plain 15-year window."""
    Wc, Wd, W15 = (np.zeros((len(times), len(WAVES))) for _ in range(3))
    for c, w in enumerate(WAVES):
        age = (np.datetime64(ENUM[w]) - times) / np.timedelta64(1, "D") / 365.25
        Wc[:, c] = age > 0
        ok = (age > 0) & (age <= M_YEARS)
        Wd[ok, c] = 2.0 ** (-age[ok] / HALF)
        W15[ok, c] = 1.0
    return Wc, Wd, W15


t_obs = E.time.to_numpy()
Wc, Wd, W15 = wmat(t_obs)
C, MA, N15 = KP @ Wc, KP @ Wd, KS @ W15
rng = np.random.default_rng(SEED)
sC, sMA = np.zeros_like(C), np.zeros_like(MA)
for r in range(NDRAW):
    a, b, _ = wmat(rng.permutation(t_obs))
    sC += KP @ a
    sMA += KP @ b
muC, muMA = sC / NDRAW, sMA / NDRAW
log.info(f"BH: corr(C, muC) {np.corrcoef(C.ravel(), muC.ravel())[0, 1]:.3f}; corr(MA, muMA) "
         f"{np.corrcoef(MA.ravel(), muMA.ravel())[0, 1]:.3f}; units with C = 0 in 2024 {int((C[:, -1] == 0).sum()):,}; "
         "N15 (>= VI in 15 y) in 2024: " + str(pd.Series(N15[:, -1]).clip(upper=3).value_counts().sort_index().to_dict()))
PX = pd.concat([pd.DataFrame({"uid": U.uid, "wave": w, "C": C[:, k], "muC": muC[:, k], "MA": MA[:, k],
                              "muMA": muMA[:, k], "N15": N15[:, k]}) for k, w in enumerate(WAVES)], ignore_index=True)
PX.to_parquet(CLEAN / "p12_paparan_gmpe.parquet", index=False)
old = pd.read_parquet(CLEAN / "p08_paparan_ma_bh.parquet", columns=["uid", "wave", "MA"]).rename(columns={"MA": "MA_v3"})
cmpx = PX.merge(old, on=["uid", "wave"])
log.info(f"Spearman MA v4 vs v3: {cmpx.MA.corr(cmpx.MA_v3, method='spearman'):.3f}")

for nm, b in BASES.items():
    S = pd.read_stata(CLEAN / f"p04_ide3_krb_{nm}.dta", columns=["uid", "t", "wave", "prov", "kabn", "y"])
    S = S.merge(PX, on=["uid", "wave"], how="left", validate="1:1")
    assert S.C.notna().all()
    sc, sm = S.C.std(), (S.MA - S.muMA).std()
    S["C_sd"], S["muC_sd"], S["Cx_sd"] = S.C / sc, S.muC / sc, (S.C - S.muC) / sc
    S["MAx_sd"] = (S.MA - S.muMA) / sm
    S["C_sdval"] = sc
    first = S[S.t == 1].set_index("uid").C
    stay = S.groupby("uid").C.apply(lambda s: s.nunique() == 1)
    log.info(f"{nm}: units {S.uid.nunique():,}; period-one dose zero {int((first == 0).sum()):,}; dose never changes "
             f"{int(stay.sum()):,}; SD C {sc:.3f} g")
    p_ = CLEAN / f"p12_dosis_krb_{nm}.dta"
    S.to_stata(p_, write_index=False, version=118)
    log.info(f"written {p_.name} rows {len(S):,} sha256 {hashlib.sha256(p_.read_bytes()).hexdigest()[:16]}")
log.info("# done")
