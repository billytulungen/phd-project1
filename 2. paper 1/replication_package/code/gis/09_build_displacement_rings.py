#!/usr/bin/env python3
"""
09_build_displacement_rings.py
------------------------------
Spatial-displacement exposure for the earthquake-conflict design (nb2005),
responding to the spatial-displacement channel in Amarasinghe et al. (2025).

For every NEVER-treated village and every survey wave, compute the distance to
the nearest ALREADY-treated village (a village whose window-aligned first
MMI>=VI exposure g_wave <= current wave), and assign it to one mutually
exclusive proximity ring:

  ring0_25   = nearest already-treated village within 0-25 km
  ring25_50  = nearest already-treated village within 25-50 km
  ring50_100 = nearest already-treated village within 50-100 km
  (>100 km   = pure control, all three indicators 0)

Because the set of already-treated villages grows over waves, the ring
indicators are TIME-VARYING: a never-treated village switches "on" only after a
nearby village is first treated. With village + wave fixed effects this
identifies the within-village change in conflict when a neighbour becomes
treated. Positive ring coefficients => conflict displaces outward (Amarasinghe
pattern); zero/negative => the local suppression is not offset by displacement.

Input:  3. temp/displacement_input_nb2005.csv
        (id_parent_2003, wave_num, g_wave, lat, lon) -- STABLE key, includes the
        always-treated g_wave==2 cohort so distances see the 2005 cohort too.
Output: 3. temp/displacement_rings_nb2005.csv
        (id_parent_2003, wave_num, ring0_25, ring25_50, ring50_100, near_treat_km)

Notes:
  - Equirectangular projection about the mean latitude; accurate to well under
    1% over the <=100 km distances used here.
  - Only never-treated villages (g_wave==0/missing) get rows; treated villages
    are excluded from the displacement sample.
"""
import os
import sys
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
R_KM = 6371.0088
RINGS = [(0.0, 25.0, "ring0_25"), (25.0, 50.0, "ring25_50"), (50.0, 100.0, "ring50_100")]
WAVES = [2, 3, 4, 5, 6, 7, 8]

inp = PROJECT_ROOT / "3. temp" / "displacement_input_nb2005.csv"
out = PROJECT_ROOT / "3. temp" / "displacement_rings_nb2005.csv"

df = pd.read_csv(inp, dtype={"id_parent_2003": str})
assert {"id_parent_2003", "g_wave", "lat", "lon"}.issubset(df.columns), "missing cols"
log.info(f"[load] rows={len(df):,}")

vil = (df.groupby("id_parent_2003")
         .agg(g_wave=("g_wave", "first"), lat=("lat", "first"), lon=("lon", "first"))
         .reset_index())
vil["g_wave"] = vil["g_wave"].fillna(0)
assert vil["lat"].notna().all() and vil["lon"].notna().all(), "null coords"
n = len(vil)
n_treat = int(((vil.g_wave > 0)).sum())
n_never = int((vil.g_wave == 0).sum())
log.info(f"[villages] {n:,}  ever-treated={n_treat:,}  never-treated={n_never:,}")

# Equirectangular projection (km)
lat = np.radians(vil["lat"].to_numpy())
lon = np.radians(vil["lon"].to_numpy())
lat0 = lat.mean()
x = R_KM * lon * np.cos(lat0)
y = R_KM * lat
xy = np.column_stack([x, y])

is_never = (vil["g_wave"].to_numpy() == 0)
g = vil["g_wave"].to_numpy()
never_xy = xy[is_never]
never_codes = vil["id_parent_2003"].to_numpy()[is_never]
log.info(f"[proj] never-treated points={len(never_xy):,}  treated(g>=2)={int((g>=2).sum()):,}")

rows = []
for w in WAVES:
    # villages already treated by wave w
    treated_mask = (g > 0) & (g <= w)
    if treated_mask.sum() == 0:
        near = np.full(len(never_xy), np.inf)
    else:
        tree = cKDTree(xy[treated_mask])
        near, _ = tree.query(never_xy, k=1)  # km to nearest already-treated
    r0_25 = (near <= 25).astype(np.int8)
    r25_50 = ((near > 25) & (near <= 50)).astype(np.int8)
    r50_100 = ((near > 50) & (near <= 100)).astype(np.int8)
    sub = pd.DataFrame({
        "id_parent_2003": never_codes,
        "wave_num": w,
        "ring0_25": r0_25,
        "ring25_50": r25_50,
        "ring50_100": r50_100,
        "near_treat_km": np.where(np.isfinite(near), np.round(near, 2), np.nan),
    })
    rows.append(sub)
    log.info(f"[wave {w}] already-treated={int(treated_mask.sum()):,}  "
             f"ring0_25={int(r0_25.sum()):,}  ring25_50={int(r25_50.sum()):,}  "
             f"ring50_100={int(r50_100.sum()):,}")

res = pd.concat(rows, ignore_index=True)
res.to_csv(out, index=False)
assert out.exists(), f"output not created: {out}"
log.info(f"[save] {out}  rows={len(res):,}")
