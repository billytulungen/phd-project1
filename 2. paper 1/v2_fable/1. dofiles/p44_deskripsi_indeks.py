"""
p44_deskripsi_indeks.py  (v2_fable; deviation D85e, logged in log_deviasi_v3.md before this code)
-----------------------
Descriptive tables and figures of the exposure index. NO OUTCOME IS READ OR USED.
Sample: the 17,333 B11 units of D83 (unit list taken from p43_indeks_varian_B11.parquet), waves 2011-2024.
  (1) by wave: mean, SD, quantiles, share at zero, new component, share of unit-waves whose index fell;
  (2) variance: between and within units; share of within variation carried by the new component and by mu;
  (3) element by element: correlation of each variant with the baseline index, in levels and within unit
      (unit + wave effects removed), concentration (max / median, share of the top 1%);
  (4) catalogue: M >= 5 quakes since 2000 by magnitude and depth class, sequences, zones, quakes that enter the index;
  (5) share of the summed index contributed by each magnitude class, promotor index and Allen sibling;
  (6) figures: binned map (0.25 degree cells; no unit identifiers), kernel shapes, within-unit variation.
The age-weight function is the one of the frozen p41 script (function definition executed, nothing else).
Input : 4. cleandata/{p43_indeks_varian_B11.parquet, p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv,
        p04_ide3_krb_B11.dta (columns uid, wave, n_vil only)};
        00. input/hdx_cod_ab (province outlines, display only)
Output: 5. output/tables/p44_{gelombang,varians,varian,katalog,magnitudo}.csv;
        5. output/figures/fig_v5_{peta_indeks,kernel,dalam_desa}.pdf; 2. log/p44_deskripsi_indeks.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I p44_deskripsi_indeks.py   (no randomness)
"""
import ast
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import sparse

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p44_deskripsi_indeks")
BLEN, LN2 = 30.4375, np.log(2)
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
IPE = (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)      # AllenEtAl2012Rhypo (as in p42)
INK, SOFT, C1, C2, C3 = "#2f3e4e", "#9aa7b4", "#33658a", "#c0553a", "#7a9e7e"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})

V = pd.read_parquet(K.CLEAN / "p43_indeks_varian_B11.parquet")
YEARS = sorted(V.wave.unique())
NAMES = list(V.varian.unique())
uid = np.sort(V[V.varian == "dasar"].uid.unique())
N = len(uid)
G = {nm: V[V.varian == nm].pivot(index="uid", columns="wave", values="indeks").loc[uid, YEARS].to_numpy() for nm in NAMES}
Bn = {nm: V[V.varian == nm].pivot(index="uid", columns="wave", values="baru").loc[uid, YEARS].to_numpy() for nm in NAMES}
MU = V[V.varian == "dasar"].pivot(index="uid", columns="wave", values="mu").loc[uid, YEARS].to_numpy()
sd0 = G["dasar"].std(ddof=1)
log.info(f"units {N:,}; waves {YEARS}; variants {NAMES}; SD of the baseline index {sd0:.5f}")


def dm(A: np.ndarray) -> np.ndarray:
    Ai = A - A.mean(1, keepdims=True)
    return Ai - Ai.mean(0, keepdims=True)


# ── (1) by wave ───────────────────────────────────────────────────────────────────────────────────────────────
g = G["dasar"] / sd0
b = Bn["dasar"] / sd0
rec = []
for k, w in enumerate(YEARS):
    x = g[:, k]
    r = dict(gelombang=w, rerata=x.mean(), sd=x.std(ddof=1), p10=np.quantile(x, 0.10), median=np.median(x),
             p90=np.quantile(x, 0.90), p99=np.quantile(x, 0.99), maks=x.max(), pct_nol=100 * (x == 0).mean(),
             rerata_baru=b[:, k].mean(), pct_baru_positif=100 * (b[:, k] > 0).mean())
    r["pct_turun"] = 100 * (g[:, k] < g[:, k - 1]).mean() if k > 0 else np.nan
    r["pct_naik"] = 100 * (g[:, k] > g[:, k - 1]).mean() if k > 0 else np.nan
    rec.append(r)
x = g.ravel()
r = dict(gelombang="semua", rerata=x.mean(), sd=x.std(ddof=1), p10=np.quantile(x, 0.10), median=np.median(x),
         p90=np.quantile(x, 0.90), p99=np.quantile(x, 0.99), maks=x.max(), pct_nol=100 * (x == 0).mean(),
         rerata_baru=b.mean(), pct_baru_positif=100 * (b > 0).mean(),
         pct_turun=100 * (g[:, 1:] < g[:, :-1]).mean(), pct_naik=100 * (g[:, 1:] > g[:, :-1]).mean())
