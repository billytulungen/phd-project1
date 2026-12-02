"""
q49_peta_v8.py  (v2_fable; deviation D181, logged BEFORE this code; exposure only, no conflict outcome)
--------------
Map of the v8 estimation samples for the paper.
  Panel A: 2011 village polygons coloured by the hazard population of their unit (estimation samples of Table 1:
           2010 hazard map >= 0.40 g; 0.25-0.40 g); other located villages in light grey.
  Panel B: mean stock of ShakeMap intensity above V over the five censuses 2011-2024, units of the 0.25 g sample
           (which contains the 0.40 g sample); log colour scale, zero stock shown separately.
Estimation sample rule as q40/q48: every 2011 member village matched to 2010 Population Census counts.
No village codes or outcome data appear in the figure.
Input : 4. cleandata/q02_peta_desa_2011.gpkg, q01_crosswalk_2011.parquet, q30_pop_pu{040,025}_v2.parquet;
        census 2010 population (matching rule only)
Output: 5. output/figures/fig_v8_peta.{pdf,png}; 2. log/q49_peta_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q49_peta_v8.py"
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, FIG = V2 / "4. cleandata", V2 / "5. output/figures"
log = K.get_log("q49_peta_v8")
log.info("# q49 started (D181)")

SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)][["code", "unit11_id"]].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
UP = CW.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(n=("code", "size"), m=("pop_2010", "count"))
LENGKAP = set(UP.index[UP.n == UP.m])

POP = {}
for pop, fn in (("PU040", "q30_pop_pu040_v2.parquet"), ("PU025", "q30_pop_pu025_v2.parquet")):
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "G_MMI_SM"])
    Q = Q[Q.unit11_id.isin(LENGKAP)]
    POP[pop] = Q
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units in the estimation sample")
u40 = set(POP["PU040"].unit11_id)
u25 = set(POP["PU025"].unit11_id)
assert u40 <= u25, "0.40 g sample must lie inside the 0.25 g sample"
mg = POP["PU025"].groupby("unit11_id").G_MMI_SM.mean()

G = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg", layer="desa")
assert G.crs is not None
if G.crs.to_epsg() != 4326:
    G = G.to_crs(4326)
G["code"] = G.code2011.astype(str).str.zfill(10)
G = G.merge(CW, on="code", how="left")
log.info(f"village polygons: {len(G):,}; linked to a 2011 unit: {G.unit11_id.notna().mean():.3f}")
G["grp"] = np.where(G.unit11_id.isin(u40), "040", np.where(G.unit11_id.isin(u25), "025", "lain"))
G["mg"] = G.unit11_id.map(mg)
G["geometry"] = G.geometry.simplify(0.005, preserve_topology=False)
log.info("villages by group: " + str(G.grp.value_counts().to_dict()))

fig, axes = plt.subplots(2, 1, figsize=(10, 8.4))
ext = dict(xlim=(94.5, 141.5), ylim=(-11.5, 6.5))
ax = axes[0]
G[G.grp == "lain"].plot(ax=ax, color="#e6e6e6", linewidth=0, rasterized=True)
G[G.grp == "025"].plot(ax=ax, color="#9ecae1", linewidth=0, rasterized=True)
G[G.grp == "040"].plot(ax=ax, color="#08519c", linewidth=0, rasterized=True)
from matplotlib.patches import Patch  # noqa: E402
ax.legend(handles=[Patch(color="#08519c", label=f"Hazard $\\geq$ 0.40 g ({len(u40):,} units)"),
                   Patch(color="#9ecae1", label=f"Hazard 0.25–0.40 g ({len(u25 - u40):,} units)"),
                   Patch(color="#e6e6e6", label="Other villages")], loc="lower left", fontsize=8, frameon=False)
ax.set_title("A. Hazard populations (2010 national seismic hazard map)", fontsize=10, loc="left")
ax = axes[1]
G[G.mg.isna()].plot(ax=ax, color="#e6e6e6", linewidth=0, rasterized=True)
G[G.mg == 0].plot(ax=ax, color="#fff7bc", linewidth=0, rasterized=True)
pos = G[G.mg > 0]
vmin, vmax = float(np.quantile(pos.mg, 0.01)), float(pos.mg.max())
pos.plot(ax=ax, column="mg", cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax), linewidth=0, rasterized=True, legend=True,
         legend_kwds=dict(shrink=0.6, label="Mean stock, intensity above V (log scale)"))
ax.set_title("B. Mean shaking stock 2011–2024, hazard $\\geq$ 0.25 g sample (pale yellow: zero)", fontsize=10, loc="left")
for ax in axes:
    ax.set_xlim(*ext["xlim"]); ax.set_ylim(*ext["ylim"]); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values():
        s_.set_visible(False)
fig.tight_layout()
for ext_ in ("pdf", "png"):
    out = FIG / f"fig_v8_peta.{ext_}"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    assert out.exists()
    log.info(f"output {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
log.info(f"mean stock: zero share {float((mg == 0).mean()):.3f}; median {float(mg.median()):.3f}; max {float(mg.max()):.3f}")
log.info("# done (D181)")
