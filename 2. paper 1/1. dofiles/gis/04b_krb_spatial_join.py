"""
04b_krb_spatial_join.py
=======================
Spatial overlay: KRB (Kawasan Rawan Bencana Gempa Bumi) → peta desa 2003

Pipeline:
  1. Load KRB vector (00. INDONESIA_kelas.gpkg)
  2. Load peta desa 2003 (peta_desa_2003.gpkg)
  3. Spatial overlay (intersection) KRB × peta desa
  4. Assign kelas dominan per desa berdasarkan area terbesar (area-weighted majority)
  5. Desa yang tidak ter-cover KRB → no_krb_cover = 1
  6. Export CSV

KRB kelas_num:
  1 = Sangat Rendah  (KRBID 205, < V MMI)
  2 = Rendah         (KRBID 204, V–VI MMI)
  3 = Menengah       (KRBID 203, VII–VIII MMI)
  4 = Tinggi         (KRBID 202, > VIII MMI)

Output: 4. cleandata/krb_desa_raw.csv

Usage:
  cd "/Users/billytulungen/PhD Project/2. paper 1"
  python3 "1. dofiles/gis/04b_krb_spatial_join.py"
"""

import os
import logging
import time
import warnings
from pathlib import Path
from typing import cast

import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT     = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
ROOT_KRB = Path("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/vector")
PETA     = ROOT / "3. temp/peta_desa_2003.gpkg"
KRB_GPKG = ROOT_KRB / "00. INDONESIA_kelas.gpkg"
OUT_CSV  = ROOT / "4. cleandata/krb_desa_raw.csv"
LOG_FILE = ROOT / "2. log/krb_spatial_join.log"

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger()

t0 = time.time()
log.info("=" * 70)
log.info("04b_krb_spatial_join.py  START")
log.info("=" * 70)

# ── 1. Load KRB ───────────────────────────────────────────────────────────────
log.info("Memuat KRB vector...")
krb = gpd.read_file(KRB_GPKG)
log.info(f"  KRB polygons : {len(krb):,}")
log.info(f"  CRS          : {krb.crs}")
log.info(f"  Kolom        : {list(krb.columns)}")

# Normalise CRS ke EPSG:4326
if krb.crs is None:
    krb = cast(gpd.GeoDataFrame, krb.set_crs("EPSG:4326"))  # type: ignore[union-attr]
elif krb.crs.to_epsg() != 4326:
    krb = cast(gpd.GeoDataFrame, krb.to_crs("EPSG:4326"))  # type: ignore[union-attr]

# Fix geometri
krb["geometry"] = krb["geometry"].apply(
    lambda g: make_valid(g) if g is not None and not g.is_valid else g
)
krb = krb[krb["geometry"].notna() & ~krb["geometry"].is_empty].copy()

# Pastikan kelas_num ada
assert "kelas_num" in krb.columns, "kelas_num tidak ditemukan di KRB GPKG"
krb["kelas_num"] = pd.to_numeric(krb["kelas_num"], errors="coerce").astype("Int64")
log.info(f"  Distribusi kelas_num: {krb['kelas_num'].value_counts().sort_index().to_dict()}")

# ── 2. Load peta desa 2003 ────────────────────────────────────────────────────
log.info("\nMemuat peta_desa_2003.gpkg...")
peta = gpd.read_file(PETA, layer="peta_desa_2003")
peta["id_parent_2003"] = peta["id_parent_2003"].astype(str).str.zfill(10)
peta["prov_kode"]      = peta["id_parent_2003"].str[:2]
peta["kab_kode"]       = peta["id_parent_2003"].str[:4]

# Normalise CRS
if peta.crs is None:
    peta = cast(gpd.GeoDataFrame, peta.set_crs("EPSG:4326"))  # type: ignore[union-attr]
elif peta.crs.to_epsg() != 4326:
    peta = cast(gpd.GeoDataFrame, peta.to_crs("EPSG:4326"))  # type: ignore[union-attr]
log.info(f"  Peta: {len(peta):,} desa")

# Hitung luas asli (degree² — hanya untuk proporsi, tidak perlu utm)
peta["area_desa"] = peta["geometry"].area
peta_ids = set(peta["id_parent_2003"])

# ── 3. Spatial overlay (intersection area-based) ──────────────────────────────
log.info("\nSpatial overlay KRB × peta desa (intersection)...")
t1 = time.time()

# Proyeksikan ke UTM untuk kalkulasi area yang akurat
# Indonesia: EPSG:32749 (UTM Zone 49S) sebagai centroid aproximasi
peta_utm = cast(gpd.GeoDataFrame, peta.to_crs("EPSG:32749"))  # type: ignore[union-attr]
krb_utm  = cast(gpd.GeoDataFrame, krb.to_crs("EPSG:32749"))  # type: ignore[union-attr]
peta_utm["area_desa_m2"] = peta_utm["geometry"].area

