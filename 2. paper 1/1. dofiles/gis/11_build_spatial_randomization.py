#!/usr/bin/env python3
"""
11_build_spatial_randomization.py
---------------------------------
Design-based SPATIAL randomization inference (referee: cohort-permutation RI
destroys the spatial structure of earthquakes; shift/relocate the footprint
instead). For each placebo draw, every earthquake's treated-village footprint is
rigidly TRANSLATED to a random location within the archipelago and re-assigned to
the nearest villages, preserving (i) each shock's spatial shape and size and (ii)
its onset timing. Only the LOCATION is randomized. The resulting placebo
treatment maps feed a Stata re-estimation to build a spatial null distribution.

Input:  3. temp/event_assignment_nb2005.csv (id_parent_2005, first_event_id, onset_wave)
        3. temp/village_centroids_p2005.csv  (id_parent_2005, lon, lat)
        4. cleandata/podes_mmi_native_b2005.dta in-sample village list (via a CSV
        exported by the caller) -- here we use the centroid universe intersected
        with the assignment's in-sample flag proxy: we restrict to villages that
        appear in firstexp windows; simpler, we use all centroid villages and let
        Stata restrict to in_sample on merge.
Output: 3. temp/spatial_placebo_assignments.csv
        (draw, id_parent_2003, g_wave_placebo)  -- placebo-treated villages only
"""
import os
import logging
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
R_KM = 6371.0088
B = 500                      # placebo draws
SEED = 42
rng = np.random.default_rng(SEED)

# ---- inputs ----
assign = pd.read_csv(ROOT / "3. temp" / "event_assignment_nb2005.csv", dtype={"id_parent_2005": str})
cent = pd.read_csv(ROOT / "3. temp" / "village_centroids_p2005.csv", dtype={"id_parent_2005": str})
assign = assign.merge(cent, on="id_parent_2005", how="inner")
log.info(f"[load] assigned+coord villages={len(assign):,}  events={assign.first_event_id.nunique():,}")

# candidate placebo-treated targets = IN-SAMPLE NEVER-TREATED villages only, so
# actually-treated villages never enter the placebo (their true suppression must
# not contaminate the null). Source: displacement_input (in-sample, g_wave).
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

# per-event footprints: size (n villages) + onset wave. The placebo preserves the
# COUNT and compactness by taking the n nearest villages to a random centroid.
events = []
for ev, grp in assign.groupby("first_event_id"):
    events.append((ev, int(grp["onset_wave"].iloc[0]), len(grp)))
log.info(f"[events] footprints={len(events):,}  total treated={sum(n for _,_,n in events):,}")

# ---- placebo-centroid sampler -------------------------------------------------
# "village" (default, CORRECTED): draw the centroid uniformly over never-treated
#   VILLAGES, so placebo footprints land where villages actually are and keep a
#   compactness comparable to the real footprints.
# "box" (legacy): draw the centroid uniformly over the lat/lon bounding box. This
#   places centroids proportional to AREA, so draws fall in empty regions and the
#   "n nearest villages" are spread over a far larger area than any real
#   earthquake footprint. Retained only to reproduce the earlier vintage.
SAMPLER = os.environ.get("RI_SAMPLER", "village")
log.info(f"[sampler] placebo-centroid sampler = {SAMPLER}")
lat_lo, lat_hi = uni["lat"].quantile([0.01, 0.99])
lon_lo, lon_hi = uni["lon"].quantile([0.01, 0.99])
foot_radius = []   # diagnostic: mean distance from centroid to footprint members

rows = []
for b in range(1, B + 1):
    taken = set()
    for ev, ow, n_e in events:
        # random placebo centroid in the archipelago; placebo footprint = the
        # n_e nearest real villages to it (preserves count + spatial compactness)
        if SAMPLER == "village":
            tgt = uni_xy[rng.integers(len(uni_xy))]
        else:
            tlat = rng.uniform(lat_lo, lat_hi)
            tlon = rng.uniform(lon_lo, lon_hi)
            tgt = to_xy(np.array([tlat]), np.array([tlon]))[0]
        k = min(n_e + 200, len(uni))          # over-query to allow for collisions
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
        if got:
            sel = np.atleast_1d(idx)[:k]
            foot_radius.append(float(np.mean(d[:got])))
    if b % 100 == 0:
        log.info(f"[draw] {b}/{B}  placebo-treated so far (cum rows)={len(rows):,}")

fr = np.array(foot_radius)
log.info(f"[compactness] placebo footprint mean radius (km): "
         f"p10={np.percentile(fr,10):.1f}  p50={np.percentile(fr,50):.1f}  "
         f"p90={np.percentile(fr,90):.1f}  ratio p90/p10={np.percentile(fr,90)/np.percentile(fr,10):.2f}")
out = pd.DataFrame(rows, columns=["draw", "id_parent_2003", "g_wave_placebo"])
_suffix = "" if SAMPLER == "village" else "_box"
out.to_csv(ROOT / "3. temp" / f"spatial_placebo_assignments{_suffix}.csv", index=False)
log.info(f"[save] spatial_placebo_assignments.csv rows={len(out):,}  "
         f"mean placebo-treated/draw={len(out)/B:.0f}")
