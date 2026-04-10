"""
validate_gps_crosswalk.py
==========================
Untuk SEMUA desa PODES 2021 & 2024 yang punya GPS:
  → Lakukan spatial join titik GPS ke peta desa 2003
  → Bandingkan hasilnya dengan chain crosswalk yang sudah ada
  → Hasilkan tabel: desa 2021 → desa 2003 (GPS-based vs chain-based)

Tiga kategori hasil:
  AGREE      : GPS-based == chain-based → crosswalk valid ✅
  DISAGREE   : GPS-based ≠ chain-based → perlu review ⚠️
  UNMATCHED  : belum ada di chain, GPS sekarang resolve → baru ✅

Output:
  3. temp/gps_xwalk_2021.csv   ← crosswalk GPS-based 2021→2003
  3. temp/gps_xwalk_2024.csv   ← crosswalk GPS-based 2024→2003
  5. output/tables/gps_validation_report.xlsx ← laporan perbandingan

Usage:
  cd "2. paper 1"
  python3 "1. dofiles/auxiliary/validate_gps_crosswalk.py"
"""

import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

warnings.filterwarnings("ignore")

ROOT      = Path("/Users/billytulungen/PhD Project/2. paper 1")
PETA_2003 = ROOT / "3. temp/peta_desa_2003.gpkg"
CHAIN_XW  = ROOT / "3. temp/chain_crosswalk_to_2003.csv"
PODES21   = ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
PODES24   = ROOT / "00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta"
OUT_DIR   = ROOT / "5. output/tables"

t0 = time.time()

# ── 1. Load peta desa 2003 ─────────────────────────────────────────────────
print("=" * 60)
print("STEP 1: Load peta desa 2003")
print("=" * 60)
peta = gpd.read_file(PETA_2003, layer="peta_desa_2003")
peta_proj = peta.to_crs("EPSG:32749")   # UTM zone 49S, untuk distance (meter)
print(f"  Polygons: {len(peta):,}  CRS: {peta.crs}")

# ── 2. Load chain crosswalk (existing) ────────────────────────────────────
print()
print("=" * 60)
print("STEP 2: Load chain crosswalk existing")
print("=" * 60)
chain = pd.read_csv(CHAIN_XW, dtype=str)
print(f"  Chain crosswalk rows: {len(chain):,}")
print(f"  Waves: {sorted(chain['year_podes'].unique())}")

# ── Helper: load GPS, build point GeoDataFrame, spatial join ──────────────
def build_gps_gdf(df_raw, id_col, lat_col, lon_col, dir_col=None):
    """
    Buat GeoDataFrame titik GPS dari raw PODES.
    dir_col: kolom arah (1=North/+, 2=South/-) — untuk PODES 2021.
             Jika None, lat sudah signed (PODES 2024).
    """
    df = df_raw[[id_col, lat_col, lon_col] +
                ([dir_col] if dir_col else [])].copy()
    df[id_col] = df[id_col].astype(str).str.strip().str.zfill(10)
    df["lat"]  = pd.to_numeric(df[lat_col], errors="coerce")
    df["lon"]  = pd.to_numeric(df[lon_col], errors="coerce")

    # Flip sign untuk Lintang Selatan (PODES 2021)
    if dir_col:
        df["la0"] = pd.to_numeric(df[dir_col], errors="coerce")
        df["lat"] = df.apply(
            lambda r: -r["lat"] if r["la0"] == 2 else r["lat"], axis=1
        )

    # Filter koordinat valid dalam batas Indonesia
    valid = (
        df["lat"].notna() & df["lon"].notna() &
        df["lat"].between(-12, 8) &
        df["lon"].between(94, 142)
    )
    df_valid   = df[valid].copy()
    df_invalid = df[~valid].copy()

    geom = [Point(r.lon, r.lat) for _, r in df_valid.iterrows()]
    gdf  = gpd.GeoDataFrame(df_valid.rename(columns={id_col: "id_raw_str"}),
                            geometry=geom, crs="EPSG:4326")
    return gdf[["id_raw_str", "lat", "lon", "geometry"]], df_invalid


