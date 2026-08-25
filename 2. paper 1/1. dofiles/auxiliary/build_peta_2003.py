"""
build_peta_2003.py
==================
Bangun peta desa 2003 dari shapefile BPS 2014 (correctly attributed) + chain crosswalk.

LATAR BELAKANG:
  Admin_Desa_Indonesia_BPS_2011.shp punya geometri BENAR tapi atribut (KODE2010)
  SALAH — .dbf terlepas dari .shp dan di-attach ulang dalam urutan yang salah.
  Contoh: KODE2010=5102020001 (label Bali) punya geometri di 96°E 2°N (Simeulue).

  GPS cross-validation PODES 2021:
    - GPS-rebuilt peta (pakai 2011 shapefile) : 83.8% benar
    - BPS 2014 shapefile (Batas_Desa_Terbaru) : 95.8% benar ✓

SOLUSI — BPS 2014 dissolve approach:
  1. Load Batas_Desa_Terbaru_2014_BPS.shp  (81,133 polygons, atribut BENAR)
  2. Build id2014 dari komponen PROVNO/KABKOTNO/KECNO/DESANO (10-digit)
     Cross-check dengan kolom ID2013 yang ada di shapefile
  3. Join dengan chain_crosswalk_to_2003.csv wave 2014: wave_id → id_parent_2003
  4. Drop polygon yang tidak ada di chain (non-desa / kode tidak dikenal)
  5. Dissolve oleh id_parent_2003 → batas 2003
  6. Export ke peta_desa_2003.gpkg + peta_desa_2003.shp
  7. Validasi dengan GPS PODES 2021 & 2024

HASIL EKSPEKTASI:
  68,816 unique id_parent_2003  (vs 59,403 dari GPS re-attribution = +9,413 desa)
  Gap hanya 2.2% vs target ~69,097  (vs 13% dari GPS re-attribution)
  GPS accuracy 95.8%  (vs 83.8% dari GPS re-attribution)

Usage:
  cd "/Users/billytulungen/PhD Project/2. paper 1"
  python3 "1. dofiles/auxiliary/build_peta_2003.py"
"""

import os
import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

ROOT     = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SHP_2014 = ROOT / "00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
CHAIN_XW = ROOT / "3. temp/chain_crosswalk_to_2003.csv"
PODES21  = ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
PODES24  = ROOT / "00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta"
OUT_DIR  = ROOT / "3. temp"
OUT_GPKG = OUT_DIR / "peta_desa_2003.gpkg"
OUT_SHP  = OUT_DIR / "peta_desa_2003.shp"

t0 = time.time()

# ══════════════════════════════════════════════════════════════════════════════
# STEP 1: Load BPS 2014 shapefile (correctly attributed)
# ══════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("STEP 1: Load BPS 2014 shapefile")
print("=" * 65)

shp = gpd.read_file(SHP_2014)
print(f"  Polygons : {len(shp):,}")
print(f"  CRS      : {shp.crs}")
print(f"  Columns  : {list(shp.columns)}")

# Pastikan CRS = EPSG:4326
if shp.crs is None:
    shp = shp.set_crs("EPSG:4326")
elif shp.crs.to_epsg() != 4326:
    shp = shp.to_crs("EPSG:4326")

# Fix geometri tidak valid
n_invalid = (~shp["geometry"].is_valid).sum()
if n_invalid > 0:
    print(f"  Fix {n_invalid} invalid geometries...")
    shp["geometry"] = shp["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g
    )

print(f"  Load time: {time.time()-t0:.1f}s")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 2: Bangun id2014 dari komponen kode & validasi dengan ID2013
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 2: Build id2014 dari komponen kode")
print("=" * 65)

# Pastikan kolom numerik
for col in ["PROVNO", "KABKOTNO", "KECNO", "DESANO"]:
    shp[col] = pd.to_numeric(shp[col], errors="coerce")

# Build 10-digit kode: 2-digit prov + 2-digit kab + 3-digit kec + 3-digit desa
shp["id2014"] = (
    shp["PROVNO"].astype(int).astype(str).str.zfill(2) +
    shp["KABKOTNO"].astype(int).astype(str).str.zfill(2) +
    shp["KECNO"].astype(int).astype(str).str.zfill(3) +
    shp["DESANO"].astype(int).astype(str).str.zfill(3)
)

