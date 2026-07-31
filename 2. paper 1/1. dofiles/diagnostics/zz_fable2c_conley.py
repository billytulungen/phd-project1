#!/usr/bin/env python3
"""
zz_fable2c_conley.py — audit replication of 08_conley_kdtree.py on the CURRENT
primary spec residuals (exported by zz_fable2c_diag3.do to the audit scratchpad).
Same Bartlett-spatial, uniform-temporal kernel. Read-only on project files.
"""
import numpy as np
import pandas as pd

BASE = "/private/tmp/claude-501/-Users-billytulungen-PhD-Project/16f31ab8-81c8-42d8-be26-5e7136dfd5f9/scratchpad"
R_KM = 6371.0088
CUTOFFS = [50.0, 100.0, 150.0]

df = pd.read_csv(f"{BASE}/conley_fwl_fable2c.csv")
par = pd.read_csv(f"{BASE}/conley_params_fable2c.csv").iloc[0]
bread = float(par["bread"])
print(f"[load] obs={len(df):,}  bread={bread:,.4f}")
print(f"       beta_any={par['b_any']:.5f} (clust SE {par['se_any_cl']:.5f})  "
      f"beta_warga={par['b_warga']:.5f} (clust SE {par['se_warga_cl']:.5f})")

grp = df.groupby("village_code")
vil = grp.agg(G_any=("g_any", "sum"), G_warga=("g_warga", "sum"),
              lat=("lat", "first"), lon=("lon", "first")).reset_index()
print(f"[collapse] villages={len(vil):,}")

lat = np.radians(vil["lat"].to_numpy())
lon = np.radians(vil["lon"].to_numpy())
G_any = vil["G_any"].to_numpy()
G_warga = vil["G_warga"].to_numpy()

from scipy.spatial import cKDTree
lat0 = lat.mean()
x = R_KM * lon * np.cos(lat0)
y = R_KM * lat
xy = np.column_stack([x, y])
ck = cKDTree(xy)

def conley_se(G, cutoff_km):
    meat = 0.0
    pairs = ck.query_ball_tree(ck, cutoff_km)
    for a in range(len(G)):
        j = np.array(pairs[a])
        d_km = np.sqrt(((xy[j] - xy[a]) ** 2).sum(axis=1))
        w = 1.0 - d_km / cutoff_km
        meat += G[a] * np.dot(w, G[j])
    var = meat / (bread ** 2)
    return np.sqrt(var) if var > 0 else float("nan")

b_any, b_warga = float(par["b_any"]), float(par["b_warga"])
print("\n=== Conley spatial-HAC SEs (Bartlett), current primary spec ===")
print(f"{'cutoff':>8} | {'SE any':>10} {'t any':>8} | {'SE warga':>10} {'t warga':>8}")
for c in CUTOFFS:
    se_a = conley_se(G_any, c)
    se_w = conley_se(G_warga, c)
    print(f"{c:>6.0f}km | {se_a:>10.5f} {b_any/se_a:>8.2f} | {se_w:>10.5f} {b_warga/se_w:>8.2f}")
print(f"\nclustered(village): any {par['se_any_cl']:.5f}  warga {par['se_warga_cl']:.5f}")
