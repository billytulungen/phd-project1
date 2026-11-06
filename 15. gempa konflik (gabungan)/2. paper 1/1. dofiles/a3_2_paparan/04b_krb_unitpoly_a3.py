"""04b_krb_unitpoly_a3.py (2b, 2026-09-30) -- copy of 04b_krb_spatial_join_native.py; only the a3 unit-polygon spec
(4. cleandata/peta_satuan_a3.gpkg, key unit_id2005) and outputs/logs to 2b. Overlay method identical."""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
"""
04b_krb_spatial_join_native.py
================================
KRB spatial overlay at native 2005, 2008, and 2011 village boundaries.
Mirrors 04b_krb_spatial_join.py but uses native boundary GeoPackages.

Input:
  - 4. cleandata/peta_desa_{2005,2008,2011}.gpkg       (built by build_peta_native.py)
  - KRB vector: 00. INDONESIA_kelas.gpkg

Output:
  - 4. cleandata/krb_flag_native_b2005.csv
  - 4. cleandata/krb_flag_native_b2008.csv
  - 4. cleandata/krb_flag_native_b2011.csv
  - Columns: id_parent_YYYY, krb_kelas_num, krb_kelas, krb_area_frac,
             no_krb_cover, prov_kode, kab_kode, in_sample

Notes:
  in_sample = 1 if KRB Medium (kelas_num == 3) or High (kelas_num == 4).
"""

import os
import logging
import sys
import time
import warnings
from pathlib import Path
from typing import cast

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT     = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
ROOT_KRB = Path("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/vector")
KRB_GPKG = ROOT_KRB / "00. INDONESIA_kelas.gpkg"
# One fixed log path in mode "w" shared by every anchor meant the b2003 run
# overwrote the 2008 and 2011 logs, destroying the only evidence those joins
# ever ran. Name the log after the anchor.
_LOGTAG = "_" + sys.argv[1].replace("nb", "") if len(sys.argv) > 1 else "_all"
OUTROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG_FILE = OUTROOT / f"2. log/krb_unitpoly{_LOGTAG}.log"

_ALL_NATIVE_SPECS = [
    {"year": "a3", "layer": "peta_satuan_a3", "key": "unit_id2005"},
]
_OLD_SPECS = [
    # 2003 reuses the existing peta_desa_2003.gpkg from build_peta_2003.py
    {"year": "2003", "layer": "peta_desa_2003", "key": "id_parent_2003"},
    {"year": "2005", "layer": "peta_desa_2005", "key": "id_parent_2005"},
    {"year": "2008", "layer": "peta_desa_2008", "key": "id_parent_2008"},
    {"year": "2011", "layer": "peta_desa_2011", "key": "id_parent_2011"},
]

# Optional command-line argument: python script.py 2005  -> process only nb2005
# Accepts "2005", "2008", "2011", or "nb2005", "nb2008", "nb2011"
if len(sys.argv) > 1:
    _target = sys.argv[1].replace("nb", "")
    NATIVE_SPECS = [s for s in _ALL_NATIVE_SPECS if s["year"] == _target]
    if not NATIVE_SPECS:
        print(f"ERROR: Unknown baseline year '{sys.argv[1]}'. Use a3.")
        sys.exit(1)
else:
    NATIVE_SPECS = _ALL_NATIVE_SPECS

# ── Logging ───────────────────────────────────────────────────────────────────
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

t0 = time.time()
log.info("=" * 70)
log.info("04b_krb_spatial_join_native.py  START")
log.info("KRB overlay at native 2005/2008/2011 boundaries")
log.info("=" * 70)

# ── Load KRB vector once ──────────────────────────────────────────────────────
log.info("\nLoading KRB vector...")
krb = gpd.read_file(KRB_GPKG)
log.info(f"  KRB polygons : {len(krb):,}")
log.info(f"  CRS          : {krb.crs}")

if krb.crs is None:
    krb = cast(gpd.GeoDataFrame, krb.set_crs("EPSG:4326"))
elif krb.crs.to_epsg() != 4326:
    krb = cast(gpd.GeoDataFrame, krb.to_crs("EPSG:4326"))

krb["geometry"] = krb["geometry"].apply(
    lambda g: make_valid(g) if g is not None and not g.is_valid else g
)
krb = krb[krb["geometry"].notna() & ~krb["geometry"].is_empty].copy()
assert "kelas_num" in krb.columns, "kelas_num not found in KRB GPKG"
krb["kelas_num"] = pd.to_numeric(krb["kelas_num"], errors="coerce").astype("Int64")
log.info(f"  kelas_num distribution: {krb['kelas_num'].value_counts().sort_index().to_dict()}")

kelas_labels = (
    krb[["kelas_num","KELAS"]].dropna(subset=["kelas_num"])
    .drop_duplicates(subset="kelas_num")
)

krb_utm = cast(gpd.GeoDataFrame, krb.to_crs("EPSG:32749"))