def spatial_join_to_2003(gdf_pts, peta_gdf, peta_proj_gdf):
    """
    Spatial join titik GPS → peta desa 2003.
    Fallback nearest untuk titik di luar semua polygon.
    Return DataFrame dengan kolom: id_raw_str, id_parent_gps, gps_method, dist_km
    """
    # Within
    joined = gpd.sjoin(
        gdf_pts,
        peta_gdf[["id_parent_2003","nm_desa","nm_kec","nm_kab","nm_prov","geometry"]],
        how="left", predicate="within"
    )
    within  = joined[joined["id_parent_2003"].notna()].copy()
    outside = joined[joined["id_parent_2003"].isna()].copy()

    within["gps_method"] = "within"
    within["dist_km"]    = 0.0

    # Nearest fallback
    nearest_list = []
    if len(outside) > 0:
        out_proj = outside[["id_raw_str","lat","lon","geometry"]].to_crs("EPSG:32749")
        nr = gpd.sjoin_nearest(
            out_proj,
            peta_proj_gdf[["id_parent_2003","nm_desa","nm_kec","nm_kab","nm_prov","geometry"]],
            how="left", distance_col="dist_m"
        ).to_crs("EPSG:4326")
        nr["gps_method"] = "nearest"
        nr["dist_km"]    = nr["dist_m"] / 1000.0
        nearest_list.append(nr)

    parts = [within] + nearest_list
    result = pd.concat(parts, ignore_index=True)

    # Rename kolom peta → prefiks parent_
    result = result.rename(columns={
        "id_parent_2003": "id_parent_gps",
        "nm_desa"       : "parent_nm_desa",
        "nm_kec"        : "parent_nm_kec",
        "nm_kab"        : "parent_nm_kab",
        "nm_prov"       : "parent_nm_prov",
    })
    return result[["id_raw_str","lat","lon",
                   "id_parent_gps","parent_nm_prov","parent_nm_kab",
                   "parent_nm_kec","parent_nm_desa",
                   "gps_method","dist_km"]].drop_duplicates("id_raw_str")


# ── 3 & 4. Proses per wave ─────────────────────────────────────────────────
results = {}

