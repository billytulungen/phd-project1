"""
build_peta_native.py
====================
Build native village boundary GeoPackages for 2005, 2008, and 2011 baselines.

Input:
  - 00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011/  (2011 shapefile)
  - 00. rawdata/Crosswalks/village_crosswalk_1998_2013/*.dbf             (DBF lookup)
  - 3. temp/chain_crosswalk_to_2003.csv                                  (fallback)

Output:
  - 4. cleandata/peta_desa_2011.gpkg   (native 2011 boundaries, key=id_parent_2011)
  - 4. cleandata/peta_desa_2008.gpkg   (native 2008 boundaries, key=id_parent_2008)
  - 4. cleandata/peta_desa_2005.gpkg   (native 2005 boundaries, key=id_parent_2005)

Notes:
  - The 2011 BPS shapefile KODE2010 column = IDPODES11 native 2011 village codes.
  - DBF files map IDPODES11 -> IDPODES (2008 code) and IDPODES11 -> ID2005 (2005 code).
  - For 8 provinces where DBF lacks IDPODES11: chain crosswalk fallback is used.
  - 2005/2008 boundaries are obtained by dissolving 2011 polygons by their ancestor code.
"""

import os
import logging
import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

# ── Logging ───────────────────────────────────────────────────────────────────
ROOT     = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = ROOT / "2. log/build_peta_native.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger()

# ── Paths ─────────────────────────────────────────────────────────────────────
SHP_2011  = ROOT / "00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011/Admin_Desa_Indonesia_BPS_2011.shp"
DBF_DIR   = ROOT / "00. rawdata/Crosswalks/village_crosswalk_1998_2013"
CHAIN_XW  = ROOT / "3. temp/chain_crosswalk_to_2003.csv"
OUT_DIR   = ROOT / "4. cleandata"
OUT_2011  = OUT_DIR / "peta_desa_2011.gpkg"
OUT_2008  = OUT_DIR / "peta_desa_2008.gpkg"
OUT_2005  = OUT_DIR / "peta_desa_2005.gpkg"

t0 = time.time()
log.info("=" * 70)
log.info("build_peta_native.py  START")
log.info("Native boundary GeoPackages: 2011, 2008, 2005")
log.info("=" * 70)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1: Load 2011 BPS shapefile
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 1: Load 2011 BPS shapefile")
shp = gpd.read_file(SHP_2011)
log.info(f"  Total rows: {len(shp):,}")
log.info(f"  CRS       : {shp.crs}")

if shp.crs is None:
    shp = shp.set_crs("EPSG:4326")
elif shp.crs.to_epsg() != 4326:
    shp = shp.to_crs("EPSG:4326")

# Normalize KODE2010 to 10-digit string
shp["KODE2010"] = shp["KODE2010"].astype(str).str.strip().str.zfill(10)

# Filter to villages (last 3 digits of DESANO != 0)
shp["DESANO_num"] = pd.to_numeric(shp["DESANO"], errors="coerce").fillna(0)
shp_vil = shp[shp["DESANO_num"] > 0].copy()
log.info(f"  Village rows (DESANO > 0): {len(shp_vil):,}")
log.info(f"  Unique KODE2010          : {shp_vil['KODE2010'].nunique():,}")

# Fix invalid geometries
n_invalid = (~shp_vil["geometry"].is_valid).sum()
if n_invalid > 0:
    log.info(f"  Fixing {n_invalid:,} invalid geometries...")
    shp_vil["geometry"] = shp_vil["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g
    )

shp_vil = shp_vil.reset_index(drop=True)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2: Load DBF files, build KODE2010 -> (IDPODES, ID2005) lookup
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 2: Load DBF files and build native code lookups")

dbf_files = sorted(DBF_DIR.glob("*.dbf"))
log.info(f"  DBF files found: {len(dbf_files)}")

rows_podes11 = []   # IDPODES11 -> IDPODES, ID2005
rows_podes   = []   # IDPODES   -> ID2005 (for provinces without IDPODES11)

n_with_podes11 = 0
n_without_podes11 = 0

