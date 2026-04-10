#!/usr/bin/env python3
"""
aggregate_map_to_2003.py
========================
Aggregate BPS 2011 village boundary map to PODES 2003 baseline boundaries.

INPUT:
  1. Admin_Desa_Indonesia_BPS_2011.shp  (77,861 village polygons, raw — NOT modified)
  2. crosswalk_all_waves_to_2003.dta    (built by clean_podes_0024.do)
     → We only need the year_podes==2011 rows, mapping id_raw_str → id_parent_2003.

OUTPUT:
  Admin_Desa_Indonesia_BPS_2003_baseline.shp  (saved in 3. temp/map/)
  → Village polygons dissolved to 2003 parent boundaries.
  → Raw map data is NOT modified.

METHOD:
  - For each village polygon in 2011 map, look up its 2003 parent ID via crosswalk.
  - Dissolve (merge) polygons that share the same 2003 parent ID.
  - Keep geographic attributes from 2003 parent (province, kab, kec names).

REQUIRES: geopandas, pandas
"""

import os
import sys

# ---- Paths ----
PROJECT = "/Users/billytulungen/PhD Project/2. paper 1"
MAP_RAW = os.path.join(PROJECT,
    "00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011",
    "Admin_Desa_Indonesia_BPS_2011.shp")
CROSSWALK = os.path.join(PROJECT, "3. temp/crosswalk_all_waves_to_2003.dta")
OUTPUT_DIR = os.path.join(PROJECT, "3. temp/map")
OUTPUT_SHP = os.path.join(OUTPUT_DIR, "Admin_Desa_Indonesia_BPS_2003_baseline.shp")


