"""
spatial_join_gps_to_2003.py
============================
Match desa unmatched PODES 2021 & 2024 ke peta desa 2003 menggunakan
koordinat GPS yang tersedia di data raw PODES.

Logika:
  1. Identifikasi unmatched: obs di panel yang id_raw_str-nya TIDAK ada
     di chain_crosswalk_to_2003.csv → ini yang belum punya id_parent_2003
  2. Ambil GPS dari raw PODES:
       2021: podes21_desa_1.dta  → r307b1_lat (absolut) + r307b1_la0 (arah) + r307b1_lon
       2024: podes2024_desa_01.dta → r307b_lat (sudah signed) + r307b_long
  3. Spatial join titik GPS → polygon peta_desa_2003 (predicate: within)
  4. Fallback nearest: titik yang jatuh di luar semua polygon → nearest polygon
  5. Flag confidence & jarak ke batas polygon
  6. Export:
       5. output/tables/corrections_gps_2021_2024.csv   ← merge ke pipeline
       5. output/tables/corrections_gps_review.xlsx      ← untuk spot-check

Definisi confidence:
  HIGH    : titik jatuh DI DALAM polygon 2003
  MEDIUM  : titik di luar semua polygon, pakai nearest (jarak < 5 km)
  LOW     : titik di luar semua polygon, nearest jarak ≥ 5 km → perlu cek manual
  NO_GPS  : tidak ada koordinat GPS → harus manual review dari Excel

Usage:
  cd "2. paper 1"
  python3 "1. dofiles/auxiliary/spatial_join_gps_to_2003.py"
"""

import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT      = Path("/Users/billytulungen/PhD Project/2. paper 1")
PETA_2003 = ROOT / "3. temp/peta_desa_2003.gpkg"
CHAIN_XW  = ROOT / "3. temp/chain_crosswalk_to_2003.csv"
PREAG     = ROOT / "3. temp/podes_full_preaggregate.dta"
PODES21   = ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
PODES24   = ROOT / "00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta"
OUT_DIR   = ROOT / "5. output/tables"
OUT_CSV   = OUT_DIR / "corrections_gps_2021_2024.csv"
OUT_XLSX  = OUT_DIR / "corrections_gps_review.xlsx"

NEAR_THRESHOLD_KM = 5.0   # jarak max untuk confidence MEDIUM (dalam km)

t0 = time.time()

# ═══════════════════════════════════════════════════════════════════════════
# STEP 1: Load peta desa 2003
# ═══════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("STEP 1: Load peta desa 2003")
print("=" * 60)

peta = gpd.read_file(PETA_2003, layer="peta_desa_2003")
print(f"  Polygons: {len(peta):,}")
print(f"  CRS     : {peta.crs}")

# Pastikan CRS = WGS84 untuk spatial join berbasis lat/lon
if peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")

# Buat projected CRS untuk distance calculation (meter)
# Pakai UTM zone 49S sebagai proxy Indonesia tengah
PETA_PROJ = peta.to_crs("EPSG:32749")   # UTM zone 49S, meter

# ═══════════════════════════════════════════════════════════════════════════
# STEP 2: Identifikasi unmatched dari panel × crosswalk
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 2: Identifikasi unmatched desa (2021 & 2024)")
print("=" * 60)

panel = pd.read_stata(
    PREAG,
    columns=["id_raw_str", "year_podes", "id_parent_2003",
             "prov_id", "region_id", "kec_id", "desa",
             "region", "kec", "province"],
    convert_categoricals=False
)

xwalk = pd.read_csv(CHAIN_XW, dtype=str)

unmatched_list = []
for yr in [2021, 2024]:
    p = panel[panel["year_podes"] == yr].copy()
    matched_ids = set(xwalk[xwalk["year_podes"] == str(yr)]["wave_id"])
    p["is_unmatched"] = ~p["id_raw_str"].isin(matched_ids)
    unm = p[p["is_unmatched"]].copy()
    unm["year_podes"] = yr
    unmatched_list.append(unm)
    print(f"  {yr}: {len(p):,} total, {len(unm):,} unmatched")

