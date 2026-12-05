"""
q64a_stok_desa_tahun.py  (v2_fable; deviation D226, logged BEFORE this code; exposure and geometry only, no outcome)
-----------------------
Village x year exposure for the satellite mechanism panel (D226), without PODES outcomes.
  * Stocks [10] MMI_SM (main) and [9] PGA_SM per 2011 village, the same w_gmpe weights as the v8 paper (half-life 6
    years, quakes since 2000), evaluated on 1 January of each year 2012-2025 (quakes inside year t do not enter).
  * Lead placebo F: undecayed shaking of quakes dated 1 January t+1 .. 31 December t+2 (not yet happened at t).
  * Sample: 2011 villages with PODES 2011 records that belong to PU040 units (q30_pop_pu040_v2) and have a polygon.
  * Random IDs (seed 42) for the geometry sent to Earth Engine; the key rid <-> code2011 stays in 4. cleandata.
The q50a front (q31 matching chain, q06 area weights) is executed verbatim up to its gate block.
GATE G0: village stocks at the PODES enumeration dates, area-weighted to units, reproduce q17 G_MMI_SM / G_PGA_SM.
Output: 4. cleandata/q64a_stok_desa_tahun.parquet (code2011, rid, prov, kab, kec, year, G_MMI_SM, G_PGA_SM, F_MMI_SM,
        F_PGA_SM)   [restricted: BPS codes]
        4. cleandata/q64a_kunci_rid.parquet (rid, code2011)   [restricted]
        3. temp/q64a/poligon_rid.gpkg (rid, area_km2, geometry; simplified 1e-4 deg; no BPS codes)
        4. cleandata/q64a_guncangan_tahunan.parquet (rid, year, S_* undecayed shaking of quakes in year, 2000-2024;
        J_* stock on 1 January, 2005-2025) [D227]
        2. log/q64a_stok_desa_tahun.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q64a_stok_desa_tahun.py"
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TEMP = V2 / "4. cleandata", V2 / "3. temp" / "q64a"
TEMP.mkdir(parents=True, exist_ok=True)
log = K.get_log("q64a_stok_desa_tahun")
log.info("# q64a started (D226)")
YEARS = list(range(2012, 2026))
SIMPLIFY_DEG = 1e-4                     # about 11 m, below the 30 m pixel of the coarsest granular product
SEED = 42

# ── q50a front (q31 chain + q06 area weights) executed verbatim up to its gate ──────────────────────────────────
src = (HERE / "q50a_stok_susenas.py").read_text()
a, b = src.index('log = K.get_log("q50a_stok_susenas")'), src.index("# ── GATE: PODES dates reproduce q17")
front = src[:a] + "log = LOGQ\n" + src[src.index("\n", a) + 1:b]
front = front.replace('log.info("# q50a started (D186)")', 'log.info("q50a front running inside q64a")')
g = {"__name__": "q50a_front", "__file__": str(HERE / "q50a_stok_susenas.py"), "LOGQ": log}
exec(compile(front, "q50a_front", "exec"), g)
s, vi, qi, codes, mp, ME, tq, Q17 = (g[k] for k in ("s", "vi", "qi", "codes", "mp", "ME", "tq", "Q17"))


def village_stock(W: np.ndarray, k: str) -> np.ndarray:
    """W: quake x date weights -> village x date stock for index k (villages = codes)."""
    x = s[f"x_{k}"].to_numpy(float)
    return np.column_stack([np.bincount(vi, x * W[qi, j], minlength=len(codes)) for j in range(W.shape[1])])


# ── GATE G0: PODES dates, area weights -> q17 ───────────────────────────────────────────────────────────────────
WP = ME["w_gmpe"](tq, 6.0)
ok_vi = mp.vi.notna().to_numpy()
for k in ("PGA_SM", "MMI_SM"):
    Gv = village_stock(WP, k)
    gv = np.where(ok_vi[:, None], Gv[np.nan_to_num(mp.vi.to_numpy(), nan=0).astype(int)], 0.0) * mp.w.to_numpy()[:, None]
    L = pd.DataFrame(gv, columns=U.WAVES).assign(unit11_id=mp.unit11_id.to_numpy()).groupby("unit11_id").sum()
    L = L[U.B11].stack().rename("g").reset_index().rename(columns={"level_1": "wave"})
    cmp = Q17.merge(L, on=["unit11_id", "wave"], how="left")
    dmax = float(np.nanmax(np.abs(cmp[f"G_{k}"] - cmp.g.fillna(0.0))))
    log.info(f"CHECK G0 {k}: village stocks -> unit = q17, max |diff| {dmax:.2e} over {len(cmp):,} unit-waves")
    assert dmax < 1e-9, "gate q17"

# ── sample: PU040 villages with polygon ─────────────────────────────────────────────────────────────────────────
pu = set(pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id"]).unit11_id)
smp = mp[mp.unit11_id.isin(pu)][["code2011", "unit11_id"]].drop_duplicates("code2011")
log.info(f"PU040 units {len(pu):,}; member 2011 villages {len(smp):,}")
poly = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg")[["code2011", "area_km2", "geometry"]]
poly["code2011"] = poly.code2011.astype(str)
assert poly.crs.to_epsg() == 4326 and poly.code2011.is_unique
smp = smp.merge(poly[["code2011"]], on="code2011", how="left", indicator=True)
n_nopoly = int((smp._merge == "left_only").sum())
log.info(f"villages without polygon: {n_nopoly:,} ({n_nopoly / len(smp):.2%}) -> dropped (no satellite outcome possible)")
assert n_nopoly / len(smp) < 0.10, "too many villages without polygon"     # 5.06% found on first run; see D226 note
smp = smp.drop(columns="_merge").assign(has_poly=lambda d: d.code2011.isin(poly.code2011))

# ── village x year stocks on 1 January, and lead shaking ────────────────────────────────────────────────────────
jan = np.array([float((pd.Timestamp(f"{y}-01-01") - U.T0).days) for y in YEARS])
WJ = ME["w_gmpe"](tq, 6.0, en=jan)
lo = np.array([float((pd.Timestamp(f"{y + 1}-01-01") - U.T0).days) for y in YEARS])
hi = np.array([float((pd.Timestamp(f"{y + 3}-01-01") - U.T0).days) for y in YEARS])
WF = ((tq[:, None] >= lo[None, :]) & (tq[:, None] < hi[None, :])).astype(float)
cix = pd.Series(np.arange(len(codes)), index=codes)
row = cix.reindex(smp.code2011).to_numpy()
assert not np.isnan(row.astype(float)).any(), "sample village not in exposure code list"
for k in ("MMI_SM", "PGA_SM"):                # are the villages without polygon more shaken? (descriptive)
    Gall = village_stock(WJ, k)[cix.reindex(smp.code2011).to_numpy()]
    hp = smp.has_poly.to_numpy()
    log.info(f"no-polygon vs polygon villages, G_{k} 1 Jan 2019: mean {Gall[~hp, 7].mean():.4f} vs {Gall[hp, 7].mean():.4f}; "
             f"share>0 {(Gall[~hp, 7] > 0).mean():.3f} vs {(Gall[hp, 7] > 0).mean():.3f}; "
             f"provinces of no-polygon villages: {smp[~hp].code2011.str[:2].value_counts().head(6).to_dict()}")
smp = smp[smp.has_poly].drop(columns="has_poly")
row = cix.reindex(smp.code2011).to_numpy()
OUT = []
for k in ("MMI_SM", "PGA_SM"):
    G = village_stock(WJ, k)[row]
    F = village_stock(WF, k)[row]
    OUT.append(pd.DataFrame({"code2011": np.repeat(smp.code2011.to_numpy(), len(YEARS)),
                             "year": np.tile(YEARS, len(smp)),
                             f"G_{k}": G.ravel(), f"F_{k}": F.ravel()}))
D = OUT[0].merge(OUT[1], on=["code2011", "year"], validate="1:1")
D["prov"], D["kab"], D["kec"] = D.code2011.str[:2], D.code2011.str[:4], D.code2011.str[:7]

# ── random IDs and geometry for Earth Engine ────────────────────────────────────────────────────────────────────
rng = np.random.default_rng(SEED)
key = pd.DataFrame({"code2011": smp.code2011.to_numpy()})
key["rid"] = [f"r{i:06d}" for i in rng.permutation(len(key)) + 1]
D = D.merge(key, on="code2011", validate="m:1")
geo = poly.merge(key, on="code2011")[["rid", "area_km2", "geometry"]]
geo["geometry"] = geo.geometry.simplify(SIMPLIFY_DEG, preserve_topology=True)
geo = geo[~geo.geometry.is_empty & geo.geometry.notna()]
assert len(geo) == len(key), "geometry lost in simplification"

# ── summaries and output ────────────────────────────────────────────────────────────────────────────────────────
for k in ("MMI_SM", "PGA_SM"):
    z = D[f"G_{k}"]
    log.info(f"G_{k}: mean {z.mean():.4f} sd {z.std():.4f} share>0 {(z > 0).mean():.3f}; "
             f"F_{k} share>0 {(D[f'F_{k}'] > 0).mean():.3f}")
log.info(f"panel {D.code2011.nunique():,} villages x {len(YEARS)} years = {len(D):,} rows; "
         f"provinces {D.prov.nunique()}, districts {D.kab.nunique()}, subdistricts {D.kec.nunique()}")
D.to_parquet(CLEAN / "q64a_stok_desa_tahun.parquet", index=False, compression="zstd")
old_key = CLEAN / "q64a_kunci_rid.parquet"
if old_key.exists():                          # D227 rerun: the IDs sent to Earth Engine must not change
    ok_key = pd.read_parquet(old_key).sort_values("code2011").reset_index(drop=True).equals(
        key.sort_values("code2011").reset_index(drop=True))
    log.info(f"CHECK K0 random-ID key identical to the key used for the D226 exports: {ok_key}")
    assert ok_key, "rid key changed"
key.to_parquet(old_key, index=False)

# ── D227: undecayed shaking by calendar year S_{v,y} and stocks on 1 January for the lag model ──────────────────
YS = list(range(2000, 2025))                  # quake years with complete catalogue
a0 = np.array([float((pd.Timestamp(f"{y}-01-01") - U.T0).days) for y in YS])
a1 = np.array([float((pd.Timestamp(f"{y + 1}-01-01") - U.T0).days) for y in YS])
WS = ((tq[:, None] >= a0[None, :]) & (tq[:, None] < a1[None, :])).astype(float)
YJ = list(range(2005, 2026))
WJ2 = ME["w_gmpe"](tq, 6.0, en=np.array([float((pd.Timestamp(f"{y}-01-01") - U.T0).days) for y in YJ]))
LAG = []
for k in ("MMI_SM", "PGA_SM"):
    S = village_stock(WS, k)[row]
    J = village_stock(WJ2, k)[row]
    LAG.append(pd.DataFrame({"code2011": np.repeat(smp.code2011.to_numpy(), len(YS)), "year": np.tile(YS, len(smp)),
                             f"S_{k}": S.ravel()}).merge(
        pd.DataFrame({"code2011": np.repeat(smp.code2011.to_numpy(), len(YJ)), "year": np.tile(YJ, len(smp)),
                      f"J_{k}": J.ravel()}), on=["code2011", "year"], how="outer"))
    # identity: a quake in year y enters the 1 Jan y+1 stock with weight 2^(-age/6), age < 1 year; check S>0 -> J rises
    dd = (pd.Timestamp("2019-01-01") - pd.Timestamp("2018-01-01")).days / 365.25      # w_gmpe ages in days / 365.25
    jj = J[:, YJ.index(2019)] - J[:, YJ.index(2018)] * 2 ** (-dd / 6)
    ss = S[:, YS.index(2018)]
    log.info(f"CHECK L0 {k}: villages with 2018 shaking have a stock jump into 1 Jan 2019 "
             f"(min jump where S>0: {jj[ss > 0].min():.4f}; max |jump| where S=0: {np.abs(jj[ss == 0]).max():.2e})")
    assert (jj[ss > 0] > 0).all() and np.abs(jj[ss == 0]).max() < 1e-9, "lag identity"
LG = LAG[0].merge(LAG[1], on=["code2011", "year"], validate="1:1").merge(key, on="code2011", validate="m:1")
gcheck = LG.merge(D[["code2011", "year", "G_MMI_SM"]], on=["code2011", "year"])
dmax = float((gcheck.J_MMI_SM - gcheck.G_MMI_SM).abs().max())
log.info(f"CHECK L1 J (1 Jan stock, 2005-2025) = G of the D226 panel on overlapping years: max |diff| {dmax:.2e}")
assert dmax < 1e-12
LG.drop(columns="code2011").to_parquet(CLEAN / "q64a_guncangan_tahunan.parquet", index=False, compression="zstd")
log.info(f"output q64a_guncangan_tahunan.parquet: {LG.rid.nunique():,} villages x years {min(YJ + YS)}-{max(YJ + YS)}")
out = TEMP / "poligon_rid.gpkg"
geo.to_file(out, driver="GPKG", layer="desa")
log.info(f"output poligon_rid.gpkg ({out.stat().st_size / 1e6:.1f} MB, {len(geo):,} polygons, total area "
         f"{geo.area_km2.sum():,.0f} km2)")
log.info("# done (D226)")
