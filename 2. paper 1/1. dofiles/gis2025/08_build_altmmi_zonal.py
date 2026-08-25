#!/usr/bin/env python3
"""
08_build_altmmi_zonal.py
------------------------
ALTERNATIVE MMI EXPOSURE CONSTRUCTIONS (referee item: exposure validation).
Re-runs zonal statistics on every event ShakeMap raster, computing per
village x event:

  mmi_mean_e  area-weighted pixel mean   (reproduces the main construction)
  mmi_max_e   pixel max within boundary
  mmi_med_e   pixel median within boundary
  mmi_cent_e  raster value sampled at the village representative point

Also exports village areas (km2, cylindrical-equal-area) for the
"drop largest villages" robustness.

Then builds window-aligned absorbing first-exposure cohorts (>=VI) per
construction, using the SAME rule as 08_build_firstexp_windowed_nb2005.do /
08_build_firstexp_loeo_lowint.py: cohort = first PODES wave whose May-1
enumeration is on/after the first qualifying event date.

Input : 4. cleandata/mmi_event_raw.csv       (event list + dates)
        3. temp/peta_desa_2003.gpkg          (2003-parent village polygons)
        ShakeMap rasters {SHAKE}/{decade}an/{year}/{event_id}/mmi_mean.flt
Output: 3. temp/mmi_event_altconstructions.csv  (village x event, 4 stats)
        3. temp/firstexp_altmmi_nb2005.csv      (g_wave_mean/max/med/cent)
        3. temp/village_area_2003.csv           (id_parent_2003, area_km2)
Log   : 2. log/08_build_altmmi_zonal.log
"""
import os
import logging
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
from rasterstats import zonal_stats

warnings.filterwarnings("ignore")