unmatched = pd.concat(unmatched_list, ignore_index=True)
print(f"  TOTAL unmatched: {len(unmatched):,}")

# Kode geo dari id_raw_str
unmatched["prov_kode"] = unmatched["id_raw_str"].str[:2]
unmatched["kab_kode"]  = unmatched["id_raw_str"].str[:4]
unmatched["kec_kode"]  = unmatched["id_raw_str"].str[:7]

# ═══════════════════════════════════════════════════════════════════════════
# STEP 3: Ambil GPS dari raw PODES
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 3: Load GPS dari raw PODES 2021 & 2024")
print("=" * 60)

# ── PODES 2024 ──────────────────────────────────────────────────────────
df24 = pd.read_stata(
    PODES24,
    columns=["iddesa", "r307b_lat", "r307b_long", "r307b_lat2"],
    convert_categoricals=False
)
df24 = df24.rename(columns={
    "iddesa"    : "id_raw_str",
    "r307b_lat" : "lat_raw",
    "r307b_long": "lon",
    "r307b_lat2": "lat_dir"     # 1=LU/North, 2=LS/South (tapi 2024 sudah signed)
})
df24["id_raw_str"] = df24["id_raw_str"].astype(str).str.strip().str.zfill(10)
# 2024: lat sudah signed (negatif = selatan) → langsung pakai
df24["lat"] = pd.to_numeric(df24["lat_raw"], errors="coerce")
df24["lon"] = pd.to_numeric(df24["lon"], errors="coerce")
df24["year_podes"] = 2024
df24 = df24[["id_raw_str", "year_podes", "lat", "lon"]]

n_gps24 = df24[df24["lat"].notna() & df24["lon"].notna()
               & (df24["lat"] != 0) & (df24["lon"] != 0)].shape[0]
print(f"  PODES 2024: {len(df24):,} rows, GPS valid: {n_gps24:,}")

# ── PODES 2021 ──────────────────────────────────────────────────────────
df21 = pd.read_stata(
    PODES21,
    columns=["r101","r102","r103","r104",
             "r307b1_lat", "r307b1_la0", "r307b1_lon"],
    convert_categoricals=False
)
# Build 10-digit ID dari komponen
df21["id_raw_str"] = (
    df21["r101"].astype(str).str.strip().str.zfill(2) +
    df21["r102"].astype(str).str.strip().str.zfill(2) +
    df21["r103"].astype(str).str.strip().str.zfill(3) +
    df21["r104"].astype(str).str.strip().str.zfill(3)
)
# 2021: lat adalah nilai absolut, arah di r307b1_la0 (1=LU/+, 2=LS/-)
df21["lat_abs"] = pd.to_numeric(df21["r307b1_lat"], errors="coerce")
df21["la0"]     = pd.to_numeric(df21["r307b1_la0"], errors="coerce")
df21["lon"]     = pd.to_numeric(df21["r307b1_lon"],  errors="coerce")
# Flip tanda: la0==2 (Lintang Selatan) → lat negatif
df21["lat"] = df21.apply(
    lambda r: -r["lat_abs"] if r["la0"] == 2 else r["lat_abs"],
    axis=1
)
df21["year_podes"] = 2021
df21 = df21[["id_raw_str", "year_podes", "lat", "lon"]]

n_gps21 = df21[df21["lat"].notna() & df21["lon"].notna()
               & (df21["lat"] != 0) & (df21["lon"] != 0)].shape[0]
print(f"  PODES 2021: {len(df21):,} rows, GPS valid: {n_gps21:,}")

# Gabung GPS kedua wave
gps_all = pd.concat([df21, df24], ignore_index=True)

# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: Merge GPS ke unmatched list
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 4: Merge GPS → unmatched")
print("=" * 60)

