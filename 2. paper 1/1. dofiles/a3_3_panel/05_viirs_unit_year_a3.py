"""05_viirs_unit_year_a3.py (2026-10-03)
Annual VIIRS night lights per a3 unit polygon, 2013-2025, for the economic-channel tests (55_*.do).

Source: NOAA/EOG VIIRS VNL annual composites (V21 2013-2021, V22 2022-2025), downloaded via GEE to the BILLY drive,
15 arc-sec (~460 m), bands 1 average, 2 average_masked, 3 median, 4 median_masked (nW/cm2/sr), 5 cf_cvg (cloud-free
observations). average_masked (transient lights and dim background set to zero by NOAA) is the main measure.

Per unit-year: mean radiance over pixels whose centre lies in the polygon (nodata -9999 excluded); units smaller than
one pixel take the pixel at their representative point (npix = 0). lit_share = share of the unit's pixels with
masked radiance > 0. cf_mean = mean cloud-free observation count (low values = thin data, common in Indonesia).

Input : 4. cleandata/peta_satuan_a3.gpkg; /Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/viirs_tahunan/*.tif
Output: 4. cleandata/viirs_unit_year_a3.csv (unit_id2005, year, rad_masked, rad_avg, lit_share, cf_mean, npix)
"""
import glob
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
V_DIR = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/viirs_tahunan")
NODATA = -9999.0
if not V_DIR.exists():
    raise SystemExit(f"ERROR: {V_DIR} not found (drive BILLY not mounted?)")

U = gpd.read_file(PROJECT_ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]]
U = U.to_crs(epsg=4326) if U.crs.to_epsg() != 4326 else U
assert U.unit_id2005.is_unique
log.info(f"unit polygons: {len(U):,}")

files = {int(Path(f).stem.split("_")[-1]): f for f in glob.glob(str(V_DIR / "viirs_tahunan_*.tif"))}
years = sorted(files)
log.info(f"VIIRS years: {years[0]}-{years[-1]} ({len(years)})")

with rasterio.open(files[years[0]]) as r0:
    transform, shape = r0.transform, r0.shape
code = np.arange(1, len(U) + 1, dtype=np.int32)
grid = features.rasterize(zip(U.geometry, code), out_shape=shape, transform=transform, fill=0,
                          dtype="int32", all_touched=False).ravel()
pts = U.geometry.representative_point()
rows, cols = rasterio.transform.rowcol(transform, pts.x.values, pts.y.values)
rows = np.clip(np.asarray(rows), 0, shape[0] - 1)
cols = np.clip(np.asarray(cols), 0, shape[1] - 1)
npix_all = np.bincount(grid, minlength=len(U) + 1)[1:]
log.info(f"units without a pixel centre (representative point used): {(npix_all == 0).sum():,}")


def unit_stats(a: np.ndarray, positive_share: bool = False) -> tuple:
    """Mean (or share > 0) over valid pixels per unit; units without valid pixels use the representative point."""
    flat = a.ravel()
    ok = flat != NODATA
    n = np.bincount(grid[ok], minlength=len(U) + 1)[1:]
    vals = (flat[ok] > 0).astype(np.float64) if positive_share else flat[ok]
    s = np.bincount(grid[ok], weights=vals, minlength=len(U) + 1)[1:]
    pt = a[rows, cols].astype(np.float64)
    pt = np.where(pt == NODATA, np.nan, (pt > 0).astype(np.float64) if positive_share else pt)
    return np.where(n > 0, s / np.maximum(n, 1), pt), n


out = []
for y in years:
    with rasterio.open(files[y]) as r:
        assert r.shape == shape and r.transform == transform, f"grid differs in {y}"
        avg = r.read(1).astype(np.float64)
        msk = r.read(2).astype(np.float64)
        cf = r.read(5).astype(np.float64)
    m_msk, n = unit_stats(msk)
    m_avg, _ = unit_stats(avg)
    lit, _ = unit_stats(msk, positive_share=True)
    cfm, _ = unit_stats(cf)
    out.append(pd.DataFrame({"unit_id2005": U.unit_id2005, "year": y, "rad_masked": m_msk, "rad_avg": m_avg,
                             "lit_share": lit, "cf_mean": cfm, "npix": n}))
    log.info(f"{y}: mean masked {np.nanmean(m_msk):.3f} | units lit {np.nanmean(lit > 0):.1%} | "
             f"mean cloud-free obs {np.nanmean(cfm):.1f} | missing {np.isnan(m_msk).mean():.2%}")

res = pd.concat(out, ignore_index=True)
assert not res.duplicated(["unit_id2005", "year"]).any()
op = PROJECT_ROOT / "4. cleandata" / "viirs_unit_year_a3.csv"
res.to_csv(op, index=False)
log.info(f"saved {op} ({len(res):,} rows, {res.unit_id2005.nunique():,} units)")
