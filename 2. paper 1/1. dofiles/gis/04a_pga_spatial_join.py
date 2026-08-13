"""
04a_pga_spatial_join.py
=======================
Spatial overlay: USGS ShakeMap PGA raster -> peta desa 2003

Pipeline:
  1. Load earthquake metadata (usgs_earthquakes_indonesia.csv)
  2. For each calendar year 2000–2024 (annual windows):
       Read pga_mean.flt raster per event (PGA in %g, nodata=999.0)
       Sample at village centroids (fast path, same as MMI script)
  3. Aggregate:
       Step 1: MEAN PGA per village per event (centroid sampling)
       Step 2: MAX across events within each calendar year (matches MMI aggregation)
  4. Apply Wald et al. (1999) conversion to annual max PGA:
       pga_mmi_wald = 3.66 × log10(PGA_cmss) − 1.66
       where PGA_cmss = pga_mean × 9.80665  (converting %g → cm/s²)
       [1%g = 0.01g × 980.665 cm/s² = 9.80665 cm/s²]
  5. Save annual raster-only panel (USE THIS IN STATA)

ShakeMap source (per event folder):
  pga_mean.flt  -> raster Float32, nodata=999.0, ~0.008 deg pixel (~1km)
    Units: %g  for pre-~2019 events (ShakeMap v3)
           ln(%g) for ~2019+ events (ShakeMap v4) — auto-detected per event

No polygon (shp) fallback for PGA — USGS ShakeMap pga polygon files do not carry
a PARAMVALUE column consistent with the MMI mi.shp structure.

AGGREGATION — same logic as MMI (mean-then-max):
  Step 1 (raster): mean PGA = centroid point sample per village per event.
    Note: centroid sampling returns a single pixel value, not a spatial mean;
    this is consistent with the MMI fast path in 04a_mmi_spatial_join.py.
  Step 2 (annual): max across events within each calendar year.
  Wald conversion applied AFTER annual max (monotonic, so order does not matter).

Usage in robustness check (Paper 1 CLAUDE.md, §Robustness):
  "PGA conversion: re-estimate using PGA converted to MMI (Wald et al. 1999)"
  Use L1_pga_mmi_wald, L1_D_pga_mmi6 in place of L1_mmi_mean, L1_D_mmi6.

Annual windows (Jan 1 – Dec 31, same as MMI):
  year 2000 -> 2000-01-01 to 2000-12-31 ... year 2024 -> 2024-01-01 to 2024-12-31

Output (annual, aggregated — USE THIS IN STATA):
  4. cleandata/pga_annual_raster_only.csv
    Columns: id_parent_2003, year, pga_mean, pga_mmi_wald, D_pga_mmi6,
             n_events_with_pga, window_start, window_end

  pga_mean      : max PGA across events in year (units: %g)
  pga_mmi_wald  : Wald et al. (1999) MMI derived from pga_mean
  D_pga_mmi6    : 1 if pga_mmi_wald >= 6.0

Log: 2. log/pga_spatial_join.log

Prerequisites (must exist before running):
  1. peta_desa_2003.gpkg     -- Created by: 1. dofiles/gis/00_prep_peta_desa.py
  2. usgs_earthquakes_indonesia.csv -- Created by: 00. rawdata/Earthquake/fetch_usgs_catalog.py
  3. pga_mean.flt per event  -- Same folders as mmi_mean.flt (download_shakemap.py)
     All 1,672 event folders confirmed to contain pga_mean.flt.

Run order:
  Step 1: 04a_mmi_spatial_join.py       -> mmi_annual_raster_only.csv
  Step 2: 04a_pga_spatial_join.py       -> pga_annual_raster_only.csv  (this file)
  Step 3: 04_mmi_merge.do               -> podes_mmi_b{year}.dta (both MMI + PGA)

Usage:
  cd "/Users/billytulungen/PhD Project/2. paper 1"
  python3 "1. dofiles/gis/04a_pga_spatial_join.py"

References:
  Wald, D.J., Quitoriano, V., Heaton, T.H., Kanamori, H. (1999).
    Relationships between Peak Ground Acceleration, Peak Ground Velocity,
    and Modified Mercalli Intensity in California. Earthquake Spectra, 15(3), 557–564.
    Equation used: MMI = 3.66 log10(PGA_cmss) − 1.66  (low-motion regime, PGA in cm/s²)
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
import sys
from pathlib import Path
from datetime import date
from typing import Optional, cast, Any

import rasterio
import geopandas as gpd
import pandas as pd
import numpy as np

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
G_TO_CMSS: float = 9.80665   # 1%g = 9.80665 cm/s² (ShakeMap PGA in %g → cm/s²)
WALD_A:    float = 3.66      # Wald et al. (1999) slope
WALD_B:    float = -1.66     # Wald et al. (1999) intercept
MMI_STRONG_THRESHOLD: float = 6.0   # MMI VI "Strong" = treatment threshold

# ── PATHS ─────────────────────────────────────────────────────────────────────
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
PETA          = ROOT / "3. temp/peta_desa_2003.gpkg"
EQ_CSV_PRIMARY = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
EQ_CSV_LEGACY  = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_combined.csv"

OUT_ANNUAL_RASTER = ROOT / "4. cleandata/pga_annual_raster_only.csv"

LOG_FILE = ROOT / "2. log/pga_spatial_join.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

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
    symlink is left at the old location. This script already asserts on PETA, CRS
    and output volume, but nothing checks ROOT_GIS: with the drive unmounted the
    per-event lookup finds nothing and the run dies much later at
    `raise RuntimeError("No PGA data ...")`, which names the wrong cause.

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
    ROOT_GIS / "2000an/2004/usp000cnd7/pga_mean.flt",
    "sentinel raster PGA (arsip mounted tetapi tidak lengkap?)",
)
log.info(f"[guard] sumber eksternal terkonfirmasi: {ROOT_GIS}")

# ── ANNUAL WINDOWS ────────────────────────────────────────────────────────────
WINDOWS = [
    (year, date(year, 1, 1), date(year, 12, 31))
    for year in range(2000, 2025)
]

# ── WALD CONVERSION ───────────────────────────────────────────────────────────
def pga_to_mmi_wald(pga_pctg: float) -> float:
    """
    Convert PGA (%g) to MMI using Wald et al. (1999).
    Returns np.nan for PGA <= 0 (log10 undefined).
    """
    pga_cmss = pga_pctg * G_TO_CMSS
    if pga_cmss <= 0:
        return float(np.nan)
    return WALD_A * np.log10(pga_cmss) + WALD_B


def pga_series_to_mmi_wald(pga_series: "pd.Series[Any]") -> "pd.Series[Any]":
    """Vectorised Wald conversion for a pandas Series."""
    pga_cmss = cast(Any, pga_series) * G_TO_CMSS
    mmi = cast(Any, pd.Series(np.where(
        pga_cmss > 0,
        WALD_A * np.log10(np.where(pga_cmss > 0, pga_cmss, np.nan)) + WALD_B,
        np.nan
    ), index=pga_series.index))
    return mmi

# ── FIND EVENT FOLDER ─────────────────────────────────────────────────────────
def find_event_folder(event_id: str, event_year: int) -> Optional[Path]:
    decade = f"{(event_year // 10) * 10}an"
    base = ROOT_GIS / decade / str(event_year)
    if not base.exists():
        return None
    for d in base.iterdir():
        if d.is_dir() and d.name == event_id:
            return d
    return None

# ── RASTER JOIN (centroid fast path) ─────────────────────────────────────────
def join_pga_raster(
    raster_path: Path,
    peta: gpd.GeoDataFrame,
    centroid_coords: list[tuple[float, float]],
) -> Optional[pd.DataFrame]:
    """
    Sample PGA raster at village centroids.
    Returns DataFrame with id_parent_2003 and pga_mean_event (%g), or None.

    Unit handling (corrected 2026-07-14, validated against pga.shp contour
    levels which are in g): ShakeMap pga_mean.flt comes in two encodings, detected
    per raster (not by year):
      Linear rasters: PGA in %g (positive values), used as-is.
      Log rasters:    PGA in ln(g) (values negative for PGA < 1g). exp() recovers
                      g, which we multiply by 100 to express in %g.
    Detection: if any sampled non-nodata value < -0.5, the raster is log-scale.
    Cross-check: exp(max) of the 2009/2022 log rasters (0.042 g, 0.10 g) matches
    their pga.shp max contour (0.04 g, 0.10 g); the 2018 linear raster (8.3 %g)
    matches its 0.06 g contour. The PRIOR code treated the exp'd ln(g) value as
    %g, understating log-raster PGA by 100x (a constant ~7.3 MMI-point deficit);
    this is the bug the appendix data note described as ``up to 86g''.
    """
    with rasterio.open(str(raster_path)) as src_raw:
        src = cast(Any, src_raw)
        nodata = float(src.nodata) if src.nodata is not None else 999.0
        sampled = list(src.sample(centroid_coords))

    # Detect scale using sampled values (avoids full raster re-read)
    raw_vals = [float(v[0]) for v in sampled]
    non_nodata = [v for v in raw_vals if v != nodata and not np.isnan(v)]
    is_log_scale = len(non_nodata) > 0 and min(non_nodata) < -0.5

    ids = cast(Any, peta["id_parent_2003"])
    rows = []
    for village_id, v_raw in zip(ids, raw_vals):
        if v_raw == nodata or np.isnan(v_raw):
            continue
        # log rasters are ln(g): exp -> g, then x100 -> %g. linear rasters are %g.
        v = float(np.exp(v_raw)) * 100.0 if is_log_scale else v_raw
        if v > 0:
            rows.append({
                "id_parent_2003": village_id,
                "pga_mean_event": v,       # units: %g (g x100 if ln-scale)
            })
    return pd.DataFrame(rows) if rows else None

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
    res["year"]         = year
    res["event_id"]     = ev_id
    res["event_date"]   = ev["event_date"]
    res["event_year"]   = ev_year
    res["mag"]          = ev["mag"]       if "mag"       in ev and pd.notna(ev["mag"]) else np.nan
    res["lat_eq"]       = ev["latitude"]  if "latitude"  in ev                         else np.nan
    res["lon_eq"]       = ev["longitude"] if "longitude" in ev                         else np.nan
    res["window_start"] = str(w_start)
    res["window_end"]   = str(w_end)
    return res

# ── ANNUAL AGGREGATION ────────────────────────────────────────────────────────
def aggregate_to_year(df_in: pd.DataFrame) -> pd.DataFrame:
    """
    Collapse event-level PGA to village × calendar year.
    Step 1 (mean per event): already done by centroid sampling.
    Step 2 (max across events): done here — matches MMI aggregation logic.
    Wald conversion applied to annual max PGA.
    """
    n_events = (
        cast(Any, df_in)
        .groupby(["id_parent_2003", "year"])["event_id"]
        .nunique()
        .reset_index()
        .rename(columns={"event_id": "n_events_with_pga"})
    )

    agg = (
        cast(Any, df_in)
        .groupby(["id_parent_2003", "year"])
        .agg(
            pga_mean     = ("pga_mean_event", "max"),
            window_start = ("window_start",   "first"),
            window_end   = ("window_end",     "first"),
        )
        .reset_index()
    )

    agg = cast(pd.DataFrame, agg.merge(n_events, on=["id_parent_2003", "year"], how="left"))

    # Wald conversion on annual max PGA
    agg["pga_mmi_wald"] = pga_series_to_mmi_wald(cast(Any, agg["pga_mean"]))
    agg["D_pga_mmi6"]   = (cast(Any, agg["pga_mmi_wald"]) >= MMI_STRONG_THRESHOLD).astype(int)

    return cast(pd.DataFrame, agg)

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

t0 = time.time()
log.info("START — PGA spatial join (04a_pga_spatial_join.py)")
log.info(f"Python: {sys.version}")

# ── RESOLVE EARTHQUAKE CATALOG ────────────────────────────────────────────────
if EQ_CSV_PRIMARY.exists():
    EQ_CSV = EQ_CSV_PRIMARY
    log.info(f"Catalog : {EQ_CSV_PRIMARY.name}")
elif EQ_CSV_LEGACY.exists():
    EQ_CSV = EQ_CSV_LEGACY
    log.warning(
        f"PRIMARY catalog not found: {EQ_CSV_PRIMARY.name}\n"
        f"  FALLING BACK to legacy: {EQ_CSV_LEGACY.name}"
    )
else:
    log.error(f"No earthquake catalog CSV found. Expected: {EQ_CSV_PRIMARY}")
    raise FileNotFoundError(str(EQ_CSV_PRIMARY))

# ── LOAD VILLAGE MAP ──────────────────────────────────────────────────────────
assert PETA.exists(), f"peta_desa_2003.gpkg not found: {PETA}"
peta_raw = cast(Any, gpd).read_file(PETA, layer="peta_desa_2003")
peta = cast(gpd.GeoDataFrame, peta_raw)

peta_id = cast(Any, peta["id_parent_2003"])
peta["id_parent_2003"] = peta_id.astype(str).str.zfill(10)

if peta.crs is None:
    peta = cast(gpd.GeoDataFrame, cast(Any, peta).set_crs("EPSG:4326"))
else:
    peta = cast(gpd.GeoDataFrame, cast(Any, peta).to_crs("EPSG:4326"))

assert not peta.empty, "peta_desa_2003 is empty — check input file"
assert cast(Any, peta.crs).to_epsg() == 4326, f"Expected EPSG:4326, got {peta.crs}"

peta_centroids = cast(Any, peta.copy())
peta_centroids["geometry"] = cast(Any, peta.geometry).centroid
centroid_coords: list[tuple[float, float]] = [
    (float(geom.x), float(geom.y)) for geom in cast(Any, peta_centroids.geometry)
]
log.info(f"Villages  : {len(centroid_coords):,} centroids precomputed")

# ── LOAD EARTHQUAKE CATALOG ───────────────────────────────────────────────────
eq_df = pd.read_csv(EQ_CSV, dtype={"id": str})
eq = cast(pd.DataFrame, eq_df)

eq_time = cast(Any, eq["time"])
eq["event_date"] = pd.to_datetime(eq_time.astype(str).str[:10], errors="coerce")
eq["event_year"] = cast(Any, eq["event_date"]).dt.year

window_years = {w[0] for w in WINDOWS}
year_min, year_max = min(window_years), max(window_years)
n_outside = int((
    (cast(Any, eq["event_date"]).dt.year < year_min) |
    (cast(Any, eq["event_date"]).dt.year > year_max)
).sum())
if n_outside > 0:
    log.warning(f"EQ catalog: {n_outside:,} events outside {year_min}–{year_max} (skipped)")

log.info(f"EQ catalog: {len(eq):,} events loaded")

# ── MAIN LOOP ─────────────────────────────────────────────────────────────────
all_rows: list[pd.DataFrame] = []

n_global_no_folder = 0
n_global_no_raster = 0
n_global_no_data   = 0
n_global_processed = 0

for year, w_start, w_end in WINDOWS:
    mask = (
        (cast(Any, eq["event_date"]).dt.date >= w_start) &
        (cast(Any, eq["event_date"]).dt.date <= w_end)
    )
    eq_wave = cast(pd.DataFrame, eq[mask])
    n_total = len(eq_wave)

    n_no_folder = 0
    n_no_raster = 0
    n_no_data   = 0
    n_processed = 0

    for _, ev in eq_wave.iterrows():
        ev_id    = str(ev["id"])
        raw_year = ev["event_year"]

        if pd.isna(raw_year):
            log.warning(f"  event_year NaN for {ev_id} — using window year {year}")
            ev_year = year
        else:
            ev_year = int(raw_year)

        folder = find_event_folder(ev_id, ev_year)
        if folder is None:
            n_no_folder += 1
            continue

        raster_path = folder / "pga_mean.flt"
        if not raster_path.exists():
            n_no_raster += 1
            continue

        res = join_pga_raster(raster_path, peta, centroid_coords)
        if res is None or res.empty:
            n_no_data += 1
            continue

        all_rows.append(attach_metadata(res, year, ev_id, ev, ev_year, w_start, w_end))
        n_processed += 1

    n_global_no_folder += n_no_folder
    n_global_no_raster += n_no_raster
    n_global_no_data   += n_no_data
    n_global_processed += n_processed

    log.info(
        f"Year {year}: {n_total} events | "
        f"{n_processed} processed | "
        f"{n_no_folder} folder not found | "
        f"{n_no_raster} no pga_mean.flt | "
        f"{n_no_data} no valid PGA pixels"
    )

log.info(
    f"TOTAL: {n_global_processed:,} processed | "
    f"{n_global_no_folder:,} no folder | "
    f"{n_global_no_raster:,} no raster | "
    f"{n_global_no_data:,} no valid pixels"
)

# ── CONCAT & SAVE ─────────────────────────────────────────────────────────────
if not all_rows:
    log.error("No PGA data processed. Check ShakeMap folder paths.")
    raise RuntimeError("No PGA data — cannot write output")

df = cast(pd.DataFrame, pd.concat(cast(Any, all_rows), ignore_index=True))

assert len(df) > 1_000, (
    f"Too few event-level rows ({len(df):,}) — likely path misconfiguration."
)

# ── EVENT-LEVEL OUTPUT (for survey-window-aligned first exposure, parallel to
#    mmi_event_raw.csv consumed by 06_build_exposure_windowed.py) ──────────────
df_ev = df.copy()
df_ev["pga_mmi_event"] = pga_series_to_mmi_wald(cast(Any, df_ev["pga_mean_event"]))
OUT_EVENT_RAW = ROOT / "4. cleandata/pga_event_raw.csv"
cast(Any, df_ev[["id_parent_2003", "event_date", "event_id",
                 "pga_mean_event", "pga_mmi_event"]]).to_csv(
    OUT_EVENT_RAW, index=False, encoding="utf-8")
log.info(f"EVENT-LEVEL: {OUT_EVENT_RAW} ({len(df_ev):,} rows)")

df_annual = aggregate_to_year(df)

assert len(df_annual) > 0, "Annual aggregation returned 0 rows"

n_mmi_nan = int(cast(Any, df_annual["pga_mmi_wald"]).isna().sum())
if n_mmi_nan > 0:
    log.warning(
        f"  {n_mmi_nan:,} village-years have pga_mmi_wald=NaN "
        f"(pga_mean=0 or missing — log10 undefined). D_pga_mmi6 set to 0."
    )
    cast(Any, df_annual).loc[
        cast(Any, df_annual["pga_mmi_wald"]).isna(), "D_pga_mmi6"
    ] = 0

# Column order matching mmi_annual_raster_only.csv for easy side-by-side merge in Stata
col_order = [
    "id_parent_2003", "year",
    "pga_mean", "pga_mmi_wald", "D_pga_mmi6",
    "n_events_with_pga", "window_start", "window_end",
]
df_annual = cast(pd.DataFrame, cast(Any, df_annual)[col_order])

cast(Any, df_annual).to_csv(OUT_ANNUAL_RASTER, index=False, encoding="utf-8")
assert OUT_ANNUAL_RASTER.exists(), f"Output not created: {OUT_ANNUAL_RASTER}"
log.info(f"OUTPUT   : {OUT_ANNUAL_RASTER} ({len(df_annual):,} rows × {len(df_annual.columns)} cols)")

# ── SUMMARY STATISTICS ────────────────────────────────────────────────────────
log.info("Annual PGA summary (villages with ≥1 earthquake):")
log.info(f"  {'Year':<6} {'N_vill':>8} {'D_pga6=1':>10} {'%treated':>10} {'mean_PGA':>10} {'mean_MMI_wd':>12}")
for year, _, _ in WINDOWS:
    sub = cast(Any, df_annual[cast(Any, df_annual["year"]) == year])
    if len(sub) == 0:
        continue
    n_treated = int((cast(Any, sub["D_pga_mmi6"]) == 1).sum())
    mean_pga  = float(cast(Any, sub["pga_mean"]).mean())
    mean_mmi  = float(cast(Any, sub["pga_mmi_wald"]).mean(skipna=True))
    log.info(
        f"  {year:<6} {len(sub):>8,}  {n_treated:>8,}  "
        f"{100*n_treated/len(sub):>8.1f}%  {mean_pga:>10.3f}  {mean_mmi:>12.2f}"
    )

log.info(f"DONE — Total time: {(time.time()-t0)/60:.1f} min")