def main():
    try:
        import geopandas as gpd
        import pandas as pd
    except ImportError as e:
        print(f"ERROR: Missing required package: {e}")
        print("Install with: pip3 install geopandas pandas")
        sys.exit(1)

    # ---- Step 1: Load crosswalk (2011 → 2003) ----
    print("Loading crosswalk...")
    try:
        cw = pd.read_stata(CROSSWALK)
    except FileNotFoundError:
        print(f"ERROR: Crosswalk file not found: {CROSSWALK}")
        print("Run clean_podes_0024.do first to generate the crosswalk.")
        sys.exit(1)

    # Keep only 2011 rows (we're matching 2011 map → 2003 parent)
    cw2011 = cw[cw['year_podes'] == 2011][['id_raw_str', 'id_parent_2003']].copy()
    cw2011 = cw2011.drop_duplicates(subset='id_raw_str')
    print(f"  Crosswalk 2011 rows: {len(cw2011)}")

    # ---- Step 2: Load BPS 2011 map (READ ONLY — not modifying raw data) ----
    print("Loading BPS 2011 village map (this may take a minute)...")
    gdf = gpd.read_file(MAP_RAW)
    print(f"  Map polygons: {len(gdf)}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Columns: {list(gdf.columns)}")

    # ---- Step 3: Create 10-digit composite ID from map attributes ----
    # Map fields: PROVNO (2 digit), KABKOTNO (2 digit), KECNO (3 digit), DESANO (3 digit)
    # Also has KODE2010 (pre-built 10-digit) — use this if available
    if 'KODE2010' in gdf.columns:
        gdf['id_2011_str'] = gdf['KODE2010'].astype(str).str.zfill(10)
        print("  Using KODE2010 as composite ID")
    else:
        # Build from components
        gdf['id_2011_str'] = (
            gdf['PROVNO'].astype(str).str.zfill(2) +
            gdf['KABKOTNO'].astype(str).str.zfill(2) +
            gdf['KECNO'].astype(str).str.zfill(3) +
            gdf['DESANO'].astype(str).str.zfill(3)
        )
        print("  Built composite ID from PROVNO+KABKOTNO+KECNO+DESANO")

    # ---- Step 4: Merge crosswalk → get id_parent_2003 for each polygon ----
    print("Merging crosswalk...")
    gdf = gdf.merge(
        cw2011,
        left_on='id_2011_str',
        right_on='id_raw_str',
        how='left'
    )

    n_matched = gdf['id_parent_2003'].notna().sum()
    n_unmatched = gdf['id_parent_2003'].isna().sum()
    print(f"  Matched: {n_matched} ({100*n_matched/len(gdf):.1f}%)")
    print(f"  Unmatched: {n_unmatched} ({100*n_unmatched/len(gdf):.1f}%)")

    # For unmatched polygons: use their own 2011 ID as parent (no aggregation)
    gdf['id_parent_2003'] = gdf['id_parent_2003'].fillna(gdf['id_2011_str'])

    # ---- Step 5: Parse 2003 parent ID into components ----
    gdf['PROV_2003'] = gdf['id_parent_2003'].str[:2]
    gdf['KAB_2003']  = gdf['id_parent_2003'].str[2:4]
    gdf['KEC_2003']  = gdf['id_parent_2003'].str[4:7]
    gdf['DESA_2003'] = gdf['id_parent_2003'].str[7:10]

    # Keep geographic names from first polygon in each group
    # (province/kab/kec names are consistent within parent group)
    name_cols = ['PROVINSI', 'KABKOT', 'KECAMATAN', 'DESA']
    available_name_cols = [c for c in name_cols if c in gdf.columns]

    # ---- Step 6: Dissolve polygons sharing the same 2003 parent ----
    print("Dissolving polygons to 2003 baseline boundaries...")
    print("  (this may take several minutes for ~77,000 polygons)")

    # Prepare aggregation dict for dissolve
    agg_dict = {}
    for col in available_name_cols:
        agg_dict[col] = 'first'  # Take first name (usually parent's name)
    for col in ['PROV_2003', 'KAB_2003', 'KEC_2003', 'DESA_2003', 'id_2011_str']:
        if col in gdf.columns:
            agg_dict[col] = 'first'
    # Add PANTAI if exists (numeric field)
    if 'PANTAI' in gdf.columns:
        agg_dict['PANTAI'] = 'max'

    dissolved = gdf.dissolve(by='id_parent_2003', aggfunc=agg_dict)
    dissolved = dissolved.reset_index()

    print(f"  Result: {len(dissolved)} polygons (from {len(gdf)} original)")
    print(f"  Polygons merged: {len(gdf) - len(dissolved)}")

    # ---- Step 7: Rename columns for clarity ----
    dissolved = dissolved.rename(columns={
        'id_parent_2003': 'KODE_2003',
        'id_2011_str': 'KODE_2011_FIRST'  # first child's 2011 code (for reference)
    })

    # Keep only useful columns
    keep_cols = ['KODE_2003', 'PROV_2003', 'KAB_2003', 'KEC_2003', 'DESA_2003',
                 'KODE_2011_FIRST'] + available_name_cols + ['PANTAI', 'geometry']
    keep_cols = [c for c in keep_cols if c in dissolved.columns]
    dissolved = dissolved[keep_cols]

    # ---- Step 8: Save output ----
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Saving to: {OUTPUT_SHP}")
    dissolved.to_file(OUTPUT_SHP)

    print()
    print("=" * 70)
    print("MAP AGGREGATION COMPLETE")
    print(f"  Input:  {MAP_RAW} ({len(gdf)} polygons, BPS 2011)")
    print(f"  Output: {OUTPUT_SHP} ({len(dissolved)} polygons, 2003 baseline)")
    print(f"  Raw map data: NOT modified")
    print("=" * 70)

    # ---- Diagnostics ----
    print()
    print("Diagnostics:")
    print(f"  Unique provinces:  {dissolved['PROV_2003'].nunique()}")
    print(f"  Unique kabupaten:  {(dissolved['PROV_2003'] + dissolved['KAB_2003']).nunique()}")
    n_dissolved = (gdf.groupby('id_parent_2003').size() > 1).sum()
    print(f"  Parent IDs with >1 child polygon (merged): {n_dissolved}")


if __name__ == "__main__":
    main()