rec.append(r)
GEL = pd.DataFrame(rec)
n_zero_all = int((g == 0).all(axis=1).sum())

# ── (2) variance ──────────────────────────────────────────────────────────────────────────────────────────────
tot = ((g - g.mean()) ** 2).sum()
within_u = ((g - g.mean(1, keepdims=True)) ** 2).sum()
within_uw = (dm(g) ** 2).sum()
rb = np.corrcoef(dm(g).ravel(), dm(b).ravel())[0, 1]
rm = np.corrcoef(dm(g).ravel(), dm(MU / sd0).ravel())[0, 1]
rl = np.corrcoef(g.ravel(), (MU / sd0).ravel())[0, 1]
dg = g[:, 1:] - g[:, :-1]
VARI = pd.DataFrame([
    dict(butir="share of variance between units", nilai=1 - within_u / tot),
    dict(butir="share of variance within units", nilai=within_u / tot),
    dict(butir="share of variance left after unit and wave effects", nilai=within_uw / tot),
    dict(butir="SD of the index after unit and wave effects (panel SD units)", nilai=np.sqrt(within_uw / g.size)),
    dict(butir="within correlation, index and new component", nilai=rb),
    dict(butir="within R2, index on expected exposure mu", nilai=rm ** 2),
    dict(butir="level correlation, index and expected exposure mu", nilai=rl),
    dict(butir="mean wave-to-wave change (panel SD units)", nilai=dg.mean()),
    dict(butir="mean new component, waves 2014-2024 (panel SD units)", nilai=b[:, 1:].mean()),
    dict(butir="mean decay, waves 2014-2024 (panel SD units)", nilai=(dg - b[:, 1:]).mean()),
    dict(butir="units at zero in every wave", nilai=n_zero_all),
    dict(butir="units", nilai=N),
])

