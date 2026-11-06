"""
04a_mmi_unitpoly_a3.py (2b, 2026-09-30) -- copy of 2. paper 1/1. dofiles/gis/04a_mmi_spatial_join_native.py
Only change: one new spec ("a3") using fixed polygons per 2005 village unit
(4. cleandata/peta_satuan_a3.gpkg, key unit_id2005; crosswalk 30-32), with outputs/logs written to 2b.
Zonal statistics method, 1990-2024 window and earthquake catalogue are identical to the original.
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
"""
04a_mmi_spatial_join_native.py
==============================
ShakeMap MMI raster -> native 2005, 2008, 2011 village boundaries.
Mirrors 04a_mmi_spatial_join.py but runs against native GeoPackages.

Input:
  - 4. cleandata/peta_desa_{2005,2008,2011}.gpkg   (built by build_peta_native.py)
  - 00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
  - ShakeMap rasters (mmi_mean.flt per event folder)

Output (intermediate, aggregated to id_parent_2003 in Stata):
  - 4. cleandata/mmi_annual_raster_native_b2005.csv  (id_parent_2005 x year)
  - 4. cleandata/mmi_annual_raster_native_b2008.csv  (id_parent_2008 x year)
  - 4. cleandata/mmi_annual_raster_native_b2011.csv  (id_parent_2011 x year)
  Columns: id_parent_YYYY, year, mmi_mean, D_mmi5, D_mmi6, D_mmi7, n_events_with_mmi

Aggregation rule (same as 04a_mmi_spatial_join.py):
  Step 1: MEAN MMI per village per event (area-weighted zonal statistics on raster pixels)
  Step 2: MAX across events within each calendar year -> mmi_mean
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
from affine import Affine
from rasterstats import zonal_stats

# Supersampling factor for the area-weighted overlay (see sample_raster_zonal_stats).
# K=5 resolves overlap area to ~4% of a pixel, which is far finer than the
# village-size distribution needs, and is capped by MAX_UPSAMPLED_CELLS so a large
# ShakeMap raster cannot blow up memory.
SUPERSAMPLE_K = 5
MAX_UPSAMPLED_CELLS = 60_000_000

DROP_AUDIT: dict[str, Any] = {
    "fallback_all_touched": 0,   # fine grid missed it, native all_touched caught it
    "fallback_point": 0,         # both grids missed it, representative point caught it
    "outside_footprint": 0,      # genuinely no raster coverage, correct to omit
    "k_used": {},
}


def src_sample(raster_path: Path, points) -> list:
    """Sample a raster at point geometries; returns raw values (may be nodata)."""
    with rasterio.open(str(raster_path)) as s:
        return [v[0] for v in s.sample([(p.x, p.y) for p in points])]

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

# One fixed log path in mode "w" shared by every anchor meant the b2003 run
# overwrote the 2008 and 2011 logs, destroying the only evidence those joins
# ever ran. Name the log after the anchor.
_LOGTAG = "_" + sys.argv[1].replace("nb", "") if len(sys.argv) > 1 else "_all"
OUTROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG_FILE = OUTROOT / f"2. log/mmi_unitpoly{_LOGTAG}.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

_ALL_NATIVE_SPECS_P1 = [
    # 2003 reuses the existing map from auxiliary/build_peta_2003.py (2014
    # shapefile dissolved onto id_parent_2003 via the chain crosswalk), so no
    # new boundary build is needed for that anchor.
    {"year": "2003", "bdta": "b2003", "key": "id_parent_2003",
     "gpkg": ROOT / "4. cleandata/peta_desa_2003.gpkg", "layer": "peta_desa_2003"},
    {"year": "2005", "bdta": "b2005", "key": "id_parent_2005",
     "gpkg": ROOT / "4. cleandata/peta_desa_2005.gpkg", "layer": "peta_desa_2005"},
    {"year": "2008", "bdta": "b2008", "key": "id_parent_2008",
     "gpkg": ROOT / "4. cleandata/peta_desa_2008.gpkg", "layer": "peta_desa_2008"},
    {"year": "2011", "bdta": "b2011", "key": "id_parent_2011",
     "gpkg": ROOT / "4. cleandata/peta_desa_2011.gpkg", "layer": "peta_desa_2011"},
]

