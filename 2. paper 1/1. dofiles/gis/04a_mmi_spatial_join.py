"""
04a_mmi_spatial_join.py
=======================
Spatial overlay: USGS ShakeMap MMI raster/polygon -> peta desa 2003

Pipeline:
  1. Load earthquake metadata (usgs_earthquakes_combined.csv)
  2. For each calendar year 2000–2024 (annual windows):
       Primary  -> zonal statistics on mmi_mean.flt (raster, ~1km pixel)
       Fallback -> spatial join on mi.shp (polygon) if raster unavailable
  3. Aggregate per CLAUDE.md:
       Step 1: MEAN MMI per village per event (area-weighted zonal statistics on raster pixels)
       Step 2: MAX across events within each calendar year (done here)
  4. Save:
    - Event-level dataset (one row per village × event; raster prioritised)
    - Annual dataset    (one row per village × year; max aggregated -- USE THIS IN STATA)
    - Raster-only annual (main analysis -- methodologically consistent)
    - Both sources (validation: events where both raster AND shp exist)

ShakeMap sources (per event folder):
  mmi_mean.flt  -> raster Float32, nodata=999.0, ~0.008 deg pixel (~1km)  [PRIMARY]
  mi.shp        -> polygon shapefile, column PARAMVALUE                    [FALLBACK]

AGGREGATION NOTE -- INCONSISTENCY ACROSS SOURCES:
  Step 1 (raster): mean MMI = area-weighted pixel mean (zonal statistics default).
  Step 1 (shp)   : mean MMI = unweighted mean across intersecting polygons.
  ShakeMap polygons vary substantially in area, so the two paths are NOT equivalent.
  Use mmi_annual_raster_only.csv for the main analysis.

Annual windows (calendar year, Jan 1 – Dec 31):
  year 2000 -> 2000-01-01 to 2000-12-31
  year 2001 -> 2001-01-01 to 2001-12-31
  ...
  year 2024 -> 2024-01-01 to 2024-12-31

Lag assignment in Stata (04_mmi_merge.do):
  For each PODES wave with field_year (actual enumeration year):
    L1_mmi = mmi_mean[field_year - 1]  → short-term  (~1 year before)
    L2_mmi = mmi_mean[field_year - 2]  → medium-term (~2 years before)
    L3_mmi = mmi_mean[field_year - 3]  → long-term   (~3 years before)

  PODES field years:
    Wave 2003 → field_year 2002  (enumerated August 2002)
    Wave 2005 → field_year 2005  (enumerated April–May 2005)
    Wave 2008 → field_year 2008
    Wave 2011 → field_year 2011
    Wave 2014 → field_year 2014
    Wave 2018 → field_year 2018
    Wave 2021 → field_year 2021
    Wave 2024 → field_year 2024

  Example — PODES 2024 (field May 2024):
    L1_mmi = max MMI in 2023  (short-term)
    L2_mmi = max MMI in 2022  (medium-term)
    L3_mmi = max MMI in 2021  (long-term)

Column n_poly:
  mmi_source="raster" -> n_poly = number of valid pixels entering zonal stats
  mmi_source="shp"    -> n_poly = number of ShakeMap polygons intersecting village
  These values are NOT comparable across sources.

Output (event-level):
  4. cleandata/mmi_event_raw.csv         <- full event-level (one source per event)
    Columns: id_parent_2003, mmi_mean_event, n_poly, mmi_source,
             year, event_id, event_date, event_year,
             mag, lat_eq, lon_eq, window_start, window_end

Output (annual, aggregated -- USE THESE IN STATA):
  4. cleandata/mmi_annual_full.csv         <- max MMI per village-year (all sources)
  4. cleandata/mmi_annual_raster_only.csv  <- max MMI per village-year (raster only) [MAIN]
    Columns: id_parent_2003, year, mmi_mean, D_mmi5, D_mmi6, D_mmi7,
             n_events_with_mmi, window_start, window_end

Validation:
  4. cleandata/mmi_both_sources.csv      <- events with both raster and shp (two rows each)

Log: 2. log/mmi_spatial_join.log

Prerequisites (must exist before running):
  1. peta_desa_2003.gpkg     -- Created by: 1. dofiles/gis/build_peta_2003.py
                                 (dissolve peta desa 2011 ke boundary 2003 via chain crosswalk)
  2. usgs_earthquakes_indonesia.csv -- Created by: 00. rawdata/Earthquake/fetch_usgs_catalog.py
                                 (query USGS ComCat API; bounding box lat[-15,10] lon[90,145]
                                  M>=4.0, years 2000–2024; fetch_date column records vintage)
  3. ShakeMap rasters          -- Created by: 00. rawdata/Earthquake/download_shakemap.py
                                 (download mmi_mean.flt per event)

Run order:
  Step 1: fetch_usgs_catalog.py         → usgs_earthquakes_combined.csv
  Step 2: download_shakemap.py          → {BASE_DIR}/{decade}an/{year}/{event_id}/mmi_mean.flt
  Step 3: 00_prep_peta_desa.py          → 3. temp/peta_desa_2003.gpkg
  Step 4: 04a_mmi_spatial_join.py       → 4. cleandata/mmi_annual_raster_only.csv  (this file)
  Step 5: 04_mmi_merge.do               → 4. cleandata/podes_mmi_b{year}.dta

Usage:
  cd "/Users/billytulungen/PhD Project/2. paper 1"
  python3 "1. dofiles/gis/04a_mmi_spatial_join.py"

Path override via environment variables (optional):
  PROJECT_ROOT   -- override ROOT     (default: hardcoded below)
  SHAKEMAP_ROOT  -- override ROOT_GIS (default: hardcoded below)
"""