# ── (3) element by element ────────────────────────────────────────────────────────────────────────────────────
rec = []
for nm in NAMES:
    a = G[nm]
    pos = a[a > 0]
    srt = np.sort(a.ravel())
    rec.append(dict(varian=nm, r_tingkat=np.corrcoef(a.ravel(), G["dasar"].ravel())[0, 1],
                    r_dalam=np.corrcoef(dm(a).ravel(), dm(G["dasar"]).ravel())[0, 1],
                    r_baru_dalam=np.corrcoef(dm(Bn[nm]).ravel(), dm(Bn["dasar"]).ravel())[0, 1],
                    pct_nol=100 * (a == 0).mean(), maks_per_median=a.max() / np.median(pos),
                    porsi_1pct=srt[-max(1, len(srt) // 100):].sum() / srt.sum(),
                    pct_turun=100 * (a[:, 1:] < a[:, :-1]).mean(),
                    porsi_varians_dalam=(dm(a) ** 2).sum() / ((a - a.mean()) ** 2).sum()))
VARN = pd.DataFrame(rec)

# ── (4) catalogue and (5) contribution by magnitude ───────────────────────────────────────────────────────────
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, seq, mag, zones = Z["uid"], Z["tq"], Z["seq"], Z["mag"], Z["zone"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
cols = [WAVES.index(w) for w in YEARS]
Cq = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Cq) == len(tq) and (Cq.seq.to_numpy() == seq).all()
depth = Cq.depth.to_numpy(float)
rows = pd.Index(UID).get_indexer(uid)
assert (rows >= 0).all()

src = (HERE / "p41_kausal_bersyarat.py").read_text()
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "weights"]
NS = dict(np=np, EN=EN, NW=NW, BLEN=BLEN, MBLK=180, THETA=LN2 / 72, T_MULAI=T_MULAI)
exec(compile(ast.Module(body=fn, type_ignores=[]), "p41_weights", "exec"), NS)
W0 = NS["weights"](tq)[:, :NW]


def ipe(m, rh):
    c0, c1, c2, c4, m1, m2 = IPE
    rm_ = m1 + m2 * np.exp(m - 5.0)
    return c0 + c1 * m + c2 * np.log(np.sqrt(rh ** 2 + rm_ ** 2)) + np.where(rh > 50, c4 * np.log(np.maximum(rh, 50.0) / 50.0), 0.0)


qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
ii_, jj_, dd_ = [], [], []
for i0 in range(0, N, 2000):
    sl = slice(i0, min(i0 + 2000, N))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a_, b_ = np.nonzero(d <= 100.0)
    ii_.append(a_ + i0), jj_.append(b_), dd_.append(d[a_, b_])
ii, jj, dd = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del h, d
rh = np.sqrt(dd ** 2 + depth[jj] ** 2)
KM = sparse.csr_matrix((mag[jj] / rh ** 2, (ii, jj)), shape=(N, len(tq)))
KI = sparse.csr_matrix((np.maximum(ipe(mag[jj], rh) - 4, 0), (ii, jj)), shape=(N, len(tq)))
assert np.allclose(np.asarray(KM @ W0)[:, cols], G["dasar"], atol=1e-12), "index does not reproduce p43"
assert np.allclose(np.asarray(KI @ W0)[:, cols], G["allen"], atol=1e-9), "Allen index does not reproduce p43"

NVd = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "n_vil"])   # member villages only; no outcome column
NVd = NVd[NVd.uid.isin(uid)]
NV = NVd.groupby("wave").n_vil.apply(lambda x: (x > 1).mean())
since = tq >= T_MULAI
before_last = tq < EN[-1]
used = since & before_last
MB = [(5.0, 5.5), (5.5, 6.0), (6.0, 6.5), (6.5, 7.0), (7.0, 7.5), (7.5, 10.0)]
MLAB = ["5.0-5.4", "5.5-5.9", "6.0-6.4", "6.5-6.9", "7.0-7.4", "7.5+"]
wcol = W0[:, cols]                                                # quake x wave weights of the B11 waves
cp = np.asarray((KM.T @ np.ones(N)))                              # sum over units of the kernel, per quake
ci = np.asarray((KI.T @ np.ones(N)))
tot_p = (cp[:, None] * wcol).sum(1)                               # per quake: summed contribution over unit-waves
tot_i = (ci[:, None] * wcol).sum(1)
in100 = np.zeros(len(tq), bool)
in100[np.unique(jj)] = True
enters = (wcol.sum(1) > 0) & in100
rec = []
for (lo, hi), lab in zip(MB, MLAB):
    m = (mag >= lo) & (mag < hi)
    rec.append(dict(kelas_m=lab, n_gempa=int((m & used).sum()), n_masuk_indeks=int((m & enters).sum()),
                    porsi_indeks_promotor=tot_p[m].sum() / tot_p.sum(), porsi_indeks_allen=tot_i[m].sum() / tot_i.sum(),
                    median_kedalaman=float(np.median(depth[m & used])) if (m & used).any() else np.nan))
MAGdf = pd.DataFrame(rec)
shallow, mid, deep = depth <= 35, (depth > 35) & (depth <= 70), depth > 70
KAT = pd.DataFrame([
    dict(butir="quakes M >= 5 in the catalogue file (since 1990)", nilai=len(tq)),
    dict(butir="quakes M >= 5 from 1 Jan 2000 to the 2024 enumeration", nilai=int(used.sum())),
    dict(butir="quakes M >= 5 since 1 Jan 2000 (all)", nilai=int(since.sum())),
    dict(butir="... with epicentre within 100 km of a sample unit and positive weight in a 2011-2024 wave", nilai=int(enters.sum())),
    dict(butir="sequences (Gardner-Knopoff) among quakes since 2000", nilai=int(len(np.unique(seq[since])))),
    dict(butir="sequences among quakes that enter the index", nilai=int(len(np.unique(seq[enters])))),
    dict(butir="zones (Slab2 zones and one residual zone)", nilai=int(len(np.unique(zones)))),
    dict(butir="share of quakes since 2000 with M < 6", nilai=float((mag[used] < 6).mean())),
    dict(butir="share of quakes since 2000 with M < 7", nilai=float((mag[used] < 7).mean())),
    dict(butir="median depth, km", nilai=float(np.median(depth[used]))),
    dict(butir="share with depth <= 35 km", nilai=float(shallow[used].mean())),
    dict(butir="share with depth 35-70 km", nilai=float(mid[used].mean())),
    dict(butir="share with depth > 70 km", nilai=float(deep[used].mean())),
    dict(butir="unit-quake pairs within 100 km (all dates)", nilai=int(len(dd))),
    dict(butir="median number of quakes within 100 km with positive weight, per unit-wave",
         nilai=float(np.median(np.asarray(sparse.csr_matrix((np.ones(len(dd)), (ii, jj)), shape=KM.shape) @ (wcol > 0)).ravel()))),
    dict(butir="ratio of the per-quake term M/r^2 for M 8 to M 5 at equal distance", nilai=8 / 5),
    dict(butir="SD of the index, raw units (M per km^2)", nilai=sd0),
    dict(butir="hypocentral distance (km) at which one M 6 quake at age 0 contributes one SD", nilai=float(np.sqrt(6 / sd0))),
    dict(butir="contribution of one M 7 quake at 50 km at age 0, in SD", nilai=float(7 / 50 ** 2 / sd0)),
    dict(butir="share of units with more than one member village, minimum over waves", nilai=float(NV.min())),
    dict(butir="share of units with more than one member village, maximum over waves", nilai=float(NV.max())),
])