_ALL_NATIVE_SPECS = [
    {"year": "a3", "bdta": "a3", "key": "unit_id2005",
     "gpkg": OUTROOT / "4. cleandata/peta_satuan_a3.gpkg", "layer": "peta_satuan_a3"},
]
# Optional command-line argument: python script.py 2005  -> process only nb2005
# Accepts "2003", "2005", "2008", "2011", or the same with an "nb" prefix.
# With no argument every baseline runs, which is rarely what you want: each one
# is a full raster pass over 2,109 event directories.
if len(sys.argv) > 1:
    _target = sys.argv[1].replace("nb", "")  # "nb2005" -> "2005"
    NATIVE_SPECS = [s for s in _ALL_NATIVE_SPECS if s["year"] == _target]
    if not NATIVE_SPECS:
        print(f"ERROR: Unknown baseline year '{sys.argv[1]}'. Use a3.")
        sys.exit(1)
else:
    NATIVE_SPECS = _ALL_NATIVE_SPECS

# [2026-08-01] Extended back to 1990. The panel itself only ever looks up lags
# from 2002 on, so the extra years add nothing to the annual exposure the
# regressions read. They matter for COHORT VALIDITY: 12d assigns a village's
# first-exposure wave with `collapse (min) first_event` over this event set, so a
# window starting in 2000 silently labels a village first exposed in 2004 even if
# its true first strong shaking was in 1994. Under Callaway-Sant'Anna the cohort
# is the identifying structure and the comparison group must genuinely be
# not-yet-treated, so a truncated history contaminates it. Aceh and the west
# coast of Sumatra, which carry most of the identification after the 2026-08-01
# rebuild, are also the most seismically active parts of the country and thus the
# most likely to be mislabelled. USGS ShakeMap coverage of M>=5.5 events is flat
# at roughly 50-60% back to 1980, so 1990 costs little and buys a real check.
WINDOW_MIN, WINDOW_MAX = 1990, 2024
WINDOWS = [
    (yr, date(yr, 1, 1), date(yr, 12, 31))
    for yr in range(WINDOW_MIN, WINDOW_MAX + 1)
]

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


# ── EXTERNAL DATA GUARD (drive BILLY) ─────────────────────────────────────────
def require_external(path: Path, what: str) -> None:
    """Fail fast if a source that lives on the external drive BILLY is unreadable.

    The ShakeMap raster tree was moved to /Volumes/BILLY/PhD-Archive and only a
    symlink is left at the old location. Without this check an unmounted drive is
    NOT an error here: the per-event lookup just records has_mi_shp = 0 and the
    run completes, treating every village as never-exposed. That exact failure
    mode already cost this project once (see the decade-folder bug documented at
    the top of this file), which is why it now aborts instead of degrading.

    Checked through the effective path (ROOT_GIS, which honours SHAKEMAP_ROOT)
    rather than a hard-coded /Volumes/BILLY: that also catches a symlink that has
    been broken or deleted, and stays correct if the drive is renamed.
    """
    if not path.exists():
        raise SystemExit(
            f"ERROR: {what} is not readable: {path}\n"
            "  Drive BILLY is probably not mounted, or the symlink is broken.\n"
            "  Mount /Volumes/BILLY and rerun."
        )


require_external(ROOT_GIS, "ShakeMap raster tree")
require_external(
    ROOT_GIS / "2000an/2004/usp000cnd7/mmi_mean.flt",
    "ShakeMap sentinel raster (archive mounted but incomplete?)",
)
log.info(f"[guard] external source confirmed: {ROOT_GIS}")


# ── Helpers ───────────────────────────────────────────────────────────────────
def decade_folder(year: int) -> str:
    """Bucket name used ON DISK by download_shakemap.py:get_decade_folder.

    It is NOT a true decade: everything before 2010 goes into "2000an". This
    function must mirror the downloader exactly, because the downloader is what
    created the directories.
    """
    if year < 2010:
        return "2000an"
    if year < 2020:
        return "2010an"
    return "2020an"


