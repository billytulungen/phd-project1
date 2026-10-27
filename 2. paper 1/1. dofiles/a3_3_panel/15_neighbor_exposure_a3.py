"""15_neighbor_exposure_a3.py (2026-10-05)
Exposure of each unit's NEIGHBOURS, for the spillover test in 65_poly_a3_mechanism_tests.do: inter-village fights
need two villages, so if strong shaking reduces them by disrupting contact between villages, un-shaken villages next
to shaken ones should also lose inter-village fights (their counterpart is disrupted) while their within-village
fights should not move.
For every unit with a polygon: date of its own first MMI >= VI event, and the earliest first MMI >= VI date among
(a) units sharing a border and (b) units whose representative point is within 10 km. Neighbours are taken from all
unit polygons, not only the main panel.

Input : 4. cleandata/peta_satuan_a3.gpkg, mmi_event_native_a3.csv
Output: 4. cleandata/neighbor_exposure_a3.csv (unit_id2005, own_first, nb_touch_first, nb10_first, n_touch, n_10km)
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(6933)
U["geometry"] = U.geometry.buffer(0)
E = pd.read_csv(ROOT / "4. cleandata" / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
E["unit_id2005"] = E.unit_id2005.str.zfill(10)
E["d"] = pd.to_datetime(E.event_date)
first = E[E.mmi_mean_event >= 6].groupby("unit_id2005").d.min()

t = gpd.sjoin(U, U, predicate="intersects", how="inner")
t = t[t.unit_id2005_left != t.unit_id2005_right][["unit_id2005_left", "unit_id2005_right"]]
c = U.copy(); c["geometry"] = U.geometry.representative_point()
b = c.copy(); b["geometry"] = c.geometry.buffer(10000)
k = gpd.sjoin(b, c, predicate="contains", how="inner")
k = k[k.unit_id2005_left != k.unit_id2005_right][["unit_id2005_left", "unit_id2005_right"]]


def earliest(pairs: pd.DataFrame) -> pd.Series:
    """Earliest first-strong-shaking date among each unit's neighbours."""
    p = pairs.assign(d=pairs.unit_id2005_right.map(first))
    return p.groupby("unit_id2005_left").d.min()


out = pd.DataFrame({"unit_id2005": U.unit_id2005})
out["own_first"] = out.unit_id2005.map(first)
out["nb_touch_first"] = out.unit_id2005.map(earliest(t))
out["nb10_first"] = out.unit_id2005.map(earliest(k))
out["n_touch"] = out.unit_id2005.map(t.groupby("unit_id2005_left").size()).fillna(0).astype(int)
out["n_10km"] = out.unit_id2005.map(k.groupby("unit_id2005_left").size()).fillna(0).astype(int)
for v in ["own_first", "nb_touch_first", "nb10_first"]:
    out[v] = out[v].dt.strftime("%Y-%m-%d")
op = ROOT / "4. cleandata" / "neighbor_exposure_a3.csv"
out.to_csv(op, index=False)
never = out.own_first.isna()
print(f"units {len(out):,}; never shaken themselves {never.sum():,}; of which with a shaken touching neighbour "
      f"{(never & out.nb_touch_first.notna()).sum():,}, with a shaken unit within 10 km {(never & out.nb10_first.notna()).sum():,}")
print(f"saved {op}")
