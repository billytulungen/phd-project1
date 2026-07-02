"""
build_peta_2005_from2014.py
===========================
Bangun peta desa NATIVE 2005 (key=id_parent_2005) dari shapefile BPS 2014 yang
akurat — konsisten dengan build_peta_2003.py. Menggantikan peta_desa_2005.gpkg
lama yang dibangun dari shapefile BPS 2011 (atribut KODE2010 rusak, coverage 85%).

LATAR BELAKANG:
  - Shapefile BPS 2011 (Admin_Desa_Indonesia_BPS_2011): geometri benar tapi
    atribut KODE2010 salah-attach → hanya ~83.8% GPS-correct, coverage 85.2%.
  - Shapefile BPS 2014 (Batas_Desa_Terbaru_2014_BPS): atribut BENAR, 95.8%
    GPS-correct. Dipakai peta 2003; sekarang dipakai juga untuk peta 2005.

METODE:
  1. Load shapefile 2014 (81,133 polygon), key ID2013 (10-digit).
  2. Lookup ID2013 -> ID2005 dari MFD village_crosswalk_1998_2013 (kolom
     ID2013_1 + ID2005 satu baris). Coverage lookup ~97.3%.
  3. Assign id_parent_2005 = ID2005 ke tiap polygon 2014.
  4. Drop polygon tanpa leluhur 2005 (desa yang baru muncul pasca-2005).
  5. Dissolve by id_parent_2005 -> batas native 2005.
  6. Validasi coverage vs universe PODES 2005 + GPS province-match (PODES 2021).
  7. Export peta_desa_2005.gpkg.

Input:
  - 00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp
  - 00. rawdata/Crosswalks/village_crosswalk_1998_2013/*.dbf   (ID2013_1 -> ID2005)
  - 00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv       (universe 2005)
  - 00. rawdata/PODES/PODES 2021/podes21_desa_1.dta             (GPS validation)
Output:
  - 3. temp/peta_desa_2005.gpkg   (key=id_parent_2005)
"""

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

# ── Logging ───────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG_FILE = PROJECT_ROOT / "2. log/build_peta_2005_from2014.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler()],
)
log = logging.getLogger()

# ── Paths ─────────────────────────────────────────────────────────────────────
SHP_2014 = PROJECT_ROOT / "00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
DBF_DIR  = PROJECT_ROOT / "00. rawdata/Crosswalks/village_crosswalk_1998_2013"
PODES05  = PROJECT_ROOT / "00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv"
PODES21  = PROJECT_ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
OUT_GPKG = PROJECT_ROOT / "3. temp/peta_desa_2005.gpkg"

CRS_TARGET = 4326
MAX_UNMATCHED_SHARE = 0.20   # alert threshold (2005 has genuine post-2005 new villages)

t0 = time.time()
log.info("=" * 70)
log.info("build_peta_2005_from2014.py  START")
log.info("=" * 70)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1: Load BPS 2014 shapefile (correctly attributed)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 1: Load BPS 2014 shapefile")
shp = gpd.read_file(SHP_2014)
assert not shp.empty, "2014 shapefile empty"
if shp.crs is None:
    shp = shp.set_crs(f"EPSG:{CRS_TARGET}")
elif shp.crs.to_epsg() != CRS_TARGET:
    shp = shp.to_crs(f"EPSG:{CRS_TARGET}")
log.info(f"  Polygons: {len(shp):,}   CRS: {shp.crs}")

