"""13_unit_neighbors_a3.py (2026-10-05)
Pre-quake connectivity of each a3 unit for the mobilisation-channel heterogeneity test (63_poly_a3_contact_het.do):
number of units whose polygon touches the unit (shared border), and number of unit centroids within 5 km.
Output: 4. cleandata/unit_neighbors_a3.csv (unit_id2005, n_touch, n_5km)
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(6933)
U["geometry"] = U.geometry.buffer(0)
j = gpd.sjoin(U, U, predicate="intersects", how="inner")
j = j[j.unit_id2005_left != j.unit_id2005_right]
n_touch = j.groupby("unit_id2005_left").size()
c = U.copy()
c["geometry"] = U.geometry.representative_point()
b = c.copy()
b["geometry"] = c.geometry.buffer(5000)
k = gpd.sjoin(b, c, predicate="contains", how="inner")
k = k[k.unit_id2005_left != k.unit_id2005_right]
n5 = k.groupby("unit_id2005_left").size()
out = pd.DataFrame({"unit_id2005": U.unit_id2005})
out["n_touch"] = out.unit_id2005.map(n_touch).fillna(0).astype(int)
out["n_5km"] = out.unit_id2005.map(n5).fillna(0).astype(int)
op = ROOT / "4. cleandata" / "unit_neighbors_a3.csv"
out.to_csv(op, index=False)
print(out[["n_touch", "n_5km"]].describe().round(1).to_string())
print(f"saved {op}: {len(out):,} units")