def find_event_folder(event_id: str, event_year: int) -> Optional[Path]:
    """Locate an event's ShakeMap folder.

    BUG FIX 2026-08-06. This used to compute the bucket arithmetically:
        decade = f"{(event_year // 10) * 10}an"
    which yields "1990an" for a 1992 event. download_shakemap.py never creates
    that folder -- it files everything before 2010 under "2000an" -- so the
    lookup hit a non-existent path, returned None, and the caller recorded the
    event as having no raster. Every earthquake from 1990-1999 was therefore
    dropped in silence: 430 rasters sat on disk unused, including Flores 1992
    (M7.8, 37 km from Maumere), Biak 1996 (M8.1), Palu 1996 (M7.9) and Gorontalo
    1990 (M7.8). Verified from the A.5a log: 0 events processed in every year of
    that decade, against 430 mmi_mean.flt files present under 2000an/199x/.

    Consequence for the design: villages struck in the 1990s were treated as
    never-exposed for the whole 2005-2024 panel, or assigned to a later cohort on
    the strength of some weaker later event. They sat in the not-yet-treated
    control group while in fact having been hit.

    The fallback scan below is deliberate: if the downloader's convention ever
    changes again, a missing raster should be a real absence, not a path mismatch.
    """
    base = ROOT_GIS / decade_folder(event_year) / str(event_year)
    if base.exists():
        for d in base.iterdir():
            if d.is_dir() and d.name == event_id:
                return d

    # Convention-independent fallback: the year folder is unique across buckets.
    for bucket in ("2000an", "2010an", "2020an"):
        cand = ROOT_GIS / bucket / str(event_year) / event_id
        if cand.is_dir():
            return cand
    return None


