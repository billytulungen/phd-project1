"""
c05_gambar.py  (v2_fable, Stage C2)
-----------------------------------
Paper figures F1-F5 from the actual-mode outputs (PDF, matplotlib, muted palette readable in grayscale).
  F1  fig_F1_peta_episode.pdf      map of the 7 main episodes with unit MMI bands (T >= VII, VI excluded, C IV-V same
                                   province, C far, < IV) and contaminated units hatched; inset: Indonesia overview
      fig_F1b_sebaran_mmi.pdf      histogram of unit MMI (>= IV) per episode
  F2  fig_F2_studi_peristiwa.pdf   leads -5...0 (equal-weight means over episodes with the lead) with RI 95% intervals
  F3  fig_F3_honestdid.pdf         HonestDiD robust intervals, relative magnitudes and smoothness, RI and jackknife cov
  F4  fig_F4_buang_satu.pdf        tau_e per episode and leave-one-episode-out tau
  F5  fig_F5_tahap_pertama.pdf     first stage by MMI band for the 4 observed episodes
  F6  fig_F6_level_per_episode.pdf share reporting a mass fight by wave, treated and comparison units, per episode
                                   (exploratory, from c10_eksplorasi_wasit.py; Stage F)
No estimand is computed here beyond leave-one-out means of the per-episode contrasts that c02 already wrote.
Map polygons: 4. cleandata/units_peta.gpkg read per-episode by bounding box (columns unit_id only) and simplified.

Input:  v2_fable/5. output/tables/c02_estimasi.csv, c02_per_episode.csv, c03_honestdid.csv;
        v2_fable/4. cleandata/c01_satuan_episode.parquet, c01_episode.parquet;
        4. cleandata/units_titik.parquet, units_peta.gpkg, mmi_gempa_ringkas.parquet
Output: v2_fable/5. output/figures/fig_F*.pdf; log v2_fable/2. log/c05_gambar.log
"""
from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

P = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = P / "v2_fable"
CLEAN_OLD, CLEAN, TAB, FIG, LOG = P / "4. cleandata", V2 / "4. cleandata", V2 / "5. output/tables", \
    V2 / "5. output/figures", V2 / "2. log"
FIG.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "c05_gambar.log", mode="w"), logging.StreamHandler(sys.stdout)],
                    force=True)
log = logging.getLogger("c05")
logging.getLogger("fontTools").setLevel(logging.WARNING)      # silence font-subsetting chatter in the log
META = {"CreationDate": None, "ModDate": None}                 # no timestamps: PDF bytes reproducible for the manifest

# muted blue-grey palette ordered by lightness (readable in grayscale)
COL = {"R": "#f2f2f2", "Cf": "#e0e5ea", "Cs": "#b9c7d4", "VI": "#7f98ae", "T": "#2f4356", "ink": "#222222",
       "ri": "#2f4356", "jk": "#8da3b5", "band": "#c9d3dc", "accent": "#7a5c3e"}
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
                     "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42, "figure.dpi": 150})
