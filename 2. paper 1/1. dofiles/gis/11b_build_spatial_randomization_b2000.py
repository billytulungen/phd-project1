#!/usr/bin/env python3
"""
11b_build_spatial_randomization_b2000.py
-----------------------------------------
Higher-power variant of 11_build_spatial_randomization.py, built 2026-07-22 for
the top-field inference determination (Fable audit: the B=500 grid put the
reported one-sided p=0.002 at k=0/500, i.e. the grid floor -- no finite number
of draws below the floor can distinguish p=0.002 from p<0.001). Raises B to
2000 (4x) so the one-sided p is properly resolved away from the floor and the
recentered two-sided p gets a finer grid. Otherwise IDENTICAL design/seed logic
to the original: same events, same never-treated candidate universe, same
translate-preserving-count-and-compactness procedure, same rng seed (so the
first ~500 draws of this run are the same sequence as the original B=500 run).

Input:  3. temp/event_assignment_nb2005.csv (id_parent_2005, first_event_id, onset_wave)
        3. temp/village_centroids_p2005.csv  (id_parent_2005, lon, lat)
        3. temp/displacement_input_nb2005.csv (never-treated candidate universe)
Output: 3. temp/spatial_placebo_assignments_b2000.csv
        (draw, id_parent_2003, g_wave_placebo)  -- placebo-treated villages only,
        does NOT overwrite the original B=500 file (kept for audit trail).
"""
import logging
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
R_KM = 6371.0088
B = 2000                      # placebo draws (was 500 in the original producer)
SEED = 42
rng = np.random.default_rng(SEED)

# ---- inputs ----
assign = pd.read_csv(ROOT / "3. temp" / "event_assignment_nb2005.csv", dtype={"id_parent_2005": str})
cent = pd.read_csv(ROOT / "3. temp" / "village_centroids_p2005.csv", dtype={"id_parent_2005": str})
assign = assign.merge(cent, on="id_parent_2005", how="inner")
log.info(f"[load] assigned+coord villages={len(assign):,}  events={assign.first_event_id.nunique():,}")

di = pd.read_csv(ROOT / "3. temp" / "displacement_input_nb2005.csv", dtype={"id_parent_2003": str})
never = di[di["g_wave"] == 0].drop_duplicates("id_parent_2003")[["id_parent_2003", "lat", "lon"]]
never = never.rename(columns={"id_parent_2003": "id_parent_2005"})
uni = never.dropna(subset=["lat", "lon"]).reset_index(drop=True)
log.info(f"[universe] in-sample never-treated candidate villages={len(uni):,}")
lat0 = np.radians(uni["lat"].to_numpy()).mean()
def to_xy(lat, lon):
    x = R_KM * np.radians(lon) * np.cos(lat0)
    y = R_KM * np.radians(lat)
    return np.column_stack([x, y])
uni_xy = to_xy(uni["lat"].to_numpy(), uni["lon"].to_numpy())
uni_codes = uni["id_parent_2005"].to_numpy()
tree = cKDTree(uni_xy)
log.info(f"[universe] candidate target villages={len(uni):,}")

events = []
for ev, grp in assign.groupby("first_event_id"):
    events.append((ev, int(grp["onset_wave"].iloc[0]), len(grp)))
log.info(f"[events] footprints={len(events):,}  total treated={sum(n for _,_,n in events):,}")

lat_lo, lat_hi = uni["lat"].quantile([0.01, 0.99])
lon_lo, lon_hi = uni["lon"].quantile([0.01, 0.99])

rows = []
for b in range(1, B + 1):
    taken = set()
    for ev, ow, n_e in events:
        tlat = rng.uniform(lat_lo, lat_hi)
        tlon = rng.uniform(lon_lo, lon_hi)
        tgt = to_xy(np.array([tlat]), np.array([tlon]))[0]
        k = min(n_e + 200, len(uni))
        d, idx = tree.query(tgt, k=k)
        got = 0
        for j in np.atleast_1d(idx):
            code = uni_codes[j]
            if code in taken:
                continue
            taken.add(code)
            rows.append((b, code, ow))
            got += 1
            if got >= n_e:
                break
    if b % 200 == 0:
        log.info(f"[draw] {b}/{B}  placebo-treated so far (cum rows)={len(rows):,}")

out = pd.DataFrame(rows, columns=["draw", "id_parent_2003", "g_wave_placebo"])
out_path = ROOT / "3. temp" / "spatial_placebo_assignments_b2000.csv"
out.to_csv(out_path, index=False)
log.info(f"[save] {out_path.name} rows={len(out):,}  mean placebo-treated/draw={len(out)/B:.0f}")
assert out_path.exists()