unmatched = unmatched.merge(
    gps_all, on=["id_raw_str", "year_podes"], how="left"
)

# Tandai mana yang punya GPS valid
unmatched["has_gps"] = (
    unmatched["lat"].notna() &
    unmatched["lon"].notna() &
    (unmatched["lat"] != 0) &
    (unmatched["lon"] != 0) &
    unmatched["lat"].between(-12, 8) &    # batas wajar Indonesia
    unmatched["lon"].between(94, 142)
)

n_has_gps    = unmatched["has_gps"].sum()
n_no_gps     = (~unmatched["has_gps"]).sum()
print(f"  Unmatched dengan GPS valid: {n_has_gps:,}")
print(f"  Unmatched tanpa GPS        : {n_no_gps:,}  ← harus manual review")

# Split: yang punya GPS vs tidak
with_gps    = unmatched[unmatched["has_gps"]].copy()
without_gps = unmatched[~unmatched["has_gps"]].copy()

# ═══════════════════════════════════════════════════════════════════════════
# STEP 5: Buat GeoDataFrame dari titik GPS
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 5: Buat GeoDataFrame titik GPS")
print("=" * 60)

geometry = [Point(row.lon, row.lat) for _, row in with_gps.iterrows()]
gdf_pts  = gpd.GeoDataFrame(with_gps.copy(), geometry=geometry, crs="EPSG:4326")

# Drop kolom yang akan clash dengan kolom peta saat sjoin
# (id_parent_2003 dari panel = self-assigned placeholder, bukan yang kita cari)
clash_cols = [c for c in ["id_parent_2003","prov_kode","kab_kode","kec_kode"]
              if c in gdf_pts.columns]
gdf_pts = gdf_pts.drop(columns=clash_cols)

print(f"  GeoDataFrame titik: {len(gdf_pts):,}")

# ═══════════════════════════════════════════════════════════════════════════
# STEP 6: Spatial join — titik dalam polygon (within)
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 6: Spatial join — point within polygon")
print("=" * 60)
t1 = time.time()

joined = gpd.sjoin(
    gdf_pts,
    peta[["id_parent_2003", "nm_prov", "nm_kab", "nm_kec", "nm_desa", "geometry"]],
    how="left",
    predicate="within"
)
print(f"  Spatial join selesai: {time.time()-t1:.1f}s")

# Pisahkan: berhasil within vs tidak
within_ok  = joined[joined["id_parent_2003"].notna()].copy()
outside    = joined[joined["id_parent_2003"].isna()].copy()

print(f"  Titik DALAM polygon  : {len(within_ok):,}  → confidence HIGH")
print(f"  Titik LUAR polygon   : {len(outside):,}   → fallback nearest")

within_ok["match_method"] = "gps_within"
within_ok["confidence"]   = "HIGH"
within_ok["dist_km"]      = 0.0

# Rename kolom hasil join agar tidak conflict
within_ok = within_ok.rename(columns={
    "nm_prov" : "parent_nm_prov",
    "nm_kab"  : "parent_nm_kab",
    "nm_kec"  : "parent_nm_kec",
    "nm_desa" : "parent_nm_desa",
})

# ═══════════════════════════════════════════════════════════════════════════
# STEP 7: Fallback nearest untuk titik di luar polygon
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 7: Fallback — nearest polygon untuk titik di luar")
print("=" * 60)

nearest_results = []

