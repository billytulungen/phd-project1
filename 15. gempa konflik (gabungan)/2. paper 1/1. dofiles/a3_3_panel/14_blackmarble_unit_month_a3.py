"""14_blackmarble_unit_month_a3.py (2026-10-05)
Monthly night lights for EVERY main-panel unit, Jan 2012 - Aug 2026, so the monthly test uses the same exposure as
the main design (first MMI >= VI event on the unit polygon) instead of event-by-event boxes (64_*.do).
Source: NASA Black Marble VNP46A2 monthly mean of Gap_Filled_DNB_BRDF_Corrected_NTL (nW/cm2/sr), 15", nodata -9999.
Unit-month value = mean over pixels whose centre lies in the polygon; units smaller than a pixel use the pixel at the
representative point (npix = 0). Reads retry on the transient I/O errors of the BILLY drive.

Input : 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta; .../satelit/gee/blackmarble_bulanan/*.tif
Output: 4. cleandata/blackmarble_unit_month_a3.dta (unit_id2005, ym = months since Jan 1960, rad float, npix)
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
BM = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/blackmarble_bulanan")
if not BM.exists():
    raise SystemExit(f"ERROR: {BM} not found (drive BILLY not mounted?)")
NODATA = -9999.0

panel = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
U = U[U.unit_id2005.isin(panel)].reset_index(drop=True)
log.info(f"panel units with polygon: {len(U):,}")
files = sorted(BM.glob("blackmarble_bulanan_*.tif"))
months = [(int(f.stem.split("_")[-2]), int(f.stem.split("_")[-1])) for f in files]
log.info(f"months: {months[0]} - {months[-1]} ({len(files)})")


def read(f: Path) -> np.ndarray:
    for i in range(6):
        try:
            with rasterio.open(f) as r:
                return r.read(1)
        except rasterio.errors.RasterioIOError:
            if i == 5:
                raise
            time.sleep(10 * (i + 1))


with rasterio.open(files[0]) as r0:
    tr, shape = r0.transform, r0.shape
grid = features.rasterize(zip(U.geometry, np.arange(1, len(U) + 1, dtype=np.int32)), out_shape=shape, transform=tr,
                          fill=0, dtype="int32").ravel()
pts = U.geometry.representative_point()
rr, cc = rasterio.transform.rowcol(tr, pts.x.values, pts.y.values)
rr = np.clip(np.asarray(rr), 0, shape[0] - 1); cc = np.clip(np.asarray(cc), 0, shape[1] - 1)
inside = grid > 0
g_in = grid[inside] - 1

out = []
for k, (f, (y, m)) in enumerate(zip(files, months)):
    a = read(f)
    flat = a.ravel()[inside].astype(np.float64)
    ok = flat != NODATA
    n = np.bincount(g_in[ok], minlength=len(U))
    s = np.bincount(g_in[ok], weights=flat[ok], minlength=len(U))
    pt = a[rr, cc].astype(np.float64)
    pt = np.where(pt == NODATA, np.nan, pt)
    out.append(pd.DataFrame({"unit_id2005": U.unit_id2005.values, "ym": (y - 1960) * 12 + m - 1,
                             "rad": np.where(n > 0, s / np.maximum(n, 1), pt).astype(np.float32),
                             "npix": n.astype(np.int32)}))
    if k % 24 == 0:
        log.info(f"  {y}-{m:02d}: mean {np.nanmean(out[-1].rad):.3f}, missing {out[-1].rad.isna().mean():.2%}")
res = pd.concat(out, ignore_index=True)
assert not res.duplicated(["unit_id2005", "ym"]).any()
op = ROOT / "4. cleandata" / "blackmarble_unit_month_a3.dta"
res.to_stata(op, write_index=False, version=118)
log.info(f"saved {op}: {len(res):,} unit-months, {res.unit_id2005.nunique():,} units; missing rad {res.rad.isna().mean():.2%}")