MAIN_EPS = [64, 84, 121, 128, 129, 148, 149]
SHORT = {64: "Yogyakarta 2006", 84: "West Sumatra 2009", 121: "Pidie Jaya 2016", 128: "Lombok 2018",
         129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023"}


def load():
    E = pd.read_csv(TAB / "c02_estimasi.csv").set_index("estimand")
    PE = pd.read_csv(TAB / "c02_per_episode.csv")
    PE = PE[PE.utama].set_index("ep").loc[MAIN_EPS]
    H = pd.read_csv(TAB / "c03_honestdid.csv")
    return E, PE, H


# ── F1 maps ────────────────────────────────────────────────────────────────────────────────────────────────────
def f1_peta(PE: pd.DataFrame):
    t0 = time.time()
    R = pd.read_parquet(CLEAN / "c01_satuan_episode.parquet",
                        columns=["unit_id", "ep", "mmi", "adm1", "band", "keep_act", "samep"])
    R = R[R.ep.isin(MAIN_EPS)]
    U = pd.read_parquet(CLEAN_OLD / "units_titik.parquet", columns=["unit_id", "lon", "lat"])
    EP = pd.read_parquet(CLEAN / "c01_episode.parquet", columns=["ep", "label", "main_event", "mag", "main_date"])
    EP = EP[EP.ep.isin(MAIN_EPS)].set_index("ep")
    S = pd.read_parquet(CLEAN_OLD / "mmi_gempa_ringkas.parquet", columns=["event_id", "lat", "lon"]).set_index("event_id")
    EP["lat"], EP["lon"] = EP.main_event.map(S.lat), EP.main_event.map(S.lon)
    gpkg = CLEAN_OLD / "units_peta.gpkg"
    fig, axes = plt.subplots(4, 2, figsize=(7.4, 10.2))
    axes = axes.ravel()
    legend_items = [Patch(facecolor=COL["T"], edgecolor="none", label="Treated, MMI $\\geq$ VII"),
                    Patch(facecolor=COL["VI"], edgecolor="none", label="VI $\\leq$ MMI < VII (excluded)"),
                    Patch(facecolor=COL["Cs"], edgecolor="none", label="Comparison, IV $\\leq$ MMI < VI, same province"),
                    Patch(facecolor=COL["Cf"], edgecolor="none", label="IV $\\leq$ MMI < VI, other province"),
                    Patch(facecolor=COL["R"], edgecolor="#cccccc", label="MMI < IV"),
                    Patch(facecolor="white", edgecolor="#555555", hatch="////", label="Dropped: other shock $\\geq$ VI in window"),
                    Line2D([0], [0], marker="*", color="none", markerfacecolor=COL["accent"], markeredgecolor="black",
                           markersize=11, label="Main-shock epicentre")]
    for ax, ep in zip(axes[:7], MAIN_EPS):
        d = R[R.ep == ep].merge(U, on="unit_id", how="left")
        core = d[(d.mmi >= 4) & (d.samep | (d.mmi >= 6))]
        pad = 0.25
        minx, maxx = core.lon.min() - pad, core.lon.max() + pad
        miny, maxy = core.lat.min() - pad, core.lat.max() + pad
        G = gpd.read_file(gpkg, bbox=(minx, miny, maxx, maxy), columns=["unit_id"])
        G["geometry"] = G.geometry.simplify(0.004, preserve_topology=True)
        G = G.merge(d[["unit_id", "mmi", "band", "keep_act", "samep"]], on="unit_id", how="left")
        G["cls"] = np.select([G.band == "T", G.band == "VI", (G.band == "C") & G.samep.fillna(False),
                              G.band == "C"], ["T", "VI", "Cs", "Cf"], "R")
        for cls in ("R", "Cf", "Cs", "VI", "T"):
            g = G[G.cls == cls]
            if len(g):
                g.plot(ax=ax, color=COL[cls], edgecolor="none" if cls != "R" else "#d9d9d9", linewidth=0.1)
        drop = G[(G.cls != "R") & (G.keep_act == False)]  # noqa: E712
        if len(drop):
            drop.plot(ax=ax, facecolor="none", edgecolor="#555555", hatch="////", linewidth=0.0)
        ax.plot(EP.loc[ep, "lon"], EP.loc[ep, "lat"], marker="*", color=COL["accent"], markeredgecolor="black",
                markersize=11, linestyle="none", zorder=5)
        ax.set_xlim(minx, maxx); ax.set_ylim(miny, maxy)
        ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(True); s.set_linewidth(0.4); s.set_color("#999999")
        # counts = estimation sample (non-missing outcome in both waves), as in Table T1
        nT = int(PE.loc[ep, "n_T_bersih"]); nC = int(PE.loc[ep, "n_C_bersih"])
        ax.set_title(f"{SHORT[ep]} (M{EP.loc[ep, 'mag']:.1f}, {pd.Timestamp(EP.loc[ep, 'main_date']):%d %b %Y})\n"
                     f"T = {nT:,}, C = {nC:,} units (estimation sample)", fontsize=9)
        log.info(f"F1 {SHORT[ep]}: {len(G):,} polygons in bbox, T {nT}, C {nC} ({time.time() - t0:.0f} s)")
        del G
    # overview panel
    ax = axes[7]
    ax.scatter(U.lon, U.lat, s=0.05, color="#cfcfcf", rasterized=True, linewidths=0)
    for ep in MAIN_EPS:
        ax.plot(EP.loc[ep, "lon"], EP.loc[ep, "lat"], marker="*", color=COL["accent"], markeredgecolor="black",
                markersize=8, linestyle="none")
    offs = {64: (-3.0, -3.6), 84: (-1, 2.4), 121: (0.5, 1.4), 128: (2.5, -2.6), 129: (0.6, 2.2), 148: (-8, -2.2), 149: (0.8, -0.3)}
    for ep in MAIN_EPS:
        dx, dy = offs[ep]
        ax.annotate(SHORT[ep].split(" ")[0] if ep not in (84, 121) else ("W. Sumatra" if ep == 84 else "Pidie Jaya"),
                    (EP.loc[ep, "lon"], EP.loc[ep, "lat"]), xytext=(EP.loc[ep, "lon"] + dx, EP.loc[ep, "lat"] + dy),
                    fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.4, color="#777777"))
    ax.set_xlim(94, 142); ax.set_ylim(-12, 7); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_linewidth(0.4); s.set_color("#999999")
    ax.set_title("Unit centroids and the seven main shocks", fontsize=9)
    fig.legend(handles=legend_items, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.005), fontsize=8.5)
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    out = FIG / "fig_F1_peta_episode.pdf"
    fig.savefig(out, bbox_inches="tight", metadata=META); plt.close(fig)
    log.info(f"Output: {out.name} ({out.stat().st_size / 1e6:.2f} MB, {time.time() - t0:.0f} s)")

    # F1b: MMI histograms (units >= IV, actual-pair clean rows), per episode
    fig, axes = plt.subplots(2, 4, figsize=(11, 4.8), sharey=False)
    axes = axes.ravel()
    bins = np.arange(4.0, 9.6, 0.25)
    for ax, ep in zip(axes[:7], MAIN_EPS):
        d = R[(R.ep == ep) & (R.mmi >= 4) & R.keep_act]
        ds, df = d[d.samep], d[~d.samep]
        ax.hist(df.mmi, bins=bins, color=COL["Cf"], edgecolor="white", linewidth=0.3, label="other province")
        ax.hist(ds.mmi, bins=bins, color=COL["Cs"], edgecolor="white", linewidth=0.3, label="same province")
        ax.axvspan(6, 7, color="#000000", alpha=0.06, lw=0)
        for x in (6, 7):
            ax.axvline(x, color=COL["ink"], lw=0.6, ls=(0, (3, 2)))
        ax.set_yscale("log")
        ax.set_xlabel("Unit MMI (area-weighted mean)")
        ax.set_xlim(4, 9.5)
        nT = int((d.mmi >= 7).sum()); nVI = int(((d.mmi >= 6) & (d.mmi < 7)).sum()); nC = int(((d.mmi < 6) & d.samep).sum())
        ax.set_title(f"{SHORT[ep]}\n$\\geq$VII: {nT:,}; VI: {nVI:,}; IV–V same prov.: {nC:,}", fontsize=8)
    axes[0].set_ylabel("Units (log scale)"); axes[4].set_ylabel("Units (log scale)")
    axes[7].axis("off")
    axes[7].legend(handles=[Patch(facecolor=COL["Cs"], label="Same province as a treated unit"),
                            Patch(facecolor=COL["Cf"], label="Other province"),
                            Line2D([0], [0], color=COL["ink"], lw=0.6, ls=(0, (3, 2)), label="MMI VI and VII thresholds")],
                   loc="center", frameon=False)
    fig.tight_layout()
    out = FIG / "fig_F1b_sebaran_mmi.pdf"
    fig.savefig(out, bbox_inches="tight", metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}")