if len(outside) > 0:
    t2 = time.time()

    # Pakai projected CRS untuk distance dalam meter
    outside_proj = outside[["id_raw_str","year_podes","lat","lon","geometry"]].to_crs("EPSG:32749")

    joined_near = gpd.sjoin_nearest(
        outside_proj,
        PETA_PROJ[["id_parent_2003","nm_prov","nm_kab","nm_kec","nm_desa","geometry"]],
        how="left",
        distance_col="dist_m"
    )
    joined_near["dist_km"] = joined_near["dist_m"] / 1000.0
    joined_near = joined_near.to_crs("EPSG:4326")

    print(f"  Nearest join selesai: {time.time()-t2:.1f}s")
    print(f"  Distribusi jarak (km):")
    print(f"    < 1 km   : {(joined_near['dist_km'] < 1).sum():,}")
    print(f"    1–5 km   : {((joined_near['dist_km'] >= 1) & (joined_near['dist_km'] < 5)).sum():,}")
    print(f"    5–20 km  : {((joined_near['dist_km'] >= 5) & (joined_near['dist_km'] < 20)).sum():,}")
    print(f"    ≥ 20 km  : {(joined_near['dist_km'] >= 20).sum():,}")

    # Assign confidence berdasarkan jarak
    joined_near["confidence"] = joined_near["dist_km"].apply(
        lambda d: "MEDIUM" if d < NEAR_THRESHOLD_KM else "LOW"
    )
    joined_near["match_method"] = "gps_nearest"
    joined_near = joined_near.rename(columns={
        "nm_prov" : "parent_nm_prov",
        "nm_kab"  : "parent_nm_kab",
        "nm_kec"  : "parent_nm_kec",
        "nm_desa" : "parent_nm_desa",
    })
    nearest_results.append(joined_near)

# ═══════════════════════════════════════════════════════════════════════════
# STEP 8: Gabung semua hasil + desa tanpa GPS
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 8: Gabung semua hasil")
print("=" * 60)

# Kolom output yang seragam
OUT_COLS = [
    "id_raw_str", "year_podes",
    "prov_kode", "kab_kode", "kec_kode",
    "province", "region", "kec", "desa",        # nama dari PODES
    "lat", "lon",
    "id_parent_2003",
    "parent_nm_prov", "parent_nm_kab", "parent_nm_kec", "parent_nm_desa",
    "match_method", "confidence", "dist_km",
    "CATATAN_REVIEWER", "STATUS"
]

# Siapkan without_gps
without_gps["match_method"]    = "no_gps"
without_gps["confidence"]      = "NO_GPS"
without_gps["dist_km"]         = None
without_gps["id_parent_2003"]  = None
without_gps["parent_nm_prov"]  = None
without_gps["parent_nm_kab"]   = None
without_gps["parent_nm_kec"]   = None
without_gps["parent_nm_desa"]  = None

# Tambahkan kolom blank untuk reviewer
for df in [within_ok, without_gps] + nearest_results:
    df["CATATAN_REVIEWER"] = ""
    df["STATUS"]           = ""

# Concat semua
all_parts = [within_ok]
if nearest_results:
    all_parts += nearest_results
all_parts.append(without_gps)

final = pd.concat(all_parts, ignore_index=True)

# Pastikan kolom yang ada
for c in OUT_COLS:
    if c not in final.columns:
        final[c] = None

final = final[OUT_COLS].copy()
final = final.drop_duplicates(subset=["id_raw_str","year_podes"])

print(f"  Total rows final: {len(final):,}")
print()
print("  Ringkasan confidence:")
print(final["confidence"].value_counts().to_string())

# ═══════════════════════════════════════════════════════════════════════════
# STEP 9: Export
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("STEP 9: Export")
print("=" * 60)

# ── CSV untuk merge ke pipeline ──────────────────────────────────────────
# Hanya rows yang berhasil di-resolve (HIGH atau MEDIUM) → bisa langsung dipakai
csv_resolved = final[final["confidence"].isin(["HIGH","MEDIUM"])][
    ["id_raw_str","year_podes","id_parent_2003","match_method","confidence","dist_km"]
].copy()
csv_resolved.to_csv(OUT_CSV, index=False)
print(f"  Saved corrections CSV: {OUT_CSV.name}")
print(f"  Rows HIGH+MEDIUM     : {len(csv_resolved):,}")

