#!/usr/bin/env python3
"""
08_sutva_spatial.py — SUTVA / spatial-spillover objects for the absorbing
first-exposure design (nb2005). From 08_sutva_export_nb2005.do output.

Produces per village-wave:
  sl_r{10,25,50} = share of OTHER villages within r km that are treated at that
                   wave (neighbours' treatment intensity = spatial lag).
And per village (repeated across waves):
  donut_r{10,25,50} = 1 if the village is NEVER-treated but has >=1 ever-treated
                      village within r km (a spillover-contaminated control).

Village locations are time-invariant -> build adjacency once per radius, then a
sparse mat-vec per wave. scipy cKDTree, equirectangular projection (fine <=50km).
Output: 3. temp/sutva_spatial_nb2005.csv
"""
import os
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
import scipy.sparse as sp

BASE = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/3. temp"
R_KM = 6371.0088
RADII = [10.0, 25.0, 50.0]

df = pd.read_csv(f"{BASE}/sutva_input_nb2005.csv")
print(f"[load] rows={len(df):,}")

# village-level table (time-invariant coords + cohort)
vil = (df.groupby("village_code")
         .agg(lat=("lat", "first"), lon=("lon", "first"), g_wave=("g_wave", "first"))
         .reset_index())
n = len(vil)
print(f"[villages] {n:,}")

lat = np.radians(vil["lat"].to_numpy())
lon = np.radians(vil["lon"].to_numpy())
lat0 = lat.mean()
x = R_KM * lon * np.cos(lat0)
y = R_KM * lat
xy = np.column_stack([x, y])
tree = cKDTree(xy)

gwave = vil["g_wave"].to_numpy()
ever = (gwave > 0).astype(np.float64)          # ever-treated village
vidx = {v: i for i, v in enumerate(vil["village_code"].to_numpy())}

waves = list(range(2, 9))                       # wave_num grid 2..8
out_cols = {}                                   # sl_r{r} : (n, n_waves) share matrix per village-wave
donut = {}                                      # donut_r{r} : (n,) village-level

for r in RADII:
    # adjacency within r km (exclude self)
    A = tree.sparse_distance_matrix(tree, r, output_type="coo_matrix")
    A.data[:] = 1.0
    A = A.tocsr()
    A.setdiag(0)
    A.eliminate_zeros()
    nbr_count = np.asarray(A.sum(axis=1)).ravel()
    nbr_count_safe = np.where(nbr_count > 0, nbr_count, 1.0)
    print(f"[r={r:.0f}km] nnz={A.nnz:,}  mean nbrs={nbr_count.mean():.1f}  max={int(nbr_count.max())}")

    # spatial lag per wave: share of neighbours treated at wave t
    sl = np.zeros((n, len(waves)))
    for k, t in enumerate(waves):
        treated_t = ((gwave > 0) & (gwave <= t)).astype(np.float64)
        nbr_treated = A.dot(treated_t)
        sl[:, k] = nbr_treated / nbr_count_safe
    out_cols[f"sl_r{int(r)}"] = sl

    # donut: never-treated with >=1 ever-treated neighbour
    ever_nbr = A.dot(ever)
    donut[f"donut_r{int(r)}"] = ((gwave == 0) & (ever_nbr > 0)).astype(int)

# long format: one row per village-wave
recs = []
vcodes = vil["village_code"].to_numpy()
for k, t in enumerate(waves):
    d = {"village_code": vcodes, "wave_num": t}
    for r in RADII:
        d[f"sl_r{int(r)}"] = out_cols[f"sl_r{int(r)}"][:, k]
    for r in RADII:
        d[f"donut_r{int(r)}"] = donut[f"donut_r{int(r)}"]
    recs.append(pd.DataFrame(d))
res = pd.concat(recs, ignore_index=True)
res.to_csv(f"{BASE}/sutva_spatial_nb2005.csv", index=False)
print(f"[save] {BASE}/sutva_spatial_nb2005.csv  rows={len(res):,}")

# quick diagnostics
print("\n=== diagnostics ===")
for r in RADII:
    ri = int(r)
    nt = donut[f"donut_r{ri}"].sum()
    n_never = int((gwave == 0).sum())
    print(f"  r={ri}km: contaminated never-treated = {nt:,} / {n_never:,} "
          f"({100*nt/n_never:.1f}%)  | mean sl (wave 8) = "
          f"{out_cols[f'sl_r{ri}'][:,-1].mean():.4f}")
