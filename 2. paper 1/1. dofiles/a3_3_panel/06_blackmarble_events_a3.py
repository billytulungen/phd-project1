"""06_blackmarble_events_a3.py (2026-10-04)
Monthly night lights around every large earthquake of 2014-2023 (list in EVENTS)
for month-by-month drop and recovery (read by 56_poly_a3_blackmarble.do).

Source: NASA Black Marble VNP46A2 monthly mean of Gap_Filled_DNB_BRDF_Corrected_NTL (nW/cm2/sr), Jan 2012 - Aug 2026,
15 arc-sec, same grid as the VIIRS annual files.

Units: main-panel units (panel_poly2005_a3.dta). Treated = MMI >= 6 in the event (04a_mmi_unitpoly_a3 output).
Controls = units inside the treated units' bounding box plus a 1-degree margin whose MMI in the event is below 5
(or not in the footprint) and that have no MMI >= 6 event of any kind from 24 months before to 36 months after.
Window: 24 months before to 36 months after the event month. Unit-month value = mean over pixels whose centre lies in
the polygon; units smaller than a pixel use the representative point (npix = 0).

Input : 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta, mmi_event_native_a3.csv; Black Marble monthly tifs
Output: 4. cleandata/blackmarble_event_unit_month_a3.csv (event, unit_id2005, ym, rel, rad, npix, treated, mmi)
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features, windows

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
BM = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/blackmarble_bulanan")
if not BM.exists():
    raise SystemExit(f"ERROR: {BM} not found (drive BILLY not mounted?)")
NODATA = -9999.0
# Every earthquake from 2014 that shook >= 20 main-panel units at MMI >= VI and has 24 months of Black Marble before
# and 36 after (Jan 2012 - Aug 2026). Same-sequence events are left out (Lombok 19 Aug 2018 after 5 Aug; the second
# Palu event of 28 Sep 2018), so a village is not counted twice for one shock. Extended from three events on 2026-10-05.
EVENTS = {"talaud16": "us10004dj5", "pidiejaya": "us10007ghm", "tasik17": "us2000c4v8", "lombok": "us1000g3ub",
          "palu": "us1000h3p4", "ambon": "us70005lfd", "pulau20": "us70006vkq", "tapanuli": "us6000ipri",
          "cianjur": "us7000ir9t", "maluku23": "us7000j36j"}
PRE, POST, MARGIN = 24, 36, 1.0

panel_units = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(epsg=4326)
U = U[U.unit_id2005.isin(panel_units)].reset_index(drop=True)
E = pd.read_csv(ROOT / "4. cleandata" / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
E["unit_id2005"] = E.unit_id2005.str.zfill(10)
E["d"] = pd.to_datetime(E.event_date)
strong = E[E.mmi_mean_event >= 6]
log.info(f"panel units with polygon: {len(U):,}")


def ym_add(p: pd.Period, k: int) -> pd.Period:
    return p + k


out = []
for name, ev in EVENTS.items():
    e = E[E.event_id == ev]
    d0 = e.d.iloc[0]
    p0 = pd.Period(d0, "M")
    mmi = dict(zip(e.unit_id2005, e.mmi_mean_event))
    treated = set(e[e.mmi_mean_event >= 6].unit_id2005) & panel_units
    # treated units already hit by another strong event in the 24 months before are left out (contaminated pre-period)
    prior = set(strong[(strong.d >= d0 - pd.DateOffset(months=PRE)) & (strong.d < d0) & (strong.event_id != ev)].unit_id2005)
    log.info(f"{name}: treated {len(treated):,}, of which hit by another strong event in the pre-window (dropped): "
             f"{len(treated & prior):,}")
    treated -= prior
    T = U[U.unit_id2005.isin(treated)]
    minx, miny, maxx, maxy = T.total_bounds
    box = (minx - MARGIN, miny - MARGIN, maxx + MARGIN, maxy + MARGIN)
    lo, hi = d0 - pd.DateOffset(months=PRE), d0 + pd.DateOffset(months=POST)
    hit = set(strong[(strong.d >= lo) & (strong.d <= hi)].unit_id2005)
    inbox = U.cx[box[0]:box[2], box[1]:box[3]]
    ctrl = inbox[~inbox.unit_id2005.isin(hit) & inbox.unit_id2005.map(lambda u: mmi.get(u, 0) < 5)]
    S = pd.concat([T.assign(treated=1), ctrl.assign(treated=0)], ignore_index=True)
    log.info(f"{name} ({ev}, {d0.date()}): treated {len(T):,}, controls {len(ctrl):,}, box {np.round(box, 2)}")

    months = [ym_add(p0, k) for k in range(-PRE, POST + 1)]
    files = {m: BM / f"blackmarble_bulanan_{m.year}_{m.month:02d}.tif" for m in months}
    missing = [m for m, f in files.items() if not f.exists()]
    assert not missing, f"missing Black Marble months: {missing}"
    with rasterio.open(files[months[0]]) as r0:
        win = windows.from_bounds(*box, transform=r0.transform).round_offsets().round_lengths()
        wt = r0.window_transform(win)
        shape = (int(win.height), int(win.width))
    code = np.arange(1, len(S) + 1, dtype=np.int32)
    grid = features.rasterize(zip(S.geometry, code), out_shape=shape, transform=wt, fill=0, dtype="int32").ravel()
    pts = S.geometry.representative_point()
    rr, cc = rasterio.transform.rowcol(wt, pts.x.values, pts.y.values)
    rr = np.clip(np.asarray(rr), 0, shape[0] - 1); cc = np.clip(np.asarray(cc), 0, shape[1] - 1)
    for k, m in zip(range(-PRE, POST + 1), months):
        for attempt in range(6):          # the BILLY drive throws transient read errors
            try:
                with rasterio.open(files[m]) as r:
                    # boundless: event boxes can extend past the raster edge (Pidie Jaya reaches 6.5 N)
                    a = r.read(1, window=win, boundless=True, fill_value=NODATA).astype(np.float64)
                break
            except rasterio.errors.RasterioIOError:
                if attempt == 5:
                    raise
                time.sleep(10 * (attempt + 1))
        flat = a.ravel(); ok = flat != NODATA
        n = np.bincount(grid[ok], minlength=len(S) + 1)[1:]
        s = np.bincount(grid[ok], weights=flat[ok], minlength=len(S) + 1)[1:]
        pt = a[rr, cc]; pt = np.where(pt == NODATA, np.nan, pt)
        out.append(pd.DataFrame({"event": name, "unit_id2005": S.unit_id2005, "ym": str(m), "rel": k,
                                 "rad": np.where(n > 0, s / np.maximum(n, 1), pt), "npix": n,
                                 "treated": S.treated, "mmi": S.unit_id2005.map(lambda u: mmi.get(u, 0.0))}))
    log.info(f"{name}: {len(months)} months done")

res = pd.concat(out, ignore_index=True)
assert not res.duplicated(["event", "unit_id2005", "ym"]).any()
op = ROOT / "4. cleandata" / "blackmarble_event_unit_month_a3.csv"
res.to_csv(op, index=False)
log.info(f"saved {op}: {len(res):,} rows; missing rad {res.rad.isna().mean():.2%}")
for name in EVENTS:
    d = res[res.event == name]
    g = d.groupby(["treated", "rel"]).rad.mean().unstack(0)
    log.info(f"{name}: mean rad treated/control at rel -1 {g.loc[-1].round(3).to_dict()}, rel 0 {g.loc[0].round(3).to_dict()}, "
             f"rel 1 {g.loc[1].round(3).to_dict()}, rel 12 {g.loc[12].round(3).to_dict()}")