for dbf_path in dbf_files:
    try:
        df = gpd.read_file(str(dbf_path))
        prov = dbf_path.stem[:2]

        has_podes11 = "IDPODES11" in df.columns
        has_podes   = "IDPODES" in df.columns
        has_2005    = "ID2005" in df.columns
        has_2003    = "ID2003" in df.columns

        # Normalise code columns to 10-digit strings
        def norm(series: pd.Series) -> pd.Series:
            return series.astype(str).str.strip().str.zfill(10)

        if has_podes11 and has_podes and has_2005:
            n_with_podes11 += 1
            df["IDPODES11"] = norm(df["IDPODES11"])
            df["IDPODES"]   = norm(df["IDPODES"])
            df["ID2005"]    = norm(df["ID2005"])
            df_vil = df[df["IDPODES11"].str[-3:] != "000"].copy()
            df_vil = df_vil[df_vil["IDPODES11"] != "0000000000"].copy()
            rows_podes11.append(df_vil[["IDPODES11","IDPODES","ID2005"]].dropna())

        elif has_podes11 and has_2005:
            n_with_podes11 += 1
            df["IDPODES11"] = norm(df["IDPODES11"])
            df["ID2005"]    = norm(df["ID2005"])
            df_vil = df[df["IDPODES11"].str[-3:] != "000"].copy()
            df_vil = df_vil[df_vil["IDPODES11"] != "0000000000"].copy()
            # No IDPODES column: IDPODES = IDPODES11 for this province (no 2008 split)
            df_vil["IDPODES"] = df_vil["IDPODES11"]
            rows_podes11.append(df_vil[["IDPODES11","IDPODES","ID2005"]].dropna())

        elif has_podes and has_2005:
            # Province without IDPODES11: store IDPODES -> ID2005 for fallback
            n_without_podes11 += 1
            df["IDPODES"] = norm(df["IDPODES"])
            df["ID2005"]  = norm(df["ID2005"])
            df_vil = df[df["IDPODES"].str[-3:] != "000"].copy()
            df_vil = df_vil[df_vil["IDPODES"] != "0000000000"].copy()
            rows_podes.append(df_vil[["IDPODES","ID2005"]].dropna())
            log.info(f"  {dbf_path.name}: no IDPODES11 (prov {prov}); using IDPODES->ID2005 fallback")

    except Exception as e:
        log.warning(f"  {dbf_path.name}: error: {e}")

log.info(f"  DBF files with IDPODES11  : {n_with_podes11}")
log.info(f"  DBF files without IDPODES11: {n_without_podes11}")

# Build primary lookup: KODE2010 (~ IDPODES11) -> (IDPODES, ID2005)
if rows_podes11:
    lkp11 = pd.concat(rows_podes11, ignore_index=True)
    # Keep first occurrence per IDPODES11 (deduplicate)
    lkp11 = lkp11.drop_duplicates(subset="IDPODES11", keep="first")
    log.info(f"\n  Primary lookup (IDPODES11->IDPODES,ID2005): {len(lkp11):,} entries")
else:
    lkp11 = pd.DataFrame(columns=["IDPODES11","IDPODES","ID2005"])

# Build fallback: IDPODES -> ID2005 (for provinces without IDPODES11)
if rows_podes:
    lkp_podes = pd.concat(rows_podes, ignore_index=True)
    lkp_podes = lkp_podes.drop_duplicates(subset="IDPODES", keep="first")
    log.info(f"  Fallback lookup (IDPODES->ID2005)         : {len(lkp_podes):,} entries")
else:
    lkp_podes = pd.DataFrame(columns=["IDPODES","ID2005"])

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3: Load chain crosswalk, fallback for provinces without IDPODES11
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 3: Load chain crosswalk for fallback mapping")
chain = pd.read_csv(CHAIN_XW, dtype=str)
for col in ["wave_id","id_parent_2003"]:
    chain[col] = chain[col].astype(str).str.strip().str.zfill(10)

# Build: KODE2010-like (chain year=2011) -> id_parent_2003
chain11 = chain[chain["year_podes"] == "2011"][["wave_id","id_parent_2003"]].copy()
chain11 = chain11.rename(columns={"wave_id":"KODE2010_11","id_parent_2003":"p2003_via_2011"})
chain11 = chain11.drop_duplicates(subset="KODE2010_11")
log.info(f"  Chain 2011 entries: {len(chain11):,}")

# Build: chain year=2008 -> id_parent_2003 (for IDPODES -> id_parent_2003 fallback)
chain08 = chain[chain["year_podes"] == "2008"][["wave_id","id_parent_2003"]].copy()
chain08 = chain08.rename(columns={"wave_id":"IDPODES_08","id_parent_2003":"p2003_via_2008"})
chain08 = chain08.drop_duplicates(subset="IDPODES_08")

# Build: chain year=2005 -> id_parent_2003 (for ID2005 -> id_parent_2003 fallback)
chain05 = chain[chain["year_podes"] == "2005"][["wave_id","id_parent_2003"]].copy()
chain05 = chain05.rename(columns={"wave_id":"ID2005_05","id_parent_2003":"p2003_via_2005"})
chain05 = chain05.drop_duplicates(subset="ID2005_05")
log.info(f"  Chain 2008 entries: {len(chain08):,}")
log.info(f"  Chain 2005 entries: {len(chain05):,}")

