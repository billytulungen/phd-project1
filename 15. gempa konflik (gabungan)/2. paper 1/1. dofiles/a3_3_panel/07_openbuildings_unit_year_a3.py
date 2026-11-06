"""07_openbuildings_unit_year_a3.py (2026-10-04)
Building stock per a3 unit and year, 2016-2023, around the earthquakes downloaded by gis/07a_openbuildings_download.py
(Google Open Buildings 2.5D Temporal, annual snapshots dated 30 June, aggregated to 3 arc-sec). Read by
57_poly_a3_openbuildings.do.

Per unit-year, over pixels whose centre lies in the polygon:
  bcount    sum of buildings (fractional count)
  presence  mean building presence (0-1)
  height    mean building height (m, zero where no building)
  npix      pixels used; nodata_share = share of the unit's pixels without data
Units smaller than a pixel use the pixel at their representative point, with bcount scaled by unit area / pixel area.
Coverage: the temporal product has no buildings in Aceh (boxes b01 Pidie Jaya and b06; zero even in Banda Aceh,
checked 2026-10-04), so those units come out with missing bcount and drop from the estimates.
A unit is assigned to the box that contains its representative point (first box if boxes overlap).

Input : 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta, openbuildings_boxes_a3.csv;
        .../satelit/gee/openbuildings_temporal_events/ob_<box>_<year>.tif (drive BILLY)
Output: 4. cleandata/openbuildings_unit_year_a3.csv
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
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
OB = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/openbuildings_temporal_events")
if not OB.exists():
    raise SystemExit(f"ERROR: {OB} not found (drive BILLY not mounted?)")
NODATA = -9999.0
YEARS = range(2016, 2024)

B = pd.read_csv(ROOT / "4. cleandata" / "openbuildings_boxes_a3.csv")
panel = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
U = U[U.unit_id2005.isin(panel)].reset_index(drop=True)
rp = U.geometry.representative_point()
U["box"] = None
for r in B.itertuples():
    inside = U.box.isna() & rp.x.between(r.xmin, r.xmax) & rp.y.between(r.ymin, r.ymax)
    U.loc[inside, "box"] = r.box
U = U[U.box.notna()].reset_index(drop=True)
log.info(f"panel units inside the {len(B)} boxes: {len(U):,} {U.box.value_counts().sort_index().to_dict()}")
area_m2 = U.to_crs(6933).area.values          # equal-area projection for the sub-pixel scaling

out = []
for r in B.itertuples():
    S = U[U.box == r.box]
    idx = S.index.values
    files = {y: OB / f"ob_{r.box}_{y}.tif" for y in YEARS}
    missing = [y for y, f in files.items() if not f.exists()]
    assert not missing, f"{r.box}: missing years {missing}"
    with rasterio.open(files[2016]) as r0:
        tr, shape = r0.transform, r0.shape
        px_m2 = None
    code = np.arange(1, len(S) + 1, dtype=np.int32)
    grid = features.rasterize(zip(S.geometry, code), out_shape=shape, transform=tr, fill=0, dtype="int32").ravel()
    nall = np.bincount(grid, minlength=len(S) + 1)[1:]
    pts = S.geometry.representative_point()
    rr, cc = rasterio.transform.rowcol(tr, pts.x.values, pts.y.values)
    rr = np.clip(np.asarray(rr), 0, shape[0] - 1); cc = np.clip(np.asarray(cc), 0, shape[1] - 1)
    # pixel area (m2) at each representative point, for scaling sub-pixel units
    lat = np.radians(pts.y.values)
    px_area = (tr.a * 111320.0) * (abs(tr.e) * 111320.0 * np.cos(lat))
    for y in YEARS:
        with rasterio.open(files[y]) as src:
            assert src.transform == tr and src.shape == shape, f"{r.box} {y}: grid differs"
            a = src.read().astype(np.float64)       # bands: bcount, presence, height
        ok = a[0].ravel() != NODATA
        n = np.bincount(grid[ok], minlength=len(S) + 1)[1:]
        stats = {}
        for b, name in enumerate(["bcount", "presence", "height"]):
            s = np.bincount(grid[ok], weights=a[b].ravel()[ok], minlength=len(S) + 1)[1:]
            pt = a[b, rr, cc]; pt = np.where(pt == NODATA, np.nan, pt)
            if name == "bcount":
                stats[name] = np.where(n > 0, s, pt * np.minimum(area_m2[idx] / px_area, 1.0))
            else:
                stats[name] = np.where(n > 0, s / np.maximum(n, 1), pt)
        out.append(pd.DataFrame({"box": r.box, "unit_id2005": S.unit_id2005.values, "year": y, **stats, "npix": n,
                                 "nodata_share": np.where(nall > 0, 1 - n / np.maximum(nall, 1), np.nan)}))
    log.info(f"{r.box}: {len(S):,} units, {len(YEARS)} years")

res = pd.concat(out, ignore_index=True)
assert not res.duplicated(["unit_id2005", "year"]).any()
op = ROOT / "4. cleandata" / "openbuildings_unit_year_a3.csv"
res.to_csv(op, index=False)
log.info(f"saved {op}: {len(res):,} rows, {res.unit_id2005.nunique():,} units; missing bcount {res.bcount.isna().mean():.2%}; "
    f"unit-years with any nodata pixel {(res.nodata_share > 0).mean():.2%}")
log.info("total buildings by year: " + str(res.groupby("year").bcount.sum().round(-3).astype(int).to_dict()))
