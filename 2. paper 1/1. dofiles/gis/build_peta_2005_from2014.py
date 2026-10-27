"""
build_peta_2005_from2014.py
===========================
Build the native 2005 village map (key=id_parent_2005) from the accurate BPS 2014
shapefile, with a maximal layered fill and province validation in every layer.
Replaces the old peta_desa_2005.gpkg (2011 shapefile base, 85% coverage).

Layers (highest to lowest accuracy):
  L0  native id2005      : 2014 polygons dissolved by ID2005 (direct 2005 ancestor)
  L1  MFD alt-vintage    : PODES-2005 codes that do not match ID2005 are looked up in
                           other MFD columns (ID2003/IDPODES11/IDPODES/ID2002) -> borrow
                           their 2014 polygon. PODES 2005 iddesa_gab mixes code vintages.
                           Validated: code province == polygon province.
  L2  peta 2011 fill     : remaining codes present in the old 2011 map are used if the
                           centroid falls in the right province.
  L3  parent-2003 borrow : remaining codes that chain to id_parent_2003 -> borrow the
                           peta_desa_2003 polygon (accurate). Province-validated.

Coverage: 90.5% (L0) -> ~96.1% (L0+L1+L2+L3). Floor ~3.9% = PODES 2005 codes
unknown to every BPS master file (no name/GPS -> unrecoverable).

Input:
  - 00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp
  - 00. rawdata/Crosswalks/village_crosswalk_1998_2013/*.dbf
  - 00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv
  - 00. rawdata/PODES/PODES 2021/podes21_desa_1.dta   (GPS validation)
  - 4. cleandata/peta_desa_2005_OLD_2011shp.gpkg.bak       (L2 source)
  - 4. cleandata/peta_desa_2003.gpkg                        (L3 source)
  - 3. temp/chain_crosswalk_to_2003.csv                (L3 mapping)
Output:
  - 4. cleandata/peta_desa_2005.gpkg   (key=id_parent_2005, + `source` column)
"""

import os
import glob
import logging
import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from pyogrio import read_dataframe
from shapely.geometry import Point
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = PROJECT_ROOT / "2. log/build_peta_2005_from2014.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler()])
log = logging.getLogger()

SHP_2014 = PROJECT_ROOT / "00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
DBF_DIR  = PROJECT_ROOT / "00. rawdata/Crosswalks/village_crosswalk_1998_2013"
PODES05  = PROJECT_ROOT / "00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv"
PODES21  = PROJECT_ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
OLD_2005 = PROJECT_ROOT / "4. cleandata/peta_desa_2005_OLD_2011shp.gpkg.bak"
PETA2003 = PROJECT_ROOT / "4. cleandata/peta_desa_2003.gpkg"
CHAIN_XW = PROJECT_ROOT / "3. temp/chain_crosswalk_to_2003.csv"
OUT_GPKG = PROJECT_ROOT / "4. cleandata/peta_desa_2005.gpkg"
CRS = 4326
COLS = ["id_parent_2005", "prov_kode", "kab_kode", "nm_prov", "nm_kab", "nm_kec", "nm_desa", "source", "geometry"]


def is_desa(s: pd.Series) -> pd.Series:
    return (s.str.len() == 10) & (s.str[7:10] != "000") & (s != "0000000000")


t0 = time.time()
log.info("=" * 70); log.info("build_peta_2005_from2014.py  START"); log.info("=" * 70)

# ── PODES 2005 universe ───────────────────────────────────────────────────────
p05 = pd.read_csv(PODES05, dtype=str)
idc = [c for c in p05.columns if "iddesa" in c.lower()][0]
u05s = p05[idc].astype(str).str.strip().str.zfill(10)
U05 = set(u05s[is_desa(u05s)])
log.info(f"PODES 2005 universe: {len(U05):,}")

# ══ STEP 1: Load 2014 shapefile ═══════════════════════════════════════════════
log.info("\nSTEP 1: Load BPS 2014 shapefile")
shp = gpd.read_file(SHP_2014)
if shp.crs is None: shp = shp.set_crs(f"EPSG:{CRS}")
elif shp.crs.to_epsg() != CRS: shp = shp.to_crs(f"EPSG:{CRS}")
n_inv = (~shp.geometry.is_valid).sum()
if n_inv: shp["geometry"] = shp.geometry.apply(lambda g: make_valid(g) if g is not None and not g.is_valid else g)
shp["id_shp"] = shp["ID2013"].astype(str).str.strip().str.zfill(10)
shp["nm_prov"] = shp["PROVINSI"].astype(str).str.strip()
shp["nm_kab"]  = shp["KABKOT"].astype(str).str.strip()
shp["nm_kec"]  = shp["KECAMATAN"].astype(str).str.strip()
shp["nm_desa"] = shp["DESA"].astype(str).str.strip()
log.info(f"  Polygons: {len(shp):,} (fixed {n_inv} invalid)")

