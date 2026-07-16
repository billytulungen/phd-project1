#!/usr/bin/env python3
"""
08_conley_kdtree.py  — scalable Conley (1999) spatial-HAC SEs for the absorbing
first-exposure LPM (nb2005), from FWL residuals exported by
08_conley_fwl_export_nb2005.do.

Uniform-temporal, Bartlett-spatial kernel (guarantees non-negative variance):
  V(beta) = bread^{-2} * sum_{a,b: d(a,b)<=cutoff} w_ab * G_a * G_b
  w_ab = max(0, 1 - d_ab/cutoff),  G_v = sum_t (Dtil_vt * e_vt),  bread = sum Dtil^2
Village locations are time-invariant, so the meat collapses to a village-level
quadratic form -> only ~39k unique locations enter the KD-tree (O(N log N)).

Sanity: Conley SE should sit between village-clustered and kabupaten-clustered SE.
"""
import os
import numpy as np
import pandas as pd

BASE = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/3. temp"
R_KM = 6371.0088
CUTOFFS = [50.0, 100.0, 150.0]

df = pd.read_csv(f"{BASE}/conley_fwl_nb2005.csv")
par = pd.read_csv(f"{BASE}/conley_params_nb2005.csv").iloc[0]
bread = float(par["bread"])
print(f"[load] obs={len(df):,}  bread(sum Dtil^2)={bread:,.4f}")
print(f"       beta_any={par['b_any']:.4f} (clust SE {par['se_any_cl']:.4f})  "
      f"beta_warga={par['b_warga']:.4f} (clust SE {par['se_warga_cl']:.4f})")

# ---- collapse to village level: G_v = sum_t Dtil*e ; coords time-invariant ----
grp = df.groupby("village_code")
vil = grp.agg(G_any=("g_any", "sum"),
              G_warga=("g_warga", "sum"),
              lat=("lat", "first"),
              lon=("lon", "first")).reset_index()
print(f"[collapse] villages={len(vil):,}")

lat = np.radians(vil["lat"].to_numpy())
lon = np.radians(vil["lon"].to_numpy())
coords = np.column_stack([lat, lon])
G_any = vil["G_any"].to_numpy()
G_warga = vil["G_warga"].to_numpy()

# ---- neighbour graph (haversine via sklearn BallTree) ----
try:
    from sklearn.neighbors import BallTree
    tree = BallTree(coords, metric="haversine")
    have_tree = True
    print("[tree] sklearn BallTree(haversine) ready")
except Exception as e:
    have_tree = False
    print(f"[tree] sklearn unavailable ({e}); using scipy cKDTree equirectangular")
    from scipy.spatial import cKDTree
    lat0 = lat.mean()
    x = R_KM * lon * np.cos(lat0)
    y = R_KM * lat
    xy = np.column_stack([x, y])
    ck = cKDTree(xy)

def conley_se(G, cutoff_km):
    meat = 0.0
    if have_tree:
        r = cutoff_km / R_KM
        ind, dist = tree.query_radius(coords, r=r, return_distance=True)
        for a in range(len(G)):
            j = ind[a]
            d_km = dist[a] * R_KM
            w = 1.0 - d_km / cutoff_km          # Bartlett; self (d=0) -> 1
            meat += G[a] * np.dot(w, G[j])
    else:
        for a in range(len(G)):
            j = ck.query_ball_point(xy[a], cutoff_km)
            d_km = np.sqrt(((xy[j] - xy[a]) ** 2).sum(axis=1))
            w = 1.0 - d_km / cutoff_km
            meat += G[a] * np.dot(w, G[np.array(j)])
    var = meat / (bread ** 2)
    return np.sqrt(var) if var > 0 else float("nan"), meat

print("\n=== Conley spatial-HAC SEs (Bartlett kernel) ===")
print(f"{'cutoff':>8} | {'SE any':>10} {'t any':>8} | {'SE warga':>10} {'t warga':>8}")
b_any, b_warga = float(par["b_any"]), float(par["b_warga"])
for c in CUTOFFS:
    se_a, m_a = conley_se(G_any, c)
    se_w, m_w = conley_se(G_warga, c)
    ta = b_any / se_a if se_a == se_a else float("nan")
    tw = b_warga / se_w if se_w == se_w else float("nan")
    print(f"{c:>6.0f}km | {se_a:>10.4f} {ta:>8.2f} | {se_w:>10.4f} {tw:>8.2f}")

print("\nBenchmarks: clustered(village) any SE=%.4f warga SE=%.4f" %
      (par["se_any_cl"], par["se_warga_cl"]))
print("Conley SE should exceed village-clustered (spatial correlation adds variance).")