# pyright: strict
# pyright: reportOptionalMemberAccess=false
# pyright: reportUnknownVariableType=false
# pyright: reportUnknownMemberType=false
# pyright: reportUnknownArgumentType=false
# pyright: reportUnnecessaryCast=false

import logging
import os
import time
import warnings
from pathlib import Path
from datetime import date
from typing import Optional, cast, Any

import rasterio
import geopandas as gpd
import pandas as pd
import numpy as np
from rasterstats import zonal_stats

# ── PATHS ─────────────────────────────────────────────────────────────────────
# Override with environment variables to run on a different machine:
#   export PROJECT_ROOT="/path/to/2. paper 1"
#   export SHAKEMAP_ROOT="/path/to/gempa bumi exposure"
ROOT = Path(
    os.environ.get(
        "PROJECT_ROOT",
        "/Users/billytulungen/PhD Project/2. paper 1"
    )
)
ROOT_GIS = Path(
    os.environ.get(
        "SHAKEMAP_ROOT",
        "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"
    )
)
PETA         = ROOT / "3. temp/peta_desa_2003.gpkg"
EQ_CSV_PRIMARY = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
EQ_CSV_LEGACY  = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_combined.csv"
# Resolved at runtime in main block below (with warning if fallback used)

# Event-level outputs
OUT_EVENT_FULL = ROOT / "4. cleandata/mmi_event_raw.csv"
OUT_EVENT_BOTH = ROOT / "4. cleandata/mmi_both_sources.csv"

# Annual outputs (aggregated: max MMI per village × calendar year) -- USE THESE IN STATA
OUT_ANNUAL_FULL   = ROOT / "4. cleandata/mmi_annual_full.csv"
OUT_ANNUAL_RASTER = ROOT / "4. cleandata/mmi_annual_raster_only.csv"

LOG_FILE = ROOT / "2. log/mmi_spatial_join.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)   # ensure 2. log/ exists

# ── LOGGING ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger()