# Build fallback id_parent_2008: for provinces without IDPODES11,
# use KODE2010 -> p2003 (from chain11) -> IDPODES (from chain08, first match per p2003)
# This handles the majority of stable villages (no split between 2008 and 2011)
p2003_to_idpodes08 = (
    chain08[["IDPODES_08","p2003_via_2008"]]
    .drop_duplicates(subset="p2003_via_2008", keep="first")  # take first 2008 code per 2003 parent
    .rename(columns={"IDPODES_08":"IDPODES_fallback","p2003_via_2008":"p2003"})
)
p2003_to_id2005 = (
    chain05[["ID2005_05","p2003_via_2005"]]
    .drop_duplicates(subset="p2003_via_2005", keep="first")
    .rename(columns={"ID2005_05":"ID2005_fallback","p2003_via_2005":"p2003"})
)

# ══════════════════════════════════════════════════════════════════════════════
# STEP 4: Assign native codes to 2011 shapefile polygons
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 4: Assign native 2008/2005 codes to 2011 shapefile polygons")

# Join primary lookup (DBF-based: KODE2010 -> IDPODES + ID2005)
shp_vil = shp_vil.merge(
    lkp11.rename(columns={"IDPODES11":"KODE2010"}),
    on="KODE2010",
    how="left"
)

n_direct = shp_vil["IDPODES"].notna().sum()
n_missing = shp_vil["IDPODES"].isna().sum()
log.info(f"  Direct match (DBF IDPODES11): {n_direct:,} / {len(shp_vil):,}")
log.info(f"  Needing fallback            : {n_missing:,}")

# For unmatched polygons: use chain fallback
if n_missing > 0:
    # Join chain11 (KODE2010 -> p2003)
    unmatched_mask = shp_vil["IDPODES"].isna()
    shp_vil.loc[unmatched_mask, "p2003_chain"] = shp_vil.loc[
        unmatched_mask, "KODE2010"
    ].map(chain11.set_index("KODE2010_11")["p2003_via_2011"])

    # For those with p2003_chain: lookup IDPODES fallback
    has_p2003 = shp_vil["p2003_chain"].notna() & shp_vil["IDPODES"].isna()
    shp_vil.loc[has_p2003, "IDPODES"] = shp_vil.loc[has_p2003, "p2003_chain"].map(
        p2003_to_idpodes08.set_index("p2003")["IDPODES_fallback"]
    )
    shp_vil.loc[has_p2003, "ID2005"] = shp_vil.loc[has_p2003, "p2003_chain"].map(
        p2003_to_id2005.set_index("p2003")["ID2005_fallback"]
    )

    n_fallback = has_p2003.sum()
    log.info(f"  Filled via chain fallback   : {n_fallback:,}")

# For still-unmatched: use KODE2010 itself as IDPODES (stable village, no split)
still_missing_08 = shp_vil["IDPODES"].isna()
shp_vil.loc[still_missing_08, "IDPODES"] = shp_vil.loc[still_missing_08, "KODE2010"]
still_missing_05 = shp_vil["ID2005"].isna()
shp_vil.loc[still_missing_05, "ID2005"] = shp_vil.loc[still_missing_05, "KODE2010"]

log.info(f"\n  Final IDPODES coverage : {shp_vil['IDPODES'].notna().sum():,} / {len(shp_vil):,}")
log.info(f"  Final ID2005 coverage  : {shp_vil['ID2005'].notna().sum():,} / {len(shp_vil):,}")

direct_match_rate = n_direct / len(shp_vil)
assert direct_match_rate > 0.90, (
    f"Too many indirect DBF matches: direct rate={direct_match_rate:.1%} "
    f"(threshold >90%). Check DBF file completeness."
)
log.info(f"  Unique KODE2010 (2011) : {shp_vil['KODE2010'].nunique():,}")
log.info(f"  Unique IDPODES (2008)  : {shp_vil['IDPODES'].nunique():,}")
log.info(f"  Unique ID2005 (2005)   : {shp_vil['ID2005'].nunique():,}")

# Build admin code columns from KODE2010 as reference
shp_vil["prov_kode"] = shp_vil["KODE2010"].str[:2]
shp_vil["kab_kode"]  = shp_vil["KODE2010"].str[:4]
shp_vil["nm_prov"]   = shp_vil["PROVINSI"].astype(str).str.strip()
shp_vil["nm_kab"]    = shp_vil["KABKOT"].astype(str).str.strip()
shp_vil["nm_kec"]    = shp_vil["KECAMATAN"].astype(str).str.strip()
shp_vil["nm_desa"]   = shp_vil["DESA"].astype(str).str.strip()

# ══════════════════════════════════════════════════════════════════════════════
# STEP 5: Export peta_desa_2011 (native 2011 = 2011 shapefile directly)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 5: Export peta_desa_2011")