# ── F2 event study ─────────────────────────────────────────────────────────────────────────────────────────────
def f2_studi_peristiwa(E: pd.DataFrame):
    ks = [-5, -4, -3, -2, -1, 0]
    names = {-5: "lead_m5", -4: "lead_m4", -3: "lead_m3", -2: "lead_m2", 0: "tau"}
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    ax.axhline(0, color="#888888", lw=0.6)
    ax.axvspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
    for k in ks:
        if k == -1:
            ax.plot(k, 0, marker="o", color=COL["ink"], markerfacecolor="white", markersize=5)
            ax.text(k, 0.6, "ref.", ha="center", fontsize=7)
            continue
        r = E.loc[names[k]]
        ax.errorbar(k, r.estimasi_pp, yerr=[[r.estimasi_pp - r.ci95_fisher_lo_pp], [r.ci95_fisher_hi_pp - r.estimasi_pp]],
                    fmt="o", color=COL["ri"], markersize=5, capsize=3, lw=1)
        ax.text(k, r.ci95_fisher_hi_pp + 0.6, f"E={int(r.n_episode)}", ha="center", fontsize=7, color="#555555")
    r7 = E.loc["tau_lead7"]
    ax.errorbar(0.18, r7.estimasi_pp, yerr=[[r7.estimasi_pp - r7.ci95_fisher_lo_pp], [r7.ci95_fisher_hi_pp - r7.estimasi_pp]],
                fmt="s", color=COL["jk"], markersize=4.5, capsize=2, lw=0.9)
    ax.set_xticks(ks)
    ax.set_xticklabels(["$-5$", "$-4$", "$-3$", "$-2$", "$-1$", "0"])
    ax.set_xlabel("Census wave relative to the post-wave (0); $-1$ = pre-wave")
    ax.set_ylabel("Treated minus comparison,\nrelative to the pre-wave (pp)")
    ax.legend(handles=[Line2D([0], [0], marker="o", color=COL["ri"], lw=0, label="Equal-weight mean over episodes with the lead, placebo-in-time 95% interval"),
                       Line2D([0], [0], marker="s", color=COL["jk"], lw=0, label="$k=0$ on the 6 episodes with leads")],
              loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False, ncol=1)
    fig.tight_layout()
    out = FIG / "fig_F2_studi_peristiwa.pdf"
    fig.savefig(out, bbox_inches="tight", metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}")