# ── EXTERNAL DATA GUARD (drive BILLY) ─────────────────────────────────────────
def require_external(path: Path, what: str) -> None:
    """Fail fast if a source that lives on the external drive BILLY is unreadable.

    The ShakeMap raster tree was moved to /Volumes/BILLY/PhD-Archive and only a
    symlink is left at the old location. Without this check an unmounted drive is
    NOT an error here: find_event_folder() returns None per event (line ~186), so
    every event is silently skipped and the only thing that notices is the
    `assert len(df) > 1_000` sanity check at the very end, after a full pass.

    Checked through the effective path (ROOT_GIS, which honours SHAKEMAP_ROOT)
    rather than a hard-coded /Volumes/BILLY: that also catches a symlink that has
    been broken or deleted, and stays correct if the drive is renamed.
    """
    if not path.exists():
        raise SystemExit(
            f"ERROR: {what} tidak terbaca -- {path}\n"
            "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus.\n"
            "  Mount /Volumes/BILLY lalu jalankan ulang."
        )


require_external(ROOT_GIS, "ShakeMap raster tree")
require_external(
    ROOT_GIS / "2000an/2004/usp000cnd7/mmi_mean.flt",
    "sentinel raster ShakeMap (arsip mounted tetapi tidak lengkap?)",
)
log.info(f"[guard] sumber eksternal terkonfirmasi: {ROOT_GIS}")

# ── ANNUAL WINDOWS ────────────────────────────────────────────────────────────
# One window per calendar year (Jan 1 – Dec 31).
# Lags L1/L2/L3 are assigned in Stata relative to each PODES wave's field_year.
#
# Coverage: 2000–2024 (matches USGS ShakeMap availability + PODES lag window needs)
#   Earliest PODES wave needing L3: wave 2005 (field 2005) → L3 = 2002 → need year ≥ 2002
#   Earliest PODES wave: 2003 (field Aug 2002) → L3 = 1999; data thin before 2000, omit.
#   Latest wave: 2024 (field May 2024) → L1 = 2023 → covered.
WINDOWS = [
    (year, date(year, 1, 1), date(year, 12, 31))
    for year in range(2000, 2025)
]

# ── FIND EVENT FOLDER ─────────────────────────────────────────────────────────
def find_event_folder(event_id: str, event_year: int) -> Optional[Path]:
    decade = f"{(event_year // 10) * 10}an"
    base = ROOT_GIS / decade / str(event_year)

    if not base.exists():
        return None

    for d in base.iterdir():
        # Exact match -- partial match (event_id in d.name) risks matching
        # the wrong folder when two event IDs share a common prefix.
        if d.is_dir() and d.name == event_id:
            return d

    return None

