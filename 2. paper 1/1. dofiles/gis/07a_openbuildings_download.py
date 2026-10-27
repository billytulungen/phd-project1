"""07a_openbuildings_download.py (2026-10-04)
Downloads Google Open Buildings 2.5D Temporal (GOOGLE/Research/open-buildings-temporal/v1; annual snapshots dated
30 June, 2016-2023, 0.5 m native) aggregated to a 3 arc-sec grid (~92 m) around every earthquake in the window that
shook at least MIN_TREATED main-panel units to MMI >= VI. Read by a3_3_panel/07_openbuildings_unit_year_a3.py.

Bands written per pixel (float32, nodata -9999):
  bcount    building count = mean building_fractional_count over the 0.5 m pixels x pixel area / 0.25 m2
  presence  mean building_presence (model confidence that a 0.5 m pixel is building)
  height    mean building_height (m; zero where no building, so it scales with built volume)
Aggregation: the 16 m mean pyramid level averaged to 3". Check (Mataram, 1.1 x 1.1 km, 2018): 3,976 buildings vs
4,047 summed at 0.5 m (-1.8%, partly box-edge alignment).

Data acquisition step, not run by the master: it needs Earth Engine credentials and the satellite venv
(/Volumes/BILLY/PhD-Archive/0. dataset/satelit/_venv, which has `ee` and geopandas). Only rasters are downloaded;
nothing is uploaded. Existing tiles and files are skipped, so the script can be rerun after an interruption.

Input : 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta, mmi_event_native_a3.csv
Output: .../satelit/gee/openbuildings_temporal_events/ob_<box>_<year>.tif
        4. cleandata/openbuildings_boxes_a3.csv (box, events, bounds)
"""
import math
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/openbuildings_temporal_events")
if not OUT.parent.exists():
    raise SystemExit(f"ERROR: {OUT.parent} not found (drive BILLY not mounted?)")
