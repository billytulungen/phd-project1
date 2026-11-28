"""
p66_cek_pra_pap.py  (v2_fable; deviation D98, logged in log_deviasi_v3.md BEFORE this code; OUTCOME-FREE except the
D87 power rule: observed outcome residual x COUNTERFACTUAL exposures only. No observed exposure is ever regressed on
or correlated with the outcome here.)
-------------------
Five checks promised in laporan_promotor_2026-11-23b ("Rencana uji gempa berulang") before PAP v6 is frozen.

Index: Allen stock of D95/p62, z_it = sum_q 2^(-a/6) max(0, MMI_hat_iq - 5), AllenEtAl2012Rhypo, hypocentral R,
ComCat M >= 5 since 2000-01-01, enumeration start dates per wave. The code of p62 (which executes p56) is executed up
to its kernel and sample block; draw() is that of p41/p56; the alternative schemes are draw() of p14 (executed).
Sample: the 17,505 balanced B11 KRB 4 units, waves 2011, 2014, 2018, 2021, 2024.
Spec (1) unit + wave effects; spec (2) unit + province x wave effects (main).

CHECK 1  new shock F, old stock S, interaction.
   F_it     = sum of max(0, MMI_hat - 5) over quakes with E_{t-1} <= date < E_t (weight 1, NO decay inside the
              interval; E = enumeration start; for 2011, E_{t-1} = 2008-04-24), quakes since 2000 only.
   S_{i,t-1} = Allen stock at E_{t-1}.
   Recentring with the SAME 2,000 counterfactual catalogues (seed 20261210): mu_F, mu_S, mu_FS = mean_b(F_b x S_b).
   Scale: F / SD(F), S / SD(S), (F S - mu_FS) / (SD(F) SD(S)); SDs of the observed raw variables on the sample.
   Descriptives, correlations, concentration of the identifying variation of every coefficient of the joint
   regression (FWL residual: net of the fixed effects and of the two other regressors) by Gardner-Knopoff sequence.
   MDE by the D87 rule (5,000 draws, seed 20261212) for beta1, beta2, beta3 of the joint regression; power curve by
   the normal approximation to the RI null: power(b) = Phi(|b|/SD - 1.96) + Phi(-|b|/SD - 1.96).
CHECK 2  catalogue: magnitude of completeness by maximum curvature + 0.2 (Woessner & Wiemer 2005) per Slab2 zone and
   period from the stored M >= 4.5 download (truncated at 4.5: a mode in the lowest bin only bounds Mc <= 4.7);
   magnitude types; Mw-only Allen stock against the main stock.
CHECK 3  assignment schemes S1, S2 (p14) against the main S3: mu, recentred stock, SD of the D87 null of beta_total;
   Poisson / exchangeability diagnostics of declustered sequence start dates per zone (Luen & Stark 2012).
CHECK 4  stock with quakes since 1990 against since 2000.
CHECK 5  population-weighted unit points from GHS-POP 2005 (30 arcsec) and the unit polygons, if both are local.

Input : as p62 (p17 kernel, p14 sequences, ipe_allen2012, p17 flags); ../00. input/usgs_comcat_m45 (manifest checked),
        usgs_slab2, usgs_strec_config; 4. cleandata/p12_gempa_rezim.csv (zone check), p62_indeks_allen.parquet (identity
        checks), p04_ide3_krb_B11.dta (uid, prov; y ONLY in the D87 block), d10_panel_paparan_v3_vi.dta (uid, unit_id
        only), c11_units_peta_CAS26.gpkg, c11_units_titik_CAS26.parquet; 5. output/tables/p62_g2.csv (check);
        0. dataset/gempa/usgs_comcat_global_m55_1989_2024/aux_ghspop/GHS_POP_E2005_GLOBE_R2023A_4326_30ss_V1_0.zip
Output: 5. output/tables/p66_{c1_deskripsi,c1_korelasi,c1_rangkaian,c1_mde,c1_daya,c2_mc,c2_jenis,c2_mw,c3_skema,
        c3_poisson,c4_awal,c5_titik,cek}.csv (aggregates only; no unit ids); 2. log/p66_cek_pra_pap.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p66_cek_pra_pap.py"  (smoke: P66_SMOKE=1 P66_OUT=dir)
"""
import ast
import glob
import hashlib
import re
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
# ── p62 (and through it p56) executed up to the kernel, sample flag and build(); nothing is copied ───────────
p62 = (HERE / "p62_indeks_allen.py").read_text()
seg = p62[p62.index("import hashlib\n"):p62.index("OBS = build(tq)\n")]
for a, b in (('"p62_indeks_allen" + ("_smoke" if SMOKE else "")', '"p66_cek_pra_pap" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P62_SMOKE", "0")', 'os.environ.get("P66_SMOKE", "0")'),
             ('os.environ["P62_OUT"]', 'os.environ["P66_OUT"]')):
    assert seg.count(a) == 1, a
    seg = seg.replace(a, b)
