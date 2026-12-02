"""
q53_gambar_v8.py  (v2_fable; deviation D192, logged BEFORE this code)
----------------
Two figures for draft v8, locked cell PU040, ShakeMap index 10 (intensity above V), unit + province x wave FE,
ln(population 2010) x wave by FWL; engine and data setup as q48 (SD of the stock from the full panel, held fixed).
  (a) binned scatter: residual y and residual Gs after FE and controls; 20 equal-count bins of residual Gs;
      points = bin mean of residual y + mean of y; line = OLS of the residuals (slope = main beta).
      Gate: slope = q40 (|db| < 1e-7).
  (b) leave-one-province-out: every province of the sample dropped in turn; b and 95% CI (district clusters, t(G-1)).
      Gate: dropping 72 and 52 equals q48 (|db| < 1e-7). All provinces are reported.
Output: 5. output/figures/fig_v8_{binscatter,buang_provinsi}.pdf; 5. output/tables/q53/q53_{bin,buang,cek}.csv
        (aggregates only); 2. log/q53_gambar_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q53_gambar_v8.py"
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB, FIG = V2 / "4. cleandata", V2 / "5. output/tables", V2 / "5. output/figures"
OUT = TAB / "q53"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q53_gambar_v8")
log.info("# q53 started (D192)")
W5 = [2011, 2014, 2018, 2021, 2024]
NBIN = 20
INK, MARK, GRID = "#1f2328", "#2f5d8a", "#d0d7de"
PROV = {"11": "Aceh", "12": "North Sumatra", "13": "West Sumatra", "14": "Riau", "15": "Jambi", "16": "South Sumatra",
        "17": "Bengkulu", "18": "Lampung", "19": "Bangka Belitung", "21": "Riau Islands", "31": "Jakarta", "32": "West Java",
        "33": "Central Java", "34": "Yogyakarta", "35": "East Java", "36": "Banten", "51": "Bali", "52": "West Nusa Tenggara",
        "53": "East Nusa Tenggara", "61": "West Kalimantan", "62": "Central Kalimantan", "63": "South Kalimantan",
        "64": "East Kalimantan", "65": "North Kalimantan", "71": "North Sulawesi", "72": "Central Sulawesi",
        "73": "South Sulawesi", "74": "Southeast Sulawesi", "75": "Gorontalo", "76": "West Sulawesi", "81": "Maluku",
        "82": "North Maluku", "91": "West Papua", "94": "Papua"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q53_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    """q48: two-way FE by alternating projections."""
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def resid(d):
    """Residual y and Gs after unit + province x wave FE and ln pop x wave (FWL)."""
    ui = np.unique(d.unit11_id, return_inverse=True)[1]
    gi = np.unique(d.prov + "_" + d.wave.astype(str), return_inverse=True)[1]
    ws = sorted(d.wave.unique())
    Zc = np.column_stack([(d.wave == w).to_numpy(float) * d.lnpop.to_numpy(float) for w in ws[1:]])
    A = demean(np.column_stack([d.y.to_numpy(float), d.Gs.to_numpy(float), Zc]), ui, gi)
    P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
    return A[:, :2] - A[:, 2:] @ P


def est(d):
    """b, district-clustered SE (CR1), G, 95% CI from t(G-1)."""
    R = resid(d)
    y_, x_ = R[:, 0], R[:, 1]
    b = float(x_ @ y_ / (x_ @ x_))
    e = y_ - b * x_
    kk = np.unique(d.kab, return_inverse=True)[1]
    G_ = int(kk.max() + 1)
    sc = np.bincount(kk, x_ * e, minlength=G_)
    se = float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * G_ / (G_ - 1)))
    t = stats.t.ppf(0.975, G_ - 1)
    return dict(b=b, se_kab=se, G_kab=G_, p_kab=float(2 * stats.t.sf(abs(b / se), G_ - 1)), ci_lo=b - t * se, ci_hi=b + t * se), R


# ═════ data (q48 setup, PU040 only) ═══════════════════════════════════════════════════════════════════════════
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
MEM = CW[["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
Q = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id", "wave", "y", "G_MMI_SM"])
units = Q.unit11_id.drop_duplicates()
units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
Q = Q[Q.unit11_id.isin(units)].join(SAT, on="unit11_id")
Q["prov"], Q["kab"] = Q.prov.astype(str), Q.kab.astype(str)
Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
SD = Q.G_MMI_SM.std(ddof=1)
Q["Gs"] = Q.G_MMI_SM / SD
log.info(f"PU040: {len(units):,} units, {len(Q):,} unit-waves; SD {SD:.6f}")

Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
r40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2) & (Q40.populasi == "PU040") & (Q40.indeks == "MMI_SM")].iloc[0]
Q48 = pd.read_csv(TAB / "q48/q48_buang.csv")
Q48 = Q48[(Q48.populasi == "PU040") & (Q48.indeks == "MMI_SM")].set_index("uji")

# ═════ (a) binned scatter ════════════════════════════════════════════════════════════════════════════════════
o, R = est(Q)
cek("C1 full-sample slope = q40", f"{o['b']:.8f} vs {r40.b:.8f}", abs(o["b"] - r40.b) < 1e-7 and abs(o["se_kab"] - r40.se_kab) < 1e-6)
ybar = float(Q.y.mean())
ry, rx = R[:, 0], R[:, 1]
bins = pd.qcut(pd.Series(rx).rank(method="first"), NBIN, labels=False).to_numpy()
B = pd.DataFrame({"bin": bins, "x": rx, "y": ry + ybar}).groupby("bin").agg(x=("x", "mean"), y=("y", "mean"), n=("x", "size"),
                                                                           x_min=("x", "min"), x_max=("x", "max")).reset_index()
B.to_csv(OUT / "q53_bin.csv", index=False)
log.info("bins:\n" + B.round(4).to_string(index=False))
fig, ax = plt.subplots(figsize=(6.2, 4.0), constrained_layout=True)
xs = np.linspace(B.x.min(), B.x.max(), 50)
ax.plot(xs, ybar + o["b"] * xs, color=INK, lw=1.2, zorder=2)
ax.scatter(B.x, B.y, s=30, color=MARK, edgecolor="white", linewidth=1.0, zorder=3)
ax.axhline(ybar, color=GRID, lw=0.8, zorder=1)
ax.set_xlabel("Shaking stock, residual (standard deviations)", color=INK)
ax.set_ylabel("Mass fight reported (percent), residual + mean", color=INK)
for s_ in ("top", "right"):
    ax.spines[s_].set_visible(False)
ax.tick_params(colors=INK)
fig.savefig(FIG / "fig_v8_binscatter.pdf")
plt.close(fig)
log.info("fig_v8_binscatter.pdf written")

# ═════ (b) leave-one-province-out ════════════════════════════════════════════════════════════════════════════
RB = []
for p_ in sorted(Q.prov.unique()):
    d = Q[Q.prov != p_]
    oo, _ = est(d)
    RB.append(dict(prov=p_, nama=PROV.get(p_, p_), n_satuan_buang=int(Q[Q.prov == p_].unit11_id.nunique()), **oo))
D = pd.DataFrame(RB)
for p_, uji in (("72", "tanpa_sulteng"), ("52", "tanpa_ntb")):
    a = D[D.prov == p_].iloc[0]
    cek(f"C2 drop {p_} = q48 {uji}", f"{a.b:.8f} vs {Q48.loc[uji].b:.8f}", abs(a.b - Q48.loc[uji].b) < 1e-7)
cek("C3 every province named", int(D.nama.eq(D.prov).sum()), not D.nama.eq(D.prov).any())
D.to_csv(OUT / "q53_buang.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("leave-one-province-out:\n" + D.round(4).to_string(index=False))
D = D.sort_values("b").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(6.2, 0.22 * len(D) + 1.0), constrained_layout=True)
yy = np.arange(len(D))
ax.hlines(yy, D.ci_lo, D.ci_hi, color=MARK, lw=1.2)
ax.scatter(D.b, yy, s=22, color=MARK, edgecolor="white", linewidth=1.0, zorder=3)
ax.axvline(o["b"], color=INK, lw=0.9, ls="--")
ax.axvline(0, color=GRID, lw=0.9)
ax.set_yticks(yy)
ax.set_yticklabels([f"{n} ({k:,})" for n, k in zip(D.nama, D.n_satuan_buang)], fontsize=7.5, color=INK)
ax.set_xlabel("Coefficient per SD of the shaking stock (percentage points), 95% CI", color=INK)
for s_ in ("top", "right"):
    ax.spines[s_].set_visible(False)
ax.tick_params(colors=INK)
fig.savefig(FIG / "fig_v8_buang_provinsi.pdf")
plt.close(fig)
log.info(f"fig_v8_buang_provinsi.pdf written; checks: {len(CEK)} passed\n# done (D192)")