with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 90):
    log.info("(1) index by wave (panel SD units):\n" + GEL.round(4).to_string(index=False))
    log.info("(2) variance:\n" + VARI.round(4).to_string(index=False))
    log.info("(3) variants against the baseline index:\n" + VARN.round(4).to_string(index=False))
    log.info("(4) catalogue:\n" + KAT.round(4).to_string(index=False))
    log.info("(5) by magnitude class:\n" + MAGdf.round(4).to_string(index=False))
GEL.to_csv(K.TAB / "p44_gelombang.csv", index=False)
VARI.to_csv(K.TAB / "p44_varians.csv", index=False)
VARN.to_csv(K.TAB / "p44_varian.csv", index=False)
KAT.to_csv(K.TAB / "p44_katalog.csv", index=False)
MAGdf.to_csv(K.TAB / "p44_magnitudo.csv", index=False)

# ── (6a) binned map: mean index per 0.25 degree cell, by wave (no unit identifiers) ───────────────────────────
CELL = 0.25
lon, lat = Z["ulon"][rows], Z["ulat"][rows]
cx, cy = np.floor(lon / CELL), np.floor(lat / CELL)
cell = pd.DataFrame({"cx": cx, "cy": cy})
key = cell.groupby(["cx", "cy"]).ngroup().to_numpy()
ncell = key.max() + 1
cnt = np.bincount(key, minlength=ncell)
cxu = np.zeros(ncell)
cyu = np.zeros(ncell)
cxu[key], cyu[key] = cx, cy
log.info(f"map: {ncell:,} cells of {CELL} degrees; units per cell median {int(np.median(cnt))}, min {cnt.min()}, max {cnt.max()}")
try:
    import geopandas as gpd
    prov = gpd.read_file(K.INPUT / "hdx_cod_ab/gdb/idn_admin_boundaries.gdb", layer="idn_admin1")
    prov["geometry"] = prov.geometry.simplify(0.05)
except Exception as e:  # display only
    log.warning(f"province outlines not drawn: {e}")
    prov = None
pos_vals = g[g > 0]
norm = LogNorm(vmin=float(np.quantile(pos_vals, 0.02)), vmax=float(np.quantile(pos_vals, 0.995)))
fig, axs = plt.subplots(3, 2, figsize=(7.4, 6.4))
fig.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.15, hspace=0.16, wspace=0.05)
axs = axs.ravel()
for ax, (k, w) in zip(axs[:5], enumerate(YEARS)):
    if prov is not None:
        prov.boundary.plot(ax=ax, linewidth=0.25, color="#c5ccd3", zorder=1)
    mean = np.bincount(key, weights=g[:, k], minlength=ncell) / cnt
    z = mean <= 0
    ax.scatter((cxu[z] + 0.5) * CELL, (cyu[z] + 0.5) * CELL, s=2.2, marker="s", color="#d5d9dd", linewidths=0, zorder=2)
    sc = ax.scatter((cxu[~z] + 0.5) * CELL, (cyu[~z] + 0.5) * CELL, s=2.2, marker="s", c=mean[~z], cmap="YlGnBu",
                    norm=norm, linewidths=0, zorder=3)
    c = WAVES.index(w)
    new = (tq > EN[c - 1]) & (tq <= EN[c]) & (mag >= 6.5)
    ax.scatter(Z["qlon"][new], Z["qlat"][new], s=4 * (mag[new] - 5.5) ** 2.5, facecolors="none", edgecolors=C2,
               linewidths=0.5, zorder=4)
    ax.set_title(f"{w}", fontsize=9, loc="left", color=INK)
    ax.set_xlim(94.5, 141.5)
    ax.set_ylim(-11.5, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
ax = axs[5]
bins = np.logspace(np.log10(norm.vmin / 3), np.log10(pos_vals.max()), 45)
for k, w in enumerate(YEARS):
    x = g[:, k]
    ax.hist(x[x > 0], bins=bins, histtype="step", linewidth=0.9, color=plt.get_cmap("YlGnBu")(0.3 + 0.17 * k), label=str(w))
ax.set_xscale("log")
ax.set_xlabel("index (SD units, log scale; zeros not shown)")
ax.set_ylabel("villages")
ax.legend(frameon=False, fontsize=7, ncol=2)
cax = fig.add_axes([0.08, 0.085, 0.38, 0.012])
cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
cb.set_label("mean index in the cell (panel SD units)", fontsize=7.5)
cb.ax.tick_params(labelsize=7)
fig.savefig(K.FIG / "fig_v5_peta_indeks.pdf", dpi=300)
plt.close(fig)

# ── (6b) kernel shapes (formulas only) ────────────────────────────────────────────────────────────────────────
fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.6))
fig.subplots_adjust(left=0.07, right=0.985, top=0.9, bottom=0.2, wspace=0.34)
r_ = np.linspace(10, 140, 300)
shade = [0.35, 0.55, 0.75, 0.95]
for m, s in zip((5, 6, 7, 8), shade):
    axs[0].plot(r_, m / r_ ** 2 * 1e3, color=plt.get_cmap("Blues")(s), linewidth=1.2, label=f"M {m}")
    axs[1].plot(r_, np.maximum(ipe(float(m), r_) - 4, 0), color=plt.get_cmap("Oranges")(s), linewidth=1.2, label=f"M {m}")