# ══ STEP 2: MFD lookups id2013 -> vintage codes ═══════════════════════════════
log.info("\nSTEP 2: Build MFD vintage lookups")
fr = []
for f in sorted(glob.glob(str(DBF_DIR / "*.dbf"))):
    d = read_dataframe(f, read_geometry=False); d.columns = [c.lower() for c in d.columns]
    keep = [c for c in ["id2002","id2003","id2005","idpodes","idpodes11","id2013_1"] if c in d.columns]
    if "id2013_1" in keep: fr.append(d[keep].astype(str))
mfd = pd.concat(fr, ignore_index=True)
for c in mfd.columns: mfd[c] = mfd[c].str.strip().str.zfill(10)
mfd = mfd[is_desa(mfd["id2013_1"])]
POLY13 = set(shp["id_shp"])

# ══ STEP 3: L0, native id2005 dissolve ═══════════════════════════════════════
log.info("\nSTEP 3: L0 native id2005")
lk05 = mfd[is_desa(mfd["id2005"])].drop_duplicates("id2013_1")[["id2013_1","id2005"]]
lk05 = lk05.rename(columns={"id2013_1":"id_shp","id2005":"id_parent_2005"})
s0 = shp.merge(lk05, on="id_shp", how="inner")
s0["prov_kode"] = s0["id_parent_2005"].str[:2]; s0["kab_kode"] = s0["id_parent_2005"].str[:4]
L0 = s0.dissolve(by="id_parent_2005", as_index=False,
                 aggfunc={"prov_kode":"first","kab_kode":"first","nm_prov":"first",
                          "nm_kab":"first","nm_kec":"first","nm_desa":"first"})
L0["source"] = "L0_native_id2005"
covered = set(L0["id_parent_2005"]) & U05
log.info(f"  L0 polygons: {len(L0):,}  | covers {len(covered):,} PODES-2005 ({len(covered)/len(U05)*100:.1f}%)")

# ══ STEP 4: L1, MFD alt-vintage fill (province-validated) ════════════════════
log.info("\nSTEP 4: L1 MFD alt-vintage fill")
missing = U05 - set(L0["id_parent_2005"])
assign_rows = []  # id_shp -> id_parent_2005
for col in ["id2003","idpodes11","idpodes","id2002"]:
    m = mfd[is_desa(mfd[col]) & mfd["id2013_1"].isin(POLY13)][[col,"id2013_1"]].copy()
    m = m[m[col].isin(missing)]
    m = m[m[col].str[:2] == m["id2013_1"].str[:2]]          # province validation
    m = m.rename(columns={col:"id_parent_2005","id2013_1":"id_shp"})
    m["prio"] = ["id2003","idpodes11","idpodes","id2002"].index(col)
    assign_rows.append(m)
    missing = missing - set(m["id_parent_2005"])
asg = pd.concat(assign_rows, ignore_index=True)
# keep highest-priority source per (code); a code may span several polygons -> keep all its id_shp
best = asg.sort_values("prio").drop_duplicates(["id_parent_2005","id_shp"])
best = best.merge(best.groupby("id_parent_2005")["prio"].min().rename("mp"), on="id_parent_2005")
best = best[best["prio"] == best["mp"]]
s1 = shp.merge(best[["id_shp","id_parent_2005"]], on="id_shp", how="inner")
s1["prov_kode"] = s1["id_parent_2005"].str[:2]; s1["kab_kode"] = s1["id_parent_2005"].str[:4]
L1 = s1.dissolve(by="id_parent_2005", as_index=False,
                 aggfunc={"prov_kode":"first","kab_kode":"first","nm_prov":"first",
                          "nm_kab":"first","nm_kec":"first","nm_desa":"first"})
L1["source"] = "L1_mfd_altvintage"
log.info(f"  L1 recovered: {len(L1):,} villages (province-validated)")

# ══ STEP 5: L2, 2011 map fill (centroid province-validated) ═══════════════════
# Optional layer: only runs if the old 2011-based map backup is present.
# In practice contributes ~0 (its scrambled attribution fails province-validation),
# so a fresh clone without the .bak reproduces the same coverage.
log.info("\nSTEP 5: L2 peta-2011 fill")
done = set(L0["id_parent_2005"]) | set(L1["id_parent_2005"])
still = (U05 - done)
L2 = gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
if not OLD_2005.exists():
    log.info(f"  Old 2011 map backup not found, L2 skipped (optional layer)")
else:
    old = gpd.read_file(OLD_2005)
    if old.crs is None: old = old.set_crs(f"EPSG:{CRS}")
    L2 = old[old["id_parent_2005"].isin(still)].copy()
    # province reference from L0 (dissolve by prov) for centroid validation
    provref = L0.dissolve(by="prov_kode", as_index=False)[["prov_kode","geometry"]]
    if len(L2):
        L2 = L2.to_crs(f"EPSG:{CRS}")
        cent = L2.copy(); cent["geometry"] = cent.geometry.centroid
        j = gpd.sjoin(cent, provref, how="left", predicate="within")
        j["okprov"] = j["prov_kode_left"].str[:2] == j["prov_kode_right"]
        keep_ids = set(j.loc[j["okprov"], "id_parent_2005"])
        L2 = L2[L2["id_parent_2005"].isin(keep_ids)].copy()
        for c in ["prov_kode","kab_kode","nm_prov","nm_kab","nm_kec","nm_desa"]:
            if c not in L2.columns: L2[c] = ""
        L2["prov_kode"] = L2["id_parent_2005"].str[:2]; L2["kab_kode"] = L2["id_parent_2005"].str[:4]
        L2["source"] = "L2_peta2011"
