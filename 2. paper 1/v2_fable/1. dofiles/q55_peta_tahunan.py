"""
q55_peta_tahunan.py  (v2_fable; deviation D211, logged BEFORE this code; exposure only, no conflict outcome)
-------------------
Village-level stock of ShakeMap intensity above V (index 10, half-life 72 months = 6 years, quakes since 2000) on
1 January of every year 2006-2025, mapped for two districts zooms (Palu-Sigi-Donggala, Lombok; D211b), plus a trend figure.
The q50a front (q31 matching, stock function and GATE: PODES-date unit stocks = q17) is executed verbatim; the
village stock is the same sum before the unit aggregation (village polygons of the 2011 BPS map).
Output: 5. output/figures/q55/fig_q55_<prov>.{pdf,png}, fig_q55_tren.{pdf,png};
        5. output/tables/q55/q55_ringkas.csv (province-year aggregates, no village codes); 2. log/q55_peta_tahunan.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q55_peta_tahunan.py"
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.ticker
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

V2 = HERE.parent
CLEAN = V2 / "4. cleandata"
FIG, TAB = V2 / "5. output/figures/q55", V2 / "5. output/tables/q55"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)
YEARS = list(range(2006, 2026))
PROV = {"72": "Central Sulawesi", "52": "West Nusa Tenggara"}      # provinces that contain the two zooms
# district zooms (BPS 2011 district codes): Palu city with Sigi and Donggala; the island of Lombok (D211b: these two only)
ZOOM = {"palu": ("Palu, Sigi and Donggala", ["7271", "7210", "7205"]),
        "lombok": ("Lombok island", ["5201", "5202", "5203", "5208", "5271"])}
GREY, ZERO = "#e6e6e6", "#fff7bc"
PK = dict(linewidth=0, rasterized=True)

# ── q50a front, stock function and q17 gate, executed verbatim ──────────────────────────────────────────────────
src = (HERE / "q50a_stok_susenas.py").read_text()
body = src[src.index("import sys"):src.index("# ── Susenas reference dates")]
body = body.replace('K.get_log("q50a_stok_susenas")', 'K.get_log("q55_peta_tahunan")').replace(
    'log.info("# q50a started (D186)")', 'log.info("# q55 started (D211); q50a front follows")')
ns = {"__name__": "q50a_front", "__file__": str(HERE / "q50a_stok_susenas.py")}
exec(compile(body, "q50a_front", "exec"), ns)
log, ME, s, vi, qi, codes = ns["log"], ns["ME"], ns["s"], ns["vi"], ns["qi"], ns["codes"]
log.info("q17 gate of the q50a front passed (see CHECK G0 lines above)")

# ── village stocks on 1 January of each year ───────────────────────────────────────────────────────────────────
EN = np.array([float((pd.Timestamp(f"{y}-01-01") - U.T0).days) for y in YEARS])
W = ME["w_gmpe"](ME["tq"], 6.0, en=EN)
x = s["x_MMI_SM"].to_numpy(float)
GV = np.column_stack([np.bincount(vi, x * W[qi, j], minlength=len(codes)) for j in range(len(YEARS))])
V = pd.DataFrame(GV, index=pd.Index(codes, name="code"), columns=YEARS)
log.info(f"village stocks: {V.shape[0]:,} villages x {V.shape[1]} years; max {V.to_numpy().max():.3f}")

G = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg", layer="desa")
if G.crs.to_epsg() != 4326:
    G = G.to_crs(4326)
G["code"] = G.code2011.astype(str).str.zfill(10)
G["prov"] = G.code.str[:2]
G["kab"] = G.code.str[:4]
G = G[G.prov.isin(PROV)].copy()
G = G.join(V, on="code")
log.info(f"polygons in the two provinces: {len(G):,}; without a stock (no ShakeMap value) {int(G[YEARS[0]].isna().sum()):,}")
G[YEARS] = G[YEARS].fillna(0.0)          # villages never inside a matched ShakeMap grid: zero shaking above V
G["geometry"] = G.geometry.simplify(0.0008, preserve_topology=False)

R = []
AREAS = [(z, nm, G.kab.isin(ks)) for z, (nm, ks) in ZOOM.items()]
for p_, nm, sel in AREAS:
    D = G[sel]
    log.info(f"{nm}: {len(D):,} villages")
    vals = D[YEARS].to_numpy()
    pos = vals[vals > 0]
    vmin, vmax = float(np.quantile(pos, 0.02)), float(pos.max())
    for y in YEARS:
        v = D[y].to_numpy()
        R.append(dict(prov=p_, nama=nm, year=y, villages=len(v), mean=float(v.mean()), p90=float(np.quantile(v, 0.9)),
                      max=float(v.max()), share_pos=float((v > 0).mean())))
    minx, miny, maxx, maxy = D.total_bounds
    asp = (maxy - miny) / (maxx - minx)
    nr, nc = (2, 10) if asp > 1.3 else (4, 5)         # tall areas: two rows of ten years
    fig, axes = plt.subplots(nr, nc, figsize=(20, 20 / nc * asp * nr + 1.2) if asp > 1.3 else (17, 17 * 0.8 * asp + 1.2),
                             constrained_layout=True)
    for ax, y in zip(axes.ravel(), YEARS):
        Z0 = D[D[y] == 0]
        if len(Z0):
            Z0.plot(ax=ax, color=ZERO, aspect=None, **PK)
        P = D[D[y] > 0]
        if len(P):
            P.plot(ax=ax, column=y, cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax), aspect=None, **PK)
        D.boundary.plot(ax=ax, color="#bbbbbb", linewidth=0.08, rasterized=True, aspect=None)
        ax.set_xlim(minx, maxx); ax.set_ylim(miny, maxy); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"1 January {y}", fontsize=10, loc="left")
    sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax))
    cb = fig.colorbar(sm, ax=axes.ravel().tolist(), shrink=0.5, pad=0.01)
    cb.set_label("Stock of ShakeMap intensity above V (village, log scale); pale yellow = 0", fontsize=9)
    fig.suptitle(f"{nm}: accumulated earthquake shaking by village, 2006–2025", fontsize=13, x=0.02, ha="left")
    for e in ("pdf", "png"):
        out = FIG / f"fig_q55_{p_}.{e}"
        fig.savefig(out, dpi=220, bbox_inches="tight")
        log.info(f"output {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
    plt.close(fig)
    if p_ == "lombok":                                   # D212: presentation version, six selected years, larger panels
        SEL = [2017, 2018, 2019, 2021, 2023, 2025]
        fig, axes = plt.subplots(2, 3, figsize=(13, 13 / 3 * asp * 2 + 0.6), constrained_layout=True)
        for ax, y in zip(axes.ravel(), SEL):
            Z0 = D[D[y] == 0]
            if len(Z0):
                Z0.plot(ax=ax, color=ZERO, aspect=None, **PK)
            P = D[D[y] > 0]
            if len(P):
                P.plot(ax=ax, column=y, cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax), aspect=None, **PK)
            D.boundary.plot(ax=ax, color="#bbbbbb", linewidth=0.1, rasterized=True, aspect=None)
            ax.set_xlim(minx, maxx); ax.set_ylim(miny, maxy); ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f"1 January {y}", fontsize=12, loc="left")
        sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=LogNorm(vmin=vmin, vmax=vmax))
        cb = fig.colorbar(sm, ax=axes.ravel().tolist(), shrink=0.7, pad=0.01)
        cb.set_label("Village stock, intensity above V (log scale)", fontsize=10)
        for e in ("pdf", "png"):
            out = FIG / f"fig_q55_lombok_slide.{e}"
            fig.savefig(out, dpi=220, bbox_inches="tight")
            log.info(f"output {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
        plt.close(fig)

S = pd.DataFrame(R)
assert set(S.prov) == set(ZOOM)
S.to_csv(TAB / "q55_ringkas.csv", index=False)
with pd.option_context("display.width", 200, "display.max_rows", 200):
    log.info("area-year summary (village stock):\n" + S.round(3).to_string(index=False))

fig, axes = plt.subplots(1, 3, figsize=(14, 4), constrained_layout=True)
for p_, (nm, _) in ZOOM.items():
    d = S[S.prov == p_]
    axes[0].plot(d.year, d["mean"], marker="o", ms=3, lw=1.4, label=nm)
    axes[1].plot(d.year, d.p90, marker="o", ms=3, lw=1.4, label=nm)
    axes[2].plot(d.year, 100 * d.share_pos, marker="o", ms=3, lw=1.4, label=nm)
for ax in axes:
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
for ax, t in zip(axes, ("Mean village stock", "90th percentile of village stock", "Villages with stock > 0 (%)")):
    ax.set_title(t, fontsize=10, loc="left")
    ax.grid(color="#e5e5e5", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[0].legend(fontsize=8, frameon=False)
for e in ("pdf", "png"):
    fig.savefig(FIG / f"fig_q55_tren.{e}", dpi=200, bbox_inches="tight")
plt.close(fig)
log.info("# done (D211)")