axs[0].set_title("(a) index term, $M/r^2$ ($\\times 10^3$)", fontsize=8.5, loc="left")
axs[1].set_title("(b) sibling term, $\\max(I-4,0)$", fontsize=8.5, loc="left")
for ax in axs[:2]:
    ax.set_xlabel("hypocentral distance $r$ (km)")
    ax.legend(frameon=False, fontsize=7)
age = np.arange(0, 241)
for hl, s in zip((3, 6, 12), (0.45, 0.9, 0.65)):
    wv = np.where(age <= 180, np.exp(-LN2 / (12 * hl) * age), 0)
    axs[2].plot(age / 12, wv, color=plt.get_cmap("Greens")(s), linewidth=1.6 if hl == 6 else 1.0,
                label=f"{hl} years" + (" (index)" if hl == 6 else ""))
axs[2].plot(age / 12, np.where(age <= 180, 1.0, 0), color=SOFT, linewidth=1.0, linestyle="--", label="no decay")
axs[2].set_title("(c) weight by age", fontsize=8.5, loc="left")
axs[2].set_xlabel("years before enumeration")
axs[2].legend(frameon=False, fontsize=6.5, title="half-life", title_fontsize=6.5, loc="lower left")
axs[2].set_ylim(0, 1.08)
fig.savefig(K.FIG / "fig_v5_kernel.pdf")
plt.close(fig)

# ── (6c) within-unit variation ────────────────────────────────────────────────────────────────────────────────
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.7))
fig.subplots_adjust(left=0.08, right=0.985, top=0.9, bottom=0.19, wspace=0.28)
ax = axs[0]
xw = np.arange(len(YEARS))
ax.bar(xw - 0.2, g.mean(0), width=0.38, color=C1, label="index")
ax.bar(xw + 0.2, b.mean(0), width=0.38, color=C2, label="new component")
ax.set_xticks(xw)
ax.set_xticklabels([str(w) for w in YEARS])
ax.set_ylabel("mean (panel SD units)")
ax.set_title("(a) mean index and new component by wave", fontsize=8.5, loc="left")
ax.legend(frameon=False, fontsize=7)
ax = axs[1]
lim = 3.0
bins = np.linspace(-lim, lim, 81)
ax.hist(np.clip(dg.ravel(), -lim, lim), bins=bins, color=C1, alpha=0.85)
ax.axvline(0, color=INK, linewidth=0.6)
ax.set_yscale("log")
ax.set_xlabel("change from the previous wave (SD units; clipped at $\\pm 3$)")
ax.set_ylabel("village-waves (log scale)")
ax.set_title("(b) wave-to-wave changes, 2014-2024", fontsize=8.5, loc="left")
fig.savefig(K.FIG / "fig_v5_dalam_desa.pdf")
plt.close(fig)
log.info("figures written: fig_v5_peta_indeks.pdf, fig_v5_kernel.pdf, fig_v5_dalam_desa.pdf")
log.info("# done")
