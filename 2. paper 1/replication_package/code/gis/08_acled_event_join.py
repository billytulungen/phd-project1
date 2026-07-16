#!/usr/bin/env python3
"""
08_acled_event_join.py
----------------------
Scripted, reproducible ACLED event-level pipeline (replaces the undocumented
ID2013 join): raw yearly CSVs -> filter -> point-in-polygon on id_parent_2003
village polygons -> exact May-to-May PODES conflict windows -> village-wave panel.

Filters: event_type in {Riots, Violence against civilians, Battles};
         geo_precision == 1 (exact location) — precision 2/3 (district/province
         centroids) excluded to avoid false village assignment.
Windows: wave t outcome window = (May 1 [t-1], May 1 [t]]  for t in 2018, 2021, 2024
         — identical to the PODES conflict reference window.
Sub-events: riots split into Mob violence (communal analogue) vs Violent
         demonstration (protest-type).

Input : 00. rawdata/ACLED /ACLED {2016..2024}.csv ; 3. temp/peta_desa_2003.gpkg
Output: 3. temp/acled_event_wave_nb2005.csv
"""
import os
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
RAW = PROJECT_ROOT / "00. rawdata" / "ACLED "
KEEP_TYPES = {"Riots", "Violence against civilians", "Battles"}
WAVES = [2018, 2021, 2024]

# ── load & filter events ─────────────────────────────────────────────────────
frames = []
for y in range(2016, 2025):
    d = pd.read_csv(RAW / f"ACLED {y}.csv",
                    usecols=["event_date", "event_type", "sub_event_type",
                             "latitude", "longitude", "geo_precision"])
    frames.append(d)
ev = pd.concat(frames, ignore_index=True)
ev["event_date"] = pd.to_datetime(ev["event_date"], format="%d %B %Y", errors="coerce")
assert ev.event_date.notna().all(), "unparsed event dates"
n0 = len(ev)
ev = ev[ev.event_type.isin(KEEP_TYPES)]
n1 = len(ev)
ev = ev[ev.geo_precision == 1]
n2 = len(ev)
log.info(f"events: raw={n0:,} -> type-filtered={n1:,} -> precision-1={n2:,}")

# assign wave by exact May window
def wave_of(d):
    for t in WAVES:
        if pd.Timestamp(f"{t-1}-05-01") < d <= pd.Timestamp(f"{t}-05-01"):
            return t
    return None
ev["year_podes"] = ev.event_date.map(wave_of)
ev = ev.dropna(subset=["year_podes"])
ev["year_podes"] = ev.year_podes.astype(int)
log.info(f"events inside May-windows of waves {WAVES}: {len(ev):,}")
log.info("\n" + ev.groupby(["year_podes", "event_type"]).size().to_string())

# ── spatial join ─────────────────────────────────────────────────────────────
gdf = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.longitude, ev.latitude),
                       crs="EPSG:4326")
log.info("loading village polygons (native 2005 re-anchor, legacy key name)...")
vil = gpd.read_file(PROJECT_ROOT / "3. temp" / "peta_desa_2005.gpkg")
assert vil.crs is not None
if vil.crs.to_epsg() != 4326:
    vil = vil.to_crs(epsg=4326)
# use id_parent_2005 but keep the legacy column name so the drop-in panel merges
if "id_parent_2005" in vil.columns:
    vil = vil.rename(columns={"id_parent_2005": "id_parent_2003"})
idcol = "id_parent_2003"
assert idcol in vil.columns, f"{idcol} not in gpkg cols: {list(vil.columns)[:8]}"
j = gpd.sjoin(gdf, vil[[idcol, "geometry"]], how="left", predicate="within")
unmatched = j[idcol].isna().mean()
log.info(f"joined: {len(j):,} events; unmatched (outside polygons): {unmatched:.1%}")
j = j.dropna(subset=[idcol])

# ── aggregate to village-parent x wave ───────────────────────────────────────
j["mobviol"] = ((j.event_type == "Riots") & (j.sub_event_type == "Mob violence")).astype(int)
j["vdemo"]   = ((j.event_type == "Riots") & (j.sub_event_type == "Violent demonstration")).astype(int)
j["riots"]   = (j.event_type == "Riots").astype(int)
j["vac"]     = (j.event_type == "Violence against civilians").astype(int)
j["battles"] = (j.event_type == "Battles").astype(int)
agg = (j.groupby([idcol, "year_podes"])
        .agg(n_any=("riots", "size"), n_riots=("riots", "sum"),
             n_mobviol=("mobviol", "sum"), n_vdemo=("vdemo", "sum"),
             n_vac=("vac", "sum"), n_battles=("battles", "sum"))
        .reset_index())
for c in ["any", "riots", "mobviol", "vdemo", "vac", "battles"]:
    agg[f"d_{c}"] = (agg[f"n_{c}"] > 0).astype(int)
dest = PROJECT_ROOT / "3. temp" / "acled_event_wave_nb2005.csv"
agg.to_csv(dest, index=False)
log.info(f"saved {dest}  rows={len(agg):,}")
log.info("\n" + agg.groupby("year_podes")[["d_any","d_riots","d_mobviol","d_vdemo","d_vac","d_battles"]].sum().to_string())
