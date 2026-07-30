#!/usr/bin/env python3
"""
create_baseline_maps.py
Create per-baseline village GeoPackages from BPS 2011 boundaries + chain crosswalk.

Baseline definitions (balanced = present in ALL waves from baseline onward):
  2003: 8 waves — 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024
  2005: 7 waves — 2005, 2008, 2011, 2014, 2018, 2021, 2024
  2008: 6 waves — 2008, 2011, 2014, 2018, 2021, 2024
  2011: 5 waves — 2011, 2014, 2018, 2021, 2024

Join key: crosswalk year=2011 wave_id ↔ shapefile KODE2010 (both 10-digit 2010-era BPS codes)

Outputs (in 3. temp/):
  map_baseline_2003.gpkg  — villages balanced under 2003 baseline
  map_baseline_2005.gpkg  — villages balanced under 2005 baseline
  map_baseline_2008.gpkg  — villages balanced under 2008 baseline
  map_baseline_2011.gpkg  — villages balanced under 2011 baseline
  map_all_villages_with_flags.gpkg — all 2011 shapefile villages with all 4 balanced flags
"""

import geopandas as gpd
import pandas as pd
import logging
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

ROOT  = Path("/Users/billytulungen/PhD Project/2. paper 1")
SHP   = ROOT / "00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011/Admin_Desa_Indonesia_BPS_2011.shp"
CW    = ROOT / "3. temp/chain_crosswalk_to_2003.csv"
OUT   = ROOT / "3. temp"

BASELINES = {
    2003: [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024],
    2005: [2005, 2008, 2011, 2014, 2018, 2021, 2024],
    2008: [2008, 2011, 2014, 2018, 2021, 2024],
    2011: [2011, 2014, 2018, 2021, 2024],
}


def load_crosswalk(path: Path) -> pd.DataFrame:
    cw = pd.read_csv(
        path,
        dtype={"wave_id": str, "id_parent_2003": str, "match_method": str},
    )
    cw["year_podes"] = pd.to_numeric(cw["year_podes"], errors="coerce").astype("Int64")
    # Ensure 10-digit zero-padded strings
    cw["wave_id"]        = cw["wave_id"].str.zfill(10)
    cw["id_parent_2003"] = cw["id_parent_2003"].str.zfill(10)
    log.info(f"Crosswalk rows: {len(cw):,}")
    log.info(f"Unique id_parent_2003: {cw['id_parent_2003'].nunique():,}")
    return cw


def build_balanced_flags(cw: pd.DataFrame) -> pd.DataFrame:
    parent_waves = (
        cw.groupby("id_parent_2003")["year_podes"]
        .apply(lambda s: set(s.dropna().astype(int)))
        .reset_index()
        .rename(columns={"year_podes": "waves_present"})
    )
    for baseline, waves in BASELINES.items():
        req = set(waves)
        parent_waves[f"balanced_{baseline}"] = (
            parent_waves["waves_present"].apply(lambda s: int(req.issubset(s)))
        )
        n_bal  = int(parent_waves[f"balanced_{baseline}"].sum())
        n_base = int(parent_waves["waves_present"].apply(lambda s: baseline in s).sum())
        pct = 100 * n_bal / n_base if n_base > 0 else 0
        log.info(f"  Baseline {baseline}: {n_bal:,} balanced / {n_base:,} with base wave ({pct:.1f}%)")
    return parent_waves


def main():
    log.info("=== create_baseline_maps.py ===")

    # 1. Crosswalk
    cw = load_crosswalk(CW)

    # 2. Balanced flags per id_parent_2003
    log.info("Building balanced flags...")
    parent_flags = build_balanced_flags(cw)

    # 3. Crosswalk slice for year=2011 (join key to shapefile)
    cw_2011 = (
        cw[cw["year_podes"] == 2011][["wave_id", "id_parent_2003"]]
        .drop_duplicates("wave_id")
        .copy()
    )
    log.info(f"Year-2011 crosswalk entries: {len(cw_2011):,}")

    # 4. Load shapefile
    log.info(f"Loading shapefile: {SHP.name}")
    gdf = gpd.read_file(str(SHP))
    log.info(f"  {len(gdf):,} features, CRS: {gdf.crs}")
    gdf["KODE2010"] = gdf["KODE2010"].astype(str).str.zfill(10)

    # 5. Merge shapefile → crosswalk (2011 wave_id ↔ KODE2010)
    gdf = gdf.merge(cw_2011, left_on="KODE2010", right_on="wave_id", how="left")
    n_matched = gdf["id_parent_2003"].notna().sum()
    log.info(f"  Matched to crosswalk: {n_matched:,} / {len(gdf):,} ({100*n_matched/len(gdf):.1f}%)")

    # 6. Merge balanced flags
    flag_cols = [f"balanced_{b}" for b in BASELINES]
    gdf = gdf.merge(
        parent_flags[["id_parent_2003"] + flag_cols],
        on="id_parent_2003", how="left",
    )
    for col in flag_cols:
        gdf[col] = gdf[col].fillna(0).astype(int)

    # 7. Export per-baseline GeoPackages
    for baseline in BASELINES:
        col     = f"balanced_{baseline}"
        subset  = gdf[gdf[col] == 1].copy()
        outpath = OUT / f"map_baseline_{baseline}.gpkg"
        subset.to_file(str(outpath), driver="GPKG", layer=f"villages_b{baseline}")
        log.info(f"  Exported baseline {baseline}: {len(subset):,} villages → {outpath.name}")

    # 8. Export full map with all flags (useful for QGIS styling)
    outpath_all = OUT / "map_all_villages_with_flags.gpkg"
    gdf.to_file(str(outpath_all), driver="GPKG", layer="villages_all")
    log.info(f"  Exported full map: {len(gdf):,} villages → {outpath_all.name}")

    log.info("=== Done ===")


if __name__ == "__main__":
    main()