OUT.mkdir(exist_ok=True)
PROJECT = "phd-project-461911"
COLL = "GOOGLE/Research/open-buildings-temporal/v1"
YEARS = range(2016, 2024)
WIN0, WIN1 = "2016-07-01", "2023-06-30"     # events with at least one snapshot before and one after
MIN_TREATED, MARGIN = 20, 0.5
RES = 1 / 1200                               # 3 arc-sec
NODATA = -9999.0


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---- event boxes ----------------------------------------------------------------------
panel = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
E = pd.read_csv(ROOT / "4. cleandata" / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
E["unit_id2005"] = E.unit_id2005.str.zfill(10)
E["d"] = pd.to_datetime(E.event_date)
S = E[(E.mmi_mean_event >= 6) & E.unit_id2005.isin(panel) & (E.d >= WIN0) & (E.d <= WIN1)]
n = S.groupby("event_id").unit_id2005.nunique()
big = n[n >= MIN_TREATED].index
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
boxes = []
for ev in big:
    b = U[U.unit_id2005.isin(set(S[S.event_id == ev].unit_id2005))].total_bounds
    boxes.append([{ev}, b[0] - MARGIN, b[1] - MARGIN, b[2] + MARGIN, b[3] + MARGIN])
merged = True                                 # merge overlapping boxes (aftershock sequences, nearby events)
while merged:
    merged = False
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, c = boxes[i], boxes[j]
            if a[1] <= c[3] and c[1] <= a[3] and a[2] <= c[4] and c[2] <= a[4]:
                boxes[i] = [a[0] | c[0], min(a[1], c[1]), min(a[2], c[2]), max(a[3], c[3]), max(a[4], c[4])]
                del boxes[j]
                merged = True
                break
        if merged:
            break
rows = []
for k, (evs, x0, y0, x1, y1) in enumerate(sorted(boxes, key=lambda b: S[S.event_id.isin(b[0])].d.min())):
    # snap to the 3" grid so every year lines up
    x0, y1 = math.floor(x0 / RES) * RES, math.ceil(y1 / RES) * RES
    x1, y0 = math.ceil(x1 / RES) * RES, math.floor(y0 / RES) * RES
    rows.append({"box": f"b{k + 1:02d}", "events": ";".join(sorted(evs)), "xmin": x0, "ymin": y0, "xmax": x1, "ymax": y1})
B = pd.DataFrame(rows)
B.to_csv(ROOT / "4. cleandata" / "openbuildings_boxes_a3.csv", index=False)
log(f"{len(big)} events with >= {MIN_TREATED} treated units -> {len(B)} boxes")
for r in B.itertuples():
    log(f"  {r.box}: {r.events}  [{r.xmin:.2f}, {r.ymin:.2f}, {r.xmax:.2f}, {r.ymax:.2f}]")

# ---- download -------------------------------------------------------------------------
ee.Initialize(project=PROJECT, opt_url="https://earthengine-highvolume.googleapis.com")
proj = ee.Projection("EPSG:4326").scale(RES, RES)


def year_image(y: int, region: ee.Geometry) -> ee.Image:
    c = ee.ImageCollection(COLL).filterDate(f"{y}-01-01", f"{y + 1}-01-01").filterBounds(region)
    native = c.first().projection()
    img = c.mosaic().setDefaultProjection(native)
    # Read the mean-reduced 16 m pyramid level, then average to 3". Reducing from 0.5 m directly exceeds GEE
    # memory and output limits; 8 m and 16 m levels give identical totals on a test tile.
    m = img.reproject(native.atScale(16)).reduceResolution(ee.Reducer.mean(), maxPixels=1024).reproject(proj)
    cnt = m.select("building_fractional_count").multiply(ee.Image.pixelArea()).divide(0.25).rename("bcount")
    out = ee.Image.cat([cnt, m.select("building_presence").rename("presence"), m.select("building_height").rename("height")])
    return out.unmask(NODATA, False).toFloat()


def fetch(img, x0, y1, nx, ny, path):
    req = {"expression": img, "fileFormat": "GEO_TIFF",
           "grid": {"dimensions": {"width": nx, "height": ny},
                    "affineTransform": {"scaleX": RES, "shearX": 0, "translateX": x0,
                                        "shearY": 0, "scaleY": -RES, "translateY": y1},
                    "crsCode": "EPSG:4326"}}
    for k in range(8):
        try:
            data = ee.data.computePixels(req)
            with open(path + ".part", "wb") as f:
                f.write(data)
            # a truncated or non-TIFF response leaves a hole in the mosaic: validate before accepting
            if subprocess.run(["gdalinfo", path + ".part"], capture_output=True).returncode != 0:
                raise RuntimeError("invalid GeoTIFF returned")
            os.replace(path + ".part", path)
            return
        except Exception as e:  # transient API errors: back off and retry
            log("retry", k + 1, os.path.basename(path), str(e)[:150])
            time.sleep(min(300, 10 * 2**k))
    raise RuntimeError(f"failed after 8 attempts: {path}")


# GEE caps a request at 2^31 source pixels: 200 x 3" = 0.167 deg = ~37,000 pixels of 0.5 m per side (1.4e9)
side = 200
sidx, ugeom = U.sindex, U.geometry.values


def on_land(x0: float, y1: float, x1: float, y0: float) -> bool:
    """True if the tile touches any unit polygon (skips open sea)."""
    from shapely.geometry import box
    b = box(x0, y0, x1, y1)
    return any(ugeom[i].intersects(b) for i in sidx.query(b))

with ThreadPoolExecutor(8) as pool:
    for r in B.itertuples():
        region = ee.Geometry.Rectangle([r.xmin, r.ymin, r.xmax, r.ymax])
        nx_all, ny_all = round((r.xmax - r.xmin) / RES), round((r.ymax - r.ymin) / RES)
        for y in YEARS:
            out = OUT / f"ob_{r.box}_{y}.tif"
            if out.exists():
                continue
            img = year_image(y, region)
            tdir = OUT / f"_tiles_{r.box}_{y}"
            tdir.mkdir(exist_ok=True)
            jobs = []
            for i in range(0, ny_all, side):
                for j in range(0, nx_all, side):
                    t = tdir / f"{i:06d}_{j:06d}.tif"
                    tx0, ty1 = r.xmin + j * RES, r.ymax - i * RES
                    if not on_land(tx0, ty1, tx0 + min(side, nx_all - j) * RES, ty1 - min(side, ny_all - i) * RES):
                        continue
                    if not t.exists():
                        jobs.append(pool.submit(fetch, img, r.xmin + j * RES, r.ymax - i * RES,
                                                min(side, nx_all - j), min(side, ny_all - i), str(t)))
            for job in as_completed(jobs):
                job.result()
            tiles = sorted(str(p) for p in tdir.glob("*.tif"))
            vrt = str(tdir / "all.vrt")
            subprocess.run(["gdalbuildvrt", "-q", "-srcnodata", str(NODATA), "-vrtnodata", str(NODATA),
                            "-te", str(r.xmin), str(r.ymin), str(r.xmin + nx_all * RES), str(r.ymax), vrt] + tiles, check=True)
            subprocess.run(["gdal_translate", "-q", "-a_nodata", str(NODATA), "-co", "COMPRESS=DEFLATE", "-co", "PREDICTOR=3",
                            "-co", "TILED=YES", vrt, str(out) + ".part.tif"], check=True)
            os.replace(str(out) + ".part.tif", out)
            shutil.rmtree(tdir)
            log(f"done {out.name} ({nx_all} x {ny_all})")
log("all boxes downloaded")
sys.exit(0)