def sample_raster_zonal_stats(
    raster_path: Path,
    key_col: str,
    key_vals: list[str],
    peta: gpd.GeoDataFrame,
) -> Optional[pd.DataFrame]:
    """
    Area-weighted mean MMI across raster pixels intersecting each village polygon.

    [2026-07-31] REWRITTEN. The previous version called zonal_stats with the
    library default all_touched=False and then kept only polygons with count>0.
    That default counts a pixel only when its CENTRE falls inside the polygon, so
    a village smaller than one pixel that happened to contain no pixel centre
    produced no row at all and was silently zero-filled downstream as untreated.
    56.8% of the 72,744 villages are smaller than one 0.025 deg (~2.8 km) pixel,
    and for the 2004 Aceh M9.1 roughly 77% of the villages that should have been
    treated were missing. The docstring's "area-weighted" claim was also false:
    the statistic was an unweighted mean over pixel centres.

    The fix supersamples the raster by an integer factor before the overlay.
    Each original pixel becomes K x K identical sub-pixels, so the count of
    sub-pixel centres inside a polygon is proportional to the pixel's overlap
    AREA, which makes the mean genuinely area-weighted, and a village far below
    one original pixel still captures sub-pixel centres instead of vanishing.
    Simply flipping all_touched=True would have fixed the dropout but replaced a
    downward bias with an upward one, since a village clipping the corner of one
    high-MMI pixel would take that pixel at full weight.

    Two fallbacks guarantee no village is ever dropped for geometric reasons:
    all_touched=True on the native grid, then a representative-point sample.
    Both are counted in DROP_AUDIT so any residual is visible in the log.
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

    # Supersample so sub-pixel-centre counts approximate overlap area. K is capped
    # so the upsampled array stays bounded regardless of the raster's own size.
    with rasterio.open(str(raster_path)) as src_raw:
        src = cast(Any, src_raw)
        arr = src.read(1)
        aff = src.transform
    k = SUPERSAMPLE_K
    while k > 1 and arr.size * k * k > MAX_UPSAMPLED_CELLS:
        k -= 1
    if k > 1:
        arr_up = np.repeat(np.repeat(arr, k, axis=0), k, axis=1)
        aff_up = Affine(aff.a / k, aff.b, aff.c, aff.d, aff.e / k, aff.f)
    else:
        arr_up, aff_up = arr, aff
    DROP_AUDIT["k_used"][k] = DROP_AUDIT["k_used"].get(k, 0) + 1

    stats = cast(list[dict[str, Any]], zonal_stats(
        cast(Any, peta_local), arr_up, affine=aff_up,
        stats=["mean", "count"], nodata=nodata
    ))

    vals: dict[str, float] = {}
    missing_idx = []
    for i, (vid, s) in enumerate(zip(key_vals_local, stats)):
        m, c = s.get("mean"), s.get("count")
        if m is not None and c is not None and int(c) > 0:
            vals[vid] = float(m)
        else:
            missing_idx.append(i)

    # Fallback 1: native grid with all_touched, for anything the fine grid missed.
    if missing_idx:
        sub = cast(gpd.GeoDataFrame, peta_local.iloc[missing_idx])
        st2 = cast(list[dict[str, Any]], zonal_stats(
            cast(Any, sub), arr, affine=aff, stats=["mean", "count"],
            nodata=nodata, all_touched=True
        ))
        still = []
        for i, s in zip(missing_idx, st2):
            m, c = s.get("mean"), s.get("count")
            if m is not None and c is not None and int(c) > 0:
                vals[key_vals_local[i]] = float(m)
                DROP_AUDIT["fallback_all_touched"] += 1
            else:
                still.append(i)
        # Fallback 2: representative point. Only fires for geometries that miss
        # the raster entirely, which is legitimate (outside the footprint).
        if still:
            sub2 = cast(gpd.GeoDataFrame, peta_local.iloc[still])
            pts = sub2.geometry.representative_point()
            try:
                samp = list(src_sample(raster_path, pts))
            except Exception:                                   # noqa: BLE001
                samp = [None] * len(still)
            for i, v in zip(still, samp):
                if v is not None and not np.isnan(v) and v != nodata and v > 0:   # 0 = out-of-bounds fill when the header has no nodata (MMI rasters have no zero pixels)
                    vals[key_vals_local[i]] = float(v)
                    DROP_AUDIT["fallback_point"] += 1
                else:
                    DROP_AUDIT["outside_footprint"] += 1

    if not vals:
        return None
    return pd.DataFrame({key_col: list(vals.keys()),
                         "mmi_mean_event": list(vals.values())})


def aggregate_to_annual(event_rows: list[pd.DataFrame], key_col: str) -> pd.DataFrame:
    """
    Collapse event-level MMI rows to village x calendar year via max aggregation.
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
    log.info(f"NATIVE {yr}  ({key})  ->  mmi_annual_raster_native_{bdta}.csv")
    log.info("=" * 70)

    if not gpkg.exists():
        log.warning(f"  {gpkg.name} not found; run build_peta_native.py first. Skipping.")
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

    # ── Overlay audit (area-weighted supersampling, 2026-07-31 fix) ────────────
    log.info("")
    log.info("  Overlay method: supersampled area-weighted zonal mean")
    log.info(f"    supersample factor used (K -> n events): {DROP_AUDIT['k_used']}")
    log.info(f"    caught by native all_touched fallback : "
             f"{DROP_AUDIT['fallback_all_touched']:,}")
    log.info(f"    caught by representative-point fallback: "
             f"{DROP_AUDIT['fallback_point']:,}")
    log.info(f"    genuinely outside the footprint        : "
             f"{DROP_AUDIT['outside_footprint']:,}")
    log.info("    (the first two used to be silent dropouts zero-filled as untreated)")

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
        gap_csv = OUTROOT / f"3. temp/mmi_skipped_no_raster_{bdta}.csv"
        pd.DataFrame(skipped_no_raster).to_csv(gap_csv, index=False, encoding="utf-8")
        log.warning(f"    -> {len(skipped_no_raster)} downloaded events carry no raster "
                    f"and are absent from exposure. Audit: {gap_csv.name}")
        for r in skipped_no_raster:
            log.warning(f"       {r['event_id']} {r['year']} M{r.get('mag')} "
                        f"mi.shp={r.get('has_mi_shp')} grid.xml={r.get('has_grid_xml')}")

    # ── Aggregate to annual and save ───────────────────────────────────────────
    if not all_event_rows:
        log.warning(f"  No MMI data processed for native {yr}; check ShakeMap paths.")
        continue

    annual = aggregate_to_annual(all_event_rows, key)

    out_csv = OUTROOT / f"4. cleandata/mmi_annual_raster_native_{bdta}.csv"
    annual.to_csv(out_csv, index=False, encoding="utf-8")

    elapsed = time.time() - t_spec
    log.info(f"  Annual rows saved: {len(annual):,} -> {out_csv.name}  ({elapsed/60:.1f} min)")

    # ── Event-level dump (for survey-window-aligned exposure at native bdry) ────
    # Preserves per-event MMI + date so May-to-May windows can be built downstream
    # (needed by the 2005 re-anchor: 06_build_exposure_windowed at id_parent_2005).
    ev_level = pd.concat(all_event_rows, ignore_index=True)
    _date_map = eq_df.set_index("id")["event_date"].dt.strftime("%Y-%m-%d").to_dict()
    ev_level["event_date"] = ev_level["event_id"].map(_date_map)
    ev_out = OUTROOT / f"4. cleandata/mmi_event_native_{bdta}.csv"
    ev_level[[key, "event_id", "event_date", "mmi_mean_event"]].to_csv(
        ev_out, index=False, encoding="utf-8")
    log.info(f"  Event-level rows saved: {len(ev_level):,} -> {ev_out.name}")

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
