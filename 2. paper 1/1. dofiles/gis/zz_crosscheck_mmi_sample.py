"""
zz_crosscheck_mmi_sample.py
===========================
Independent cross-check of the MMI zonal-statistics leg of the 2026-08-06 Tier-A
rebuild.

Why this exists: A.5a is the one step whose output no other tool in the pipeline
can confirm. Stata receives the CSV and trusts it. So this script recomputes the
per-village mean MMI for a sample of village-event pairs WITHOUT rasterstats,
using rasterio.features.geometry_mask plus a plain numpy mean, and compares. A
disagreement means the zonal aggregation is wrong; agreement means two independent
code paths on the same pixels reach the same number.

It also diffs the rebuilt event-level CSV against the archived baseline, which
catches a different failure: correct per-event maths over the wrong set of events.

Run: source /Users/billytulungen/gis-env/bin/activate
     python3 "1. dofiles/gis/zz_crosscheck_mmi_sample.py"
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterstats import zonal_stats

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SHAKE = Path(os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"))
GPKG = ROOT / "3. temp/peta_desa_2005.gpkg"
LAYER = "peta_desa_2005"
EV_NEW = ROOT / "3. temp/mmi_event_native_b2005.csv"
EV_OLD = ROOT / "3. temp/_baseline_20260806/mmi_event_native_b2005.csv"
OUT = ROOT / "5. output/tables/tierA_mmi_crosscheck_20260806.csv"

N_EVENTS = 6          # events to probe
N_VILLAGES = 20       # villages per event
SEED = 42

# NODATA FIX 2026-08-06. This script originally hard-coded -999.0 and passed it to
# zonal_stats. ShakeMap .flt grids declare nodata = 999.0 (positive), so -999 masked
# nothing and the 999-valued nodata pixels were averaged in as if they were ground
# shaking: one probe returned mean MMI 667.1 (count 6) where the truth is 3.32
# (count 2). All six "disagreements" the first run reported were artifacts of that
# bug, not pipeline defects. The pipeline itself has always been correct --
# 04a_mmi_spatial_join_native.py:180 reads the value off the raster:
#     nodata = float(src.nodata) if src.nodata is not None else 999.0
# This script now does the same, so the comparison tests the pipeline's method
# rather than a strawman.


def raster_nodata(src):
    """Mirror 04a_mmi_spatial_join_native.py:180 exactly."""
    return float(src.nodata) if src.nodata is not None else 999.0


def manual_zonal_mean(geom, src, band):
    """Area-unweighted mean of pixels whose centre falls inside geom.

    Deliberately does not call rasterstats: builds the mask from the raster
    transform directly, so a bug inside rasterstats cannot hide here.
    """
    mask = geometry_mask([geom], out_shape=band.shape, transform=src.transform,
                         invert=True, all_touched=False)
    vals = band[mask]
    vals = vals[np.isfinite(vals)]
    vals = vals[vals != raster_nodata(src)]
    return float(vals.mean()) if vals.size else None


def main():
    if not GPKG.exists():
        sys.exit(f"MISSING: {GPKG} — run Tier-A step A.4 first.")

    print(f"rasterio {rasterio.__version__} | geopandas {gpd.__version__}")
    print(f"Reading {GPKG.name} ...")
    g = gpd.read_file(GPKG, layer=LAYER)
    key = "id_parent_2005" if "id_parent_2005" in g.columns else g.columns[0]
    print(f"  {len(g):,} polygons, key = {key}")
    sidx = g.sindex

    rasters = sorted(SHAKE.glob("*/*/*/mmi_mean.flt"))
    print(f"  {len(rasters):,} ShakeMap rasters on disk")
    rng = np.random.default_rng(SEED)

    rows, checked = [], 0
    picked = 0
    for idx in rng.permutation(len(rasters)):
        if picked >= N_EVENTS:
            break
        p = rasters[idx]
        with rasterio.open(p) as src:
            band = src.read(1).astype("float64")
            from shapely.geometry import box as _box
            cand = g.iloc[list(sidx.query(_box(*src.bounds), predicate="intersects"))]
            if len(cand) < N_VILLAGES:
                continue
            picked += 1
            sample = cand.sample(n=N_VILLAGES, random_state=SEED)
            event_id = p.parent.name

            zs = zonal_stats(sample, str(p), stats=["mean"], nodata=raster_nodata(src))
            for (_, r), z in zip(sample.iterrows(), zs):
                mine = manual_zonal_mean(r.geometry, src, band)
                theirs = z["mean"]
                if mine is None and theirs is None:
                    continue
                diff = (None if (mine is None or theirs is None)
                        else abs(mine - theirs))
                rows.append({"event_id": event_id, "village": r[key],
                             "rasterstats": theirs, "manual": mine, "abs_diff": diff})
                checked += 1
        print(f"  probed event {event_id}  ({picked}/{N_EVENTS})")

    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    print("\n" + "=" * 70)
    print("ZONAL-STATISTICS CROSS-CHECK")
    print("=" * 70)
    print(f"village-event pairs checked : {checked}")
    both = df.dropna(subset=["abs_diff"])
    if len(both):
        print(f"pairs with both methods     : {len(both)}")
        print(f"max  |rasterstats - manual| : {both.abs_diff.max():.10f}")
        print(f"mean |rasterstats - manual| : {both.abs_diff.mean():.10f}")
        bad = both[both.abs_diff > 1e-6]
        print(f"pairs disagreeing > 1e-6    : {len(bad)}")
        if len(bad):
            print("  DISAGREEMENTS (first 10):")
            print(bad.head(10).to_string(index=False))
    only_one = df[df.abs_diff.isna()]
    if len(only_one):
        print(f"pairs where exactly one method returned a value: {len(only_one)}")

    # ---- event-level CSV: rebuild vs baseline -------------------------------
    print("\n" + "=" * 70)
    print("EVENT-LEVEL CSV: rebuild vs baseline")
    print("=" * 70)
    if not EV_NEW.exists():
        print(f"  NEW MISSING: {EV_NEW}")
        return
    new = pd.read_csv(EV_NEW)
    print(f"  new : {len(new):,} rows, {new.shape[1]} cols")
    if not EV_OLD.exists():
        print(f"  OLD MISSING: {EV_OLD} — no comparison possible")
        return
    old = pd.read_csv(EV_OLD)
    print(f"  old : {len(old):,} rows, {old.shape[1]} cols")
    print(f"  row delta : {len(new) - len(old):+,}")

    for c in ("event_id", "eventid", "id"):
        if c in new.columns and c in old.columns:
            ne, oe = new[c].nunique(), old[c].nunique()
            print(f"  unique {c}: new={ne:,} old={oe:,} delta={ne - oe:+,}")
            break
    for c in ("mmi_mean", "mmi"):
        if c in new.columns and c in old.columns:
            print(f"  mean {c}: new={new[c].mean():.6f} old={old[c].mean():.6f} "
                  f"delta={new[c].mean() - old[c].mean():+.6f}")
            break

    skipped = ROOT / "3. temp/mmi_skipped_no_raster_b2005.csv"
    if skipped.exists():
        sk = pd.read_csv(skipped)
        print(f"\n  events skipped for missing raster: {len(sk):,}")
        if len(sk):
            print(sk.head(10).to_string(index=False))

    print(f"\nWritten to: {OUT}")


if __name__ == "__main__":
    main()