G62: dict = {"__name__": "p62_head", "__file__": str(HERE / "p62_indeks_allen.py")}
exec(compile(seg, "p62_head", "exec"), G62)
log, K, cek, CEK, SMOKE, Kern = (G62[k] for k in ("log", "K", "cek", "CEK", "SMOKE", "Kern"))
UID, tq, zones, EN, WAVES, NU, NQ = (G62[k] for k in ("UID", "tq", "zones", "EN", "WAVES", "NU", "NQ"))
heads, draw, w_gmpe, Z, T_MULAI, mag, depth = (G62[k] for k in ("heads", "draw", "w_gmpe", "Z", "T_MULAI", "mag", "depth"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB = (G62[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB"))
SIDX, NS_, SEQ_LABEL, sq_codes, ipe = (G62[k] for k in ("SIDX", "NS_", "SEQ_LABEL", "sq_codes", "ipe"))
KA, KA_csr, ROWS, N, HALF, THR, B11, cB = (G62[k] for k in ("KA", "KA_csr", "ROWS", "N", "HALF", "THR", "B11", "cB"))
qlat_r, qlon_r = G62["qlat_r"], G62["qlon_r"]
G56 = G62["ns"]
Cq, member, offset = G56["Cq"], G56["member"], G56["offset"]
log.info("p66 (D98): p62/p56 code executed up to the Allen kernel and the sample flag; checks above are theirs. "
         "From here on: five pre-PAP checks, outcome-free except the D87 block at the end")
T0 = pd.Timestamp("1990-01-01")
NW5 = len(cB)
cP = [c - 1 for c in cB]                                          # previous wave of every B11 wave (2008, ..., 2021)
assert [WAVES[c] for c in cP] == [2008, 2011, 2014, 2018, 2021] and abs(EN[1] - (pd.Timestamp("2008-04-24") - T0).days) < 1e-9
NSIM = 200 if SMOKE else 2000
RES: dict = {}                                                    # name -> DataFrame, written at the end
KAs = KA_csr[ROWS].tocsr()
ks = KA["V"].sub(ROWS)
ulat_s, ulon_s = G62["ulat_r"][ROWS], G62["ulon_r"][ROWS]


def save(name: str, df: pd.DataFrame, show: bool = True) -> None:
    RES[name] = df
    df.to_csv(OUT_TAB / f"p66_{name}.csv", index=False)
    if show:
        with pd.option_context("display.width", 330, "display.max_columns", 60, "display.max_colwidth", 170,
                               "display.max_rows", 400):
            log.info(f"table p66_{name}.csv:\n" + df.round(4).to_string(index=False))


def w_new(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes with E_{t-1} <= date < E_t (since 2000), one column per B11 wave; no decay."""
    W = np.zeros((len(t), NW5))
    for j, c in enumerate(cB):
        W[:, j] = ((t >= EN[c - 1]) & (t < EN[c]) & (t >= T_MULAI)).astype(float)
    return W


def w_all(t: np.ndarray) -> np.ndarray:
    """As w_gmpe but WITHOUT the since-2000 condition (every quake of the kernel, i.e. since 1990), B11 waves."""
    age = (EN[cB][None, :] - t[:, None]) / 365.25
    ok = age > 0
    return np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / HALF), 0.0)


def pieces(t: np.ndarray) -> dict:
    """z (stock at E_t), S (stock at E_{t-1}), F (new shock) and z90 (stock with quakes since 1990), N x 5 each."""
    Wg = w_gmpe(t, HALF)
    A = np.asarray(KAs @ np.hstack([Wg[:, 1:], w_new(t), w_all(t)]))
    return dict(z=A[:, 1:6], S=A[:, 0:5], F=A[:, 6:11], z90=A[:, 11:16], Wg=Wg)


OBS = pieces(tq)
# identity: the stock is the stock of p62, and S, F partition it exactly
P62 = pd.read_parquet(K.CLEAN / "p62_indeks_allen.parquet", columns=["uid", "wave", "z_V", "mu_max_V", "mu_ulang_V"])
piv62 = lambda col, wv: P62.pivot(index="uid", columns="wave", values=col).reindex(index=UID[ROWS], columns=wv).to_numpy()  # noqa: E731
e_ = (np.abs(OBS["z"] - piv62("z_V", B11)).max(), np.abs(OBS["S"] - piv62("z_V", [WAVES[c] for c in cP])).max())
cek("C0a stock z at E_t and S at E_{t-1} = z_V of p62_indeks_allen.parquet (max |diff|)", f"{e_[0]:.2e}; {e_[1]:.2e}",
    max(e_) < 1e-10)
dec = 2.0 ** (-(EN[cB] - EN[cP]) / 365.25 / HALF)
Fdec = np.asarray(KAs @ (OBS["Wg"][:, cB] * w_new(tq)))
e_ = np.abs(OBS["z"] - OBS["S"] * dec[None, :] - Fdec).max()
cek("C0b partition: z_t = S_{t-1} x 2^(-gap/6) + decayed new shocks, so F and S split the same stock by time (max |diff|)",
    f"{e_:.2e}", e_ < 1e-10, f"gaps (years) {((EN[cB] - EN[cP]) / 365.25).round(2).tolist()}; decay factors {dec.round(3).tolist()}")
cek("C0c the 1990-start stock is never below the 2000-start stock", f"{(OBS['z90'] - OBS['z']).min():.2e}",
    (OBS["z90"] - OBS["z"]).min() > -1e-12)

# ── magnitude types (raw ComCat download, manifest checked) ──────────────────────────────────────────────────
CAT = K.INPUT / "usgs_comcat_m45"
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
RAW = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
RAW["time"] = pd.to_datetime(RAW.time, utc=True).dt.tz_localize(None)
log.info(f"ComCat download: {len(man)} yearly files (hashes ok), {len(RAW):,} rows, retrieved {man.retrieved_utc.min()} to "
         f"{man.retrieved_utc.max()}; query box lat -12..7, lon 94..142, minmagnitude 4.5; types {RAW.type.value_counts().to_dict()}; "
         f"rows with preferred magnitude < 4.5: {int((RAW.mag < 4.5).sum())}; depth missing: {int(RAW.depth.isna().sum())}")


def mtype(s: pd.Series) -> np.ndarray:
    s = s.astype(str).str.lower()
    return np.select([s.str.startswith("mw"), s.str.startswith("mb"), s.str.startswith("ms")], ["Mw*", "mb", "Ms"], "lain")


RAW["jenis"] = mtype(RAW.magType)
assert RAW.id.is_unique
mt_q = RAW.set_index("id").jenis.reindex(Cq.id.to_numpy())
assert mt_q.notna().all() and np.allclose(RAW.set_index("id").mag.reindex(Cq.id.to_numpy()).to_numpy(), mag)
mt_q = mt_q.to_numpy()
IS_MW = mt_q == "Mw*"
KAs_mw = (KAs @ sparse.diags(IS_MW.astype(float))).tocsr()
log.info(f"kernel catalogue (M >= 5, 1990 to the 2024 enumeration): magnitude types {dict(zip(*np.unique(mt_q, return_counts=True)))}; "
         f"raw magType {RAW.set_index('id').magType.reindex(Cq.id.to_numpy()).str.lower().value_counts().to_dict()}")

# ── p14 schemes: its draw() executed on the kernel catalogue ─────────────────────────────────────────────────
p14 = (HERE / "p14_paparan_v41.py").read_text()
G14 = dict(np=np, t_obs=tq, zone_idx={z_: np.flatnonzero(zones == z_) for z_ in np.unique(zones)}, heads=heads,
           head_by_zone={z_: np.flatnonzero(zones[heads] == z_) for z_ in np.unique(zones[heads])},
           member_head=member, offset=offset)
exec(compile(p14[p14.index("def draw(scheme"):p14.index("MU, STATS = {}, []")], "p14_draw", "exec"), G14)
draw14 = G14["draw"]
e_ = np.abs(draw14("S3", np.random.default_rng(7)) - draw(np.random.default_rng(7))).max()
cek("C0d draw('S3') of p14 = draw() of p41/p56 for the same generator (max |diff| days)", f"{e_:.1e}", e_ == 0)


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# CHECK 5 (first, because its kernel shares the mu draws): population-weighted unit points
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
def hav_km(la1, lo1, la2, lo2):
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def allen_kernel(lat_r: np.ndarray, lon_r: np.ndarray) -> sparse.csr_matrix:
    """Allen kernel max(0, MMI_hat - 5) for arbitrary points x all kernel quakes (same lines as p62's kernel)."""
    ai_, aj_, av_ = [], [], []
    for j0 in range(0, NQ, 300):
        jq = np.arange(j0, min(j0 + 300, NQ))
        hh = (np.sin((qlat_r[None, jq] - lat_r[:, None]) / 2) ** 2
              + np.cos(lat_r[:, None]) * np.cos(qlat_r[None, jq]) * np.sin((qlon_r[None, jq] - lon_r[:, None]) / 2) ** 2)
        rep = np.maximum(2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1))), 0.1)
        ma = ipe(np.broadcast_to(mag[None, jq], rep.shape), np.sqrt(rep ** 2 + depth[None, jq] ** 2))
        a_, b_ = np.nonzero(ma > THR)
        ai_.append(a_), aj_.append(jq[b_]), av_.append(ma[a_, b_] - THR)
    return sparse.csr_matrix((np.concatenate(av_), (np.concatenate(ai_), np.concatenate(aj_))), shape=(len(lat_r), NQ))


e_ = np.abs(allen_kernel(ulat_s[:400], ulon_s[:400]) - KAs[:400]).max()
cek("C0e allen_kernel() at the current points of 400 sample units = kernel of p62 (max |diff|)", f"{e_:.1e}", e_ < 1e-12)

GHS_ZIP = Path("/Users/billytulungen/PhD Project/0. dataset/gempa/usgs_comcat_global_m55_1989_2024/aux_ghspop/"
               "GHS_POP_E2005_GLOBE_R2023A_4326_30ss_V1_0.zip")
GHS_TIF = "GHS_POP_E2005_GLOBE_R2023A_4326_30ss_V1_0.tif"
PETA, IDF = K.CLEAN / "c11_units_peta_CAS26.gpkg", K.CLEAN / "d10_panel_paparan_v3_vi.dta"
C5: list = []
c5 = lambda k, v, ket="": C5.append(dict(butir=k, nilai=v, keterangan=ket))   # noqa: E731
DS = Path("/Users/billytulungen/PhD Project/0. dataset")
for nm, p in (("ghs-built-s", DS / "gis/ghs-built-s"), ("ghs-smod", DS / "gis/ghs-smod"),
              ("worldpop", K.INPUT / "worldpop"), ("GHS-POP 2005 30ss zip", GHS_ZIP), ("unit polygons gpkg", PETA)):
    if p.is_symlink() and not p.exists():
        st = f"symlink to {p.readlink()} : target not available (drive not mounted; nothing was mounted)"
    elif not p.exists():
        st = "not found"
    elif p.is_dir():
        fl = sorted(x.name for x in p.iterdir())
        st = f"directory with {len(fl)} files: {fl[:6]}; rasters: {sum(x.lower().endswith(('.tif', '.tiff', '.vrt')) for x in fl)}"
    else:
        st = f"file, {p.stat().st_size / 1e6:.0f} MB"
    c5(f"sumber: {nm}", st)
    log.info(f"check 5 source {nm}: {st}")
PW = None                                                          # (resolved mask, kernel) if feasible
if GHS_ZIP.exists() and PETA.exists() and IDF.exists():
    import geopandas as gpd
    import shapely
    from rasterio import features
    from rasterio.windows import from_bounds

    uid2 = pd.read_stata(IDF, columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(UID[ROWS])
    assert uid2.notna().all() and uid2.is_unique
    GP = gpd.read_file(PETA, layer="units", columns=["unit_id"])
    GP = GP[GP.unit_id.isin(set(uid2))].set_index("unit_id").geometry.reindex(uid2.to_numpy())
    TT = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat", "geo_src", "area_km2"]
                         ).set_index("unit_id").reindex(uid2.to_numpy())
    e_ = max(np.abs(np.radians(TT.lon.to_numpy()) - ulon_s).max(), np.abs(np.radians(TT.lat.to_numpy()) - ulat_s).max())
    cek("E0 current unit points of the kernel = c11_units_titik_CAS26 (max |diff| rad)", f"{e_:.1e}", e_ < 1e-12,
        f"geo_src {TT.geo_src.value_counts().to_dict()}; polygons found {int(GP.notna().sum()):,} of {N:,}; unit area km2 "
        f"p10/p50/p90 {TT.area_km2.quantile([.1, .5, .9]).round(2).tolist()}")
    with rasterio.open(f"zip://{GHS_ZIP}!{GHS_TIF}") as rr:
        win = from_bounds(94, -12, 142, 7, rr.transform).round_offsets().round_lengths()
        POP = rr.read(1, window=win).astype(float)
        TR, nod = rr.window_transform(win), rr.nodata
        log.info(f"GHS-POP: {GHS_TIF}, crs {rr.crs}, resolution {rr.res[0] * 3600:.1f} arcsec, nodata {nod}, window {POP.shape}, "
                 f"cells < 0: {int((POP < 0).sum())}, population in the window {np.nansum(POP[POP > 0]) / 1e6:.1f} million")
    POP[POP < 0] = np.nan                                          # nodata stays missing, never zero
    if nod is not None:
        POP[POP == nod] = np.nan
    dx, dy, x0, y0 = TR.a, TR.e, TR.c, TR.f
    nlat, nlon, how, ncell, inside = np.full(N, np.nan), np.full(N, np.nan), np.full(N, "", dtype=object), np.zeros(N, int), np.zeros(N, bool)
    for i, g in enumerate(GP.to_numpy()):
        if g is None or g.is_empty:
            how[i] = "tanpa_poligon"
            continue
        g = shapely.force_2d(g)
        bx0, by0, bx1, by1 = g.bounds
        c0, c1 = max(int(np.floor((bx0 - x0) / dx)), 0), min(int(np.ceil((bx1 - x0) / dx)), POP.shape[1])
        r0, r1 = max(int(np.floor((by1 - y0) / dy)), 0), min(int(np.ceil((by0 - y0) / dy)), POP.shape[0])
        if c1 <= c0 or r1 <= r0:
            how[i] = "di_luar_raster"
            continue
        sub = POP[r0:r1, c0:c1]
        trs = rasterio.Affine(dx, 0, x0 + c0 * dx, 0, dy, y0 + r0 * dy)
        for touched, lab in ((False, "pusat_sel"), (True, "sel_tersentuh")):
            m = features.geometry_mask([g], out_shape=sub.shape, transform=trs, invert=True, all_touched=touched)
            w = np.where(m & np.isfinite(sub) & (sub > 0), sub, 0.0)
            if w.sum() > 0:
                rr_, cc_ = np.nonzero(w)
                ww = w[rr_, cc_]
                nlon[i] = ((x0 + (c0 + cc_ + 0.5) * dx) * ww).sum() / ww.sum()
                nlat[i] = ((y0 + (r0 + rr_ + 0.5) * dy) * ww).sum() / ww.sum()
                how[i], ncell[i] = lab, len(ww)
                inside[i] = g.contains(shapely.Point(nlon[i], nlat[i]))
                break
        else:
            how[i] = "tanpa_penduduk"
    RSV = np.isfinite(nlat)
    shift = hav_km(ulat_s[RSV], ulon_s[RSV], np.radians(nlat[RSV]), np.radians(nlon[RSV]))
    c5("status", "dihitung", "GHS-POP 2005 30 arcsec (sekitar 0,9 km) x poligon satuan; titik = rata-rata pusat sel berbobot penduduk")
    for k_, v_ in pd.Series(how).value_counts().items():
        c5(f"metode: {k_}", int(v_), "pusat_sel = sel yang pusatnya di dalam poligon; sel_tersentuh = poligon lebih kecil dari sel "
           "atau tanpa pusat sel berpenduduk; tanpa_penduduk / tanpa_poligon = TIDAK TERSELESAIKAN (tidak diisi)")
    c5("satuan terselesaikan", int(RSV.sum()), f"dari {N}")
    c5("sel berpenduduk per satuan: median", float(np.median(ncell[RSV])), f"p10 {np.quantile(ncell[RSV], .1):.0f}, p90 {np.quantile(ncell[RSV], .9):.0f}; "
       f"pangsa satuan dengan satu sel saja {np.mean(ncell[RSV] == 1):.3f}")
    c5("pangsa titik baru di dalam poligonnya", float(inside[RSV].mean()))
    for q_ in (.1, .25, .5, .75, .9, .95, .99, 1.0):
        c5(f"pergeseran km: p{int(q_ * 100)}", float(np.quantile(shift, q_)))
    c5("pergeseran km: rata-rata", float(shift.mean()))
    for th in (1, 2, 5, 10):
        c5(f"pangsa satuan bergeser > {th} km", float((shift > th).mean()))
    kk = allen_kernel(np.radians(nlat[RSV]), np.radians(nlon[RSV])).tocoo()
    KPW = sparse.csr_matrix((kk.data, (np.flatnonzero(RSV)[kk.row], kk.col)), shape=(N, NQ))
    PW = (RSV, KPW)
    log.info(f"check 5: population-weighted points for {int(RSV.sum()):,} of {N:,} units; methods "
             f"{pd.Series(how).value_counts().to_dict()}; shift km median {np.median(shift):.2f}, p90 {np.quantile(shift, .9):.2f}, "
             f"max {shift.max():.1f}")
    del POP, GP
else:
    miss = [str(p) for p in (GHS_ZIP, PETA, IDF) if not p.exists()]
    c5("status", "TIDAK DIHITUNG", "berkas yang kurang: " + "; ".join(miss))
    log.info("check 5 NOT computed; missing: " + "; ".join(miss))

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# expected exposures: 2,000 counterfactual catalogues per scheme (S3 = main, the stream of p62)
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
KEYS = ["z", "S", "F", "FS", "z90", "zmw"] + (["zpw"] if PW else [])
MU = {k: np.zeros((N, NW5)) for k in KEYS}
rng = np.random.default_rng(SEED_MU)
for b in range(NMU):
    D = pieces(draw(rng))
    for k in ("z", "S", "F", "z90"):
        MU[k] += D[k]
    MU["FS"] += D["F"] * D["S"]
    MU["zmw"] += np.asarray(KAs_mw @ D["Wg"][:, cB])
    if PW:
        MU["zpw"] += np.asarray(PW[1] @ D["Wg"][:, cB])
    if (b + 1) % 500 == 0:
        log.info(f"  mu S3: {b + 1}/{NMU}")
for k in KEYS:
    MU[k] /= NMU
OBS["FS"] = OBS["F"] * OBS["S"]
OBS["zmw"] = np.asarray(KAs_mw @ OBS["Wg"][:, cB])
if PW:
    OBS["zpw"] = np.asarray(PW[1] @ OBS["Wg"][:, cB])
MUS = {"S3": MU["z"]}
for k_s, sch in ((1, "S1"), (2, "S2")):
    rng = np.random.default_rng([SEED_MU, k_s])
    acc = np.zeros((N, NW5))
    for b in range(NMU):
        acc += np.asarray(KAs @ w_gmpe(draw14(sch, rng), HALF)[:, cB])
    MUS[sch] = acc / NMU
    log.info(f"  mu {sch}: {NMU} draws (seed [{SEED_MU}, {k_s}])")
if not SMOKE:
    e_ = (np.abs(MU["z"] - piv62("mu_max_V", B11) - piv62("mu_ulang_V", B11)).max(),
          np.abs(MU["S"] - piv62("mu_max_V", [WAVES[c] for c in cP]) - piv62("mu_ulang_V", [WAVES[c] for c in cP])).max())
    cek("C0f mu of z and of S (2,000 draws, seed 20261210) = mu_max + mu_ulang of p62 (max |diff|)",
        f"{e_[0]:.2e}; {e_[1]:.2e}", max(e_) < 1e-9)
del P62

# ── fixed effects (province read from the panel file; the outcome column is NOT read here) ───────────────────
PR = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "prov"]).drop_duplicates("uid").set_index("uid").prov.reindex(UID[ROWS])
assert PR.notna().all()
prov_i = np.unique(PR.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)
GD = dict(np=np, prov_i=prov_i, prov_n=prov_n)
exec(compile(p62[p62.index("def demean(A"):p62.index("SPECS = {")], "p62_demean", "exec"), GD)
demean = GD["demean"]                                              # returns the raveled N x 5 residual
SPECS = {"1_FE": "N", "2_ProvGel": "P"}
cc = lambda a, b: float(np.corrcoef(np.ravel(a), np.ravel(b))[0, 1])   # noqa: E731


def cor_set(a, mua, b, mub) -> dict:
    return dict(mentah=cc(a, b), terekentering=cc(a - mua, b - mub),
                dalam_spek1_mentah=cc(demean(a, "N"), demean(b, "N")),
                dalam_spek1_terekentering=cc(demean(a - mua, "N"), demean(b - mub, "N")),
                dalam_spek2_mentah=cc(demean(a, "P"), demean(b, "P")),
                dalam_spek2_terekentering=cc(demean(a - mua, "P"), demean(b - mub, "P")))


def seq_shares(num: np.ndarray, anyc: np.ndarray) -> dict:
    tot = num.sum()
    sh = num / tot
    o = np.argsort(-sh)
    cum = np.cumsum(sh[o])
    hd = tq[sq_codes]
    return dict(n_rangkaian_menyumbang=int(anyc.sum()), n_pangsa_di_atas_1pct=int((sh > 0.01).sum()),
                n_efektif=1.0 / (sh ** 2).sum(), n_untuk_50pct=int(np.argmax(cum >= 0.5) + 1),
                n_untuk_90pct=int(np.argmax(cum >= 0.9) + 1), pangsa_terbesar=sh[o[0]],
                pangsa_rangkaian_mulai_sebelum_2000=sh[hd < T_MULAI].sum(),
                pangsa_rangkaian_mulai_sebelum_pencacahan_2008=sh[hd < EN[1]].sum(),
                pangsa_rangkaian_mulai_sebelum_pencacahan_2011=sh[hd < EN[2]].sum(),
                lima_terbesar="; ".join(f"{SEQ_LABEL[s_]} {100 * sh[s_]:.1f}%" for s_ in o[:5]))


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# CHECK 1 (exposure only): F, S, F x S
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
F, S, FS, z = OBS["F"], OBS["S"], OBS["FS"], OBS["z"]
sdF, sdS, sdz, sdFS = F.std(ddof=1), S.std(ddof=1), z.std(ddof=1), FS.std(ddof=1)
KFS = sdFS / (sdF * sdS)                                           # converts beta3 to "per SD of F x S"
X = dict(F=(F - MU["F"]) / sdF, S=(S - MU["S"]) / sdS, FS=(FS - MU["FS"]) / (sdF * sdS))
log.info(f"check 1 scales on the sample: SD(F) {sdF:.4f}, SD(S) {sdS:.4f}, SD(F x S) {sdFS:.4f} = {KFS:.3f} x SD(F) SD(S); "
         f"SD(z) {sdz:.4f}; mean mu_F {MU['F'].mean():.4f} vs mean F {F.mean():.4f}; mean mu_S {MU['S'].mean():.4f} vs mean S "
         f"{S.mean():.4f}; mean mu_FS {MU['FS'].mean():.4f} vs mean mu_F x mu_S {(MU['F'] * MU['S']).mean():.4f} and mean F x S {FS.mean():.4f}")
Wf_obs, Ws_obs = w_new(tq), OBS["Wg"][:, cP]
D1 = []
for j, w in list(enumerate(B11)) + [(None, "semua")]:
    sl = slice(None) if j is None else slice(j, j + 1)
    f_, s_ = F[:, sl], S[:, sl]
    if j is None:
        live = (tq[ks.q] >= EN[cP[0]]) & (tq[ks.q] < EN[cB[-1]]) & (tq[ks.q] >= T_MULAI)
        ival = f"{T0 + pd.Timedelta(days=float(EN[cP[0]])):%Y-%m-%d} s.d. {T0 + pd.Timedelta(days=float(EN[cB[-1]])):%Y-%m-%d}"
    else:
        live = (tq[ks.q] >= EN[cP[j]]) & (tq[ks.q] < EN[cB[j]]) & (tq[ks.q] >= T_MULAI)
        ival = f"{T0 + pd.Timedelta(days=float(EN[cP[j]])):%Y-%m-%d} s.d. {T0 + pd.Timedelta(days=float(EN[cB[j]])):%Y-%m-%d}"
    qs = np.unique(ks.q[live])
    D1.append(dict(gelombang=w, selang_F=ival, pangsa_F_pos=(f_ > 0).mean(), pangsa_S_pos=(s_ > 0).mean(),
                   pangsa_keduanya_pos=((f_ > 0) & (s_ > 0)).mean(), pangsa_F_pos_S_nol=((f_ > 0) & (s_ == 0)).mean(),
                   pangsa_S_pos_bila_F_pos=(s_[f_ > 0] > 0).mean(), n_gempa_penyumbang_F=len(qs),
                   n_rangkaian_penyumbang_F=len(np.unique(SIDX[qs])), n_gempa_M6=int((mag[qs] >= 6).sum()),
                   n_gempa_M7=int((mag[qs] >= 7).sum()), m_maks=float(mag[qs].max()), rata_F=f_.mean(), rata_S=s_.mean(),
                   median_F_pos_sd=np.median(f_[f_ > 0]) / sdF, p90_F_pos_sd=np.quantile(f_[f_ > 0], .9) / sdF,
                   median_S_bila_F_pos_sd=np.median(s_[f_ > 0]) / sdS, p90_S_bila_F_pos_sd=np.quantile(s_[f_ > 0], .9) / sdS))
D1df = pd.DataFrame(D1)
D1df["pangsa_satuan_F_pos_min_sekali"] = (F > 0).any(1).mean()
D1df["pangsa_satuan_F_pos_dan_S_pos_min_sekali"] = ((F > 0) & (S > 0)).any(1).mean()
save("c1_deskripsi", D1df)

K1 = []
for (a, b) in (("F", "S"), ("F", "FS"), ("S", "FS")):
    K1.append(dict(pasangan=f"{a} ~ {b}", **cor_set(OBS[a], MU[a], OBS[b], MU[b])))
FWL = {}
for sp, fe in SPECS.items():
    Xd = np.column_stack([demean(X[k], fe) for k in ("F", "S", "FS")])
    for k_, nm in enumerate(("F", "S", "FS")):
        oth = np.delete(Xd, k_, axis=1)
        res = Xd[:, k_] - oth @ np.linalg.lstsq(oth, Xd[:, k_], rcond=None)[0]
        FWL[sp, nm] = res.reshape(N, NW5)
        K1.append(dict(pasangan=f"R2 {nm} pada dua regresor lain, {sp} (1 - R2 = pangsa variasi tersisa)",
                       terekentering=1 - (res ** 2).sum() / (Xd[:, k_] ** 2).sum()))
save("c1_korelasi", pd.DataFrame(K1))

SEQ1 = []
for sp in SPECS:
    for koef, reg, basis in (("beta1_F", "F", "rangkaian gempa baru"), ("beta2_S", "S", "rangkaian stok lama"),
                             ("beta3_FxS", "FS", "rangkaian gempa baru"), ("beta3_FxS", "FS", "rangkaian stok lama")):
        R = FWL[sp, reg]
        num, anyc, bywave = np.zeros(NS_), np.zeros(NS_, bool), np.zeros(NW5)
        for j in range(NW5):
            zf, zs_ = ks.comp(Wf_obs[:, j])[2], ks.comp(Ws_obs[:, j])[2]
            use = {("F", "rangkaian gempa baru"): zf / sdF, ("S", "rangkaian stok lama"): zs_ / sdS,
                   ("FS", "rangkaian gempa baru"): zf * S[ks.gu, j] / (sdF * sdS),
                   ("FS", "rangkaian stok lama"): zs_ * F[ks.gu, j] / (sdF * sdS)}[reg, basis]
            num += np.bincount(ks.gs, use * R[ks.gu, j], minlength=NS_)
            anyc |= np.bincount(ks.gs, use > 0, minlength=NS_) > 0
            bywave[j] = (use * R[ks.gu, j]).sum()
        raw = {"F": F / sdF, "S": S / sdS, "FS": FS / (sdF * sdS)}[reg]
        assert abs(num.sum() - (raw * R).sum()) <= 1e-8 * abs((raw * R).sum())
        SEQ1.append(dict(spek=sp, koef=koef, atribusi=basis, **seq_shares(num, anyc),
                         rasio_teramati_thd_residual=num.sum() / (R ** 2).sum(),
                         pangsa_per_gelombang=str(dict(zip(B11, (bywave / bywave.sum()).round(3))))))
save("c1_rangkaian", pd.DataFrame(SEQ1))

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# CHECK 2: completeness, magnitude types, Mw-only stock
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
p12 = (HERE / "p12_paparan_gmpe.py").read_text()
SLABS = ast.literal_eval(re.search(r"^SLABS = (\[.*\])$", p12, re.M).group(1))
E45 = RAW[(RAW.type == "earthquake") & (RAW.mag >= 4.5) & (RAW.time >= T0) & (RAW.time < pd.Timestamp("2025-01-01"))
          ].sort_values("time").reset_index(drop=True)
with tempfile.TemporaryDirectory() as td:
    G12 = dict(np=np, pd=pd, glob=glob, zipfile=zipfile, rasterio=rasterio, E=E45, SCR=Path(td), INP=K.INPUT, SLABS=SLABS)
    exec(compile(p12[p12.index("SCR.mkdir(parents=True, exist_ok=True)"):p12.index("mx = np.array([maxint.get")],
                 "p12_zone", "exec"), G12)
E45["zone"] = np.where(G12["zone"] == "", "luar_slab", G12["zone"])
zq = E45.set_index("id").zone.reindex(Cq.id.to_numpy()).to_numpy()
R12 = pd.read_csv(K.CLEAN / "p12_gempa_rezim.csv", usecols=["id", "slab_zone"]).fillna("")
z12 = E45.set_index("id").zone.reindex(R12.id.to_numpy()).to_numpy()
cek("B0 Slab2 zone by the p12 rule on the M >= 4.5 download = zone of p14 (kernel quakes) and of p12_gempa_rezim.csv",
    f"{int((zq != zones).sum())} of {NQ:,}; {int((z12 != np.where(R12.slab_zone == '', 'luar_slab', R12.slab_zone)).sum())} of {len(R12):,}",
    (zq == zones).all() and (z12 == np.where(R12.slab_zone == "", "luar_slab", R12.slab_zone)).all())
zc = pd.Series(zones).value_counts()
BIG = sorted(zc[zc >= 500].index)
SMALL = sorted(set(E45.zone) - set(BIG))                           # includes zones absent from the M >= 5 kernel catalogue
grp = lambda zz: np.where(np.isin(zz, BIG), zz, "lain")            # noqa: E731
log.info(f"zones with < 500 M >= 5 quakes in the kernel catalogue, grouped as 'lain': {SMALL} (kernel counts {zc.to_dict()}; "
         f"M >= 4.5 download counts {E45.zone.value_counts().to_dict()})")
E45["zg"], E45["m1"] = grp(E45.zone.to_numpy()), E45.mag.round(1)
PER = {"1990-1999": (1990, 1999), "2000-2009": (2000, 2009), "2010-2024": (2010, 2024), "1990-2024": (1990, 2024)}


def mc_row(d: pd.DataFrame) -> dict:
    cnt = d.m1.value_counts().sort_index()
    mode = float(cnt.idxmax())
    mc = round(mode + 0.2, 1)
    trunc = abs(mode - 4.5) < 1e-9
    out = dict(n_M45=len(d), bin_modus=mode, n_bin_modus=int(cnt.max()), Mc_maxc_plus02=mc, terpotong_di_45=trunc,
               bacaan="Mc <= 4,7 (modus di bin terendah; tidak dapat diurai lebih jauh)" if trunc else f"Mc = {mc:.1f}",
               n_M50=int((d.m1 >= 5.0).sum()))
    for lab, m0 in (("Mc", mc), ("M50", 5.0)):
        mm_ = d.m1[d.m1 >= m0 - 1e-9]
        out[f"b_{lab}"] = np.log10(np.e) / (mm_.mean() - (m0 - 0.05)) if len(mm_) >= 50 else np.nan   # Aki-Utsu, bin 0.1
    out["M5_di_atas_Mc"] = bool(mc <= 5.0)
    return out


MC = []
for zg in ["semua"] + sorted(E45.zg.unique()):
    for pl, (y0_, y1_) in PER.items():
        d = E45[(E45.time.dt.year >= y0_) & (E45.time.dt.year <= y1_) & ((E45.zg == zg) | (zg == "semua"))]
        MC.append(dict(zona=zg, periode=pl, **(mc_row(d) if len(d) else dict(n_M45=0))))
save("c2_mc", pd.DataFrame(MC))
log.info("check 2 note: the download is truncated at M 4.5, so a mode in the 4.5 bin only says Mc(MAXC + 0.2) <= 4.7; the "
         "catalogue mixes magnitude types (mb dominates below 5.5), which also shapes the frequency-magnitude curve")

yq = (T0 + pd.to_timedelta(tq, "D")).year.to_numpy()
i00 = tq >= T_MULAI
zgq = grp(zones)
mcl = np.select([mag < 5.5, mag < 6.0, mag < 7.0], ["M5,0-5,4", "M5,5-5,9", "M6,0-6,9"], "M>=7")
perq = np.where(yq <= 2009, "2000-2009", "2010-2024")
JN = []
for dim, lab in (("semua", np.full(NQ, "semua")), ("periode", perq), ("zona", zgq), ("periode x zona", np.char.add(np.char.add(perq, " | "), zgq)),
                 ("kelas magnitudo", mcl)):
    for g_ in sorted(np.unique(lab[i00])):
        m_ = i00 & (lab == g_)
        JN.append(dict(dimensi=dim, kelompok=g_, n_gempa=int(m_.sum()), **{f"pangsa_{t_}": float((mt_q[m_] == t_).mean())
                                                                          for t_ in ("mb", "Mw*", "Ms", "lain")}))
pairs_mw = float(KAs[:, i00 & IS_MW].sum() / KAs[:, i00].sum())
save("c2_jenis", pd.DataFrame(JN))
MW = [dict(butir="korelasi stok hanya-Mw dengan stok utama", **cor_set(OBS["zmw"], MU["zmw"], z, MU["z"])),
      dict(butir="pangsa jumlah (MMI - 5) pasangan sejak 2000 dari gempa Mw*", mentah=pairs_mw),
      dict(butir="pangsa satuan-gelombang stok positif: utama", mentah=float((z > 0).mean())),
      dict(butir="pangsa satuan-gelombang stok positif: hanya-Mw", mentah=float((OBS["zmw"] > 0).mean())),
      dict(butir="n gempa penyumbang: utama", mentah=len(np.unique(ks.q[(tq[ks.q] >= T_MULAI)]))),
      dict(butir="n gempa penyumbang: hanya-Mw", mentah=len(np.unique(ks.q[(tq[ks.q] >= T_MULAI) & IS_MW[ks.q]]))),
      dict(butir="rasio SD stok hanya-Mw / utama", mentah=float(OBS["zmw"].std(ddof=1) / sdz))]
for j, w in enumerate(B11):
    MW.append(dict(butir=f"pangsa stok {w} dari gempa Mw*", mentah=float(OBS["zmw"][:, j].sum() / z[:, j].sum())))
save("c2_mw", pd.DataFrame(MW))

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# CHECK 3 (exposure only): schemes; Poisson / exchangeability diagnostics
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
SK = []
for sch, mu_ in MUS.items():
    SK.append(dict(baris=sch, kor_z_mu=cc(z, mu_), rata_mu=mu_.mean(), rata_z=z.mean(),
                   sd_ztilde_dalam_spek2_per_sd=float(demean((z - mu_) / sdz, "P").std(ddof=1))))
for a, b in (("S1", "S2"), ("S1", "S3"), ("S2", "S3")):
    SK.append(dict(baris=f"{a} ~ {b}", kor_mu=cc(MUS[a], MUS[b]), kor_mu_dalam_spek1=cc(demean(MUS[a], "N"), demean(MUS[b], "N")),
                   kor_mu_dalam_spek2=cc(demean(MUS[a], "P"), demean(MUS[b], "P")), kor_ztilde=cc(z - MUS[a], z - MUS[b]),
                   kor_ztilde_dalam_spek1=cc(demean(z - MUS[a], "N"), demean(z - MUS[b], "N")),
                   kor_ztilde_dalam_spek2=cc(demean(z - MUS[a], "P"), demean(z - MUS[b], "P"))))


def ks_exp_stat(x: np.ndarray) -> np.ndarray:
    """KS distance of each row of x from the exponential with the row's own mean."""
    xs = np.sort(x, axis=1)
    n = xs.shape[1]
    cdf = 1 - np.exp(-xs / xs.mean(1, keepdims=True))
    i = np.arange(1, n + 1)[None, :]
    return np.maximum((i / n - cdf).max(1), (cdf - (i - 1) / n).max(1))


th, zh = tq[heads], zones[heads]
yh = (T0 + pd.to_timedelta(th, "D")).year.to_numpy()
rngL = np.random.default_rng(20261213)
PO = []
for pl, t_lo, y_lo in (("2000-2024", T_MULAI, 2000), ("1990-2024", 0.0, 1990)):
    for z_ in ["semua"] + sorted(np.unique(zh)):
        m_ = (th >= t_lo) & (th < EN[-1]) & ((zh == z_) | (z_ == "semua"))
        cnt = np.array([(m_ & (yh == y)).sum() for y in range(y_lo, 2024)], float)       # full calendar years to 2023
        disp = cnt.var(ddof=1) / cnt.mean() if cnt.mean() > 0 else np.nan
        chi = (len(cnt) - 1) * disp
        p_up = stats.chi2.sf(chi, len(cnt) - 1)
        tt = np.sort(th[m_])
        gaps = np.diff(tt)
        row = dict(periode=pl, zona=z_, n_rangkaian=int(m_.sum()), n_tahun=len(cnt), rata_per_tahun=cnt.mean(),
                   indeks_dispersi=disp, khi2=chi, db=len(cnt) - 1, p_lebih_sebar=p_up, p_dua_sisi=2 * min(p_up, 1 - p_up))
        if len(gaps) >= 5:
            d_obs = ks_exp_stat(gaps[None, :])[0]
            sim = np.concatenate([ks_exp_stat(rngL.exponential(size=(min(200, NSIM - s0), len(gaps))))
                                  for s0 in range(0, NSIM, 200)])
            u = (tt - t_lo) / (EN[-1] - t_lo)
            ku = stats.kstest(u, "uniform")
            row.update(n_selang=len(gaps), median_selang_hari=float(np.median(gaps)), ks_eksp_D=d_obs,
                       ks_eksp_p_naif=stats.kstest(gaps, "expon", args=(0, gaps.mean())).pvalue,
                       ks_eksp_p_lilliefors=(1 + (sim >= d_obs).sum()) / (len(sim) + 1), ks_seragam_D=ku.statistic,
                       ks_seragam_p=ku.pvalue)
        PO.append(row)
POdf = pd.DataFrame(PO)
POdf["tolak_dispersi_5pct"] = POdf.p_dua_sisi < 0.05
POdf["tolak_eksponensial_5pct"] = POdf.ks_eksp_p_lilliefors < 0.05
POdf["tolak_seragam_5pct"] = POdf.ks_seragam_p < 0.05
save("c3_poisson", POdf)
log.info("check 3 note (Luen & Stark 2012, GJI 189: declustered catalogues can still fail Poisson tests; the permutation "
         "scheme needs exchangeability of sequence start dates within zone, which a homogeneous Poisson process implies). "
         "These tests have low power in zones with few sequences, and non-rejection is not validation; the annual-count and "
         "inter-event tests look at time only, not at space-time dependence.")

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# CHECK 4 (exposure only): start year 1990 against 2000
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
z90 = OBS["z90"]
sd90 = z90.std(ddof=1)
A4 = [dict(butir="korelasi stok sejak 1990 dengan stok sejak 2000", **cor_set(z90, MU["z90"], z, MU["z"]))]
for j, w in enumerate(B11):
    pos = z90[:, j] > 0
    shu = 1 - z[pos, j] / z90[pos, j]
    A4.append(dict(butir=f"pangsa stok {w} dari gempa 1990-1999 (agregat)", mentah=float(1 - z[:, j].sum() / z90[:, j].sum()),
                   keterangan=f"per satuan berstok positif: median {np.median(shu):.4f}, p90 {np.quantile(shu, .9):.4f}, pangsa satuan "
                              f"dengan > 10% {np.mean(shu > .1):.4f}, > 50% {np.mean(shu > .5):.4f}; satuan positif hanya karena gempa "
                              f"1990-an {np.mean(pos & (z[:, j] == 0)):.4f} dari semua satuan"))
A4.append(dict(butir="pangsa satuan-gelombang stok positif: sejak 2000 / sejak 1990", mentah=float((z > 0).mean()),
               terekentering=float((z90 > 0).mean()), keterangan="kolom mentah = sejak 2000; kolom terekentering = sejak 1990"))
A4.append(dict(butir="rasio SD stok sejak 1990 / sejak 2000", mentah=float(sd90 / sdz)))
Wa_obs = w_all(tq)
for sp, fe in SPECS.items():
    r90, r00 = demean(z90 - MU["z90"], fe), demean(z - MU["z"], fe)
    R = r90.reshape(N, NW5)
    num, anyc = np.zeros(NS_), np.zeros(NS_, bool)
    for j in range(NW5):
        zs_ = ks.comp(Wa_obs[:, j])[2]
        num += np.bincount(ks.gs, zs_ * R[ks.gu, j], minlength=NS_)
        anyc |= np.bincount(ks.gs, zs_ > 0, minlength=NS_) > 0
    sh_ = seq_shares(num, anyc)
    R0 = r00.reshape(N, NW5)
    num0, any0 = np.zeros(NS_), np.zeros(NS_, bool)
    for j in range(NW5):
        zs_ = ks.comp(OBS["Wg"][:, cB[j]])[2]
        num0 += np.bincount(ks.gs, zs_ * R0[ks.gu, j], minlength=NS_)
        any0 |= np.bincount(ks.gs, zs_ > 0, minlength=NS_) > 0
    sh0 = seq_shares(num0, any0)
    A4.append(dict(butir=f"variasi pengidentifikasi {sp}: korelasi residual (terekentering, bersih efek tetap) 1990 vs 2000",
                   mentah=cc(r90, r00), keterangan=f"rasio varians residual 1990/2000 {r90.var() / r00.var():.4f}"))
    A4.append(dict(butir=f"variasi pengidentifikasi {sp}, stok sejak 1990: pangsa dari rangkaian yang mulai sebelum 2000",
                   mentah=sh_["pangsa_rangkaian_mulai_sebelum_2000"],
                   keterangan=f"n efektif {sh_['n_efektif']:.2f} (sejak 2000: {sh0['n_efektif']:.2f}); sebelum pencacahan 2011 "
                              f"{sh_['pangsa_rangkaian_mulai_sebelum_pencacahan_2011']:.4f} (sejak 2000: "
                              f"{sh0['pangsa_rangkaian_mulai_sebelum_pencacahan_2011']:.4f}); lima terbesar 1990: {sh_['lima_terbesar']}"))

# ── CHECK 5 comparison of the stock at the population-weighted points (exposure only) ────────────────────────
if PW:
    RSV = PW[0]
    zc_, zp_ = z[RSV], OBS["zpw"][RSV]
    cs = cor_set(np.where(RSV[:, None], OBS["zpw"], z), np.where(RSV[:, None], MU["zpw"], MU["z"]), z, MU["z"])
    c5("korelasi stok titik berbobot penduduk vs titik sekarang: mentah (satuan terselesaikan)", cc(zp_, zc_))
    c5("korelasi terekentering (mu dihitung ulang di titik baru; satuan terselesaikan)", cc(zp_ - MU["zpw"][RSV], zc_ - MU["z"][RSV]))
    for k_, v_ in cs.items():
        if k_.startswith("dalam"):
            c5(f"korelasi {k_}", v_, "efek tetap dihitung atas 17.505 satuan; satuan tak terselesaikan memakai titik sekarang "
               "di sini saja, supaya efek tetap provinsi x gelombang terdefinisi sama")
    for j, w in enumerate(B11):
        pos = zc_[:, j] > 0
        rel = np.abs(zp_[pos, j] - zc_[pos, j]) / zc_[pos, j]
        c5(f"stok {w}: pangsa satuan berubah > 10% (di antara stok sekarang > 0)", float((rel > .1).mean()),
           f"median |perubahan relatif| {np.median(rel):.4f}; p90 {np.quantile(rel, .9):.4f}; > 25%: {(rel > .25).mean():.4f}; "
           f"nol -> positif {np.mean((zc_[:, j] == 0) & (zp_[:, j] > 0)):.4f}; positif -> nol {np.mean(pos & (zp_[:, j] == 0)):.4f} "
           f"dari satuan terselesaikan; perubahan > 0,1 SD stok: {np.mean(np.abs(zp_[:, j] - zc_[:, j]) > .1 * sdz):.4f}")
    c5("catatan", "GHS-POP epoch 2005", "raster 2005 (sesudah Aceh 2004 dan Nias 2005) dan resolusi sekitar 0,9 km kasar untuk desa kecil; "
       "titik berbobot bisa jatuh di luar poligon cekung; ini cek kelayakan, bukan pengganti titik")
save("c5_titik", pd.DataFrame(C5))
cek("A9 every exposure-only table (checks 1-5) is finished before the outcome column is read", "p66_c5_titik.csv", True)

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# D87 block: the only part that reads the outcome (observed y residual x COUNTERFACTUAL exposures only)
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
SY = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "y"])
Yw = SY.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
assert (Yw.index.to_numpy() == UID[ROWS]).all() and [int(c) for c in Yw.columns] == B11
Y = Yw.to_numpy(float)
ybar = Y.mean()
log.info(f"D87 block: {N:,} units x {NW5} waves, {len(prov_n)} provinces, mean y {ybar:.4f}")
SC = dict(F=sdF, S=sdS, FS=sdF * sdS, z=sdz, z90=sd90)
ST = {sp: dict(fe=fe, yt=demean(Y, fe), mo={k: demean(MU[k] / SC[k], fe) for k in SC}) for sp, fe in SPECS.items()}
NULL3, NULLT, NULL90 = ({sp: [] for sp in SPECS} for _ in range(3))
rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    D = pieces(draw(rng))
    D["FS"] = D["F"] * D["S"]
    for sp, S_ in ST.items():
        pc = {k: demean(D[k] / SC[k], S_["fe"]) - S_["mo"][k] for k in SC}
        NULL3[sp].append(np.linalg.lstsq(np.column_stack([pc["F"], pc["S"], pc["FS"]]), S_["yt"], rcond=None)[0])
        NULLT[sp].append((pc["z"] @ S_["yt"]) / (pc["z"] @ pc["z"]))
        NULL90[sp].append((pc["z90"] @ S_["yt"]) / (pc["z90"] @ pc["z90"]))
    if (b + 1) % 500 == 0:
        log.info(f"  null draws S3: {b + 1}/{NRI}")