try:
    # overlay intersection: setiap fragment desa × KRB
    peta_subset = gpd.GeoDataFrame(peta_utm[["id_parent_2003","prov_kode","kab_kode","area_desa_m2","geometry"]].copy())
    krb_subset = gpd.GeoDataFrame(krb_utm[["kelas_num","KELAS","geometry"]].copy())
    overlay = gpd.overlay(
        peta_subset,
        krb_subset,
        how="intersection",
        keep_geom_type=False
    )
    overlay["frag_area"] = overlay["geometry"].area
    log.info(f"  Overlay fragments: {len(overlay):,}  ({time.time()-t1:.0f}s)")
except Exception as e:
    log.warning(f"  Overlay intersection gagal: {e}")
    log.warning("  Fallback ke sjoin centroid...")
    # Fallback: gunakan sjoin dengan centroid peta desa
    peta_cent = gpd.GeoDataFrame(peta_utm[["id_parent_2003","prov_kode","kab_kode","geometry"]].copy())
    peta_cent["geometry"] = peta_cent["geometry"].centroid
    joined = gpd.sjoin(
        peta_cent,
        gpd.GeoDataFrame(krb_utm[["kelas_num","KELAS","geometry"]]),
        how="left",
        predicate="within"
    )
    joined["frag_area"] = 1.0  # uniform weight
    joined = joined.rename(columns={"geometry":"geometry_pt"})
    overlay = joined

# ── 4. Kelas dominan per desa (area-weighted majority) ───────────────────────
log.info("\nMenghitung kelas dominan per desa...")

# Untuk desa dengan beberapa kelas KRB: ambil kelas dengan area terbesar
agg = (overlay
       .groupby(["id_parent_2003", "kelas_num"])["frag_area"]
       .sum()
       .reset_index()
       .sort_values("frag_area", ascending=False))

# Ambil kelas dominan (baris pertama per desa setelah sort descending area)
dominant = agg.drop_duplicates(subset="id_parent_2003", keep="first").copy()
dominant = dominant.rename(columns={"frag_area":"area_dominant_m2"})

# Hitung total area ter-cover KRB per desa
total_cov = (overlay
             .groupby("id_parent_2003")["frag_area"]
             .sum()
             .reset_index()
             .rename(columns={"frag_area":"area_covered_m2"}))

# Merge kembali dengan area desa asli
peta_area = peta_utm[["id_parent_2003","area_desa_m2"]].copy()
result = dominant.merge(total_cov, on="id_parent_2003", how="left")
result = result.merge(peta_area, on="id_parent_2003", how="right")

# Fraksi area ter-cover
result["krb_area_frac"] = (
    result["area_covered_m2"] / result["area_desa_m2"].replace(0, np.nan)
).clip(0, 1)

# Merge label kelas
kelas_labels = (krb[["kelas_num","KELAS"]]
                .dropna(subset=["kelas_num"])
                .drop_duplicates(subset="kelas_num"))
result = result.merge(kelas_labels, on="kelas_num", how="left")
result = result.rename(columns={"KELAS":"krb_kelas", "kelas_num":"krb_kelas_num"})

# Desa tanpa overlap KRB
result["no_krb_cover"] = result["krb_kelas_num"].isna().astype(int)

# Merge prov/kab
result = result.merge(
    peta[["id_parent_2003","prov_kode","kab_kode"]],
    on="id_parent_2003", how="left"
)

log.info(f"  Total desa     : {len(result):,}")
log.info(f"  Ter-cover KRB  : {(result['no_krb_cover']==0).sum():,}")
log.info(f"  Tidak tercover : {result['no_krb_cover'].sum():,}")
log.info(f"\n  Distribusi kelas_num:")
log.info(result["krb_kelas_num"].value_counts(dropna=False).sort_index().to_string())

# ── 5. Output ─────────────────────────────────────────────────────────────────
cols_out = [
    "id_parent_2003", "krb_kelas_num", "krb_kelas",
    "krb_area_frac", "no_krb_cover", "prov_kode", "kab_kode"
]
result = result[cols_out].sort_values("id_parent_2003")
result.to_csv(OUT_CSV, index=False, encoding="utf-8")

log.info(f"\nSaved: {OUT_CSV}")
log.info(f"  Rows : {len(result):,}")
log.info(f"  Size : {OUT_CSV.stat().st_size / 1e3:.0f} KB")
log.info(f"\nDONE. Total time: {(time.time()-t0)/60:.1f} menit")
log.info("=" * 70)