# ── F3 HonestDiD ───────────────────────────────────────────────────────────────────────────────────────────────
def f3_honestdid(E: pd.DataFrame, H: pd.DataFrame):
    base = E.loc["tau", "dasar_pra_pp"]
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.3))
    for ax, delta, xl in zip(axes, ("rm", "sd"), ("$\\bar M$ (relative magnitudes)", "$M$ (smoothness, pp per wave$^2$)")):
        ax.axhline(0, color="#888888", lw=0.6)
        ax.axhline(base, color="#bbbbbb", lw=0.6, ls=(0, (3, 2)))
        for cov, dx, col, lab in (("ri", -0.03, COL["ri"], "Placebo covariance"), ("jk", 0.03, COL["jk"], "Jackknife covariance")):
            # rows with a missing mbar are the conventional (original) interval that honestdid appends; not plotted
            h = H[(H.delta == delta) & (H.kovarians == cov) & H.mbar.notna()].sort_values("mbar")
            if h.empty:
                continue
            x = np.arange(len(h)) + dx
            ax.vlines(x, 100 * h.lb, 100 * h.ub, color=col, lw=2.2 if cov == "ri" else 1.4)
            ax.plot(x, 100 * (h.lb + h.ub) / 2, marker="_", color=col, lw=0, markersize=8)
            ax.set_xticks(np.arange(len(h)))
            ax.set_xticklabels([f"{m:g}" if delta == "rm" else f"{100 * m:g}" for m in h.mbar])
        ax.text(ax.get_xlim()[1], base, "+100% of baseline ", va="bottom", ha="right", fontsize=7, color="#777777")
        ax.set_xlabel(xl)
        if delta == "rm":
            ax.set_ylabel("Robust 95% interval for $\\tau$,\nsix episodes with leads (pp)")
    axes[0].legend(handles=[Line2D([0], [0], color=COL["ri"], lw=2.2, label="Placebo covariance"),
                            Line2D([0], [0], color=COL["jk"], lw=1.4, label="Jackknife covariance")],
                   loc="lower left", frameon=False)
    fig.tight_layout()
    out = FIG / "fig_F3_honestdid.pdf"
    fig.savefig(out, metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}")