for wave, podes_file, id_col, lat_col, lon_col, dir_col in [
    (2021, PODES21,
     None,        "r307b1_lat", "r307b1_la0", "r307b1_lon"),
    (2024, PODES24,
     "iddesa",    "r307b_lat",  None,          "r307b_long"),
]:
    print()
    print("=" * 60)
    print(f"STEP 3+4: PODES {wave} — load GPS + spatial join")
    print("=" * 60)

    # Load raw
    if wave == 2021:
        raw = pd.read_stata(podes_file,
                            columns=["r101","r102","r103","r104",
                                     "r307b1_lat","r307b1_la0","r307b1_lon",
                                     "r101n","r102n","r103n","r104n"],
                            convert_categoricals=False)
        raw["iddesa"] = (raw["r101"].astype(str).str.zfill(2) +
                         raw["r102"].astype(str).str.zfill(2) +
                         raw["r103"].astype(str).str.zfill(3) +
                         raw["r104"].astype(str).str.zfill(3))
        # Simpan nama desa dari data
        raw["nm_podes"] = (raw["r104n"].astype(str).str.strip()
                           if "r104n" in raw.columns else "")
        raw["nm_kec_podes"] = (raw["r103n"].astype(str).str.strip()
                                if "r103n" in raw.columns else "")
        raw["nm_kab_podes"] = (raw["r102n"].astype(str).str.strip()
                                if "r102n" in raw.columns else "")
        id_col_use, dir_col_use = "iddesa", "r307b1_la0"
        lat_use, lon_use = "r307b1_lat", "r307b1_lon"
    else:  # 2024
        raw = pd.read_stata(podes_file,
                            columns=["iddesa","r307b_lat","r307b_long",
                                     "r101n","r102n","r103n","r104n"],
                            convert_categoricals=False)
        raw["nm_podes"]     = (raw["r104n"].astype(str).str.strip()
                               if "r104n" in raw.columns else "")
        raw["nm_kec_podes"] = (raw["r103n"].astype(str).str.strip()
                               if "r103n" in raw.columns else "")
        raw["nm_kab_podes"] = (raw["r102n"].astype(str).str.strip()
                               if "r102n" in raw.columns else "")
        id_col_use, dir_col_use = "iddesa", None
        lat_use, lon_use = "r307b_lat", "r307b_long"

    print(f"  Raw PODES {wave}: {len(raw):,} desa")

    # Build GPS GeoDataFrame
    gdf_pts, invalid = build_gps_gdf(raw, id_col_use, lat_use, lon_use, dir_col_use)
    print(f"  GPS valid       : {len(gdf_pts):,}")
    print(f"  GPS invalid/null: {len(invalid):,}")

    # Spatial join → peta 2003
    t1 = time.time()
    gps_result = spatial_join_to_2003(gdf_pts, peta, peta_proj)
    print(f"  Spatial join    : {time.time()-t1:.1f}s")
    print(f"  within          : {(gps_result['gps_method']=='within').sum():,}")
    print(f"  nearest         : {(gps_result['gps_method']=='nearest').sum():,}")

    # Merge nama desa dari raw
    nm_df = raw[["iddesa","nm_podes","nm_kec_podes","nm_kab_podes"]].copy()
    nm_df["iddesa"] = nm_df["iddesa"].astype(str).str.zfill(10)
    gps_result = gps_result.merge(
        nm_df.rename(columns={"iddesa":"id_raw_str"}),
        on="id_raw_str", how="left"
    )

    # ── 5. Bandingkan GPS vs chain crosswalk ──────────────────────────────
    chain_wave = chain[chain["year_podes"] == str(wave)][
        ["wave_id","id_parent_2003","match_method"]
    ].rename(columns={
        "wave_id"      : "id_raw_str",
        "id_parent_2003": "id_parent_chain",
        "match_method" : "chain_method"
    })

    merged = gps_result.merge(chain_wave, on="id_raw_str", how="left")

    # Nama desa 2003 dari chain
    peta_lookup = peta[["id_parent_2003","nm_desa","nm_kec","nm_kab"]].rename(columns={
        "id_parent_2003": "id_parent_chain",
        "nm_desa"       : "chain_nm_desa",
        "nm_kec"        : "chain_nm_kec",
        "nm_kab"        : "chain_nm_kab",
    })
    merged = merged.merge(peta_lookup, on="id_parent_chain", how="left")

    # Kategorisasi
    def categorize(row):
        has_chain = pd.notna(row["id_parent_chain"])
        has_gps   = pd.notna(row["id_parent_gps"])
        if not has_chain and not has_gps:
            return "NO_MATCH"
        if not has_chain and has_gps:
            return "UNMATCHED_RESOLVED"   # GPS selesaikan yang belum match
        if has_chain and not has_gps:
            return "CHAIN_ONLY"           # tidak ada GPS fallback
        if row["id_parent_chain"] == row["id_parent_gps"]:
            return "AGREE"                # keduanya sama ✅
        return "DISAGREE"                 # berbeda ⚠️

    merged["verdict"] = merged.apply(categorize, axis=1)
    merged["year_podes"] = wave

    print()
    print(f"  Verdict PODES {wave}:")
    vc = merged["verdict"].value_counts()
    for v, n in vc.items():
        pct = 100 * n / len(merged)
        print(f"    {v:<25}: {n:>6,}  ({pct:.1f}%)")

    results[wave] = merged


# ── 6. Export ──────────────────────────────────────────────────────────────
print()
print("=" * 60)
print("STEP 5: Export")
print("=" * 60)