# Fix invalid geometries
n_invalid = (~shp["geometry"].is_valid).sum()
if n_invalid > 0:
    log.info(f"  Fixing {n_invalid:,} invalid geometries...")
    shp["geometry"] = shp["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g)

# id_shp = ID2013 (10-digit) — same key build_peta_2003.py uses
shp["id_shp"] = shp["ID2013"].astype(str).str.strip().str.zfill(10)
shp["nm_prov"] = shp["PROVINSI"].astype(str).str.strip()
shp["nm_kab"]  = shp["KABKOT"].astype(str).str.strip()
shp["nm_kec"]  = shp["KECAMATAN"].astype(str).str.strip()
shp["nm_desa"] = shp["DESA"].astype(str).str.strip()

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2: Build ID2013 -> ID2005 lookup from MFD 1998-2013 DBFs
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 2: Build ID2013 -> ID2005 lookup from MFD")
frames = []
for f in sorted(glob.glob(str(DBF_DIR / "*.dbf"))):
    d = read_dataframe(f, read_geometry=False)
    d.columns = [c.lower() for c in d.columns]
    if "id2013_1" in d.columns and "id2005" in d.columns:
        frames.append(d[["id2013_1", "id2005"]].astype(str))
assert frames, "No MFD DBF with id2013_1 & id2005 found"
mfd = pd.concat(frames, ignore_index=True)
for c in ["id2013_1", "id2005"]:
    mfd[c] = mfd[c].str.strip().str.zfill(10)
# Valid desa-level codes only
mfd = mfd[(mfd.id2013_1.str.len() == 10) & (mfd.id2013_1.str[7:10] != "000")]
mfd = mfd[(mfd.id2005.str.len() == 10) & (mfd.id2005.str[7:10] != "000")]
mfd = mfd[mfd.id2005 != "0000000000"]
lookup = mfd.drop_duplicates("id2013_1").rename(
    columns={"id2013_1": "id_shp", "id2005": "id_parent_2005"})
log.info(f"  ID2013->ID2005 lookup entries: {len(lookup):,}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3: Join shapefile -> id_parent_2005
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 3: Join shapefile 2014 -> id_parent_2005")
shp = shp.merge(lookup, on="id_shp", how="left")
n_match = shp["id_parent_2005"].notna().sum()
n_miss  = shp["id_parent_2005"].isna().sum()
log.info(f"  Matched to ID2005 : {n_match:,}")
log.info(f"  No 2005 ancestor  : {n_miss:,} (dropped — village post-2005)")

shp_m = shp[shp["id_parent_2005"].notna()].copy()
shp_m["prov_kode"] = shp_m["id_parent_2005"].str[:2]
shp_m["kab_kode"]  = shp_m["id_parent_2005"].str[:4]
log.info(f"  Unique id_parent_2005 pre-dissolve: {shp_m['id_parent_2005'].nunique():,}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 4: Dissolve -> peta native 2005
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 4: Dissolve by id_parent_2005")
t1 = time.time()
agg = {"prov_kode": "first", "kab_kode": "first",
       "nm_prov": "first", "nm_kab": "first", "nm_kec": "first", "nm_desa": "first"}
diss = shp_m.dissolve(by="id_parent_2005", as_index=False, aggfunc=agg)
n_inv = (~diss["geometry"].is_valid).sum()
if n_inv > 0:
    diss["geometry"] = diss["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g)
diss = diss[["id_parent_2005", "prov_kode", "kab_kode",
             "nm_prov", "nm_kab", "nm_kec", "nm_desa", "geometry"]]
log.info(f"  Polygons after dissolve: {len(diss):,}  ({time.time()-t1:.0f}s)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 5: Coverage validation vs PODES 2005 universe
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 5: Coverage vs PODES 2005 universe")
p05 = pd.read_csv(PODES05, dtype=str)
idc = [c for c in p05.columns if "iddesa" in c.lower()][0]
u05 = p05[idc].astype(str).str.strip().str.zfill(10)
u05 = set(u05[(u05.str.len() == 10) & (u05.str[7:10] != "000")])
peta_ids = set(diss["id_parent_2005"])
cov = len(u05 & peta_ids)
log.info(f"  PODES 2005 raw desa       : {len(u05):,}")
log.info(f"  Covered by peta_2005      : {cov:,} ({cov/len(u05)*100:.1f}%)")
log.info(f"  PODES 2005 desa TANPA poly: {len(u05)-cov:,} ({(len(u05)-cov)/len(u05)*100:.1f}%)")
unmatched_share = (len(u05) - cov) / len(u05)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 6: GPS validation — province match (PODES 2021 points)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 6: GPS province-match validation (PODES 2021)")
try:
    raw21 = pd.read_stata(
        PODES21,
        columns=["r101", "r102", "r103", "r104",
                 "r307b1_lat", "r307b1_la0", "r307b1_lon"],
        convert_categoricals=False)
    raw21["prov_pt"] = raw21["r101"].astype(str).str.zfill(2)
    raw21["lat"] = raw21.apply(
        lambda r: -abs(float(r["r307b1_lat"])) if r["r307b1_la0"] == 2
                  else abs(float(r["r307b1_lat"])), axis=1)
    raw21["lon"] = pd.to_numeric(raw21["r307b1_lon"], errors="coerce")
    ok = (raw21.lat.notna() & raw21.lon.notna()
          & raw21.lat.between(-12, 8) & raw21.lon.between(94, 142))
    g21 = raw21[ok].copy()
    gdf = gpd.GeoDataFrame(
        g21[["prov_pt"]],
        geometry=[Point(x, y) for x, y in zip(g21.lon, g21.lat)],
        crs=f"EPSG:{CRS_TARGET}")
    val = gpd.sjoin(gdf, diss[["prov_kode", "geometry"]], how="left", predicate="within")
    inpoly = val["prov_kode"].notna()
    prov_ok = (val.loc[inpoly, "prov_kode"] == val.loc[inpoly, "prov_pt"]).mean()
    log.info(f"  GPS points valid       : {len(g21):,}")
    log.info(f"  Fell inside a polygon  : {inpoly.sum():,}")
    log.info(f"  Province MATCH         : {prov_ok*100:.1f}%  (2011-shp lama ~83.8%)")
except Exception as e:
    log.warning(f"  GPS validation skipped: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 7: Export
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 7: Export")
assert unmatched_share < MAX_UNMATCHED_SHARE, (
    f"Coverage too low: {unmatched_share:.1%} unmatched (> {MAX_UNMATCHED_SHARE:.0%})")
diss.to_file(OUT_GPKG, driver="GPKG", layer="peta_desa_2005")
assert OUT_GPKG.exists(), f"Output not created: {OUT_GPKG}"
log.info(f"  Saved: {OUT_GPKG.name}  ({OUT_GPKG.stat().st_size/1e6:.1f} MB)")

log.info("\n" + "=" * 70)
log.info("SUMMARY")
log.info(f"  peta_desa_2005 polygons : {len(diss):,}")
log.info(f"  Coverage PODES 2005     : {cov/len(u05)*100:.1f}%")
log.info(f"  Total time              : {(time.time()-t0)/60:.1f} menit")
log.info("=" * 70)
log.info("DONE.")
