"""
q49c_peta_variasi_v8.py  (v2_fable; deviation D183, logged BEFORE this code; exposure only, no conflict outcome)
-----------------------
Maps of the variation in exposure that the v8 regressions use (index 10, intensity above V), estimation samples of q48b:
  (A) within-unit variation: standard deviation of the stock over the five censuses (what is left after unit effects);
  (B) identifying variation: root mean square of the residual stock after unit and province x wave effects and
      ln(pop 2010) x wave (FWL, engine of q48b), in units of SD(G) of the sample;
  (C) panel B zoomed to four regions.
The 0.25 g sample is mapped; the 0.40 g sample is residualised separately and outlined in the regional zooms.
Gate: sum of squared residual exposure in the 0.40 g sample and Central Sulawesi share = q48b (37.4 percent).
Output: 5. output/figures/fig_v8_peta_variasi{,_zoom}.{pdf,png}; 5. output/tables/q49c_variasi_satuan_ringkas.csv;
        2. log/q49c_peta_variasi_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q49c_peta_variasi_v8.py"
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
CLEAN, FIG, TAB = V2 / "4. cleandata", V2 / "5. output/figures", V2 / "5. output/tables"
log = K.get_log("q49c_peta_variasi_v8")
log.info("# q49c started (D183)")
W5 = [2011, 2014, 2018, 2021, 2024]
REG = {"Sumatra": (94.5, 106.5, -6.5, 6.5), "Java, Bali and Nusa Tenggara": (105.0, 126.0, -11.5, -5.5),
       "Sulawesi": (118.0, 126.5, -6.5, 2.5), "Maluku and Papua": (124.0, 141.5, -9.0, 3.0)}
NAT = (94.5, 141.5, -11.5, 6.5)
GREY, ZERO = "#e6e6e6", "#fff7bc"
PK = dict(linewidth=0, rasterized=True, aspect=None)


def demean(A, ui, gi, tol=1e-12, it=10000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


# ── samples and residual exposure (as q48b) ──────────────────────────────────────────────────────────────────
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)][["code", "unit11_id"]].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
UP = CW.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(n=("code", "size"), m=("pop_2010", "count"),
                                                                                    pop=("pop_2010", "sum"))
LENGKAP = set(UP.index[UP.n == UP.m])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"]).set_index("unit11_id")
SH = pd.read_csv(TAB / "q48/q48b_pangsa.csv")

RES = {}
for pop, fn in (("PU040", "q30_pop_pu040_v2.parquet"), ("PU025", "q30_pop_pu025_v2.parquet")):
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "G_MMI_SM"])
    Q = Q[Q.unit11_id.isin(LENGKAP)].join(SAT, on="unit11_id").sort_values(["unit11_id", "wave"]).reset_index(drop=True)
    Q["prov"] = Q.prov.astype(str)
    lnpop = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    sd = Q.G_MMI_SM.std(ddof=1)
    ui = np.unique(Q.unit11_id, return_inverse=True)[1]
    gi = np.unique(Q.prov + "_" + Q.wave.astype(str), return_inverse=True)[1]
    Zc = np.column_stack([(Q.wave == w).to_numpy(float) * lnpop for w in W5[1:]])
    A = demean(np.column_stack([Q.G_MMI_SM.to_numpy(float) / sd, Zc]), ui, gi)
    P = np.linalg.lstsq(A[:, 1:], A[:, :1], rcond=None)[0]
    Q["g"] = (A[:, :1] - A[:, 1:] @ P)[:, 0]
    s72 = (Q.prov == "72").to_numpy()
    share = float((Q.g[s72] ** 2).sum() / (Q.g ** 2).sum())
    ref = SH[(SH.populasi == pop) & (SH.indeks == "MMI_SM")].iloc[0].pangsa_var_72
    log.info(f"CHECK {pop}: Central Sulawesi share of residual variation {share:.4f} vs q48b {ref:.4f}")
    assert abs(share - ref) < 1e-6, "gate q48b"
    U_ = Q.groupby("unit11_id").agg(sd_within=("G_MMI_SM", "std"), rms_res=("g", lambda x: float(np.sqrt(np.mean(x ** 2)))))
    U_["sd_within"] = U_.sd_within / sd
    RES[pop] = U_
    log.info(f"{pop}: {len(U_):,} units; within SD (in SD(G)) median {U_.sd_within.median():.3f}, "
             f"residual RMS median {U_.rms_res.median():.3f}, p99 {U_.rms_res.quantile(0.99):.3f}; zero within {float((U_.sd_within == 0).mean()):.3f}")
pd.concat({k: v.describe().T for k, v in RES.items()}).to_csv(TAB / "q49c_variasi_satuan_ringkas.csv")

G = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg", layer="desa")
if G.crs.to_epsg() != 4326:
    G = G.to_crs(4326)
G["code"] = G.code2011.astype(str).str.zfill(10)
G = G.merge(CW, on="code", how="left")
for c in ("sd_within", "rms_res"):
    G[c] = G.unit11_id.map(RES["PU025"][c])
G["in40"] = G.unit11_id.isin(RES["PU040"].index)
G["geometry"] = G.geometry.simplify(0.002, preserve_topology=False)


def frame(ax, box):
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values():
        s_.set_linewidth(0.4); s_.set_color("#999999")


def vmap(ax, D, col, vmin, vmax):
    for sub, kw in ((D[D[col].isna()], dict(color=GREY)), (D[D[col] <= 1e-9], dict(color=ZERO)),
                    (D[D[col] > 1e-9], dict(column=col, cmap="PuRd", norm=LogNorm(vmin=vmin, vmax=vmax)))):
        if len(sub):
            sub.plot(ax=ax, **kw, **PK)


def cbar(fig, axes, vmin, vmax, label):
    sm = plt.cm.ScalarMappable(cmap="PuRd", norm=LogNorm(vmin=vmin, vmax=vmax))
    cb = fig.colorbar(sm, ax=axes, shrink=0.7, pad=0.02)
    cb.set_label(label, fontsize=8)
    cb.ax.tick_params(labelsize=7)


def save(fig, name):
    for e in ("pdf", "png"):
        out = FIG / f"{name}.{e}"
        fig.savefig(out, dpi=300, bbox_inches="tight")
        assert out.exists()
        log.info(f"output {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
    plt.close(fig)


pos = pd.concat([G.sd_within[G.sd_within > 1e-9], G.rms_res[G.rms_res > 1e-9]])
VMIN, VMAX = float(pos.quantile(0.01)), float(pos.max())
fig, axes = plt.subplots(2, 1, figsize=(10, 8.6), constrained_layout=True)
vmap(axes[0], G, "sd_within", VMIN, VMAX)
axes[0].set_title("A. Variation within units: standard deviation of the stock over the five censuses", fontsize=10, loc="left")
vmap(axes[1], G, "rms_res", VMIN, VMAX)
axes[1].set_title("B. Variation used by the regression: residual stock after unit and province-by-wave effects", fontsize=10, loc="left")
for ax in axes:
    frame(ax, NAT)
cbar(fig, axes.tolist(), VMIN, VMAX, "In standard deviations of the stock (log scale)")
save(fig, "fig_v8_peta_variasi")

fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.6), constrained_layout=True)
for ax, (nm, box) in zip(axes.ravel(), REG.items()):
    D = G.cx[box[0]:box[1], box[2]:box[3]]
    vmap(ax, D, "rms_res", VMIN, VMAX)
    if D.in40.any():
        gpd.GeoSeries(D[D.in40].dissolve().buffer(0.02).buffer(-0.02), crs=4326).boundary.plot(ax=ax, color="#08519c", linewidth=0.45, aspect=None)
    frame(ax, box)
    ax.set_title(nm, fontsize=10, loc="left")
cbar(fig, axes.ravel().tolist(), VMIN, VMAX, "Residual stock, root mean square in SD of the stock (log scale)")
save(fig, "fig_v8_peta_variasi_zoom")
log.info("# done (D183)")