# ── F4 leave-one-out ───────────────────────────────────────────────────────────────────────────────────────────
def f4_buang_satu(E: pd.DataFrame, PE: pd.DataFrame):
    tau = E.loc["tau"]
    te = PE.tau_pp.to_numpy()
    loo = np.array([np.delete(te, i).mean() for i in range(len(te))])
    labels = [SHORT[e] for e in PE.index]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5), sharey=False)
    y = np.arange(len(te))[::-1]
    ax = axes[0]
    ax.axvline(0, color="#888888", lw=0.6)
    ax.axvline(tau.estimasi_pp, color=COL["ri"], lw=0.8, ls=(0, (3, 2)))
    sizes = 12 + 60 * PE.n_T_bersih / PE.n_T_bersih.max()
    ax.scatter(te, y, s=sizes, color=COL["ri"], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{l}\nT = {int(r.n_T_bersih):,}, C = {int(r.n_C_bersih):,}" for l, r in zip(labels, PE.itertuples())])
    ax.set_xlabel("$\\tau_e$: episode contrast (pp)")
    ax.set_title("Per-episode contrasts (marker size $\\propto$ treated units)", fontsize=8.5)
    ax = axes[1]
    ax.axvline(0, color="#888888", lw=0.6)
    ax.axvspan(tau.ci95_fisher_lo_pp, tau.ci95_fisher_hi_pp, color=COL["band"], alpha=0.6, lw=0)
    ax.axvline(tau.estimasi_pp, color=COL["ri"], lw=0.8, ls=(0, (3, 2)))
    ax.scatter(loo, y, s=28, color=COL["ri"], zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([f"without {l}" for l in labels])
    ax.set_xlabel("$\\tau_{(-e)}$: mean of the other six episodes (pp)")
    ax.set_title("Leave-one-out; band = placebo-in-time 95% interval of $\\tau$", fontsize=8.5)
    fig.tight_layout()
    out = FIG / "fig_F4_buang_satu.pdf"
    fig.savefig(out, bbox_inches="tight", metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}; loo values {np.round(loo, 3).tolist()} (c02 range [{tau.loo_min_pp:.3f}; {tau.loo_max_pp:.3f}])")


# ── F5 first stage ─────────────────────────────────────────────────────────────────────────────────────────────
def f5_tahap_pertama(E: pd.DataFrame, PE: pd.DataFrame):
    obs = PE[PE.F_T_pp.notna()]
    bands = [("F_VI_pp", "VI"), ("F_VII_pp", "VII"), ("F_VIII_pp", "VIII+")]
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.axhline(0, color="#888888", lw=0.6)
    x0 = np.arange(len(obs))
    w = 0.24
    cols = {"VI": COL["Cs"], "VII": COL["VI"], "VIII+": COL["T"]}
    for i, (c, lab) in enumerate(bands):
        v = obs[c].to_numpy()
        ax.bar(x0 + (i - 1) * w, np.nan_to_num(v), width=w, color=cols[lab], label=f"MMI {lab} vs IV–V")
        for xi, vi in zip(x0 + (i - 1) * w, v):
            if np.isnan(vi):
                ax.text(xi, 1, "n<10", rotation=90, ha="center", va="bottom", fontsize=6.5, color="#777777")
    ax.set_xticks(x0); ax.set_xticklabels([SHORT[e] for e in obs.index], fontsize=8)
    ax.set_ylabel("Share of units reporting an earthquake\nwith losses, band minus comparison (pp)")
    FT = E.loc["F_T"]
    ax.set_title(f"Pooled $\\geq$ VII vs IV–V: {FT.estimasi_pp:.1f} pp over {int(FT.n_episode)} observed episodes "
                 f"(CV3 SE {FT.se_cv3_pp:.1f})", fontsize=8.5)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    out = FIG / "fig_F5_tahap_pertama.pdf"
    fig.savefig(out, metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}")


# ── F6 per-episode levels by wave (exploratory, Stage F) ──────────────────────────────────────────────────────
def f6_level_per_episode():
    LV = pd.read_csv(TAB / "c10_level_per_gelombang.csv")
    waves = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
    xi = {w: i for i, w in enumerate(waves)}
    fig, axes = plt.subplots(4, 2, figsize=(7.2, 8.6), sharex=True)
    axes = axes.ravel()
    for ax, ep in zip(axes[:7], MAIN_EPS):
        d = LV[LV.episode == SHORT[ep]]
        post = int(d[d.k == 0].gelombang.iloc[0])
        ax.axvspan(xi[post] - 1, xi[post], color="#000000", alpha=0.06, lw=0)
        for g, col, mk, lab in (("T", COL["T"], "o", "Treated (MMI $\\geq$ VII)"), ("C", COL["VI"], "s", "Comparison (IV–V, same province)")):
            dg = d[d.kelompok == g].sort_values("gelombang")
            ax.plot([xi[w] for w in dg.gelombang], dg.rata_pp, marker=mk, color=col, lw=1.2, markersize=4.5,
                    markerfacecolor=col if g == "T" else "white", label=lab)
        nT = int(d[(d.kelompok == "T") & (d.k == 0)].n.iloc[0]); nC = int(d[(d.kelompok == "C") & (d.k == 0)].n.iloc[0])
        ax.set_title(f"{SHORT[ep]}: {nT:,} treated, {nC:,} comparison units", fontsize=8.5)
        ax.set_ylim(bottom=0)
        ax.set_xticks(range(len(waves))); ax.set_xticklabels(waves)
        ax.tick_params(labelbottom=True)
    for ax in axes[0:7:2]:
        ax.set_ylabel("Units reporting\na mass fight (%)")
    axes[7].axis("off")
    h, l = axes[0].get_legend_handles_labels()
    axes[7].legend(handles=h + [Patch(facecolor="#000000", alpha=0.06, label="Wave pair that contains the earthquake")],
                   loc="center", frameon=False, fontsize=8.5)
    fig.tight_layout()
    out = FIG / "fig_F6_level_per_episode.pdf"
    fig.savefig(out, bbox_inches="tight", metadata=META); plt.close(fig)
    log.info(f"Output: {out.name}")


def main() -> None:
    t0 = time.time()
    E, PE, H = load()
    f6_level_per_episode()
    f2_studi_peristiwa(E)
    f3_honestdid(E, H)
    f4_buang_satu(E, PE)
    f5_tahap_pertama(E, PE)
    f1_peta(PE)
    log.info(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