log.info(f"  L2 filled: {len(L2):,} villages (centroid province-validated)")

# ══ STEP 6: L3, parent-2003 borrow ═══════════════════════════════════════════
log.info("\nSTEP 6: L3 parent-2003 borrow")
done |= set(L2["id_parent_2005"]) if len(L2) else set()
still2 = U05 - done
xw = pd.read_csv(CHAIN_XW, dtype=str)
xw["wave_id"] = xw["wave_id"].str.strip().str.zfill(10)
xw["id_parent_2003"] = xw["id_parent_2003"].str.strip().str.zfill(10)
x05 = xw[xw.year_podes == "2005"].drop_duplicates("wave_id").set_index("wave_id")["id_parent_2003"].to_dict()
p03 = gpd.read_file(PETA2003)
if p03.crs is None: p03 = p03.set_crs(f"EPSG:{CRS}")
p03g = p03.set_index("id_parent_2003")["geometry"].to_dict()
rows = []
for c in still2:
    par = x05.get(c)
    if par and par in p03g and par[:2] == c[:2]:   # province-validated borrow
        rows.append({"id_parent_2005": c, "prov_kode": c[:2], "kab_kode": c[:4],
                     "nm_prov":"", "nm_kab":"", "nm_kec":"", "nm_desa":"",
                     "source":"L3_parent2003", "geometry": p03g[par]})
L3 = gpd.GeoDataFrame(rows, geometry="geometry", crs=f"EPSG:{CRS}") if rows else gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
log.info(f"  L3 borrowed: {len(L3):,} villages (parent-2003 polygon, province-validated)")

# ══ STEP 7: Combine + export ══════════════════════════════════════════════════
log.info("\nSTEP 7: Combine layers + export")
parts = [g[COLS] for g in [L0, L1, L2, L3] if len(g)]
peta = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs=f"EPSG:{CRS}")
# one polygon per id_parent_2005, keep highest-priority layer (L0<L1<L2<L3 order)
order = {"L0_native_id2005":0,"L1_mfd_altvintage":1,"L2_peta2011":2,"L3_parent2003":3}
peta["prio"] = peta["source"].map(order)
peta = peta.sort_values("prio").drop_duplicates("id_parent_2005", keep="first").drop(columns="prio")
n_inv = (~peta.geometry.is_valid).sum()
if n_inv: peta["geometry"] = peta.geometry.apply(lambda g: make_valid(g) if g is not None and not g.is_valid else g)

cov = len(set(peta["id_parent_2005"]) & U05)
log.info("\n" + "=" * 70); log.info("COVERAGE SUMMARY")
log.info(f"  Total polygons        : {len(peta):,}")
log.info(f"  PODES-2005 covered    : {cov:,}/{len(U05):,} = {cov/len(U05)*100:.1f}%")
log.info("  Per source:")
for s, n in peta["source"].value_counts().items():
    log.info(f"    {s:22}: {n:,}")
log.info(f"  Hard floor (unrecoverable): {len(U05)-cov:,} ({(len(U05)-cov)/len(U05)*100:.2f}%)")

# GPS province-match validation (PODES 2021)
try:
    r21 = pd.read_stata(PODES21, columns=["r101","r307b1_lat","r307b1_la0","r307b1_lon"], convert_categoricals=False)
    r21["prov_pt"] = r21["r101"].astype(str).str.zfill(2)
    r21["lat"] = r21.apply(lambda r: -abs(float(r["r307b1_lat"])) if r["r307b1_la0"]==2 else abs(float(r["r307b1_lat"])), axis=1)
    r21["lon"] = pd.to_numeric(r21["r307b1_lon"], errors="coerce")
    ok = r21.lat.notna()&r21.lon.notna()&r21.lat.between(-12,8)&r21.lon.between(94,142)
    g = gpd.GeoDataFrame(r21[ok][["prov_pt"]], geometry=[Point(x,y) for x,y in zip(r21[ok].lon,r21[ok].lat)], crs=f"EPSG:{CRS}")
    v = gpd.sjoin(g, peta[["prov_kode","geometry"]], how="left", predicate="within")
    ins = v["prov_kode"].notna()
    log.info(f"  GPS province-match    : {(v.loc[ins,'prov_kode']==v.loc[ins,'prov_pt']).mean()*100:.1f}% (old map ~83.8%)")
except Exception as e:
    log.warning(f"  GPS validation skipped: {e}")

assert (len(U05)-cov)/len(U05) < 0.06, "Coverage below 94%, investigate"
peta.to_file(OUT_GPKG, driver="GPKG", layer="peta_desa_2005")
assert OUT_GPKG.exists()
log.info(f"\n  Saved: {OUT_GPKG.name} ({OUT_GPKG.stat().st_size/1e6:.1f} MB)  | {(time.time()-t0)/60:.1f} min")
log.info("DONE."); log.info("=" * 70)
