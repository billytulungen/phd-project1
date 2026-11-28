"""
d51_kausal_bersyarat_v4.py  (v2_fable; deviation D33, logged in log_deviasi_v3.md 02:00 before this code; exploratory)
--------------------------
Top-journal checks for the conditional causal reading of the D22 main estimator (R2 of d39, overlap 30):
  (a) cohort-specific ATT(g, l) and placebo k=-2, conditional RI (d34 draws, +-25%), recentred per statistic;
  (b) relative-magnitude sensitivity (Rambachan-Roth 2023, one pre-period, conservative construction of D24/d40):
      robust interval [lo - M*hi|pi|, hi + M*hi|pi|] for M in [0, 3]; breakdown M at which the upper end reaches
      1/4, 1/2 and 1 times the baseline; figure;
  (c) sup-t uniform band for (k=-2, l=0, l=1) from the joint conditional redraws saved by d39.
Input : as d48; 5. output/tables/{d39_tangga_v4.csv, d39_tarikan_v4.csv, d40_nol_kausal_v4.csv}
Output: 5. output/tables/{d51_kohort_v4.csv, d51_rm_v4.csv, d51_supt_v4.csv}; 5. output/figures/fig_F12_rm_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d51_kausal_bersyarat_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d51_kausal_bersyarat_v4")
T, MINC, SEED = 7, 30, 20261115
W = K.WAVES
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
TQ = stats.t.ppf(0.975, 16)

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())


def wide(col):
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
Yraw, Y0, D0 = wide("y"), wide("y_fe"), wide("d_fe").astype(int)
ti = np.arange(T)[None, :]
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)


def cell_fm2(Y):
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def dcdh_r2(Y, D, cell, Xm, minc=MINC, skipF=(), L_=2, P_=1):
    """copy of d48.dcdh_r2 without comparator exclusions"""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1) & ~np.isin(F, list(skipF))
    base0 = D1 == 0
    xok = np.isfinite(Xm).all(1)
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1]) & xok
        ca = cell[:, f - 1]
        cs = np.unique(ca[sw & (F == f) & ok])
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = ybase = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy) & xok
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (F > lim) & ok & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                Xc = Xm[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
                ybase += Y[s_i, a].sum()
            out[f"{kind}_{l}"] = 100 * num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"Ybase_{kind}_{l}"] = 100 * ybase / den if den else np.nan
    return out


D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D39 = D39[(D39.aturan_overlap == MINC) & (D39.anak_tangga == "R2")].set_index("horizon")
full = dcdh_r2(Y0, D0, cell_fm2(Y0), X)
assert abs(full["Effect_1"] - D39.loc["l=0", "tau_hat"]) < 1e-9

# ── (a) cohort-specific estimates ─────────────────────────────────────────────────────────────────────────────
COH = list(range(1, T))                                   # cohort index f (first treated wave), 2008..2024
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]


def stat_coh(Y, D):
    o, cf = {}, cell_fm2(Y)
    for f in COH:
        r = dcdh_r2(Y, D, cf, X, skipF=tuple(g for g in COH if g != f))
        for k, h in KEYS:
            o[f"{W[f]}|{h}"] = r[k]
            o[f"{W[f]}|{h}|N"] = r[f"N_{k}"]
            o[f"{W[f]}|{h}|base"] = r[f"Ybase_{k}"]
    return o


obs = stat_coh(Y0, D0)
# check: cohort contributions add up to the pooled estimate (estimator is additive over cohorts)
for k, h in KEYS:
    tot = sum(obs[f"{W[f]}|{h}"] * obs[f"{W[f]}|{h}|N"] for f in COH if obs[f"{W[f]}|{h}|N"] > 0)
    den = sum(obs[f"{W[f]}|{h}|N"] for f in COH)
    assert abs(tot / den - full[k]) < 1e-9, (h, tot / den, full[k])
log.info("check: cohort-specific estimates add up to the pooled R2 estimate")
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
dr = []
for b in np.where(sel)[0]:
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    dr.append(stat_coh(Y, Dd))
DR = pd.DataFrame(dr)
rows = []
for f in COH:
    for k, h in KEYS:
        key = f"{W[f]}|{h}"
        v, n_ = obs[key], obs[key + "|N"]
        if not n_:
            continue
        d = DR[key].to_numpy(float)
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rows.append(dict(kohort=W[f], horizon=h, b_tanpa_rekentering=v, b=v - m, lo=v - m - TQ * sd, hi=v - m + TQ * sd,
                         p=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()), N=int(n_), dasar=obs[key + "|base"],
                         tarikan=len(d)))
C = pd.DataFrame(rows)
C.to_csv(K.TAB / "d51_kohort_v4.csv", index=False)
log.info(f"(a) cohort-specific estimates (pp, recentred, conditional RI t16; {int(sel.sum())} redraws):\n"
         + C.round(3).to_string(index=False))

# ── (b) relative-magnitude sensitivity ────────────────────────────────────────────────────────────────────────
D40 = pd.read_csv(K.TAB / "d40_nol_kausal_v4.csv")
D40 = D40[D40.kolom == MINC].set_index("ukuran")
pl = D40.loc["plasebo"]
hipi = max(abs(pl.lo), abs(pl.hi))
base = D39.loc["l=0", "dasar"]
assert abs(D40.loc["l=0", "rm_1.0_hi"] - (D40.loc["l=0", "hi"] + hipi)) < 1e-9     # same construction as d40
Ms = np.round(np.arange(0, 3.01, 0.05), 2)
rm = []
for h in ("l=0", "l=1", "ATT"):
    r = D40.loc[h]
    for M in Ms:
        rm.append(dict(horizon=h, M=M, lo=r.lo - M * hipi, hi=r.hi + M * hipi))
RM = pd.DataFrame(rm)
RM.to_csv(K.TAB / "d51_rm_v4.csv", index=False)
for h in ("l=0", "ATT"):
    r = D40.loc[h]
    for q in (0.25, 0.5, 1.0):
        Mb = (q * base - r.hi) / hipi
        log.info(f"(b) {h}: upper end reaches {q:g} x baseline ({q * base:.2f} pp) at M = {Mb:.2f}")
log.info(f"(b) largest |placebo| inside its interval {hipi:.3f}; baseline {base:.3f}")

fig, ax = plt.subplots(figsize=(6.4, 3.8))
for h, c, lab in (("l=0", "#1B3A5C", "First census wave after"), ("l=1", "#8A9BB0", "Second census wave after")):
    x = RM[RM.horizon == h]
    ax.fill_between(x.M, x.lo, x.hi, color=c, alpha=0.25 if h == "l=0" else 0.15, lw=0, label=lab)
    ax.plot(x.M, x.hi, color=c, lw=1.2)
    ax.plot(x.M, x.lo, color=c, lw=1.2)
for q, ls in ((0.25, ":"), (0.5, "--"), (1.0, "-.")):
    ax.hlines(q * base, 0, 3, color="#C0392B", lw=0.8, ls=ls)
    ax.text(3.05, q * base, f"{q:g} x baseline", fontsize=7, va="center", ha="left", color="#C0392B")
ax.set_xlim(-0.05, 3.75)
ax.axhline(0, color="0.4", lw=0.6)
ax.set_xlabel(r"$\bar M$: post-earthquake violation relative to the largest pre-earthquake violation", fontsize=8)
ax.set_ylabel("Percentage points", fontsize=8)
ax.legend(frameon=False, fontsize=7.5, loc="lower left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
out = K.FIG / "fig_F12_rm_v4.pdf"
fig.savefig(out)
log.info(f"wrote {out}")

# ── (c) sup-t uniform band ────────────────────────────────────────────────────────────────────────────────────
T39 = pd.read_csv(K.TAB / "d39_tarikan_v4.csv")
s39 = (T39.n_berpindah_tarikan >= 0.75 * OBS_SW) & (T39.n_berpindah_tarikan <= 1.25 * OBS_SW)
H = ["k=-2", "l=0", "l=1"]
M3 = T39.loc[s39, [f"R2|{h}|{MINC}" for h in H]].to_numpy(float)
M3 = M3[np.isfinite(M3).all(1)]
mu, sdv = M3.mean(0), M3.std(0, ddof=1)
crit = float(np.quantile(np.abs((M3 - mu) / sdv).max(1), 0.95))
sup = [dict(horizon=h, tau_rc=D39.loc[h, "tau_rc"], lo=D39.loc[h, "tau_rc"] - crit * sdv[i],
            hi=D39.loc[h, "tau_rc"] + crit * sdv[i], kritis=crit, kritis_pointwise_t16=TQ) for i, h in enumerate(H)]
SU = pd.DataFrame(sup)
SU.to_csv(K.TAB / "d51_supt_v4.csv", index=False)
log.info(f"(c) sup-t critical value {crit:.3f} (pointwise t16 {TQ:.3f}); bands:\n" + SU.round(3).to_string(index=False))
log.info("# done")
