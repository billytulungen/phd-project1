#!/usr/bin/env python3
"""
08_acled_event_notes.py
-----------------------
Extracts the ACLED mob-violence events occurring in TREATED village-waves
(absorbing windowed first exposure, waves 2018/2021/2024) WITH their notes
and location fields, for the transparent event-coding appendix table.
Same filters/windows/join as 08_acled_event_join.py.

Output: 5. output/tables/acled_mobviolence_events_treated.csv
"""
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
RAW = PROJECT_ROOT / "00. rawdata" / "ACLED "
WAVES = [2018, 2021, 2024]

frames = []
for y in range(2016, 2025):
    d = pd.read_csv(RAW / f"ACLED {y}.csv",
                    usecols=["event_date", "event_type", "sub_event_type",
                             "admin1", "admin2", "location",
                             "latitude", "longitude", "geo_precision", "notes"])
    frames.append(d)
ev = pd.concat(frames, ignore_index=True)
ev["event_date"] = pd.to_datetime(ev["event_date"], format="%d %B %Y", errors="coerce")
ev = ev[(ev.event_type == "Riots") & (ev.sub_event_type == "Mob violence")]
ev = ev[ev.geo_precision == 1]

def wave_of(d):
    for t in WAVES:
        if pd.Timestamp(f"{t-1}-05-01") < d <= pd.Timestamp(f"{t}-05-01"):
            return t
    return None
ev["year_podes"] = ev.event_date.map(wave_of)
ev = ev.dropna(subset=["year_podes"])
ev["year_podes"] = ev.year_podes.astype(int)
log.info(f"mob-violence precision-1 events in windows: {len(ev):,}")

gdf = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.longitude, ev.latitude),
                       crs="EPSG:4326")
vil = gpd.read_file(PROJECT_ROOT / "3. temp" / "peta_desa_2003.gpkg")
if vil.crs.to_epsg() != 4326:
    vil = vil.to_crs(epsg=4326)
j = gpd.sjoin(gdf, vil[["id_parent_2003", "geometry"]], how="inner", predicate="within")
log.info(f"joined to villages: {len(j):,}")

# treated village-waves from the windowed first-exposure file
fe = pd.read_stata(PROJECT_ROOT / "3. temp" / "firstexp_windowed_nb2005.dta")
fe["id_parent_2003"] = fe["id_parent_2003"].astype(str)
gmap = dict(zip(fe.id_parent_2003, fe.g_wave))
WAVE_NUM = {2018: 6, 2021: 7, 2024: 8}
j["g_wave"] = j["id_parent_2003"].astype(str).map(gmap)
j["wave_num"] = j["year_podes"].map(WAVE_NUM)
treated = j[(j.g_wave.notna()) & (j.g_wave > 2) & (j.wave_num >= j.g_wave)]
log.info(f"mob-violence events in TREATED village-waves: {len(treated):,}")

out = treated[["event_date", "year_podes", "admin1", "admin2", "location",
               "id_parent_2003", "g_wave", "notes"]].sort_values("event_date")
out.to_csv(PROJECT_ROOT / "5. output/tables/acled_mobviolence_events_treated.csv",
           index=False)
for _, r in out.iterrows():
    print(f"--- {r.event_date.date()} | {r.admin1}/{r.admin2}/{r.location} | g{int(r.g_wave)}w{WAVE_NUM[r.year_podes]}")
    print(f"    {str(r.notes)[:400]}")