# Cross-check dengan ID2013 (kolom yang sudah ada di shapefile)
shp["ID2013"] = shp["ID2013"].astype(str).str.strip().str.zfill(10)
match_id = (shp["id2014"] == shp["ID2013"]).sum()
print(f"  id2014 == ID2013 : {match_id:,} / {len(shp):,} ({match_id/len(shp)*100:.1f}%)")

# Jika ada mismatch, pakai ID2013 karena sudah diverifkasi lebih andal
shp["id_shp"] = shp["ID2013"]   # Gunakan ID2013 sebagai kunci join

# Bersihkan kolom nama
shp["nm_desa_shp"] = shp["DESA"].astype(str).str.strip()
shp["nm_kec_shp"]  = shp["KECAMATAN"].astype(str).str.strip()
shp["nm_kab_shp"]  = shp["KABKOT"].astype(str).str.strip()
shp["nm_prov_shp"] = shp["PROVINSI"].astype(str).str.strip()
shp["prov_kode"]   = shp["id_shp"].str[:2]
shp["kab_kode"]    = shp["id_shp"].str[:4]
shp["kec_kode"]    = shp["id_shp"].str[:7]

# Verifikasi cepat: bounds per provinsi
bali   = shp[shp["prov_kode"] == "51"]
aceh   = shp[shp["prov_kode"] == "11"]
sulsel = shp[shp["prov_kode"] == "73"]
print(f"\n  Verifikasi bounds:")
if len(bali) > 0:
    b = bali.geometry.total_bounds
    print(f"    Bali  (51): lon [{b[0]:.2f}–{b[2]:.2f}], lat [{b[1]:.2f}–{b[3]:.2f}]  (exp: 114–116°E, -9–-8°N)")
if len(aceh) > 0:
    b = aceh.geometry.total_bounds
    print(f"    Aceh  (11): lon [{b[0]:.2f}–{b[2]:.2f}], lat [{b[1]:.2f}–{b[3]:.2f}]  (exp: 95–99°E, 2–6°N)")