# ── Excel untuk review manual ────────────────────────────────────────────
with pd.ExcelWriter(OUT_XLSX, engine="openpyxl") as writer:

    # Sheet 1: summary
    summary = final.groupby("confidence").agg(
        n=("id_raw_str","count"),
        pct=("id_raw_str", lambda x: f"{100*len(x)/len(final):.1f}%")
    ).reset_index()
    summary.columns = ["CONFIDENCE","N","PCT"]
    summary.to_excel(writer, sheet_name="ringkasan", index=False)

    # Sheet 2: HIGH — resolved, bisa langsung merge
    final[final["confidence"] == "HIGH"].to_excel(
        writer, sheet_name="HIGH_resolved", index=False
    )

    # Sheet 3: MEDIUM — resolved tapi perlu spot-check
    final[final["confidence"] == "MEDIUM"].to_excel(
        writer, sheet_name="MEDIUM_spotcheck", index=False
    )

    # Sheet 4: LOW — nearest tapi jauh, perlu review lebih hati-hati
    final[final["confidence"] == "LOW"].to_excel(
        writer, sheet_name="LOW_perlu_review", index=False
    )

    # Sheet 5: NO_GPS — tidak ada koordinat, harus manual dari Excel lama
    final[final["confidence"] == "NO_GPS"].to_excel(
        writer, sheet_name="NO_GPS_manual", index=False
    )

    # Sheet 6: semua gabungan
    final.to_excel(writer, sheet_name="all_corrections", index=False)

print(f"  Saved review Excel  : {OUT_XLSX.name}")

# ═══════════════════════════════════════════════════════════════════════════
# STEP 10: Ringkasan akhir
# ═══════════════════════════════════════════════════════════════════════════
print()
print("=" * 60)
print("RINGKASAN AKHIR")
print("=" * 60)

n_high   = (final["confidence"] == "HIGH").sum()
n_medium = (final["confidence"] == "MEDIUM").sum()
n_low    = (final["confidence"] == "LOW").sum()
n_nogps  = (final["confidence"] == "NO_GPS").sum()
n_total  = len(final)

print(f"  Total unmatched     : {n_total:,}")
print(f"  ✅ HIGH   (within)  : {n_high:,}  ({100*n_high/n_total:.1f}%) → merge langsung")
print(f"  🟡 MEDIUM (nearest <{NEAR_THRESHOLD_KM}km): {n_medium:,}  ({100*n_medium/n_total:.1f}%) → spot-check")
print(f"  🔴 LOW    (nearest ≥{NEAR_THRESHOLD_KM}km): {n_low:,}  ({100*n_low/n_total:.1f}%) → review manual")
print(f"  ⬜ NO_GPS            : {n_nogps:,}  ({100*n_nogps/n_total:.1f}%) → manual review")
print()
print(f"  Bisa di-resolve otomatis (HIGH+MEDIUM): {n_high+n_medium:,}  ({100*(n_high+n_medium)/n_total:.1f}%)")
print(f"  Perlu review manual (LOW+NO_GPS)      : {n_low+n_nogps:,}  ({100*(n_low+n_nogps)/n_total:.1f}%)")
print()
print("  Output files:")
print(f"    {OUT_CSV.name}")
print(f"      → merge ke clean_podes_0024.do sebagai Tier 6 (GPS correction)")
print(f"      → hanya HIGH+MEDIUM ({n_high+n_medium:,} rows)")
print()
print(f"    {OUT_XLSX.name}")
print(f"      → buka sheet 'MEDIUM_spotcheck' untuk verifikasi nearest")
print(f"      → buka sheet 'LOW_perlu_review' + 'NO_GPS_manual' untuk review manual")
print()
print("  Cara merge ke pipeline (di clean_podes_0024.do, setelah Tier 5):")
print("    import delimited corrections_gps_2021_2024.csv, clear")
print("    rename id_parent_2003 id_parent_gps")
print("    merge 1:m id_raw_str year_podes using panel, nogen")
print("    replace id_parent_2003 = id_parent_gps if mi(id_parent_2003)")
print()
print(f"DONE. Total time: {time.time()-t0:.0f}s")
print("=" * 60)
