"""
04a_mmi_spatial_join_native.py
==============================
ShakeMap MMI raster → native 2005, 2008, 2011 village boundaries.
Mirrors 04a_mmi_spatial_join.py but runs against native GeoPackages.

Input:
  - 3. temp/peta_desa_{2005,2008,2011}.gpkg   (built by build_peta_native.py)
  - 00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
  - ShakeMap rasters (mmi_mean.flt per event folder)

Output (intermediate — aggregated to id_parent_2003 in Stata):
  - 3. temp/mmi_annual_raster_native_b2005.csv  (id_parent_2005 × year)
  - 3. temp/mmi_annual_raster_native_b2008.csv  (id_parent_2008 × year)
  - 3. temp/mmi_annual_raster_native_b2011.csv  (id_parent_2011 × year)
  Columns: id_parent_YYYY, year, mmi_mean, D_mmi5, D_mmi6, D_mmi7, n_events_with_mmi

Aggregation rule (same as 04a_mmi_spatial_join.py):
  Step 1: MEAN MMI per village per event (area-weighted zonal statistics on raster pixels)
  Step 2: MAX across events within each calendar year → mmi_mean
  D_mmi6 = 1 if mmi_mean >= 6.0

Method: zonal statistics (area-weighted pixel mean via rasterstats).
  Each village gets the mean MMI across all raster pixels intersecting its polygon.

Log: 2. log/mmi_spatial_join_native.log
"""

import logging
import os
import sys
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

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT = Path(
    os.environ.get("PROJECT_ROOT",
                   "/Users/billytulungen/PhD Project/2. paper 1")
)
ROOT_GIS = Path(
    os.environ.get("SHAKEMAP_ROOT",
                   "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure")
)

EQ_CSV_PRIMARY = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
EQ_CSV_LEGACY  = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_combined.csv"

LOG_FILE = ROOT / "2. log/mmi_spatial_join_native.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

_ALL_NATIVE_SPECS = [
    {"year": "2005", "bdta": "b2005", "key": "id_parent_2005",
     "gpkg": ROOT / "3. temp/peta_desa_2005.gpkg", "layer": "peta_desa_2005"},
    {"year": "2008", "bdta": "b2008", "key": "id_parent_2008",
     "gpkg": ROOT / "3. temp/peta_desa_2008.gpkg", "layer": "peta_desa_2008"},
    {"year": "2011", "bdta": "b2011", "key": "id_parent_2011",
     "gpkg": ROOT / "3. temp/peta_desa_2011.gpkg", "layer": "peta_desa_2011"},
]

# Optional command-line argument: python script.py 2005  → process only nb2005
# Accepts "2005", "2008", "2011", or "nb2005", "nb2008", "nb2011"
if len(sys.argv) > 1:
    _target = sys.argv[1].replace("nb", "")  # "nb2005" → "2005"
    NATIVE_SPECS = [s for s in _ALL_NATIVE_SPECS if s["year"] == _target]
    if not NATIVE_SPECS:
        print(f"ERROR: Unknown baseline year '{sys.argv[1]}'. Use 2005, 2008, or 2011.")
        sys.exit(1)
else:
    NATIVE_SPECS = _ALL_NATIVE_SPECS

WINDOWS = [
    (yr, date(yr, 1, 1), date(yr, 12, 31))
    for yr in range(2000, 2025)
]
WINDOW_MIN, WINDOW_MAX = 2000, 2024

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger()


# ── Helpers ───────────────────────────────────────────────────────────────────
def find_event_folder(event_id: str, event_year: int) -> Optional[Path]:
    decade = f"{(event_year // 10) * 10}an"
    base = ROOT_GIS / decade / str(event_year)
    if not base.exists():
        return None
    for d in base.iterdir():
        if d.is_dir() and d.name == event_id:
            return d
    return None


def sample_raster_zonal_stats(
    raster_path: Path,
    key_col: str,
    key_vals: list[str],
    peta: gpd.GeoDataFrame,
) -> Optional[pd.DataFrame]:
    """
    Area-weighted mean MMI across raster pixels intersecting each village polygon.
    Pre-filters to raster bounding box before zonal_stats (ShakeMap covers local area only).
    Returns DataFrame(key_col, mmi_mean_event) or None if no valid hits.
    """
    with rasterio.open(str(raster_path)) as src_raw:
        src = cast(Any, src_raw)
        nodata = float(src.nodata) if src.nodata is not None else 999.0
        raster_bounds = src.bounds

    # Pre-filter: keep only polygons whose bounding box overlaps the raster extent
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
    key_vals_local = list(peta_local[key_col].astype(str))

    stats = cast(list[dict[str, Any]], zonal_stats(
        cast(Any, peta_local),
        str(raster_path),
        stats=["mean", "count"],
        nodata=nodata
    ))

    rows = []
    for vid, s in zip(key_vals_local, stats):
        val_mean  = s.get("mean")
        val_count = s.get("count")
        if val_mean is not None and val_count is not None and int(val_count) > 0:
            rows.append({key_col: vid, "mmi_mean_event": float(val_mean)})
    return pd.DataFrame(rows) if rows else None