def run_krb_overlay(peta_gpkg: Path, layer: str, key_col: str, year: str) -> pd.DataFrame:
    """Run KRB area-weighted overlay for one native boundary set."""
    log.info(f"\n--- Baseline {year} ({key_col}) ---")
    t_start = time.time()

    peta = gpd.read_file(peta_gpkg, layer=layer)
    peta[key_col] = peta[key_col].astype(str).str.zfill(10)
    peta["prov_kode"] = peta[key_col].str[:2]
    peta["kab_kode"]  = peta[key_col].str[:4]

    if peta.crs is None:
        peta = cast(gpd.GeoDataFrame, peta.set_crs("EPSG:4326"))
    elif peta.crs.to_epsg() != 4326:
        peta = cast(gpd.GeoDataFrame, peta.to_crs("EPSG:4326"))

    log.info(f"  peta loaded: {len(peta):,} polygons")
    peta_utm = cast(gpd.GeoDataFrame, peta.to_crs("EPSG:32749"))
    peta_utm["area_desa_m2"] = peta_utm["geometry"].area

    try:
        peta_sub = gpd.GeoDataFrame(
            peta_utm[[key_col,"prov_kode","kab_kode","area_desa_m2","geometry"]].copy()
        )
        krb_sub = gpd.GeoDataFrame(krb_utm[["kelas_num","KELAS","geometry"]].copy())
        overlay = gpd.overlay(peta_sub, krb_sub, how="intersection", keep_geom_type=False)
        overlay["frag_area"] = overlay["geometry"].area
        log.info(f"  Overlay fragments: {len(overlay):,}  ({time.time()-t_start:.0f}s)")
    except Exception as e:
        log.warning(f"  Overlay failed: {e}; falling back to centroid sjoin")
        peta_cent = peta_utm[[key_col,"prov_kode","kab_kode","geometry"]].copy()
        peta_cent["geometry"] = peta_cent["geometry"].centroid
        joined = gpd.sjoin(
            gpd.GeoDataFrame(peta_cent),
            gpd.GeoDataFrame(krb_utm[["kelas_num","KELAS","geometry"]]),
            how="left", predicate="within"
        )
        joined["frag_area"] = 1.0
        overlay = joined

    # Dominant class per village (area-weighted majority)
    agg = (
        overlay.groupby([key_col,"kelas_num"])["frag_area"]
        .sum().reset_index().sort_values("frag_area", ascending=False)
    )
    dominant = agg.drop_duplicates(subset=key_col, keep="first").copy()
    dominant = dominant.rename(columns={"frag_area":"area_dominant_m2"})

    total_cov = (
        overlay.groupby(key_col)["frag_area"]
        .sum().reset_index().rename(columns={"frag_area":"area_covered_m2"})
    )

    peta_area = peta_utm[[key_col,"area_desa_m2"]].copy()
    result = dominant.merge(total_cov, on=key_col, how="left")
    result = result.merge(peta_area, on=key_col, how="right")

    result["krb_area_frac"] = (
        result["area_covered_m2"] / result["area_desa_m2"].replace(0, np.nan)
    ).clip(0, 1)

    result = result.merge(kelas_labels, on="kelas_num", how="left")
    result = result.rename(columns={"KELAS":"krb_kelas","kelas_num":"krb_kelas_num"})
    result["no_krb_cover"] = result["krb_kelas_num"].isna().astype(int)

    result = result.merge(
        peta[[key_col,"prov_kode","kab_kode"]], on=key_col, how="left", suffixes=("","_peta")
    )
    # Use peta columns where available
    for col in ["prov_kode","kab_kode"]:
        result[col] = result[col].combine_first(result.get(col + "_peta", pd.Series(dtype=str)))
        if col + "_peta" in result.columns:
            result = result.drop(columns=[col + "_peta"])

    # in_sample = 1 if KRB Medium (3) or High (4)
    result["in_sample"] = (result["krb_kelas_num"].isin([3, 4])).astype(int)
    result.loc[result["krb_kelas_num"].isna(), "in_sample"] = pd.NA

    log.info(f"  Total villages : {len(result):,}")
    log.info(f"  Covered by KRB : {(result['no_krb_cover']==0).sum():,}")
    log.info(f"  in_sample==1   : {(result['in_sample']==1).sum():,}")
    log.info(f"  in_sample==0   : {(result['in_sample']==0).sum():,}")
    log.info(f"  in_sample NA   : {result['in_sample'].isna().sum():,}")

    return result


# ── Run for each native baseline ──────────────────────────────────────────────
for spec in NATIVE_SPECS:
    yr    = spec["year"]
    layer = spec["layer"]
    key   = spec["key"]
    gpkg  = OUTROOT / "4. cleandata/peta_satuan_a3.gpkg"

    if not gpkg.exists():
        log.warning(f"  {gpkg.name} not found; run build_peta_native.py first. Skipping.")
        continue

    result = run_krb_overlay(gpkg, layer, key, yr)

    cols_out = [key, "krb_kelas_num", "krb_kelas", "krb_area_frac",
                "no_krb_cover", "prov_kode", "kab_kode", "in_sample"]
    result = result[[c for c in cols_out if c in result.columns]].sort_values(key)

    out_csv = OUTROOT / f"3. temp/trace2005/krb_flag_unitpoly_{yr}.csv"
    result.to_csv(out_csv, index=False, encoding="utf-8")
    log.info(f"  Saved: {out_csv}  ({len(result):,} rows)")

log.info("\n" + "=" * 70)
log.info(f"DONE.  Total time: {(time.time()-t0)/60:.1f} min")
log.info("=" * 70)
