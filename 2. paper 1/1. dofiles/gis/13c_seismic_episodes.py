#!/usr/bin/env python3
"""
13c_seismic_episodes.py
-----------------------
Group the 26 stacked earthquakes into independent SEISMIC EPISODES (referee/JDE
comparison): aftershocks or doublets of the same rupture should not count as
separate independent shocks for inference. Two events belong to the same episode if
their epicentres are within 100 km (haversine) AND their origin times are within
180 days; episodes are the connected components under that rule (single linkage).

Input:  3. temp/stacked_event_xwalk.csv                     (ev_id, stack_id)
        00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv (id, latitude, longitude, time, mag)
Output: 3. temp/event_episode.csv                           (stack_id, ev_id, episode_id, ev_year)
"""
import logging
from pathlib import Path
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")

DIST_KM = 100.0
DAYS = 180.0


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlmb = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlmb / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


xw = pd.read_csv(ROOT / "3. temp" / "stacked_event_xwalk.csv", dtype={"ev_id": str})
cat = pd.read_csv(ROOT / "00. rawdata" / "Earthquake" / "usgs_earthquakes_indonesia.csv",
                  dtype={"id": str}, usecols=["id", "latitude", "longitude", "time", "mag"]).drop_duplicates("id")
m = xw.merge(cat, left_on="ev_id", right_on="id", how="left")
assert m["latitude"].notna().all(), "some events missing coordinates"
m["t"] = pd.to_datetime(m["time"], errors="coerce")
m["ev_year"] = m["t"].dt.year
m = m.reset_index(drop=True)
n = len(m)
log.info(f"[load] {n} stacked events with coordinates")

# union-find single-linkage clustering
parent = list(range(n))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    parent[find(a)] = find(b)

pairs = 0
for i in range(n):
    for j in range(i + 1, n):
        d = haversine(m.latitude[i], m.longitude[i], m.latitude[j], m.longitude[j])
        dt = abs((m.t[i] - m.t[j]).days)
        if d <= DIST_KM and dt <= DAYS:
            union(i, j)
            pairs += 1
            log.info(f"  same episode: {m.ev_id[i]} & {m.ev_id[j]}  ({d:.0f} km, {dt} d)")

m["root"] = [find(i) for i in range(n)]
# relabel episodes 1..K
roots = {r: k + 1 for k, r in enumerate(sorted(m["root"].unique()))}
m["episode_id"] = m["root"].map(roots)
n_ep = m["episode_id"].nunique()
log.info(f"[cluster] {n} events -> {n_ep} independent seismic episodes ({pairs} merging pairs)")

out = m[["stack_id", "ev_id", "episode_id", "ev_year"]].sort_values("stack_id")
out.to_csv(ROOT / "3. temp" / "event_episode.csv", index=False)
log.info(f"[save] event_episode.csv ({len(out)} rows, {n_ep} episodes)")
# show multi-event episodes
sz = m.groupby("episode_id").size()
for ep in sz[sz > 1].index:
    ids = m.loc[m.episode_id == ep, "ev_id"].tolist()
    yrs = m.loc[m.episode_id == ep, "ev_year"].tolist()
    log.info(f"   episode {ep}: {len(ids)} events {list(zip(ids, yrs))}")