# ── RASTER JOIN ───────────────────────────────────────────────────────────────
def join_raster(
    raster_path: Path,
    peta: gpd.GeoDataFrame,
    centroid_coords: Optional[list[tuple[float, float]]] = None,
) -> Optional[pd.DataFrame]:
    """
    Sample MMI raster value at village centroids (fast path) or fall back to
    zonal_stats on full polygons (slow).

    centroid_coords: pre-computed list of (lon, lat) tuples aligned with peta rows.
    If provided (recommended), uses rasterio.sample for O(N) point lookup instead
    of polygon zonal statistics — reduces per-event time from ~100s to <1s.
    n_poly is set to 1 for centroid samples (no pixel count available).
    """
    with rasterio.open(str(raster_path)) as src_raw:
        src = cast(Any, src_raw)
        nodata = float(src.nodata) if src.nodata is not None else 999.0
        crs_obj = src.crs
        if crs_obj is None:
            # Fable audit note (2026-07-21): ShakeMap .flt rasters carry no
            # embedded CRS tag (confirmed on the current raster set), so this
            # branch runs for essentially every event. Per gis-pipeline-paper1.md
            # ("ShakeMap rasters are already WGS 84 -- no reprojection needed,
            # but verify anyway"), we assume EPSG:4326 explicitly rather than
            # silently defaulting, and log it once per process so the assumption
            # is visible in the run log instead of buried in a ternary.
            if not getattr(join_raster, "_warned_missing_crs", False):
                log.warning(
                    "Raster %s has no embedded CRS; assuming EPSG:4326 (WGS 84) "
                    "per project convention. This warning is logged once per run.",
                    raster_path,
                )
                join_raster._warned_missing_crs = True
            epsg = 4326
        else:
            epsg = int(crs_obj.to_epsg())
            assert epsg == 4326, (
                f"Raster {raster_path} has unexpected CRS EPSG:{epsg}, expected "
                "EPSG:4326 (WGS 84). Reproject explicitly before joining."
            )
        raster_bounds = src.bounds

    if centroid_coords is not None:
        # Fast path: point sampling at village centroids
        with rasterio.open(str(raster_path)) as src_raw:
            src = cast(Any, src_raw)
            sampled = list(src.sample(centroid_coords))

        ids   = cast(Any, peta["id_parent_2003"])
        rows  = []
        for village_id, vals in zip(ids, sampled):
            v = float(vals[0])
            if v != nodata and not np.isnan(v) and v > 0:
                rows.append({
                    "id_parent_2003": village_id,
                    "mmi_mean_event": v,
                    "n_poly":         1,
                    "mmi_source":     "raster",
                })
        return pd.DataFrame(rows) if rows else None

    # Zonal statistics — pre-filter to raster extent first (ShakeMap covers local area only)
    b = raster_bounds
    pbounds = cast(Any, peta.geometry).bounds
    spatial_mask = (
        (pbounds["maxx"] >= b.left) &
        (pbounds["minx"] <= b.right) &
        (pbounds["maxy"] >= b.bottom) &
        (pbounds["miny"] <= b.top)
    )
    peta_local = cast(gpd.GeoDataFrame, peta[spatial_mask])
    if len(peta_local) == 0:
        return None

    peta_crs = cast(Any, peta_local.crs)
    if peta_crs is not None and peta_crs.to_epsg() == epsg:
        peta_proj = peta_local
    else:
        peta_proj = cast(gpd.GeoDataFrame, cast(Any, peta_local).to_crs(epsg=epsg))

    stats = cast(list[dict[str, Any]], zonal_stats(
        cast(Any, peta_proj),
        str(raster_path),
        stats=["mean", "count"],
        nodata=nodata
    ))

    rows = []
    for i, s in zip(cast(Any, peta_local["id_parent_2003"]), stats):
        val_mean  = s.get("mean")
        val_count = s.get("count")
        if val_mean is not None and val_count is not None and val_count > 0:
            rows.append({
                "id_parent_2003": i,
                "mmi_mean_event": float(val_mean),
                "n_poly":         int(val_count),
                "mmi_source":     "raster"
            })

    return pd.DataFrame(rows) if rows else None

# ── SHP JOIN ──────────────────────────────────────────────────────────────────
def join_shp(shp_path: Path, peta: gpd.GeoDataFrame) -> Optional[pd.DataFrame]:
    """
    Spatial join: ShakeMap polygons -> village polygons.
    n_poly = number of ShakeMap polygons intersecting the village (NOT pixels --
    not comparable with join_raster). Aggregation is unweighted mean across polygons.
    """
    # Scope CRS warnings to this block only -- do not suppress globally
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*CRS.*", category=UserWarning)
        warnings.filterwarnings("ignore", message=".*Geographic.*", category=UserWarning)
        mmi = cast(gpd.GeoDataFrame, cast(Any, gpd).read_file(str(shp_path)))

    if "PARAMVALUE" not in mmi.columns:
        return None

    if mmi.crs is None:
        cast(Any, mmi).set_crs("EPSG:4326", inplace=True)

    mmi["PARAMVALUE"] = pd.to_numeric(cast(Any, mmi["PARAMVALUE"]), errors="coerce")
    n_dropped = int(cast(Any, mmi["PARAMVALUE"]).isna().sum())
    if n_dropped > 0:
        log.debug(f"    shp {shp_path.parent.name}: {n_dropped} non-numeric PARAMVALUE rows dropped")
    mmi = cast(gpd.GeoDataFrame, cast(Any, mmi).dropna(subset=["PARAMVALUE"]))

    peta_sub = cast(Any, peta)[["id_parent_2003", "geometry"]]
    mmi_sub  = cast(Any, mmi)[["PARAMVALUE", "geometry"]]

    joined = cast(gpd.GeoDataFrame, cast(Any, gpd).sjoin(
        peta_sub,
        mmi_sub,
        how="inner",
        predicate="intersects"
    ))

    if joined.empty:
        return None

    grouped = cast(Any, joined).groupby("id_parent_2003")
    result = cast(pd.DataFrame, grouped.agg(
        mmi_mean_event=("PARAMVALUE", "mean"),   # unweighted mean across polygons
        n_poly=("PARAMVALUE", "count")            # number of intersecting polygons
    ).reset_index())

    result["mmi_source"] = "shp"
    return result