if len(sulsel) > 0:
    b = sulsel.geometry.total_bounds
    print(f"    Sulsel(73): lon [{b[0]:.2f}–{b[2]:.2f}], lat [{b[1]:.2f}–{b[3]:.2f}]  (exp: 117–122°E, -8–-1°N)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 3: Load chain crosswalk, ambil wave 2014
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 3: Load chain crosswalk → wave 2014")
print("=" * 65)

chain = pd.read_csv(CHAIN_XW, dtype=str)
print(f"  Chain total     : {len(chain):,} rows, waves: {sorted(chain['year_podes'].unique())}")

chain14 = chain[chain["year_podes"] == "2014"][["wave_id","id_parent_2003"]].copy()
chain14["wave_id"]        = chain14["wave_id"].str.strip().str.zfill(10)
chain14["id_parent_2003"] = chain14["id_parent_2003"].str.strip().str.zfill(10)
chain14 = chain14.dropna(subset=["id_parent_2003"])
chain14 = chain14[chain14["id_parent_2003"] != ""].copy()

n_chain14  = len(chain14)
n_parent14 = chain14["id_parent_2003"].nunique()
print(f"  Chain wave 2014 : {n_chain14:,} desa → {n_parent14:,} unique id_parent_2003")

# ── Filter ke BALANCED id_parent_2003 (ada di semua 8 wave) ──────────────────
# Panel harus balanced agar bisa di-merge dengan PODES panel
WAVES = ["2003","2005","2008","2011","2014","2018","2021","2024"]
sets_per_wave = {}
for yr in WAVES:
    ids = chain[chain["year_podes"] == yr]["id_parent_2003"].dropna()
    ids = ids.str.strip().str.zfill(10)
    ids = ids[ids != ""]
    sets_per_wave[yr] = set(ids)

balanced_ids = set.intersection(*sets_per_wave.values())
n_balanced   = len(balanced_ids)

print(f"\n  id_parent_2003 per wave:")
for yr in WAVES:
    print(f"    {yr}: {len(sets_per_wave[yr]):,}")
print(f"\n  Balanced (semua {len(WAVES)} wave) : {n_balanced:,}")
print(f"  Di-drop (tidak balanced)          : {n_parent14 - len(balanced_ids & set(chain14['id_parent_2003'])):,}")

chain14 = chain14[chain14["id_parent_2003"].isin(balanced_ids)].copy()
print(f"  Chain14 setelah filter balanced   : {len(chain14):,} desa → {chain14['id_parent_2003'].nunique():,} unique id_parent_2003")

# Statistik match
shp_ids  = set(shp["id_shp"].dropna())
chain_ids = set(chain14["wave_id"].dropna())
in_both  = shp_ids & chain_ids
only_shp = shp_ids - chain_ids
only_chain = chain_ids - shp_ids
print(f"\n  Match  (shapefile ∩ chain 2014) : {len(in_both):,}")
print(f"  Hanya di shapefile              : {len(only_shp):,}  ← akan di-drop")
print(f"  Hanya di chain 2014             : {len(only_chain):,}  ← tidak ada polygon")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 4: Join shapefile → chain crosswalk → id_parent_2003
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 4: Join shapefile → id_parent_2003")
print("=" * 65)

shp_joined = shp.merge(
    chain14.rename(columns={"wave_id": "id_shp"}),
    on="id_shp",
    how="left"
)

n_matched     = shp_joined["id_parent_2003"].notna().sum()
n_unmatched   = shp_joined["id_parent_2003"].isna().sum()
print(f"  Polygon ter-match ke id_parent_2003 : {n_matched:,}")
print(f"  Polygon tidak ter-match (drop)       : {n_unmatched:,}")

# Drop polygon yang tidak ada di chain crosswalk (bukan desa yang dikenal)
shp_matched = shp_joined[shp_joined["id_parent_2003"].notna()].copy()
print(f"  Unique id_parent_2003 sebelum dissolve: {shp_matched['id_parent_2003'].nunique():,}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 5: Dissolve → peta 2003
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 5: Dissolve → peta desa 2003")
print("=" * 65)
t1 = time.time()

# Kolom yang dipakai dalam dissolve (ambil first value — sudah konsisten per group)
agg_cols = {
    "nm_desa_shp" : "first",
    "nm_kec_shp"  : "first",
    "nm_kab_shp"  : "first",
    "nm_prov_shp" : "first",
    "prov_kode"   : "first",
    "kab_kode"    : "first",
    "kec_kode"    : "first",
}

dissolved = shp_matched.dissolve(
    by="id_parent_2003",
    as_index=False,
    aggfunc=agg_cols
)

# Rapikan nama kolom
dissolved = dissolved.rename(columns={
    "nm_desa_shp" : "nm_desa",
    "nm_kec_shp"  : "nm_kec",
    "nm_kab_shp"  : "nm_kab",
    "nm_prov_shp" : "nm_prov",
})

# Kolom output
dissolved = dissolved[[
    "id_parent_2003","prov_kode","kab_kode","kec_kode",
    "nm_prov","nm_kab","nm_kec","nm_desa","geometry"
]]

print(f"  Polygons setelah dissolve: {len(dissolved):,}")
print(f"  Dissolve time           : {time.time()-t1:.1f}s")

# Fix invalid geometries post-dissolve
n_inv = (~dissolved["geometry"].is_valid).sum()
if n_inv > 0:
    print(f"  Fix {n_inv} invalid post-dissolve...")
    dissolved["geometry"] = dissolved["geometry"].apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g
    )

# Verifikasi sample
print()
print("  Sample 5 desa:")
sample = dissolved.sample(5, random_state=42)[
    ["id_parent_2003","prov_kode","nm_kab","nm_kec","nm_desa"]
]
print(sample.to_string(index=False))

# Cek bounds Aceh & Bali menggunakan peta yang sudah di-dissolve
aceh_d = dissolved[dissolved["prov_kode"] == "11"]
bali_d = dissolved[dissolved["prov_kode"] == "51"]
print()
if len(aceh_d) > 0:
    b = aceh_d.geometry.total_bounds
    print(f"  Aceh (11) dissolved bounds: lon [{b[0]:.2f}–{b[2]:.2f}], lat [{b[1]:.2f}–{b[3]:.2f}]")
if len(bali_d) > 0:
    b = bali_d.geometry.total_bounds
    print(f"  Bali (51) dissolved bounds: lon [{b[0]:.2f}–{b[2]:.2f}], lat [{b[1]:.2f}–{b[3]:.2f}]")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 6: Validasi GPS PODES 2021
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 6: Validasi GPS PODES 2021")
print("=" * 65)
t2 = time.time()

# Load GPS PODES 2021
try:
    raw21 = pd.read_stata(
        PODES21,
        columns=["r101","r102","r103","r104",
                 "r307b1_lat","r307b1_la0","r307b1_lon",
                 "r102n","r103n","r104n"],
        convert_categoricals=False
    )
    raw21["id_raw_str"] = (
        raw21["r101"].astype(str).str.zfill(2) +
        raw21["r102"].astype(str).str.zfill(2) +
        raw21["r103"].astype(str).str.zfill(3) +
        raw21["r104"].astype(str).str.zfill(3)
    )
    raw21["lat"] = raw21.apply(
        lambda r: -abs(float(r["r307b1_lat"])) if r["r307b1_la0"] == 2
                  else abs(float(r["r307b1_lat"])), axis=1
    )
    raw21["lon"] = pd.to_numeric(raw21["r307b1_lon"], errors="coerce")

    gps_valid = (
        raw21["lat"].notna() & raw21["lon"].notna() &
        raw21["lat"].between(-12, 8) &
        raw21["lon"].between(94, 142)
    )
    gps21 = raw21[gps_valid].copy()
    print(f"  PODES 2021 GPS valid: {len(gps21):,} / {len(raw21):,}")

    # Join GPS 2021 → peta 2003 (cari id_parent_2003 yang seharusnya berdasarkan chain 2021)
    chain21 = chain[chain["year_podes"] == "2021"][["wave_id","id_parent_2003"]].copy()
    chain21["wave_id"]        = chain21["wave_id"].str.strip().str.zfill(10)
    chain21["id_parent_2003"] = chain21["id_parent_2003"].str.strip().str.zfill(10)

    gps21 = gps21.merge(chain21.rename(columns={"wave_id":"id_raw_str"}),
                        on="id_raw_str", how="inner")
    print(f"  GPS 2021 + chain matched: {len(gps21):,}")

    # Spatial join: titik GPS → dissolved peta 2003
    from shapely.geometry import Point
    gdf21 = gpd.GeoDataFrame(
        gps21[["id_raw_str","id_parent_2003"]],
        geometry=[Point(r.lon, r.lat) for _, r in gps21.iterrows()],
        crs="EPSG:4326"
    )

    val21 = gpd.sjoin(
        gdf21,
        dissolved[["id_parent_2003","prov_kode","geometry"]].rename(
            columns={"id_parent_2003":"peta_id2003","prov_kode":"peta_prov"}),
        how="left",
        predicate="within"
    )
    val21["correct"] = (val21["id_parent_2003"] == val21["peta_id2003"])
    val21["prov_ok"] = (val21["id_parent_2003"].str[:2] == val21["peta_prov"])

    n_total   = len(val21)
    n_correct = val21["correct"].sum()
    n_prov_ok = val21["prov_ok"].sum()
    n_no_poly = val21["peta_id2003"].isna().sum()
    pct_correct = n_correct / n_total * 100 if n_total > 0 else 0
    pct_prov    = n_prov_ok / n_total * 100 if n_total > 0 else 0

    print(f"\n  GPS 2021 validation results:")
    print(f"    Total GPS titik    : {n_total:,}")
    print(f"    id_parent_2003 ✓   : {n_correct:,} ({pct_correct:.1f}%)")
    print(f"    Province sama ✓    : {n_prov_ok:,} ({pct_prov:.1f}%)")
    print(f"    Tidak dalam polygon: {n_no_poly:,}")
    print(f"  Validasi time: {time.time()-t2:.1f}s")

    # Breakdown error per provinsi (top 5 error)
    if n_correct < n_total:
        err21 = val21[~val21["correct"] & val21["peta_id2003"].notna()].copy()
        err21["chain_prov"] = err21["id_parent_2003"].str[:2]
        top_err = (
            err21.groupby("chain_prov").size()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )
        top_err.columns = ["prov_kode","n_error"]
        print(f"\n  Top 5 provinsi dengan error GPS (id_parent_2003 tidak match):")
        print(top_err.to_string(index=False))

except Exception as e:
    print(f"  ERROR loading PODES 2021: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 7: Validasi GPS PODES 2024
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 7: Validasi GPS PODES 2024")
print("=" * 65)
t3 = time.time()

try:
    # Deteksi kolom PODES 2024 menggunakan pd.read_stata dengan iterator
    # (hindari load seluruh file, cukup baca 1 baris untuk dapat nama kolom)
    _sample24 = pd.read_stata(PODES24, convert_categoricals=False, chunksize=1)
    _chunk24  = next(_sample24)
    cols24_all = list(_chunk24.columns)

    # Kolom ID: coba berbagai kemungkinan nama
    id_cols_2024 = []
    for cand in ["r101","r102","r103","r104","r101n","r102n","r103n","r104n",
                 "r101a","r102a","r103a","r104a"]:
        if cand in cols24_all:
            id_cols_2024.append(cand)

    # Kolom GPS 2024
    gps_cols_2024 = []
    for cand in ["r307b_lat","r307b_long","r307b_lon","r307_lat","r307_long",
                 "lat","lon","latitude","longitude"]:
        if cand in cols24_all:
            gps_cols_2024.append(cand)

    print(f"  Kolom ID tersedia di 2024: {id_cols_2024}")
    print(f"  Kolom GPS tersedia di 2024: {gps_cols_2024}")

    # Load kolom yang ada
    load_cols24 = [c for c in id_cols_2024 + gps_cols_2024 if c in cols24_all]
    if load_cols24:
        raw24 = pd.read_stata(PODES24, columns=load_cols24, convert_categoricals=False)
        print(f"  PODES 2024 loaded: {len(raw24):,} baris")

        # Build id_raw_str
        need = ["r101","r102","r103","r104"]
        if all(c in raw24.columns for c in need):
            raw24["id_raw_str"] = (
                raw24["r101"].astype(str).str.zfill(2) +
                raw24["r102"].astype(str).str.zfill(2) +
                raw24["r103"].astype(str).str.zfill(3) +
                raw24["r104"].astype(str).str.zfill(3)
            )

            # GPS: cari kolom lat/lon yang ada
            lat_col = next((c for c in ["r307b_lat","r307_lat","lat","latitude"]
                           if c in raw24.columns), None)
            lon_col = next((c for c in ["r307b_long","r307b_lon","r307_long","lon","longitude"]
                           if c in raw24.columns), None)

            if lat_col and lon_col:
                raw24["lat"] = pd.to_numeric(raw24[lat_col], errors="coerce")
                raw24["lon"] = pd.to_numeric(raw24[lon_col], errors="coerce")

                gps_valid24 = (
                    raw24["lat"].notna() & raw24["lon"].notna() &
                    raw24["lat"].between(-12, 8) &
                    raw24["lon"].between(94, 142)
                )
                gps24 = raw24[gps_valid24].copy()
                print(f"  PODES 2024 GPS valid: {len(gps24):,} / {len(raw24):,}")

                # Chain 2024
                chain24 = chain[chain["year_podes"] == "2024"][["wave_id","id_parent_2003"]].copy()
                chain24["wave_id"]        = chain24["wave_id"].str.strip().str.zfill(10)
                chain24["id_parent_2003"] = chain24["id_parent_2003"].str.strip().str.zfill(10)

                gps24 = gps24.merge(chain24.rename(columns={"wave_id":"id_raw_str"}),
                                    on="id_raw_str", how="inner")
                print(f"  GPS 2024 + chain matched: {len(gps24):,}")

                if len(gps24) > 0:
                    from shapely.geometry import Point
                    gdf24 = gpd.GeoDataFrame(
                        gps24[["id_raw_str","id_parent_2003"]],
                        geometry=[Point(r.lon, r.lat) for _, r in gps24.iterrows()],
                        crs="EPSG:4326"
                    )
                    val24 = gpd.sjoin(
                        gdf24,
                        dissolved[["id_parent_2003","prov_kode","geometry"]].rename(
                            columns={"id_parent_2003":"peta_id2003","prov_kode":"peta_prov"}),
                        how="left",
                        predicate="within"
                    )
                    val24["correct"] = (val24["id_parent_2003"] == val24["peta_id2003"])
                    n_t24 = len(val24)
                    n_c24 = val24["correct"].sum()
                    n_np24 = val24["peta_id2003"].isna().sum()
                    print(f"\n  GPS 2024 validation results:")
                    print(f"    Total GPS titik    : {n_t24:,}")
                    print(f"    id_parent_2003 ✓   : {n_c24:,} ({n_c24/n_t24*100:.1f}%)")
                    print(f"    Tidak dalam polygon: {n_np24:,}")
            else:
                print(f"  GPS kolom tidak ditemukan (lat:{lat_col}, lon:{lon_col})")
        else:
            print(f"  Kolom ID tidak lengkap: {[c for c in need if c not in raw24.columns]}")
    else:
        print("  Tidak ada kolom yang bisa di-load dari PODES 2024")

except Exception as e:
    print(f"  ERROR loading PODES 2024: {e}")

print(f"  Validasi 2024 time: {time.time()-t3:.1f}s")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 8: Export
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("STEP 8: Export")
print("=" * 65)

# GeoPackage (format utama — tidak ada limit nama kolom)
dissolved.to_file(OUT_GPKG, driver="GPKG", layer="peta_desa_2003")
print(f"  Saved GPKG: {OUT_GPKG.name}  ({OUT_GPKG.stat().st_size/1e6:.1f} MB)")

# Shapefile (format legacy — nama kolom dibatasi 10 karakter)
shp_out = dissolved.rename(columns={
    "id_parent_2003" : "id2003",
    "nm_prov"        : "nm_prov",
    "nm_kab"         : "nm_kab",
    "nm_kec"         : "nm_kec",
    "nm_desa"        : "nm_desa",
    "prov_kode"      : "prov_kode",
    "kab_kode"       : "kab_kode",
    "kec_kode"       : "kec_kode",
})
# Fix degenerate geometries sebelum export shapefile
shp_out["geometry"] = shp_out["geometry"].buffer(0)
shp_out = shp_out[shp_out["geometry"].geom_type.isin(["Polygon","MultiPolygon"])].copy()
shp_out.to_file(OUT_SHP)
print(f"  Saved SHP : {OUT_SHP.name}  ({OUT_SHP.stat().st_size/1e6:.1f} MB)")

# ══════════════════════════════════════════════════════════════════════════════
# STEP 9: Ringkasan akhir
# ══════════════════════════════════════════════════════════════════════════════
print()
print("=" * 65)
print("RINGKASAN AKHIR")
print("=" * 65)
print(f"  Input shapefile     : {len(shp):,} polygons BPS 2014 (atribut BENAR)")
print(f"  Chain wave 2014     : {n_chain14:,} desa (raw, sebelum filter balanced)")
print(f"  Balanced filter     : {n_balanced:,} id_parent_2003 (ada di semua 8 wave)")
print(f"  Matched ke chain    : {n_matched:,} polygons")
print(f"  Di-drop (tdk dikenal): {n_unmatched:,} polygons")
print(f"  Dissolved ke 2003   : {len(dissolved):,} desa  ← harus == {n_balanced:,}")
print()
print(f"  Metode   : BPS 2014 dissolve, filter balanced panel (8 wave PODES)")
print(f"  Sumber   : Batas_Desa_Terbaru_2014_BPS.shp (correctly attributed)")
print(f"  Crosswalk: chain_crosswalk_to_2003.csv wave 2014 ∩ balanced set")
print()
print(f"  Output   : {OUT_GPKG.name}")
print(f"  Output   : {OUT_SHP.name}")
print(f"DONE. Total time: {time.time()-t0:.0f}s")
print("=" * 65)