NULLS = {"S3": {sp: np.array(NULLT[sp]) for sp in SPECS}}
for k_s, sch in ((1, "S1"), (2, "S2")):
    rng = np.random.default_rng([SEED_RI, k_s])
    mo = {sp: demean(MUS[sch] / sdz, fe) for sp, fe in SPECS.items()}
    acc = {sp: [] for sp in SPECS}
    for b in range(NRI):
        zb = np.asarray(KAs @ w_gmpe(draw14(sch, rng), HALF)[:, cB])
        for sp, fe in SPECS.items():
            pc_ = demean(zb / sdz, fe) - mo[sp]
            acc[sp].append((pc_ @ ST[sp]["yt"]) / (pc_ @ pc_))
    NULLS[sch] = {sp: np.array(acc[sp]) for sp in SPECS}
    log.info(f"  null draws {sch}: {NRI} (seed [{SEED_RI}, {k_s}])")

MDE, PWR = [], []
for sp in SPECS:
    n3 = np.array(NULL3[sp])
    for k_, (koef, per) in enumerate((("beta1_F", "per SD(F)"), ("beta2_S", "per SD(S)"), ("beta3_FxS", "per SD(F) x SD(S)"))):
        sd_ = n3[:, k_].std(ddof=1)
        MDE.append(dict(model="gabungan F, S, FxS", spek=sp, koef=koef, satuan=per, sd_nol=sd_, rata_nol=n3[:, k_].mean(),
                        mde_pp=2.8 * sd_, mde_pct=100 * 2.8 * sd_ / ybar, rata_y=ybar, n_tarikan=NRI))
        if koef == "beta3_FxS":
            MDE.append(dict(model="gabungan F, S, FxS", spek=sp, koef=koef, satuan="per SD(F x S) [konversi skala]",
                            sd_nol=sd_ * KFS, rata_nol=n3[:, k_].mean() * KFS, mde_pp=2.8 * sd_ * KFS,
                            mde_pct=100 * 2.8 * sd_ * KFS / ybar, rata_y=ybar, n_tarikan=NRI))
        for pct in (10, 20, 30, 50):
            bb = pct / 100 * ybar
            PWR.append(dict(spek=sp, koef=koef, satuan=per, beta_pct_rata=pct, beta_pp=bb, sd_nol=sd_,
                            daya=float(stats.norm.cdf(bb / sd_ - 1.96) + stats.norm.cdf(-bb / sd_ - 1.96))))
            if koef == "beta3_FxS":                                # the same coefficient per SD of the product itself
                PWR.append(dict(spek=sp, koef=koef, satuan="per SD(F x S) [konversi skala]", beta_pct_rata=pct, beta_pp=bb,
                                sd_nol=sd_ * KFS, daya=float(stats.norm.cdf(bb / (sd_ * KFS) - 1.96)
                                                             + stats.norm.cdf(-bb / (sd_ * KFS) - 1.96))))
    log.info(f"null correlations of the joint coefficients, {sp}: " + str(np.corrcoef(n3.T).round(3).tolist()))
    for nm, arr in (("stok total sejak 2000 (D95)", np.array(NULLT[sp])), ("stok total sejak 1990", np.array(NULL90[sp]))):
        MDE.append(dict(model=nm, spek=sp, koef="beta_total", satuan="per SD stok", sd_nol=arr.std(ddof=1), rata_nol=arr.mean(),
                        mde_pp=2.8 * arr.std(ddof=1), mde_pct=100 * 2.8 * arr.std(ddof=1) / ybar, rata_y=ybar, n_tarikan=NRI))
