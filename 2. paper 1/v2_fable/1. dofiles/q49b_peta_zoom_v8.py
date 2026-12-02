"""
q49b_peta_zoom_v8.py  (v2_fable; deviation D182, logged BEFORE this code; exposure only, no conflict outcome)
--------------------
Regional and per-wave maps of the v8 estimation samples (same data and sample rule as q49_peta_v8.py, D181):
  fig_v8_peta_zoom_populasi : hazard populations, four regions (Sumatra; Java-Bali-Nusa Tenggara; Sulawesi; Maluku-Papua);
  fig_v8_peta_zoom_stok     : mean stock of intensity above V 2011-2024, 0.25 g sample, same four regions;
  fig_v8_peta_gelombang     : stock of intensity above V at each census 2011-2024, 0.25 g sample, common log scale.
Polygons are rasterised (300 dpi) so the PDFs stay small; text and legends stay vector.
Output: 5. output/figures/fig_v8_peta_{zoom_populasi,zoom_stok,gelombang}.{pdf,png}; 2. log/q49b_peta_zoom_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q49b_peta_zoom_v8.py"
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
from matplotlib.patches import Patch  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, FIG = V2 / "4. cleandata", V2 / "5. output/figures"
log = K.get_log("q49b_peta_zoom_v8")
log.info("# q49b started (D182)")
W5 = [2011, 2014, 2018, 2021, 2024]
REG = {"Sumatra": (94.5, 106.5, -6.5, 6.5), "Java, Bali and Nusa Tenggara": (105.0, 126.0, -11.5, -5.5),
       "Sulawesi": (118.0, 126.5, -6.5, 2.5), "Maluku and Papua": (124.0, 141.5, -9.0, 3.0)}
GREY, C25, C40, ZERO = "#e6e6e6", "#9ecae1", "#08519c", "#fff7bc"
PK = dict(linewidth=0, rasterized=True)

# ── data (as q49) ────────────────────────────────────────────────────────────────────────────────────────────
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)][["code", "unit11_id"]].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
UP = CW.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(n=("code", "size"), m=("pop_2010", "count"))
LENGKAP = set(UP.index[UP.n == UP.m])
Q40 = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id"])
Q25 = pd.read_parquet(CLEAN / "q30_pop_pu025_v2.parquet", columns=["unit11_id", "wave", "G_MMI_SM"])
u40 = set(Q40.unit11_id) & LENGKAP
Q25 = Q25[Q25.unit11_id.isin(LENGKAP)]
u25 = set(Q25.unit11_id)
assert u40 <= u25
log.info(f"units: 0.40 g {len(u40):,}; 0.25 g {len(u25):,}")
GW = Q25.pivot(index="unit11_id", columns="wave", values="G_MMI_SM")
assert list(GW.columns) == W5 and GW.notna().all().all()
mg = GW.mean(axis=1)

G = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg", layer="desa")
if G.crs.to_epsg() != 4326:
    G = G.to_crs(4326)
G["code"] = G.code2011.astype(str).str.zfill(10)
G = G.merge(CW, on="code", how="left")
assert G.unit11_id.notna().mean() > 0.99
G["grp"] = np.where(G.unit11_id.isin(u40), "040", np.where(G.unit11_id.isin(u25), "025", "lain"))
G["mg"] = G.unit11_id.map(mg)
for w in W5:
    G[f"g{w}"] = G.unit11_id.map(GW[w])
G["geometry"] = G.geometry.simplify(0.002, preserve_topology=False)
pos_all = np.concatenate([GW[w][GW[w] > 0].to_numpy() for w in W5])
VMIN, VMAX = float(np.quantile(pos_all, 0.01)), float(pos_all.max())
log.info(f"log colour scale for per-wave maps: {VMIN:.4f} to {VMAX:.3f}")


def frame(ax, box):
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values():
        s_.set_linewidth(0.4); s_.set_color("#999999")


def clip(box):
    return G.cx[box[0]:box[1], box[2]:box[3]]


def stock_map(ax, D, col, vmin, vmax):
    D[D[col].isna()].plot(ax=ax, color=GREY, **PK)
    D[D[col] == 0].plot(ax=ax, color=ZERO, **PK)
    P = D[D[col] > 0]
    if len(P):
        P.plot(ax=ax, column=col, cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax), **PK)


def save(fig, name):
    for e in ("pdf", "png"):
        out = FIG / f"{name}.{e}"
        fig.savefig(out, dpi=300, bbox_inches="tight")
        assert out.exists()
        log.info(f"output {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
    plt.close(fig)


def colorbar(fig, axes, vmin, vmax, label):
    sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax))
    cb = fig.colorbar(sm, ax=axes, shrink=0.6, pad=0.02)
    cb.set_label(label, fontsize=8)
    cb.ax.tick_params(labelsize=7)


# ── (1) zoom: hazard populations ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(11, 8.6), constrained_layout=True)
for ax, (nm, box) in zip(axes.ravel(), REG.items()):
    D = clip(box)
    D[D.grp == "lain"].plot(ax=ax, color=GREY, **PK)
    D[D.grp == "025"].plot(ax=ax, color=C25, **PK)
    D[D.grp == "040"].plot(ax=ax, color=C40, **PK)
    frame(ax, box)
    ax.set_title(nm, fontsize=10, loc="left")
    log.info(f"{nm}: villages 0.40 g {int((D.grp == '040').sum()):,}, 0.25-0.40 g {int((D.grp == '025').sum()):,}")
fig.legend(handles=[Patch(color=C40, label="Hazard $\\geq$ 0.40 g"), Patch(color=C25, label="Hazard 0.25–0.40 g"),
                    Patch(color=GREY, label="Other villages")], loc="outside lower center", ncol=3, fontsize=9, frameon=False)
save(fig, "fig_v8_peta_zoom_populasi")

# ── (2) zoom: mean stock ─────────────────────────────────────────────────────────────────────────────────────
pm = G.mg[G.mg > 0]
vmin, vmax = float(np.quantile(pm, 0.01)), float(pm.max())
fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.6), constrained_layout=True)
for ax, (nm, box) in zip(axes.ravel(), REG.items()):
    stock_map(ax, clip(box), "mg", vmin, vmax)
    frame(ax, box)
    ax.set_title(nm, fontsize=10, loc="left")
colorbar(fig, axes.ravel().tolist(), vmin, vmax, "Mean stock 2011–2024, intensity above V (log scale)")
save(fig, "fig_v8_peta_zoom_stok")

# ── (3) per census wave, national ────────────────────────────────────────────────────────────────────────────
nat = (94.5, 141.5, -11.5, 6.5)
fig, axes = plt.subplots(3, 2, figsize=(11, 6.6), constrained_layout=True)
for ax, w in zip(axes.ravel(), W5):
    stock_map(ax, G, f"g{w}", VMIN, VMAX)
    frame(ax, nat)
    ax.set_title(f"Census {w}", fontsize=10, loc="left")
    log.info(f"wave {w}: mean stock {float(GW[w].mean()):.3f}; zero share {float((GW[w] == 0).mean()):.3f}")
axes.ravel()[-1].axis("off")
colorbar(fig, axes.ravel()[:5].tolist(), VMIN, VMAX, "Stock, intensity above V (log scale)")
save(fig, "fig_v8_peta_gelombang")
log.info("# done (D182)")