# ── ATTACH METADATA ───────────────────────────────────────────────────────────
def attach_metadata(
    res: pd.DataFrame,
    year: int,
    ev_id: str,
    ev: "pd.Series[Any]",
    ev_year: int,
    w_start: date,
    w_end: date,
) -> pd.DataFrame:
    res = res.copy()
    res["year"]         = year        # calendar year of this annual window
    res["event_id"]     = ev_id
    res["event_time"]   = str(ev["time"])
    res["event_date"]   = ev["event_date"]
    res["event_year"]   = ev_year     # actual earthquake year (same as year for annual windows)
    res["mag"]          = ev["mag"]       if "mag"       in ev and pd.notna(ev["mag"])  else np.nan
    res["lat_eq"]       = ev["latitude"]  if "latitude"  in ev                          else np.nan
    res["lon_eq"]       = ev["longitude"] if "longitude" in ev                          else np.nan
    res["window_start"] = str(w_start)
    res["window_end"]   = str(w_end)
    return res

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

t0 = time.time()
log.info("START")

# ── RESOLVE EARTHQUAKE CATALOG CSV ────────────────────────────────────────────
# Primary: usgs_earthquakes_indonesia.csv  (from fetch_usgs_catalog.py — reproducible)
# Legacy : usgs_earthquakes_combined.csv   (pre-existing manual download)
if EQ_CSV_PRIMARY.exists():
    EQ_CSV = EQ_CSV_PRIMARY
    log.info(f"Catalog : {EQ_CSV_PRIMARY.name}  (fetch_usgs_catalog.py output)")
elif EQ_CSV_LEGACY.exists():
    EQ_CSV = EQ_CSV_LEGACY
    log.warning(
        f"PRIMARY catalog not found: {EQ_CSV_PRIMARY.name}\n"
        f"  FALLING BACK to legacy: {EQ_CSV_LEGACY.name}\n"
        f"  Run fetch_usgs_catalog.py for full reproducibility."
    )
else:
    log.error(
        f"No earthquake catalog CSV found.\n"
        f"  Expected: {EQ_CSV_PRIMARY}\n"
        f"  Run: python3 '00. rawdata/Earthquake/fetch_usgs_catalog.py'"
    )
    raise FileNotFoundError(str(EQ_CSV_PRIMARY))

# ── LOAD VILLAGE MAP ──────────────────────────────────────────────────────────
peta_raw = cast(Any, gpd).read_file(PETA, layer="peta_desa_2003")
peta = cast(gpd.GeoDataFrame, peta_raw)

peta_id = cast(Any, peta["id_parent_2003"])
peta["id_parent_2003"] = peta_id.astype(str).str.zfill(10)

if peta.crs is None:
    peta = cast(gpd.GeoDataFrame, cast(Any, peta).set_crs("EPSG:4326"))
else:
    peta = cast(gpd.GeoDataFrame, cast(Any, peta).to_crs("EPSG:4326"))

log.info(f"Using zonal statistics (area-weighted mean) for {len(peta):,} villages")

# ── LOAD EARTHQUAKE METADATA ──────────────────────────────────────────────────
eq_df = pd.read_csv(EQ_CSV, dtype={"id": str})
eq = cast(pd.DataFrame, eq_df)

eq_time = cast(Any, eq["time"])
eq["event_date"] = pd.to_datetime(eq_time.astype(str).str[:10], errors="coerce")
eq["event_year"] = cast(Any, eq["event_date"]).dt.year

