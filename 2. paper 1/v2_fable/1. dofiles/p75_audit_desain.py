"""
p75_audit_desain.py  (v2_fable; deviations D106 and D106a, logged BEFORE this code)
-------------------
Step 3 of plans/2026-11-23_perbaikan_katalog_indeks.md: audit of the assignment design on the wide catalogue,
candidate A (chain of p73_umum / p74), 17,505 balanced KRB 4 units, schedule v2, waves 2011-2024.

HARD RULE: no coefficient of the OBSERVED exposure on conflict is computed or logged anywhere. The outcome y is read
in block 3c only, as a FIXED outcome paired with a COUNTERFACTUAL catalogue as the "realised" exposure, the reference
distribution coming from the other counterfactual catalogues.

3a  mu of G, N, L, N x L and K under S1 (global permutation of quake dates), S2 (permutation of quake dates within
    zone), S3 (sequence start dates permuted within zone; = p74) and S4 (one circular shift per zone, as p71);
    2,000 draws each, seed 20261210; saved for step 4. Cross-scheme correlations of mu and of (measure - mu).
3b  exchangeability per Slab2 zone, wide against old catalogue (diagnostic code of p66 executed).
3c  design-based size (as MC-2 of D102), 400 stored catalogues per scheme (S3, S4) and spec: G model; N, L model;
    N, L, H model (H = (N - mu_N)(L - mu_L) recentred); equality per raw unit gamma_N/SD(N) - gamma_L/SD(L) with the
    restricted plug-in RI (common beta imposed). Null designs N0 (no effect at all) and N1 (partial null: the other
    coefficients fixed at -0.5 pp per SD on the realised counterfactual exposure, a stylised value, not an estimate).
3d  Borusyak-Hull balance: predetermined, time-invariant characteristics from non-outcome files regressed on the
    recentred G~ and on (N~, L~), per wave with province effects and pooled with province x wave effects; RI p from
    2,000 catalogues (seed 20261212) under S3 and S4; joint test = sum of partial R2 over characteristics.
3e  identifying-variation shares by sequence under the S4 recentring, next to S3.
Code executed from sources: p73_umum (catalogue, zones, sequences, Allen, Kern, weights, S3 draw), p74 (gnl, frek,
shares), p14 (S1, S2 draw), p71 (S4 draw), p66 (exchangeability diagnostics), p63 (demean).
Input : as p74; 4. cleandata/p74_indeks_lebar.parquet (checks); c11_units_titik_CAS26.parquet, c11_units_peta_CAS26.gpkg,
        d10_panel_paparan_v3_vi.dta (uid, unit_id); 00. input/{usgs_vs30, gem_faults}; GHS-POP 2005 zip (as p66);
        p04_ide3_krb_B11.dta: column prov; column y ONLY in block 3c.
Output: 4. cleandata/p75_mu_skema.parquet (internal); 5. output/tables/p75_{mu_skema,pertukaran,identifikasi_s4,ciri,
        keseimbangan,ukuran,cek}.csv (aggregates only); 2. log/p75_audit_desain.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p75_audit_desain.py"   (smoke: P75_SMOKE=1 P75_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
SMOKE = os.environ.get("P75_SMOKE", "0") == "1"
log = K.get_log("p75_audit_desain" + ("_smoke" if SMOKE else ""))
NMU, NRI, NSTORE, NSIM = (20, 30, 12, 200) if SMOKE else (2000, 2000, 400, 2000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT_TAB = Path(os.environ["P75_OUT"]) if SMOKE else K.TAB
OUT_CLEAN = Path(os.environ["P75_OUT"]) if SMOKE else K.CLEAN
EN, cB, cP, DEC, HALF, NW5, B11, T0, T_MULAI = U.EN, U.cB, U.cP, U.DEC, U.HALF, U.NW5, U.B11, U.T0, U.T_MULAI
CEK = []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def save(name: str, df: pd.DataFrame, show: bool = True) -> None:
    df.to_csv(OUT_TAB / f"p75_{name}.csv", index=False)
    if show:
        with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 150, "display.max_rows", 500):
            log.info(f"table p75_{name}.csv:\n" + df.round(4).to_string(index=False))


# ── chain on the wide catalogue (as p74) ─────────────────────────────────────────────────────────────────────
S = U.satuan()
N = len(S["uid"])
ipe = U.allen_ipe()
EL, EO = U.kernel_katalog(U.katalog(K.INPUT / "usgs_comcat_m45_lebar")), U.kernel_katalog(U.katalog(K.INPUT / "usgs_comcat_m45"))
ML, MO = U.mesin(EL), U.mesin(EO)
NQ, tq, w_gmpe, w_new, heads, zones, seq = len(EL), ML["tq"], ML["w_gmpe"], ML["w_new"], ML["heads"], ML["zones"], ML["seq"]
KA = U.kernel_allen(S["lat_r"], S["lon_r"], EL, ipe)
coo = KA.tocoo()
kern = ML["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
GST = np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0])
P74 = (HERE / "p74_indeks_lebar.py").read_text()
G74 = dict(np=np, cB=cB, cP=cP, DEC=DEC, N=N, NW5=NW5, kern=kern, GST=GST)
exec(compile(P74[P74.index("def gnl(KK"):P74.index("OLD = gnl(KO")], "p74_gnl", "exec"), G74)
exec(compile(P74[P74.index("def frek(Wg"):P74.index("def ukur(t")], "p74_frek", "exec"), G74)
gnl, frek = G74["gnl"], G74["frek"]
member, offset = np.searchsorted(heads, seq), tq - tq[seq]
byzone = [np.flatnonzero(zones[heads] == z_) for z_ in np.unique(zones[heads])]
assert (heads[member] == seq).all()
P14 = (HERE / "p14_paparan_v41.py").read_text()
G14 = dict(np=np, t_obs=tq, zone_idx={z_: np.flatnonzero(zones == z_) for z_ in np.unique(zones)}, heads=heads,
           head_by_zone={z_: np.flatnonzero(zones[heads] == z_) for z_ in np.unique(zones[heads])}, member_head=member, offset=offset)
exec(compile(P14[P14.index("def draw(scheme"):P14.index("MU, STATS = {}, []")], "p14_draw", "exec"), G14)
P71 = (HERE / "p71_koreksi.py").read_text()
G71 = dict(np=np, tq=tq, heads=heads, byzone=byzone, EN=EN, T_MULAI=T_MULAI, member=member, offset=offset)
exec(compile(P71[P71.index("def draw4(rng)"):P71.index("def mu_loop(drawer")], "p71_draw4", "exec"), G71)
DRAW = {"S1": lambda r: G14["draw"]("S1", r), "S2": lambda r: G14["draw"]("S2", r), "S3": ML["draw"], "S4": G71["draw4"]}
e_ = np.abs(G14["draw"]("S3", np.random.default_rng(7)) - ML["draw"](np.random.default_rng(7))).max()
cek("A0 draw('S3') of p14 on the wide catalogue = draw() of p56 (max |diff| days)", f"{e_:.1e}", e_ == 0,
    f"zones {len(byzone)}; sequences {len(heads):,} ({int((tq[heads] >= T_MULAI).sum()):,} since 2000)")


def ukur(t: np.ndarray) -> dict:
    Wg = w_gmpe(t, HALF)
    d = gnl(KA, Wg, w_new(t))
    d["NL"], d["K"] = d["N"] * d["L"], frek(Wg)
    return d


OBS = ukur(tq)
PQ74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda c: PQ74.pivot(index="uid", columns="wave", values=c).reindex(index=S["uid"], columns=B11).to_numpy()   # noqa: E731
e_ = max(np.abs(OBS[k] - piv(k)).max() for k in ("G", "N", "L", "K"))
cek("A1 observed G, N, L, K = p74_indeks_lebar.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)

# ── 3a: mu under the four schemes ────────────────────────────────────────────────────────────────────────────
KEYS = ["G", "N", "L", "NL", "K"]
MUS = {}
for sch, dr in DRAW.items():
    rng, acc = np.random.default_rng(SEED_MU), {k: np.zeros((N, NW5)) for k in KEYS}
    for b in range(NMU):
        D = ukur(dr(rng))
        for k in KEYS:
            acc[k] += D[k]
        if (b + 1) % 500 == 0:
            log.info(f"  3a mu {sch}: {b + 1}/{NMU}")
    MUS[sch] = {k: v / NMU for k, v in acc.items()}
if not SMOKE:
    e_ = max(np.abs(MUS["S3"][k] - piv("mu_" + k)).max() for k in KEYS)
    cek("A2 mu under S3 recomputed here = p74_indeks_lebar.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
frames = []
for j, w in enumerate(B11):
    df = pd.DataFrame({"uid": S["uid"], "wave": w})
    for sch in DRAW:
        for k in KEYS:
            df[f"mu_{k}_{sch}"] = MUS[sch][k][:, j]
    frames.append(df)
pd.concat(frames, ignore_index=True).to_parquet(OUT_CLEAN / "p75_mu_skema.parquet", index=False)
log.info(f"written p75_mu_skema.parquet: mu of {KEYS} under {list(DRAW)}, {NMU} draws each, seed {SEED_MU}")
PR = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "prov"]).drop_duplicates("uid").set_index("uid").prov.reindex(S["uid"])
assert PR.notna().all()
prov_i = np.unique(PR.to_numpy(), return_inverse=True)[1]
G63 = dict(np=np, prov_i=prov_i, prov_n=np.bincount(prov_i).astype(float))
P63 = (HERE / "p63_twfe_allen.py").read_text()
exec(compile(P63[P63.index("def demean(A"):P63.index("def cl_se(A")], "p63_demean", "exec"), G63)
demean = G63["demean"]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}
cc = lambda a, b: float(np.corrcoef(np.ravel(a), np.ravel(b))[0, 1])   # noqa: E731
wu = lambda A: (A - A.mean(1, keepdims=True)).ravel()              # noqa: E731
MT = []
for sch in DRAW:
    for k in ("G", "N", "L", "K"):
        MT.append(dict(baris=f"{sch}", ukuran=k, rata_teramati=OBS[k].mean(), rata_mu=MUS[sch][k].mean(), kor_teramati_mu=cc(OBS[k], MUS[sch][k]),
                       sd_selisih_dalam_satuan=float(wu(OBS[k] - MUS[sch][k]).std(ddof=1)),
                       sd_selisih_spek2=float(demean(OBS[k] - MUS[sch][k], "P").std(ddof=1))))
    h = MUS[sch]["NL"] - MUS[sch]["N"] * MUS[sch]["L"]
    MT.append(dict(baris=f"{sch}", ukuran="E*[H] = mu_NL - mu_N mu_L", rata_mu=h.mean(),
                   rata_teramati=((OBS["N"] - MUS[sch]["N"]) * (OBS["L"] - MUS[sch]["L"])).mean()))
for a in ("S1", "S2", "S4"):
    for k in ("G", "N", "L", "K"):
        MT.append(dict(baris=f"{a} ~ S3", ukuran=k, kor_mu=cc(MUS[a][k], MUS["S3"][k]), kor_mu_dalam_satuan=cc(wu(MUS[a][k]), wu(MUS["S3"][k])),
                       kor_mu_spek2=cc(demean(MUS[a][k], "P"), demean(MUS["S3"][k], "P")),
                       kor_selisih=cc(OBS[k] - MUS[a][k], OBS[k] - MUS["S3"][k]),
                       kor_selisih_dalam_satuan=cc(wu(OBS[k] - MUS[a][k]), wu(OBS[k] - MUS["S3"][k])),
                       kor_selisih_spek2=cc(demean(OBS[k] - MUS[a][k], "P"), demean(OBS[k] - MUS["S3"][k], "P"))))
save("mu_skema", pd.DataFrame(MT))

# ── 3b: exchangeability diagnostics (p66 code), wide against old catalogue ───────────────────────────────────
P66 = (HERE / "p66_cek_pra_pap.py").read_text()
seg66 = P66[P66.index("def ks_exp_stat(x"):P66.index('save("c3_poisson", POdf)')]
PO = []
for nm, M_ in (("lebar", ML), ("lama", MO)):
    ns = dict(np=np, pd=pd, stats=stats, tq=M_["tq"], heads=M_["heads"], zones=M_["zones"], T0=T0, T_MULAI=T_MULAI, EN=EN, NSIM=NSIM)
    exec(compile(seg66, "p66_poisson", "exec"), ns)
    PO.append(ns["POdf"].assign(katalog=nm))
POdf = pd.concat(PO, ignore_index=True)
POdf = POdf[["katalog"] + [c for c in POdf.columns if c != "katalog"]]
save("pertukaran", POdf, show=False)
with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_rows", 500):
    log.info("3b exchangeability of declustered sequence start dates per zone (Luen & Stark 2012; low power in small zones):\n"
             + POdf[["katalog", "periode", "zona", "n_rangkaian", "indeks_dispersi", "p_dua_sisi", "ks_eksp_p_lilliefors", "ks_seragam_p",
                     "tolak_dispersi_5pct", "tolak_eksponensial_5pct", "tolak_seragam_5pct"]].round(4).to_string(index=False))

# ── 3e: identifying-variation shares by sequence, S4 recentring next to S3 ───────────────────────────────────
Wg_obs, Wn_obs = w_gmpe(tq, HALF), w_new(tq)
new12 = np.flatnonzero(EL.luar_kotak_lama.to_numpy() & (EL.mag.to_numpy() >= 8.0) & (EL.time.dt.strftime("%Y-%m-%d").to_numpy() == "2012-04-11"))
G74s = dict(np=np, NS_=len(ML["sq_codes"]), NW5=NW5, kern=kern, hd=tq[ML["sq_codes"]], EN=EN, cB=cB, seq12=np.unique(ML["SIDX"][new12]),
            lab=ML["label"], U=U)
exec(compile(P74[P74.index("def shares(Rm"):P74.index("W_G, W_N, W_L = ")], "p74_shares", "exec"), G74s)
shares = G74s["shares"]
W_G, W_N, W_L = Wg_obs[:, cB], Wg_obs[:, cB] * Wn_obs, Wg_obs[:, cP] * DEC[None, :]
sdv = {k: OBS[k].std(ddof=1) for k in ("G", "N", "L")}
IDN = []
for sch in ("S3", "S4"):
    for sp, fe in SPECS.items():
        X = {k: demean((OBS[k] - MUS[sch][k]) / sdv[k], fe) for k in ("G", "N", "L")}
        IDN.append(dict(skema=sch, spek=sp, regresor="G~", **shares(X["G"].reshape(N, NW5), W_G, sdv["G"])))
        rN = X["N"] - X["L"] * (X["L"] @ X["N"]) / (X["L"] @ X["L"])
        rL = X["L"] - X["N"] * (X["N"] @ X["L"]) / (X["N"] @ X["N"])
        IDN.append(dict(skema=sch, spek=sp, regresor="N~ | L~", **shares(rN.reshape(N, NW5), W_N, sdv["N"])))
        IDN.append(dict(skema=sch, spek=sp, regresor="L~ | N~", **shares(rL.reshape(N, NW5), W_L, sdv["L"])))
IDdf = pd.DataFrame(IDN)
save("identifikasi_s4", IDdf)
if not SMOKE:
    o74 = pd.read_csv(K.TAB / "p74_identifikasi.csv")
    a_ = o74[o74.spek.isin(SPECS)].n_efektif.to_numpy()
    b_ = IDdf[IDdf.skema == "S3"].n_efektif.to_numpy()
    cek("E0 S3 identifying-variation table recomputed here = p74_identifikasi.csv (max |diff| effective number)", f"{np.abs(a_ - b_).max():.1e}",
        np.abs(a_ - b_).max() < 1e-8)

# ── 3d: predetermined characteristics (non-outcome files only) ───────────────────────────────────────────────
import geopandas as gpd  # noqa: E402
import rasterio  # noqa: E402
import shapely  # noqa: E402
from rasterio import features  # noqa: E402
from rasterio.windows import from_bounds  # noqa: E402

ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(S["uid"])
assert ID.notna().all()
TT = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat", "area_km2"]).set_index("unit_id").reindex(ID.to_numpy())
assert np.abs(np.radians(TT.lat.to_numpy()) - S["lat_r"]).max() < 1e-12
CH = pd.DataFrame(index=np.arange(N))
CH["log luas poligon (km2)"] = np.log(TT.area_km2.to_numpy())
with rasterio.open(K.INPUT / "usgs_vs30/vs30_usgs_global_idn_window.tif") as rr:
    v = np.array([x[0] for x in rr.sample(zip(TT.lon, TT.lat))], float)
CH["Vs30 USGS di titik satuan (m/s)"] = np.where(v > 0, v, np.nan)
FL = gpd.read_file(K.INPUT / "gem_faults/gem_active_faults_harmonized.geojson", bbox=(89, -17, 147, 12)).to_crs(4087)
pts = gpd.GeoSeries(gpd.points_from_xy(TT.lon, TT.lat), crs=4326).to_crs(4087)
tree = shapely.STRtree(FL.geometry.to_numpy())
CH["log jarak ke sesar aktif GEM terdekat (km)"] = np.log(np.maximum(tree.query_nearest(pts.to_numpy(), return_distance=True, all_matches=False)[1] / 1000.0, 0.1))
GHS_ZIP = Path("/Users/billytulungen/PhD Project/0. dataset/gempa/usgs_comcat_global_m55_1989_2024/aux_ghspop/GHS_POP_E2005_GLOBE_R2023A_4326_30ss_V1_0.zip")
GP = gpd.read_file(K.CLEAN / "c11_units_peta_CAS26.gpkg", layer="units", columns=["unit_id"])
GP = GP[GP.unit_id.isin(set(ID))].set_index("unit_id").geometry.reindex(ID.to_numpy())
with rasterio.open(f"zip://{GHS_ZIP}!GHS_POP_E2005_GLOBE_R2023A_4326_30ss_V1_0.tif") as rr:
    win = from_bounds(94, -12, 142, 7, rr.transform).round_offsets().round_lengths()
    POP, TR = rr.read(1, window=win).astype(float), rr.window_transform(win)
POP[POP < 0] = np.nan
dx, dy, x0, y0 = TR.a, TR.e, TR.c, TR.f
pop = np.full(N, np.nan)
for i, g_ in enumerate(GP.to_numpy()):
    if g_ is None or g_.is_empty:
        continue
    g_ = shapely.force_2d(g_)
    bx0, by0, bx1, by1 = g_.bounds
    c0, c1 = max(int(np.floor((bx0 - x0) / dx)), 0), min(int(np.ceil((bx1 - x0) / dx)), POP.shape[1])
    r0, r1 = max(int(np.floor((by1 - y0) / dy)), 0), min(int(np.ceil((by0 - y0) / dy)), POP.shape[0])
    if c1 <= c0 or r1 <= r0:
        continue
    sub = POP[r0:r1, c0:c1]
    trs = rasterio.Affine(dx, 0, x0 + c0 * dx, 0, dy, y0 + r0 * dy)
    for touched in (False, True):
        m = features.geometry_mask([g_], out_shape=sub.shape, transform=trs, invert=True, all_touched=touched)
        tot = np.nansum(np.where(m, sub, 0.0))
        if tot > 0:
            pop[i] = tot
            break
CH["log kepadatan GHS-POP 2005 (jiwa/km2)"] = np.log(pop / TT.area_km2.to_numpy())
CH["lintang titik satuan"], CH["bujur titik satuan"] = TT.lat.to_numpy(), TT.lon.to_numpy()
del POP, GP
SRC = {"log luas poligon (km2)": "4. cleandata/c11_units_titik_CAS26.parquet (area_km2)",
       "Vs30 USGS di titik satuan (m/s)": "00. input/usgs_vs30/vs30_usgs_global_idn_window.tif",
       "log jarak ke sesar aktif GEM terdekat (km)": "00. input/gem_faults/gem_active_faults_harmonized.geojson (lantai 0,1 km; EPSG:4087)",
       "log kepadatan GHS-POP 2005 (jiwa/km2)": "GHS_POP_E2005_GLOBE_R2023A 30 arcsec x c11_units_peta_CAS26.gpkg; dibagi area_km2",
       "lintang titik satuan": "c11_units_titik_CAS26.parquet", "bujur titik satuan": "c11_units_titik_CAS26.parquet"}
CI = pd.DataFrame([dict(ciri=c, sumber=SRC[c], n_tersedia=int(CH[c].notna().sum()), n_kosong_tidak_diisi=int(CH[c].isna().sum()), rata=CH[c].mean(),
                        sd=CH[c].std(), p10=CH[c].quantile(.1), p50=CH[c].median(), p90=CH[c].quantile(.9)) for c in CH.columns])
save("ciri", CI)
log.info("3d not available locally and not used: elevation and slope (the Copernicus DEM folder holds tile lists only), distance to coast "
         "(no coastline file), mean KRB class (village-level GADM file only; majority class is 4 for every sample unit). PODES 2005/2008 not opened.")
masks = {}
for c in CH.columns:
    masks.setdefault(CH[c].notna().to_numpy().tobytes(), []).append(c)
BAL = []                                                          # per mask: rows, province index, standardised province-demeaned characteristics
for key, cols in masks.items():
    m = np.frombuffer(key, bool)
    pidx = np.unique(prov_i[m], return_inverse=True)[1]
    pn = np.bincount(pidx).astype(float)
    Cm = CH.loc[m, cols].to_numpy(float)
    Cm = Cm / Cm.std(0, ddof=1)
    Cm = Cm - np.column_stack([(np.bincount(pidx, Cm[:, j]) / pn)[pidx] for j in range(Cm.shape[1])])
    BAL.append(dict(m=m, pidx=pidx, pn=pn, C=Cm, cols=cols, tss=(Cm ** 2).sum(0)))


def bal_stat(D: dict, mu: dict) -> dict:
    """Coefficients of every characteristic on recentred exposure (per SD), per wave and pooled; joint statistics."""
    out = {}
    X = {k: (D[k] - mu[k]) / sdv[k] for k in ("G", "N", "L")}
    for B_ in BAL:
        xd = {}
        for k in X:
            x = X[k][B_["m"]]
            xd[k] = x - np.column_stack([(np.bincount(B_["pidx"], x[:, j]) / B_["pn"])[B_["pidx"]] for j in range(NW5)])
        xc = {k: xd[k].T @ B_["C"] for k in xd}                    # 5 x nc
        xx = {k: (xd[k] ** 2).sum(0) for k in xd}                  # 5
        nl = (xd["N"] * xd["L"]).sum(0)
        for ci, c in enumerate(B_["cols"]):
            out[c, "G", "wave"] = xc["G"][:, ci] / xx["G"]
            out[c, "G", "pool"] = xc["G"][:, ci].sum() / xx["G"].sum()
            det = xx["N"] * xx["L"] - nl ** 2
            out[c, "N", "wave"] = (xx["L"] * xc["N"][:, ci] - nl * xc["L"][:, ci]) / det
            out[c, "L", "wave"] = (xx["N"] * xc["L"][:, ci] - nl * xc["N"][:, ci]) / det
            a11, a22, a12, b1, b2 = xx["N"].sum(), xx["L"].sum(), nl.sum(), xc["N"][:, ci].sum(), xc["L"][:, ci].sum()
            dt = a11 * a22 - a12 ** 2
            bn, bl = (a22 * b1 - a12 * b2) / dt, (a11 * b2 - a12 * b1) / dt
            out[c, "N", "pool"], out[c, "L", "pool"] = bn, bl
            out[c, "R2_G"] = xc["G"][:, ci].sum() ** 2 / (xx["G"].sum() * NW5 * B_["tss"][ci])
            out[c, "R2_NL"] = (bn * b1 + bl * b2) / (NW5 * B_["tss"][ci])
    out["Q_G"] = sum(out[c, "R2_G"] for c in CH.columns)
    out["Q_NL"] = sum(out[c, "R2_NL"] for c in CH.columns)
    return out


KS_ = []
for sch in ("S3", "S4"):
    o = bal_stat(OBS, MUS[sch])
    rng, R = np.random.default_rng(SEED_RI), []
    for b in range(NRI):
        R.append(bal_stat(ukur(DRAW[sch](rng)), MUS[sch]))
        if (b + 1) % 500 == 0:
            log.info(f"  3d balance {sch}: {b + 1}/{NRI}")
    for c in CH.columns:
        for reg in ("G", "N", "L"):
            ob, dr_ = o[c, reg, "pool"], np.array([r[c, reg, "pool"] for r in R])
            KS_.append(dict(skema=sch, ciri=c, regresor={"G": "G~ (sendiri)", "N": "N~ (bersama L~)", "L": "L~ (bersama N~)"}[reg], lingkup="gabungan, FE provinsi x gelombang",
                            beta_sd_ciri_per_sd_paparan=ob, p_ri=float((np.abs(dr_) >= abs(ob) - 1e-15).mean()), sd_nol=dr_.std(ddof=1),
                            n_satuan=int(CH[c].notna().sum()), n_tarikan=NRI))
            obw, drw = o[c, reg, "wave"], np.array([r[c, reg, "wave"] for r in R])
            for j, w in enumerate(B11):
                KS_.append(dict(skema=sch, ciri=c, regresor={"G": "G~ (sendiri)", "N": "N~ (bersama L~)", "L": "L~ (bersama N~)"}[reg], lingkup=f"gelombang {w}, FE provinsi",
                                beta_sd_ciri_per_sd_paparan=obw[j], p_ri=float((np.abs(drw[:, j]) >= abs(obw[j]) - 1e-15).mean()),
                                sd_nol=drw[:, j].std(ddof=1), n_satuan=int(CH[c].notna().sum()), n_tarikan=NRI))
        for q_, lab_ in (("R2_G", "R2 parsial ciri pada G~"), ("R2_NL", "R2 parsial ciri pada (N~, L~)")):
            dr_ = np.array([r[c, q_] for r in R])
            KS_.append(dict(skema=sch, ciri=c, regresor=lab_, lingkup="gabungan, FE provinsi x gelombang", beta_sd_ciri_per_sd_paparan=o[c, q_],
                            p_ri=float((dr_ >= o[c, q_] - 1e-15).mean()), sd_nol=dr_.std(ddof=1), n_satuan=int(CH[c].notna().sum()), n_tarikan=NRI))
    for q_, lab_ in (("Q_G", "UJI GABUNGAN: jumlah R2 parsial semua ciri pada G~"), ("Q_NL", "UJI GABUNGAN: jumlah R2 parsial semua ciri pada (N~, L~)")):
        dr_ = np.array([r[q_] for r in R])
        KS_.append(dict(skema=sch, ciri="semua ciri", regresor=lab_, lingkup="gabungan, FE provinsi x gelombang", beta_sd_ciri_per_sd_paparan=o[q_],
                        p_ri=float((dr_ >= o[q_] - 1e-15).mean()), sd_nol=dr_.std(ddof=1), n_satuan=N, n_tarikan=NRI))
KSdf = pd.DataFrame(KS_)
save("keseimbangan", KSdf, show=False)
with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_rows", 500, "display.max_colwidth", 60):
    log.info("3d balance, pooled rows (characteristic in SD units per SD of the recentred exposure; RI p):\n"
             + KSdf[KSdf.lingkup.str.startswith("gabungan")].drop(columns=["lingkup", "n_tarikan"]).round(4).to_string(index=False))
    pw = KSdf[KSdf.lingkup.str.startswith("gelombang")]
    log.info(f"3d balance, per-wave rows: {len(pw)} tests, share with RI p < 0.05: {float((pw.p_ri < .05).mean()):.3f}, p < 0.10: "
             f"{float((pw.p_ri < .10).mean()):.3f}; by scheme p < 0.05 {pw.groupby('skema').p_ri.apply(lambda s_: round(float((s_ < .05).mean()), 3)).to_dict()}")
cek("Z0 parts 3a, 3b, 3d, 3e finished before the outcome column is read; no outcome was used in them", "exposure and characteristics only", True)

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3c: design-based size. The ONLY block that reads y; y is never paired with the observed exposure.
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
SY = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "kabn", "y"])
Yw = SY.pivot(index="uid", columns="wave", values="y").reindex(index=S["uid"], columns=B11)
assert Yw.notna().all().all()
Y = Yw.to_numpy(float)
kab_i = np.unique(SY.drop_duplicates("uid").set_index("uid").kabn.reindex(S["uid"]).to_numpy(), return_inverse=True)[1]
NG = int(kab_i.max()) + 1
GI = np.repeat(kab_i, NW5)
csum = lambda v: np.bincount(GI, v, minlength=NG)                  # noqa: E731
sdH = sdv["N"] * sdv["L"]
SCALE = np.array([sdv["N"], sdv["L"]])
log.info(f"3c: {N:,} units, {NG} districts; y is used as a fixed outcome against counterfactual catalogues only; effect size of the partial-null "
         f"design N1: -0.5 pp per SD on the realised counterfactual exposure")


def xcols(D: dict, mu: dict, fe: str) -> np.ndarray:
    """Recentred, scaled, FE-demeaned columns [G, N, L, H] of one catalogue (n x 4)."""
    dn, dl = D["N"] - mu["N"], D["L"] - mu["L"]
    return np.column_stack([demean((D["G"] - mu["G"]) / sdv["G"], fe), demean(dn / sdv["N"], fe), demean(dl / sdv["L"], fe),
                            demean((dn * dl - (mu["NL"] - mu["N"] * mu["L"])) / sdH, fe)])


def rate(p: np.ndarray) -> dict:
    out = {}
    for a_ in (0.05, 0.10):
        r = float((p < a_).mean())
        out[f"tolak_{int(a_ * 100)}pct"], out[f"se_mc_{int(a_ * 100)}pct"] = r, float(np.sqrt(r * (1 - r) / len(p)))
    return out


UK = []
for sch in ("S3", "S4"):
    for sp, fe in SPECS.items():
        yt = demean(Y, fe)
        rng = np.random.default_rng(SEED_RI)
        Xf = np.empty((N * NW5, NSTORE * 4), np.float32)
        Q, RR = np.empty((NSTORE, NG, 4)), np.empty((NSTORE, NG, 4, 4))
        for b in range(NSTORE):
            Xb = xcols(ukur(DRAW[sch](rng)), MUS[sch], fe)
            Xf[:, 4 * b:4 * b + 4] = Xb
            Q[b] = np.column_stack([csum(Xb[:, j] * yt) for j in range(4)])
            for i in range(4):
                for j in range(i, 4):
                    RR[b, :, i, j] = RR[b, :, j, i] = csum(Xb[:, i] * Xb[:, j])
            if (b + 1) % 100 == 0:
                log.info(f"  3c {sch} {sp}: stored {b + 1}/{NSTORE} catalogues")
        GR = (Xf.T @ Xf).astype(float).reshape(NSTORE, 4, NSTORE, 4)
        pu = (Xf.T @ yt.astype(np.float32)).astype(float).reshape(NSTORE, 4)
        del Xf
        keep = np.ones(NSTORE, bool)

        def koef(cols: list, k: int, eff: float) -> dict:
            """Test of coefficient k = 0 in the model with columns cols; the other coefficients have true value eff."""
            K_ = len(cols)
            oth = [j for j in range(K_) if j != k]
            Gi = np.linalg.inv(np.array([GR[b, :, b, :][np.ix_(cols, cols)] for b in range(NSTORE)]))
            b0 = np.full(K_, eff)
            b0[k] = 0.0
            P = {m: [] for m in "ABC"}
            for r in range(NSTORE):
                Grr = GR[r, :, r, :][np.ix_(cols, cols)]
                Gri = np.linalg.inv(Grr)
                Xy = Grr @ b0 + pu[r, cols]
                bs = Gri @ Xy
                Sg = Q[r][:, cols] + RR[r][:, cols][:, :, cols] @ b0 - RR[r][:, cols][:, :, cols] @ bs
                V = Gri @ (Sg.T @ Sg) @ Gri * NG / (NG - 1)
                P["C"].append(2 * stats.t.sf(abs(bs[k] / np.sqrt(V[k, k])), NG - 1))
                Cbr = GR[:, :, r, :][:, cols][:, :, cols]
                base_ = Cbr @ b0 + pu[:, cols]
                keep[:] = True
                keep[r] = False
                if oth:
                    bt = np.linalg.solve(Grr[np.ix_(oth, oth)], Xy[oth])
                    pairs_ = (("A", bs[oth], bs[k]), ("B", bt, (Gri @ (Xy - Grr[:, oth] @ bt))[k]))
                else:
                    pairs_ = (("A", None, bs[k]),)
                for m_, bo, tobs in pairs_:
                    v = base_ if bo is None else base_ - Cbr[:, :, oth] @ bo
                    Tb = np.einsum("bij,bj->bi", Gi, v)[keep, k]
                    P[m_].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
            return {m: np.array(v) for m, v in P.items() if v}

        def sama(eff_raw: float) -> dict:
            """Equality gamma_N/SD(N) = gamma_L/SD(L): restricted plug-in RI (common raw beta imposed) and cluster t."""
            cols, cvec = [1, 2], np.array([1 / sdv["N"], -1 / sdv["L"]])
            Gi = np.linalg.inv(np.array([GR[b, :, b, :][np.ix_(cols, cols)] for b in range(NSTORE)]))
            b0 = eff_raw * SCALE
            P = {"B": [], "C": []}
            for r in range(NSTORE):
                Grr = GR[r, :, r, :][np.ix_(cols, cols)]
                Gri = np.linalg.inv(Grr)
                Xy = Grr @ b0 + pu[r, cols]
                bs = Gri @ Xy
                Sg = Q[r][:, cols] + RR[r][:, cols][:, :, cols] @ b0 - RR[r][:, cols][:, :, cols] @ bs
                V = Gri @ (Sg.T @ Sg) @ Gri * NG / (NG - 1)
                tobs = float(cvec @ bs)
                P["C"].append(2 * stats.t.sf(abs(tobs / np.sqrt(cvec @ V @ cvec)), NG - 1))
                bt = float(SCALE @ Xy) / float(SCALE @ Grr @ SCALE)   # common raw beta from the realised recentred G
                Cbr = GR[:, :, r, :][:, cols][:, :, cols]
                keep[:] = True
                keep[r] = False
                Tb = (np.einsum("bij,bj->bi", Gi, Cbr @ b0 + pu[:, cols] - bt * (Cbr @ SCALE)) @ cvec)[keep]
                P["B"].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
            return {m: np.array(v) for m, v in P.items()}

        NM = {"A": "RI A (plug-in tak terbatas)", "B": "RI B (plug-in terbatas)", "C": "uji t klaster kabupaten"}
        for model, cols, names in (("G", [0], ["beta_G"]), ("N, L", [1, 2], ["gamma_N", "gamma_L"]), ("N, L, H", [1, 2, 3], ["gamma_N", "gamma_L", "gamma_H"])):
            for k, nm in enumerate(names):
                for des, eff in (("N0 tanpa efek", 0.0), ("N1 koefisien lain -0,5 pp per SD", -0.5)):
                    if len(cols) == 1 and eff != 0.0:
                        continue
                    for m_, p in koef(cols, k, eff).items():
                        UK.append(dict(skema=sch, spek=sp, model=model, hipotesis=f"{nm} = 0", rancangan_nol=des,
                                       metode="RI (satu regresor)" if len(cols) == 1 and m_ == "A" else NM[m_], **rate(p), rata_p=float(p.mean()),
                                       n_replikasi=NSTORE, n_acuan=NSTORE - 1 if m_ != "C" else np.nan))
        for des, eff in (("N0 tanpa efek", 0.0), ("N1 efek bersama -0,5 pp per SD(G)", -0.5 / sdv["G"])):
            for m_, p in sama(eff).items():
                UK.append(dict(skema=sch, spek=sp, model="N, L", hipotesis="gamma_N/SD(N) = gamma_L/SD(L)", rancangan_nol=des,
                               metode="RI B (beta bersama dipaksakan)" if m_ == "B" else NM[m_], **rate(p), rata_p=float(p.mean()),
                               n_replikasi=NSTORE, n_acuan=NSTORE - 1 if m_ == "B" else np.nan))
        log.info(f"  3c {sch} {sp}: done")
        del GR, Q, RR
UKdf = pd.DataFrame(UK)
save("ukuran", UKdf)
log.info("3c: every statistic above pairs the fixed outcome with a COUNTERFACTUAL catalogue; no coefficient of the observed exposure on the "
         "outcome was computed in this script.")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p75_cek.csv", index=False)
for f in [OUT_CLEAN / "p75_mu_skema.parquet"] + sorted(OUT_TAB.glob("p75_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done")