def aggregate_to_annual(event_rows: list[pd.DataFrame], key_col: str) -> pd.DataFrame:
    """
    Collapse event-level MMI rows to village × calendar year via max aggregation.
    Villages absent in a year have no row (MMI treated as 0 in Stata merge step).
    """
    df = pd.concat(event_rows, ignore_index=True)

    n_events = (
        df.groupby([key_col, "year"])["event_id"]
        .nunique()
        .reset_index()
        .rename(columns={"event_id": "n_events_with_mmi"})
    )

    agg = (
        df.groupby([key_col, "year"])
        .agg(mmi_mean=("mmi_mean_event", "max"))
        .reset_index()
    )
    agg = agg.merge(n_events, on=[key_col, "year"], how="left")
    agg["D_mmi5"] = (agg["mmi_mean"] >= 5.0).astype(int)
    agg["D_mmi6"] = (agg["mmi_mean"] >= 6.0).astype(int)
    agg["D_mmi7"] = (agg["mmi_mean"] >= 7.0).astype(int)
    return agg[[key_col, "year", "mmi_mean", "D_mmi5", "D_mmi6", "D_mmi7", "n_events_with_mmi"]]


# ── Load earthquake catalog (once) ────────────────────────────────────────────
t0 = time.time()
log.info("=" * 70)
log.info("04a_mmi_spatial_join_native.py  START")
log.info("Native MMI overlay: 2005, 2008, 2011 village boundaries")
log.info("=" * 70)

if EQ_CSV_PRIMARY.exists():
    EQ_CSV = EQ_CSV_PRIMARY
    log.info(f"Catalog: {EQ_CSV_PRIMARY.name}")
elif EQ_CSV_LEGACY.exists():
    EQ_CSV = EQ_CSV_LEGACY
    log.warning(f"Using legacy catalog: {EQ_CSV_LEGACY.name}")
else:
    log.error(f"No earthquake catalog found at {EQ_CSV_PRIMARY}")
    raise FileNotFoundError(str(EQ_CSV_PRIMARY))

eq_df = pd.read_csv(EQ_CSV, dtype={"id": str})
eq_df["event_date"] = pd.to_datetime(eq_df["time"].astype(str).str[:10], errors="coerce")
eq_df["event_year"] = eq_df["event_date"].dt.year
log.info(f"Catalog loaded: {len(eq_df):,} events")


