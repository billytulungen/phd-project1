"""
26_chirps_unit_month_a3.py
--------------------------
Monthly CHIRPS precipitation (mm) for every main-panel unit, Jan 1981 to Jun 2025.

Input:  4. cleandata/peta_satuan_a3.gpkg, 4. cleandata/panel_poly2005_a3.dta,
        00. input/chirps_monthly/chirps-v2.0.YYYY.MM.tif (from gis/07g_chirps_monthly_cog.py)
Output: 4. cleandata/chirps_unit_month_a3.parquet (unit_id2005, ym = months since Jan 1960, prcp float32, npix int16)
        4. cleandata/chirps_unit_fallback_a3.csv (units assigned the nearest land cell, with distance in km)

Notes:
  - Same zonal rule as 14_blackmarble_unit_month_a3.py: mean over 0.05-degree cells whose centre lies in the polygon;
    a unit with no cell centre takes the cell at its representative point (npix = 0). CHIRPS cells are about 30 km2,
    so many small villages use the point cell; the share is logged.
  - Fails if any unit-month is missing (sea cell at the representative point with no land cell inside).
"""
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
CD = PROJECT_ROOT / "4. cleandata"
SRC = PROJECT_ROOT / "00. input" / "chirps_monthly"
NODATA = -9999.0

panel = set(pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]]
assert U.crs is not None
U = U.to_crs(4326)
U = U[U.unit_id2005.isin(panel)].reset_index(drop=True)
assert len(U) == len(panel), f"units with polygon {len(U):,} != panel units {len(panel):,}"
log.info(f"panel units with polygon: {len(U):,}")

files = sorted(SRC.glob("chirps-v2.0.*.tif"))
months = [(int(f.stem.split(".")[-2]), int(f.stem.split(".")[-1])) for f in files]
assert len(files) == 534 and months[0] == (1981, 1) and months[-1] == (2025, 6), f"unexpected file set: {len(files)}"

with rasterio.open(files[0]) as r0:
    tr, shape = r0.transform, r0.shape
    assert r0.crs.to_epsg() == 4326
grid = features.rasterize(zip(U.geometry, np.arange(1, len(U) + 1, dtype=np.int32)), out_shape=shape, transform=tr,
                          fill=0, dtype="int32").ravel()
pts = U.geometry.representative_point()
rr, cc = rasterio.transform.rowcol(tr, pts.x.values, pts.y.values)
rr = np.clip(np.asarray(rr), 0, shape[0] - 1)
cc = np.clip(np.asarray(cc), 0, shape[1] - 1)
inside = grid > 0
g_in = grid[inside] - 1

# Small-island units whose point cell is sea (CHIRPS masks the ocean): use the nearest land cell, and log the distance.
with rasterio.open(files[0]) as r0:
    land = r0.read(1) != NODATA
lr, lc = np.nonzero(land)
sea_pt = np.nonzero(~land[rr, cc] & (np.bincount(g_in, minlength=len(U)) == 0))[0]
moved = []
for i in sea_pt:
    d2 = (lr - rr[i]) ** 2 + (lc - cc[i]) ** 2
    j = int(np.argmin(d2))
    moved.append((U.unit_id2005[i], round(float(np.sqrt(d2[j])) * 5.5, 1)))
    rr[i], cc[i] = lr[j], lc[j]
log.info(f"units with no land cell inside and a sea point cell, moved to the nearest land cell: {len(moved)}; "
         f"distance km (approx.): {sorted(moved, key=lambda t: -t[1])}")
assert len(moved) < 50, "too many units without a land cell"
pd.DataFrame(moved, columns=["unit_id2005", "km_to_land_cell"]).to_csv(CD / "chirps_unit_fallback_a3.csv", index=False)

out = []
for k, (f, (y, m)) in enumerate(zip(files, months)):
    with rasterio.open(f) as r:
        assert r.transform == tr and r.shape == shape, f"{f.name}: grid differs from the first file"
        a = r.read(1)
    flat = a.ravel()[inside].astype(np.float64)
    ok = flat != NODATA
    n = np.bincount(g_in[ok], minlength=len(U))
    s = np.bincount(g_in[ok], weights=flat[ok], minlength=len(U))
    pt = a[rr, cc].astype(np.float64)
    pt = np.where(pt == NODATA, np.nan, pt)
    out.append(pd.DataFrame({"unit_id2005": U.unit_id2005.values, "ym": np.int16((y - 1960) * 12 + m - 1),
                             "prcp": np.where(n > 0, s / np.maximum(n, 1), pt).astype(np.float32),
                             "npix": n.astype(np.int16)}))
    if k % 60 == 0:
        log.info(f"  {y}-{m:02d}: mean {np.nanmean(out[-1].prcp):.1f} mm, missing {out[-1].prcp.isna().mean():.3%}")

res = pd.concat(out, ignore_index=True)
assert not res.duplicated(["unit_id2005", "ym"]).any()
miss = res.prcp.isna()
if miss.any():
    bad = res.loc[miss, "unit_id2005"].unique()
    raise SystemExit(f"ERROR: {miss.sum():,} unit-months missing for {len(bad):,} units, e.g. {list(bad[:5])}")
log.info(f"units using the representative-point cell (npix = 0): {(res[res.ym == res.ym.min()].npix == 0).mean():.1%}")
res["unit_id2005"] = res.unit_id2005.astype("category")
op = CD / "chirps_unit_month_a3.parquet"
res.to_parquet(op, index=False)
assert op.exists()
log.info(f"saved {op}: {len(res):,} unit-months, {res.unit_id2005.nunique():,} units, {res.ym.nunique()} months, "
         f"{op.stat().st_size / 1e6:.1f} MB")