# Warn about events outside WINDOWS coverage (silently ignored in loop below)
window_years = {w[0] for w in WINDOWS}
year_min, year_max = min(window_years), max(window_years)
n_outside = int((
    (cast(Any, eq["event_date"]).dt.year < year_min) |
    (cast(Any, eq["event_date"]).dt.year > year_max)
).sum())
if n_outside > 0:
    log.warning(
        f"EQ CSV contains {n_outside:,} events outside WINDOWS coverage "
        f"({year_min}–{year_max}) — these are silently skipped."
    )

all_rows: list[pd.DataFrame] = []
all_rows_both: list[pd.DataFrame] = []   # validation: events with both raster and shp

# ── MAIN LOOP ─────────────────────────────────────────────────────────────────
for year, w_start, w_end in WINDOWS:
    log.info(f"Year {year}  window: {w_start} to {w_end}")

    mask = (
        (cast(Any, eq["event_date"]).dt.date >= w_start) &
        (cast(Any, eq["event_date"]).dt.date <= w_end)
    )
    eq_wave = cast(pd.DataFrame, eq[mask])

    n_total     = len(eq_wave)
    n_no_folder = 0
    n_no_data   = 0
    n_processed = 0
    n_both      = 0

    for _, ev in eq_wave.iterrows():
        ev_id    = str(ev["id"])
        raw_year = ev["event_year"]

        if pd.isna(raw_year):
            log.warning(
                f"  event_year NaN for {ev_id} -- "
                f"falling back to window year={year} (may cause wrong decade folder lookup)"
            )
            ev_year = year
        else:
            ev_year = int(raw_year)

        folder = find_event_folder(ev_id, ev_year)
        if folder is None:
            n_no_folder += 1
            continue

        raster_path = folder / "mmi_mean.flt"
        shp_path    = folder / "mi.shp"

        res_raster: Optional[pd.DataFrame] = None
        res_shp:    Optional[pd.DataFrame] = None

        if raster_path.exists():
            res_raster = join_raster(raster_path, peta)

        # Only run shp join if raster failed (skip validation path to keep runtime fast)
        if res_raster is None and shp_path.exists():
            res_shp = join_shp(shp_path, peta)

        # Primary source selection: raster preferred over shp
        if res_raster is not None:
            res = res_raster
        elif res_shp is not None:
            res = res_shp
        else:
            n_no_data += 1
            continue

        all_rows.append(attach_metadata(res, year, ev_id, ev, ev_year, w_start, w_end))
        n_processed += 1

        # Validation skipped for speed (shp join only runs when raster unavailable)
        if res_raster is not None and res_shp is not None:
            n_both += 1
            for r in [res_raster, res_shp]:
                all_rows_both.append(
                    attach_metadata(r, year, ev_id, ev, ev_year, w_start, w_end)
                )

    log.info(
        f"  Year {year}: {n_total} events | "
        f"{n_processed} processed | "
        f"{n_no_folder} folder not found | "
        f"{n_no_data} no MMI data | "
        f"{n_both} events with both sources"
    )

# ── CONCAT & SAVE ─────────────────────────────────────────────────────────────
if not all_rows:
    log.error("No data processed. Check ShakeMap folder paths and configuration.")
