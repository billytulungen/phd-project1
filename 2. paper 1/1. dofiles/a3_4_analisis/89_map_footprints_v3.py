"""
89_map_footprints_v3.py
-----------------------
Map of the eleven earthquake episodes of the stacked design (paper exhibit; presentation only): village units shaken at
MMI VI or above for the first time (by episode), felt units (MMI IV-V) of the same episodes, and the other panel units.

Input:  4. cleandata/peta_satuan_a3.gpkg, stack_v3_a3.dta, episode_map_v3_a3.csv, panel_poly2005_a3.dta
Output: 5. output/figures/fig_map_v3.pdf

Notes:
  - A unit felt in one episode and shaken in another is drawn as shaken. Polygons are simplified (0.005 degrees) for
    drawing only.
"""
import logging
from pathlib import Path

import geopandas as gpd
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
OUT = PROJECT_ROOT / "5. output" / "figures" / "fig_map_v3.pdf"

S = pd.read_stata(CD / "stack_v3_a3.dta", columns=["stack", "unit", "cls"]).drop_duplicates(["stack", "unit"])
M = pd.read_csv(CD / "episode_map_v3_a3.csv")
lab = dict(zip(M["stack"], M["label"]))
shaken = S[S.cls >= 2][["unit", "stack"]].drop_duplicates("unit")
felt = set(S[S.cls == 1].unit) - set(shaken.unit)
panel = set(pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
U = U[U.unit_id2005.isin(panel)].copy()
assert len(U) == len(panel)
U["geometry"] = U.geometry.simplify(0.005, preserve_topology=True)
U["grp"] = "other"
U.loc[U.unit_id2005.isin(felt), "grp"] = "felt"
U = U.merge(shaken.rename(columns={"unit": "unit_id2005"}), on="unit_id2005", how="left")
U.loc[U["stack"].notna(), "grp"] = "shaken"
log.info(f"units: {len(U):,}; shaken {int((U.grp == 'shaken').sum()):,}; felt {int((U.grp == 'felt').sum()):,}")

fig, ax = plt.subplots(figsize=(11, 5.2))
U[U.grp == "other"].plot(ax=ax, color="#e6e6e6", linewidth=0)
U[U.grp == "felt"].plot(ax=ax, color="#f2b45c", linewidth=0)
U[U.grp == "shaken"].plot(ax=ax, color="#b2182b", linewidth=0)
cent = U[U.grp == "shaken"].dissolve(by="stack").geometry.representative_point()
for st, pt in cent.items():
    ax.annotate(lab[int(st)].rsplit(" ", 1)[0] + " " + lab[int(st)].rsplit(" ", 1)[1][:4], (pt.x, pt.y), xytext=(4, 6),
                textcoords="offset points", fontsize=6.5)
ax.set_xlim(94.8, 141.2)
ax.set_ylim(-11.2, 6.3)
ax.set_axis_off()
from matplotlib.patches import Patch  # noqa: E402
ax.legend(handles=[Patch(color="#b2182b", label="Shaken (MMI VI+), first time since 2005"),
                   Patch(color="#f2b45c", label="Felt (MMI IV-V), same episodes"),
                   Patch(color="#e6e6e6", label="Other villages in the panel")], loc="lower left", fontsize=7, frameon=False)
fig.tight_layout()
fig.savefig(OUT)
assert OUT.exists()
log.info(f"saved {OUT}")