MDEdf = pd.DataFrame(MDE)
save("c1_mde", MDEdf)
save("c1_daya", pd.DataFrame(PWR))
log.info("power curve = normal approximation to the RI null (two-sided 5%); it assumes the null spread also holds under the "
         "alternative. MDE = 2.8 x SD null is the effect with 80% power under the same approximation.")
if not SMOKE:
    g62 = pd.read_csv(K.TAB / "p62_g2.csv").query("koef == 'beta_total'").set_index("spek").sd_nol
    e_ = max(abs(np.array(NULLT[sp]).std(ddof=1) / g62[sp] - 1) for sp in SPECS)
    cek("C1 SD of the D87 null of beta_total under S3 = p62_g2.csv (max relative diff)", f"{e_:.1e}", e_ < 1e-9)
for sch in ("S1", "S2", "S3"):
    for sp in SPECS:
        sd_ = NULLS[sch][sp].std(ddof=1)
        SK.append(dict(baris=f"D87 beta_total {sch} {sp}", sd_nol=sd_, mde_pp=2.8 * sd_, mde_pct=100 * 2.8 * sd_ / ybar))
save("c3_skema", pd.DataFrame(SK))
for sp in SPECS:
    r = MDEdf[(MDEdf.spek == sp) & (MDEdf.koef == "beta_total")].set_index("model")
    A4.append(dict(butir=f"MDE D87 beta_total {sp}: sejak 2000 / sejak 1990 (% rata-rata)", mentah=float(r.mde_pct.iloc[0]),
                   terekentering=float(r.mde_pct.iloc[1]), keterangan="kolom mentah = sejak 2000; kolom terekentering = sejak 1990"))
save("c4_awal", pd.DataFrame(A4))
pd.DataFrame(CEK).to_csv(OUT_TAB / "p66_cek.csv", index=False)
for f in sorted(OUT_TAB.glob("p66_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done; no observed exposure was paired with the outcome")