# CSV per wave: crosswalk GPS-based lengkap
for wave, df in results.items():
    out_csv = ROOT / f"3. temp/gps_xwalk_{wave}.csv"
    df.to_csv(out_csv, index=False)
    print(f"  Saved: {out_csv.name}  ({len(df):,} rows)")

# Excel laporan
col_order = [
    "year_podes","id_raw_str",
    "nm_kab_podes","nm_kec_podes","nm_podes",       # nama desa di PODES wave
    "lat","lon","gps_method","dist_km",
    "id_parent_gps",                                 # hasil GPS join
    "parent_nm_kab","parent_nm_kec","parent_nm_desa",# nama desa 2003 via GPS
    "id_parent_chain","chain_method",                # hasil chain crosswalk
    "chain_nm_kab","chain_nm_kec","chain_nm_desa",  # nama desa 2003 via chain
    "verdict"
]

all_df = pd.concat(results.values(), ignore_index=True)
for c in col_order:
    if c not in all_df.columns:
        all_df[c] = None
all_df = all_df[col_order]

with pd.ExcelWriter(OUT_DIR / "gps_validation_report.xlsx", engine="openpyxl") as writer:

    # Sheet ringkasan per wave
    for wave, df in results.items():
        for c in col_order:
            if c not in df.columns:
                df[c] = None
        vc = df["verdict"].value_counts().reset_index()
        vc.columns = ["verdict","count"]
        vc["pct"] = (100 * vc["count"] / len(df)).round(1)
        vc["keterangan"] = vc["verdict"].map({
            "AGREE"              : "GPS = chain → crosswalk valid ✅",
            "DISAGREE"           : "GPS ≠ chain → perlu review ⚠️",
            "UNMATCHED_RESOLVED" : "chain kosong, GPS selesaikan ✅",
            "CHAIN_ONLY"         : "tidak ada GPS data",
            "NO_MATCH"           : "tidak ada GPS maupun chain",
        })
        vc.to_excel(writer, sheet_name=f"ringkasan_{wave}", index=False)

    # Sheet AGREE
    agree = all_df[all_df["verdict"] == "AGREE"]
    agree.to_excel(writer, sheet_name="AGREE", index=False)

    # Sheet DISAGREE — prioritas review
    dis = all_df[all_df["verdict"] == "DISAGREE"].sort_values("dist_km")
    dis.to_excel(writer, sheet_name="DISAGREE_review", index=False)

    # Sheet UNMATCHED_RESOLVED — berhasil diselesaikan GPS
    res = all_df[all_df["verdict"] == "UNMATCHED_RESOLVED"]
    res.to_excel(writer, sheet_name="UNMATCHED_RESOLVED", index=False)

    # Sheet CHAIN_ONLY — tidak ada GPS
    co = all_df[all_df["verdict"] == "CHAIN_ONLY"]
    co.to_excel(writer, sheet_name="CHAIN_ONLY", index=False)

    # Sheet semua
    all_df.to_excel(writer, sheet_name="all", index=False)

print(f"  Saved: gps_validation_report.xlsx")

# ── 7. Ringkasan akhir ──────────────────────────────────────────────────────
print()
print("=" * 60)
print("RINGKASAN AKHIR (KEDUA WAVE)")
print("=" * 60)
vc_all = all_df["verdict"].value_counts()
n_tot  = len(all_df)
for v, n in vc_all.items():
    label = {
        "AGREE"              : "GPS = chain ✅",
        "DISAGREE"           : "GPS ≠ chain ⚠️",
        "UNMATCHED_RESOLVED" : "resolved via GPS ✅",
        "CHAIN_ONLY"         : "chain ada, GPS tidak",
        "NO_MATCH"           : "tidak ada keduanya",
    }.get(v, v)
    print(f"  {label:<35}: {n:>6,}  ({100*n/n_tot:.1f}%)")

print()
print(f"DONE. Total time: {time.time()-t0:.0f}s")
print("=" * 60)