BASE = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SHAKE = Path(os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(BASE / "2. log/08_build_altmmi_zonal.log", mode="w"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)

# ── Event list (from the production event-level file: raster events only) ────
ev = pd.read_csv(BASE / "4. cleandata/mmi_event_raw.csv",
                 usecols=["event_id", "event_date", "event_year", "mmi_source"],
                 dtype={"event_id": str})
ev = ev[ev.mmi_source == "raster"]
events = (ev.drop_duplicates("event_id")[["event_id", "event_date", "event_year"]]
            .reset_index(drop=True))
events["event_date"] = pd.to_datetime(events["event_date"], errors="coerce")
log.info(f"[events] unique raster events: {len(events):,}")

# Indeks sekali di muka, bukan menebak jalur per event.
# CATATAN (2026-08-25): arsip ini menaruh folder tahun 1990-an DI DALAM
# "2000an", jadi menyusun jalur dari dekade ("1990an/1995/<id>") tidak pernah
# cocok dan hanya glob fallback yang menyelamatkannya. Indeks menghapus
# ketergantungan pada tata letak sepenuhnya, dan jauh lebih cepat.
log.info("[index] memindai folder event ber-mmi_mean.flt ...")
_EVENT_DIR = {p.parent.name: p.parent for p in SHAKE.glob("*/*/*/mmi_mean.flt")}
_EVENT_DIR.update({p.parent.name: p.parent for p in SHAKE.glob("*/*/mmi_mean.flt")})
log.info(f"[index] folder event terindeks: {len(_EVENT_DIR):,}")

def find_event_folder(event_id: str, event_year: int):
    return _EVENT_DIR.get(event_id)

# ── Villages: polygons, representative points, areas ─────────────────────────
t0 = time.time()
log.info("[peta] loading peta_desa_2005.gpkg (native 2005 re-anchor) ...")
peta = gpd.read_file(BASE / "3. temp/peta_desa_2005.gpkg")
# native-2005 re-anchor: use id_parent_2005 but keep the legacy column name
# id_parent_2003 so the downstream drop-in panel (whose key holds 2005 codes
# under the legacy name) merges correctly.
idcol = "id_parent_2005" if "id_parent_2005" in peta.columns else (
        "id_parent_2003" if "id_parent_2003" in peta.columns else None)
if idcol is None:
    cands = [c for c in peta.columns if "id" in c.lower()]
    raise SystemExit(f"village id column not found; candidates: {cands}")
peta = peta[[idcol, "geometry"]].rename(columns={idcol: "id_parent_2003"})
peta["id_parent_2003"] = peta["id_parent_2003"].astype(str)
if peta.crs is None:
    peta = peta.set_crs(epsg=4326)
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs(epsg=4326)
log.info(f"[peta] {len(peta):,} polygons loaded in {time.time()-t0:.0f}s")

# areas (equal-area projection)
area = peta.to_crs("+proj=cea").geometry.area / 1e6
pd.DataFrame({"id_parent_2003": peta["id_parent_2003"], "area_km2": area.values}) \
  .to_csv(BASE / "3. temp/village_area_2003.csv", index=False)
log.info(f"[area] saved village_area_2003.csv  (p50={area.median():.1f} km2, "
         f"p95={area.quantile(.95):.1f} km2)")

# representative points (guaranteed inside polygon)
reps = peta.geometry.representative_point()
rep_xy = np.column_stack([reps.x.values, reps.y.values])
bounds = peta.geometry.bounds  # minx miny maxx maxy per row

# ── Per-event zonal statistics ────────────────────────────────────────────────
rows = []
n_done = n_miss = 0
t_start = time.time()
for k, e in events.iterrows():
    folder = find_event_folder(e.event_id, int(e.event_year))
    if folder is None:
        n_miss += 1
        continue
    rpath = folder / "mmi_mean.flt"
    try:
        with rasterio.open(str(rpath)) as src:
            nodata = float(src.nodata) if src.nodata is not None else 999.0
            b = src.bounds
            mask = ((bounds["maxx"] >= b.left) & (bounds["minx"] <= b.right) &
                    (bounds["maxy"] >= b.bottom) & (bounds["miny"] <= b.top))
            if not mask.any():
                continue
            sub = peta[mask.values]
            sub_xy = rep_xy[mask.values]
            cent_vals = np.array([v[0] for v in src.sample(sub_xy.tolist())],
                                 dtype=float)
        zs = zonal_stats(sub, str(rpath), stats=["mean", "max", "median", "count"],
                         nodata=nodata)
        for (vid, s, cv) in zip(sub["id_parent_2003"].values, zs, cent_vals):
            cnt = s.get("count") or 0
            if cnt == 0:
                continue
            cent = cv if (cv != nodata and not np.isnan(cv) and cv > 0) else np.nan
            rows.append((vid, e.event_id, e.event_date, s["mean"], s["max"],
                         s["median"], cent))
        n_done += 1
        if n_done % 100 == 0:
            el = time.time() - t_start
            log.info(f"[zonal] {n_done}/{len(events)} events  "
                     f"rows={len(rows):,}  elapsed={el/60:.1f}m  "
                     f"eta={(el/n_done)*(len(events)-n_done)/60:.0f}m")
    except Exception as ex:
        log.warning(f"[zonal] {e.event_id}: {ex}")
        n_miss += 1

if n_miss > 0.02 * len(events):
    log.error(f"[zonal] {n_miss} dari {len(events)} event gagal (>2%); "
              "kemungkinan drive terlepas. Output TIDAK ditulis.")
    sys.exit(1)
log.info(f"[zonal] done: {n_done} events, {n_miss} missing/failed, rows={len(rows):,}")
df = pd.DataFrame(rows, columns=["id_parent_2003", "event_id", "event_date",
                                 "mmi_mean_e", "mmi_max_e", "mmi_med_e", "mmi_cent_e"])
df.to_csv(BASE / "3. temp/mmi_event_altconstructions.csv", index=False)
log.info("[save] mmi_event_altconstructions.csv")

# ── First-exposure cohorts per construction ──────────────────────────────────
ENUM = {2005: 2, 2008: 3, 2011: 4, 2014: 5, 2018: 6, 2021: 7, 2024: 8}
CUT = [(pd.Timestamp(f"{y}-05-01"), g) for y, g in ENUM.items()]

def gwave_from_dates(dates: pd.Series) -> np.ndarray:
    out = np.full(len(dates), np.nan)
    for i, d in enumerate(dates):
        for ts, g in CUT:
            if d <= ts:
                out[i] = g
                break
    return out

out = None
for col, tag in [("mmi_mean_e", "mean"), ("mmi_max_e", "max"),
                 ("mmi_med_e", "med"), ("mmi_cent_e", "cent")]:
    sub = df[df[col] >= 6.0]
    fe = sub.groupby("id_parent_2003")["event_date"].min().rename("d")
    g = pd.DataFrame({"id_parent_2003": fe.index,
                      f"g_wave_{tag}": gwave_from_dates(fe.values)})
    n23 = ((g[f"g_wave_{tag}"] >= 3) & (g[f"g_wave_{tag}"] <= 8)).sum()
    log.info(f"[cohort] {tag:5s}: ever>=VI villages={len(g):,}  estimable g3-g8={n23:,}")
    out = g if out is None else out.merge(g, on="id_parent_2003", how="outer")

out.to_csv(BASE / "3. temp/firstexp_altmmi_nb2005.csv", index=False)
log.info("[save] firstexp_altmmi_nb2005.csv")
log.info("[DONE]")