# ── Main loop: one pass per native boundary set ────────────────────────────────
for spec in NATIVE_SPECS:
    yr    = spec["year"]
    bdta  = spec["bdta"]
    key   = spec["key"]
    gpkg  = spec["gpkg"]
    layer = spec["layer"]

    log.info("")
    log.info("=" * 70)
    log.info(f"NATIVE {yr}  ({key})  →  mmi_annual_raster_native_{bdta}.csv")
    log.info("=" * 70)

    if not gpkg.exists():
        log.warning(f"  {gpkg.name} not found — run build_peta_native.py first. Skipping.")
        continue

    # Load native village boundaries
    peta = cast(gpd.GeoDataFrame, gpd.read_file(gpkg, layer=layer))
    peta[key] = peta[key].astype(str).str.zfill(10)

    if peta.crs is None:
        peta = cast(gpd.GeoDataFrame, peta.set_crs("EPSG:4326"))
    elif peta.crs.to_epsg() != 4326:
        peta = cast(gpd.GeoDataFrame, peta.to_crs("EPSG:4326"))

    log.info(f"  Villages loaded: {len(peta):,}")

    # Filter out empty/None/invalid geometries
    valid_mask = (
        peta.geometry.notna() &
        ~peta.geometry.is_empty &
        peta.geometry.is_valid
    )
    n_invalid = int((~valid_mask).sum())
    if n_invalid > 0:
        log.warning(f"  {n_invalid:,} villages with empty/invalid geometry skipped")
        peta = cast(gpd.GeoDataFrame, peta[valid_mask].copy())

    key_vals: list[str] = list(peta[key].astype(str))
    log.info(f"  Using zonal statistics (area-weighted mean) for {len(peta):,} villages")

    # ── Loop over annual windows ───────────────────────────────────────────────
    all_event_rows: list[pd.DataFrame] = []
    # Skip reasons are counted separately. Lumping them together (the pre-2026-07-31
    # behaviour) hides the only reason that is a pipeline gap rather than a fact about
    # USGS: an event whose folder WAS downloaded but holds no mmi_mean.flt, because
    # USGS published shape.zip/grid.xml for it but no raster.zip. Those events are
    # dropped from exposure entirely and nothing in the log said so.
    skipped_no_folder: list[dict] = []   # event never downloaded (no ShakeMap at USGS)
    skipped_no_raster: list[dict] = []   # downloaded, but no mmi_mean.flt  <-- pipeline gap
    skipped_no_overlap: list[dict] = []  # raster read, but covers no village polygon
    t_spec = time.time()

    for year, w_start, w_end in WINDOWS:
        mask = (
            (eq_df["event_date"].dt.date >= w_start) &
            (eq_df["event_date"].dt.date <= w_end)
        )
        eq_wave = eq_df[mask]

        n_total = len(eq_wave)
        n_proc  = 0
        n_skip  = 0

        for _, ev in eq_wave.iterrows():
            ev_id = str(ev["id"])
            raw_year = ev["event_year"]
            ev_year = year if pd.isna(raw_year) else int(raw_year)
            _audit = {"event_id": ev_id, "year": year, "mag": ev.get("mag"),
                      "place": ev.get("place")}

            folder = find_event_folder(ev_id, ev_year)
            if folder is None:
                skipped_no_folder.append(_audit)
                n_skip += 1
                continue

            raster_path = folder / "mmi_mean.flt"
            if not raster_path.exists():
                _audit["has_mi_shp"] = (folder / "mi.shp").exists()
                _audit["has_grid_xml"] = (folder / "grid.xml").exists()
                skipped_no_raster.append(_audit)
                n_skip += 1
                continue

            res = sample_raster_zonal_stats(raster_path, key, key_vals, peta)
            if res is None or res.empty:
                skipped_no_overlap.append(_audit)
                n_skip += 1
                continue

            res["year"]     = year
            res["event_id"] = ev_id
            all_event_rows.append(res)
            n_proc += 1

        if n_proc > 0 or n_total > 0:
            log.info(
                f"  {yr} | {year}: {n_total} events | {n_proc} processed | {n_skip} skipped"
            )

    # ── Skip audit ─────────────────────────────────────────────────────────────
    log.info("")
    log.info("  Skip reasons (previously reported as one undifferentiated count):")
    log.info(f"    no event folder  (no ShakeMap published by USGS) : "
             f"{len(skipped_no_folder):,}")
    log.info(f"    folder but NO mmi_mean.flt  (PIPELINE GAP)       : "
             f"{len(skipped_no_raster):,}")
    log.info(f"    raster read but no village overlap               : "
             f"{len(skipped_no_overlap):,}")
    if skipped_no_raster:
        gap_csv = ROOT / f"3. temp/mmi_skipped_no_raster_{bdta}.csv"
        pd.DataFrame(skipped_no_raster).to_csv(gap_csv, index=False, encoding="utf-8")
        log.warning(f"    -> {len(skipped_no_raster)} downloaded events carry no raster "
                    f"and are absent from exposure. Audit: {gap_csv.name}")
        for r in skipped_no_raster:
            log.warning(f"       {r['event_id']} {r['year']} M{r.get('mag')} "
                        f"mi.shp={r.get('has_mi_shp')} grid.xml={r.get('has_grid_xml')}")

    # ── Aggregate to annual and save ───────────────────────────────────────────
    if not all_event_rows:
        log.warning(f"  No MMI data processed for native {yr} — check ShakeMap paths.")
        continue

    annual = aggregate_to_annual(all_event_rows, key)

    out_csv = ROOT / f"3. temp/mmi_annual_raster_native_{bdta}.csv"
    annual.to_csv(out_csv, index=False, encoding="utf-8")

    elapsed = time.time() - t_spec
    log.info(f"  Annual rows saved: {len(annual):,} → {out_csv.name}  ({elapsed/60:.1f} min)")

    # ── Event-level dump (for survey-window-aligned exposure at native bdry) ────
    # Preserves per-event MMI + date so May-to-May windows can be built downstream
    # (needed by the 2005 re-anchor: 06_build_exposure_windowed at id_parent_2005).
    ev_level = pd.concat(all_event_rows, ignore_index=True)
    _date_map = eq_df.set_index("id")["event_date"].dt.strftime("%Y-%m-%d").to_dict()
    ev_level["event_date"] = ev_level["event_id"].map(_date_map)
    ev_out = ROOT / f"3. temp/mmi_event_native_{bdta}.csv"
    ev_level[[key, "event_id", "event_date", "mmi_mean_event"]].to_csv(
        ev_out, index=False, encoding="utf-8")
    log.info(f"  Event-level rows saved: {len(ev_level):,} → {ev_out.name}")

    # Summary: share treated per year (D_mmi6=1)
    log.info(f"  Year | N villages | D_mmi6=1 | % treated | mean MMI")
    for y_check in [2003, 2005, 2008, 2010, 2011, 2014, 2018, 2021, 2023]:
        sub = annual[annual["year"] == y_check]
        if len(sub) == 0:
            continue
        n_t = int((sub["D_mmi6"] == 1).sum())
        m   = float(sub["mmi_mean"].mean())
        log.info(f"  {y_check} | {len(sub):>8,} | {n_t:>8,} | {100*n_t/len(sub):>8.1f}% | {m:>8.2f}")

log.info("")
log.info("=" * 70)
log.info(f"DONE.  Total time: {(time.time()-t0)/60:.1f} min")
log.info("=" * 70)