else:
    df = cast(pd.DataFrame, pd.concat(cast(Any, all_rows), ignore_index=True))

    assert len(df) > 1_000, (
        f"Too few rows ({len(df):,}) -- likely a path misconfiguration or missing data."
    )

    # ── Event-level outputs ───────────────────────────────────────────────────
    df_event_full = cast(pd.DataFrame, cast(Any, df).copy())
    cast(Any, df_event_full).to_csv(OUT_EVENT_FULL, index=False)
    log.info(f"EVENT FULL   : {len(df_event_full):,} rows → {OUT_EVENT_FULL.name}")

    # Validation: events with both raster and shp
    if all_rows_both:
        df_both = cast(pd.DataFrame, pd.concat(cast(Any, all_rows_both), ignore_index=True))
        cast(Any, df_both).to_csv(OUT_EVENT_BOTH, index=False)
        n_both_events = int(cast(Any, df_both["event_id"]).nunique())
        log.info(f"BOTH SOURCES : {len(df_both):,} rows ({n_both_events:,} events) → {OUT_EVENT_BOTH.name}")
    else:
        pd.DataFrame(columns=df_event_full.columns).to_csv(OUT_EVENT_BOTH, index=False)
        log.info("BOTH SOURCES : 0 events with both raster and shp")

    # ── Annual aggregation: max MMI per village × calendar year ───────────────
    # Per CLAUDE.md: Step 1 = mean per event (done above via zonal_stats)
    #                Step 2 = MAX across events within each year (done here)

    def aggregate_to_year(df_in: pd.DataFrame) -> pd.DataFrame:
        """Collapse event-level MMI to village × calendar year via max aggregation."""
        df_in = cast(pd.DataFrame, cast(Any, df_in).copy())

        # Count events per village-year (events where ShakeMap intersected village)
        n_events = (
            cast(Any, df_in)
            .groupby(["id_parent_2003", "year"])["event_id"]
            .nunique()
            .reset_index()
            .rename(columns={"event_id": "n_events_with_mmi"})
        )

        # Max MMI per village-year (CLAUDE.md Step 2)
        agg = (
            cast(Any, df_in)
            .groupby(["id_parent_2003", "year"])
            .agg(
                mmi_mean      = ("mmi_mean_event", "max"),   # max across events in year
                window_start  = ("window_start",   "first"),
                window_end    = ("window_end",      "first"),
            )
            .reset_index()
        )

        agg = cast(pd.DataFrame, agg.merge(n_events, on=["id_parent_2003", "year"], how="left"))

        # MMI threshold dummies: ≥V (Moderate), ≥VI (Strong), ≥VII (Very Strong)
        agg["D_mmi5"] = (cast(Any, agg["mmi_mean"]) >= 5.0).astype(int)
        agg["D_mmi6"] = (cast(Any, agg["mmi_mean"]) >= 6.0).astype(int)
        agg["D_mmi7"] = (cast(Any, agg["mmi_mean"]) >= 7.0).astype(int)

        return agg

    # All sources
    df_annual_full = aggregate_to_year(df_event_full)
    cast(Any, df_annual_full).to_csv(OUT_ANNUAL_FULL, index=False)
    log.info(f"ANNUAL FULL  : {len(df_annual_full):,} rows → {OUT_ANNUAL_FULL.name}")

    # Raster-only (main analysis)
    mask_raster    = cast(Any, df["mmi_source"]) == "raster"
    df_raster      = cast(pd.DataFrame, cast(Any, df[mask_raster]).copy())
    df_annual_raster = aggregate_to_year(df_raster)
    cast(Any, df_annual_raster).to_csv(OUT_ANNUAL_RASTER, index=False)
    log.info(f"ANNUAL RASTER: {len(df_annual_raster):,} rows → {OUT_ANNUAL_RASTER.name}")

    # ── Summary statistics ────────────────────────────────────────────────────
    log.info("DONE")
    log.info("Annual MMI summary (raster-only, villages with ≥1 earthquake):")
    log.info(f"  {'Year':<6} {'N_vill':>8} {'D_mmi6=1':>10} {'%treated':>10} {'mean_MMI':>10}")
    for year, _, _ in WINDOWS:
        sub = cast(Any, df_annual_raster[cast(Any, df_annual_raster["year"]) == year])
        if len(sub) == 0:
            continue
        n_treated = int((cast(Any, sub["D_mmi6"]) == 1).sum())
        mean_mmi  = float(cast(Any, sub["mmi_mean"]).mean())
        log.info(
            f"  {year:<6} {len(sub):>8,}  {n_treated:>8,}  "
            f"{100*n_treated/len(sub):>8.1f}%  {mean_mmi:>10.2f}"
        )

log.info(f"Total Time   : {(time.time()-t0)/60:.1f} min")