peta_2011 = shp_vil[["KODE2010","prov_kode","kab_kode","nm_prov","nm_kab","nm_kec","nm_desa","geometry"]].copy()
peta_2011 = peta_2011.rename(columns={"KODE2010":"id_parent_2011"})
peta_2011 = peta_2011.drop_duplicates(subset="id_parent_2011", keep="first")

log.info(f"  peta_desa_2011: {len(peta_2011):,} polygons")
peta_2011.to_file(OUT_2011, driver="GPKG", layer="peta_desa_2011")
log.info(f"  Saved: {OUT_2011}  ({OUT_2011.stat().st_size/1e6:.1f} MB)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 6: Dissolve to peta_desa_2008 (by IDPODES)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 6: Dissolve to peta_desa_2008")
t1 = time.time()

shp_2008 = shp_vil[shp_vil["IDPODES"].notna()].copy()
shp_2008 = shp_2008.rename(columns={"IDPODES":"id_parent_2008"})

agg_cols = {
    "prov_kode": "first",
    "kab_kode" : "first",
    "nm_prov"  : "first",
    "nm_kab"   : "first",
    "nm_kec"   : "first",
    "nm_desa"  : "first",
}
dissolved_2008 = shp_2008.dissolve(by="id_parent_2008", as_index=False, aggfunc=agg_cols)

# Fix invalid geometries post-dissolve
n_inv = (~dissolved_2008["geometry"].is_valid).sum()
if n_inv > 0:
    dissolved_2008["geometry"] = dissolved_2008["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g
    )

log.info(f"  peta_desa_2008: {len(dissolved_2008):,} polygons  ({time.time()-t1:.0f}s)")
dissolved_2008[["id_parent_2008","prov_kode","kab_kode","nm_prov","nm_kab","nm_kec","nm_desa","geometry"]].to_file(
    OUT_2008, driver="GPKG", layer="peta_desa_2008"
)
log.info(f"  Saved: {OUT_2008}  ({OUT_2008.stat().st_size/1e6:.1f} MB)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 7: Dissolve to peta_desa_2005 (by ID2005)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 7: Dissolve to peta_desa_2005")
t2 = time.time()

shp_2005 = shp_vil[shp_vil["ID2005"].notna()].copy()
shp_2005 = shp_2005.rename(columns={"ID2005":"id_parent_2005"})

dissolved_2005 = shp_2005.dissolve(by="id_parent_2005", as_index=False, aggfunc=agg_cols)

n_inv = (~dissolved_2005["geometry"].is_valid).sum()
if n_inv > 0:
    dissolved_2005["geometry"] = dissolved_2005["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g
    )

log.info(f"  peta_desa_2005: {len(dissolved_2005):,} polygons  ({time.time()-t2:.0f}s)")
dissolved_2005[["id_parent_2005","prov_kode","kab_kode","nm_prov","nm_kab","nm_kec","nm_desa","geometry"]].to_file(
    OUT_2005, driver="GPKG", layer="peta_desa_2005"
)
log.info(f"  Saved: {OUT_2005}  ({OUT_2005.stat().st_size/1e6:.1f} MB)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 8: Export crosswalk table (native codes for baseline waves only)
# ══════════════════════════════════════════════════════════════════════════════
log.info("\nSTEP 8: Export native crosswalk (baseline wave only)")

xw = shp_vil[["KODE2010","IDPODES","ID2005","prov_kode"]].copy()
xw = xw.rename(columns={
    "KODE2010": "id_parent_2011",
    "IDPODES":  "id_parent_2008",
    "ID2005":   "id_parent_2005",
})
xw = xw.drop_duplicates()

OUT_XW = ROOT / "3. temp/native_code_lookup.csv"
xw.to_csv(OUT_XW, index=False, encoding="utf-8")
log.info(f"  Saved: {OUT_XW}  ({len(xw):,} rows)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 9: Summary
# ══════════════════════════════════════════════════════════════════════════════
log.info("\n" + "=" * 70)
log.info("SUMMARY")
log.info("=" * 70)
log.info(f"  Input 2011 shapefile      : {len(shp):,} total, {len(shp_vil):,} villages")
log.info(f"  peta_desa_2011 polygons   : {len(peta_2011):,}")
log.info(f"  peta_desa_2008 polygons   : {len(dissolved_2008):,}  (dissolved by IDPODES/2008)")
log.info(f"  peta_desa_2005 polygons   : {len(dissolved_2005):,}  (dissolved by ID2005/2005)")
log.info(f"  native_code_lookup.csv    : {len(xw):,} entries")
log.info(f"  Total time                : {(time.time()-t0)/60:.1f} min")
log.info("=" * 70)
log.info("DONE.")

assert OUT_2011.exists(), f"Output not created: {OUT_2011}"
assert OUT_2008.exists(), f"Output not created: {OUT_2008}"
assert OUT_2005.exists(), f"Output not created: {OUT_2005}"
