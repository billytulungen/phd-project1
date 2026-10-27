"""08_raster_unit_year_a3.py (2026-10-04)
Annual satellite measures per a3 unit for the mechanism tests in 58_poly_a3_mech_satellite.do, covering the
earthquakes before the VIIRS era as well:
  ntl_long   Chen et al. NPP-VIIRS-like night lights, mean radiance, 2000-2024, 15"   (income / activity)
  ndvi_mean  MODIS MOD13Q1 annual mean NDVI (QA <= 1), 2000-2025, 7.5"            (agricultural output)
  ndvi_max   MODIS annual maximum NDVI, same source                                 (peak-season vegetation)
  pop_wp     WorldPop 100 m unconstrained population, sum, 2000-2020, 3"          (population / displacement)
Means are over pixels whose centre lies in the polygon (nodata excluded); pop_wp is a sum. Units smaller than a
pixel use the pixel at their representative point (pop_wp scaled by unit area / pixel area). Rasters are read in
row blocks so the 3" grid fits in memory; each pixel centre belongs to exactly one block.
WorldPop is a dasymetric model that uses built-up and night-light covariates, so it is not observed migration.

Input : 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta; rasters under .../satelit/gee (drive BILLY)
Output: 4. cleandata/raster_unit_year_a3.csv (unit_id2005, year, ntl_long, ndvi_mean, ndvi_max, pop_wp)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features, windows

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
G = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee")
if not G.exists():
    raise SystemExit(f"ERROR: {G} not found (drive BILLY not mounted?)")
NODATA = -9999.0
BLOCK = 1200                                  # rows per block
# name: (folder, [(band, output column, scale)], statistic)
SETS = {
    "longntl_tahunan": [(1, "ntl_long", 1.0)],
    "modis_ndvi_tahunan": [(1, "ndvi_mean", 1e-4), (3, "ndvi_max", 1e-4)],
    "worldpop": [(1, "pop_wp", 1.0)],
}
SUM = {"pop_wp"}

panel = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
U = U[U.unit_id2005.isin(panel)].reset_index(drop=True)
assert U.unit_id2005.is_unique
area_m2 = U.to_crs(6933).area.values
rp = U.geometry.representative_point()
log.info(f"panel units with polygon: {len(U):,}")

res = None
for folder, bands in SETS.items():
    files = {int(Path(f).stem.split("_")[-1]): f for f in glob.glob(str(G / folder / f"{folder}_*.tif"))}
    years = sorted(files)
    with rasterio.open(files[years[0]]) as r0:
        tr, (H, W) = r0.transform, r0.shape
    rr, cc = rasterio.transform.rowcol(tr, rp.x.values, rp.y.values)
    rr = np.clip(np.asarray(rr), 0, H - 1); cc = np.clip(np.asarray(cc), 0, W - 1)
    px_area = (tr.a * 111320.0) * (abs(tr.e) * 111320.0 * np.cos(np.radians(rp.y.values)))
    sidx = U.sindex
    log.info(f"{folder}: {years[0]}-{years[-1]} ({len(years)} years), grid {W} x {H}")
    acc = {(y, col): [np.zeros(len(U)), np.zeros(len(U))] for y in years for _, col, _ in bands}
    pt = {(y, col): np.full(len(U), np.nan) for y in years for _, col, _ in bands}
    for r0_ in range(0, H, BLOCK):
        win = windows.Window(0, r0_, W, min(BLOCK, H - r0_))
        wtr = windows.transform(win, tr)
        x0, y1 = wtr.c, wtr.f
        y0 = y1 + wtr.e * win.height
        cand = sidx.query(gpd.GeoSeries.from_xy([x0, x0 + wtr.a * W], [y0, y1]).union_all().envelope)
        prow = (rr >= r0_) & (rr < r0_ + win.height)
        if len(cand) == 0 and not prow.any():
            continue
        if len(cand):
            grid = features.rasterize(zip(U.geometry.values[cand], cand + 1), out_shape=(int(win.height), W),
                                      transform=wtr, fill=0, dtype="int32").ravel()
        for y in years:
            with rasterio.open(files[y]) as src:
                assert src.transform == tr, f"{folder} {y}: grid differs"
                for b, col, sc in bands:
                    a = src.read(b, window=win).astype(np.float64)
                    if len(cand):
                        flat = a.ravel(); ok = (flat != NODATA) & (grid > 0)
                        g = grid[ok] - 1
                        acc[(y, col)][0] += np.bincount(g, weights=flat[ok] * sc, minlength=len(U))
                        acc[(y, col)][1] += np.bincount(g, minlength=len(U))
                    if prow.any():
                        v = a[rr[prow] - r0_, cc[prow]]
                        pt[(y, col)][prow] = np.where(v == NODATA, np.nan, v * sc)
        if (r0_ // BLOCK) % 5 == 0:
            log.info(f"  {folder}: rows {r0_:,}/{H:,}")
    frames = []
    for y in years:
        d = {"unit_id2005": U.unit_id2005.values, "year": y}
        for _, col, _ in bands:
            s, n = acc[(y, col)]
            if col in SUM:
                d[col] = np.where(n > 0, s, pt[(y, col)] * np.minimum(area_m2 / px_area, 1.0))
            else:
                d[col] = np.where(n > 0, s / np.maximum(n, 1), pt[(y, col)])
        frames.append(pd.DataFrame(d))
    f = pd.concat(frames, ignore_index=True)
    for _, col, _ in bands:
        log.info(f"  {col}: mean by year " + str(f.groupby("year")[col].mean().round(3).iloc[::4].to_dict())
            + f" | missing {f[col].isna().mean():.2%}")
    res = f if res is None else res.merge(f, on=["unit_id2005", "year"], how="outer")

res = res.sort_values(["unit_id2005", "year"])
assert not res.duplicated(["unit_id2005", "year"]).any()
op = ROOT / "4. cleandata" / "raster_unit_year_a3.csv"
res.to_csv(op, index=False)
log.info(f"saved {op}: {len(res):,} rows, {res.unit_id2005.nunique():,} units, years {res.year.min()}-{res.year.max()}")
