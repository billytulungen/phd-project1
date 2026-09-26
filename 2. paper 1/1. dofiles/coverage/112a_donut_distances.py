"""
112a_donut_distances.py
-----------------------
Jarak (km) dari setiap desa ke desa terdekat yang pertama kali terpapar MMI >= VI
di setiap kohort (gelombang 3-8), untuk uji SUTVA (donat) pada desain stacked.

Input:  3. temp/village_centroids_p2005.csv (id_parent_2005, lon, lat)
        3. temp/firstexp_windowed_p2005.dta (id_parent_2005, g_wave)
Output: 3. temp/donut_dist_p2005.csv (id_parent_2005, g_wave_stack, dist_km)

Notes:
  - Jarak tali busur pada bola bumi (R = 6371 km), diubah ke jarak lingkaran besar.
  - Desa terpapar pada kohort s sendiri mendapat jarak 0 untuk tumpukan s.
  - File keluaran memuat ID desa dan tetap di 3. temp (lokal, terbatas).
"""

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
R_EARTH = 6371.0
COHORTS = [3, 4, 5, 6, 7, 8]


def to_xyz(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Koordinat derajat ke vektor satuan 3D."""
    lo, la = np.radians(lon), np.radians(lat)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


cen = pd.read_csv(PROJECT_ROOT / "3. temp" / "village_centroids_p2005.csv", dtype={"id_parent_2005": str})
cen["id_parent_2005"] = cen["id_parent_2005"].str.zfill(10)
assert cen["id_parent_2005"].is_unique, "centroid ganda"
fe = pd.read_stata(PROJECT_ROOT / "3. temp" / "firstexp_windowed_p2005.dta")
fe["id_parent_2005"] = fe["id_parent_2005"].astype(str).str.zfill(10)
log.info(f"centroid {len(cen):,}; desa pernah terpapar {len(fe):,}")

m = fe.merge(cen, on="id_parent_2005", how="left")
n_miss = m["lon"].isna().sum()
log.info(f"desa terpapar tanpa centroid: {n_miss:,} ({n_miss / len(m):.1%})")
assert n_miss / len(m) < 0.05, "terlalu banyak desa terpapar tanpa centroid"

xyz_all = to_xyz(cen["lon"].to_numpy(), cen["lat"].to_numpy())
out = []
for s in COHORTS:
    ex = m[(m["g_wave"] == s) & m["lon"].notna()]
    tree = cKDTree(to_xyz(ex["lon"].to_numpy(), ex["lat"].to_numpy()))
    chord, _ = tree.query(xyz_all, k=1)
    dist = 2 * R_EARTH * np.arcsin(np.clip(chord / 2, 0, 1))
    out.append(pd.DataFrame({"id_parent_2005": cen["id_parent_2005"], "g_wave_stack": s, "dist_km": dist}))
    log.info(f"kohort {s}: {len(ex):,} desa terpapar; desa dalam 25 km {np.sum(dist < 25):,}, 50 km {np.sum(dist < 50):,}")

res = pd.concat(out, ignore_index=True)
op = PROJECT_ROOT / "3. temp" / "donut_dist_p2005.csv"
res.to_csv(op, index=False, encoding="utf-8")
assert op.exists()
log.info(f"Saved: {op} ({len(res):,} baris)")
