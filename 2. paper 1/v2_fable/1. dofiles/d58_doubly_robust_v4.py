"""
d58_doubly_robust_v4.py  (v2_fable; deviation D36, logged in log_deviasi_v3.md 2026-11-16 07:30 before this code)
-----------------------
Doubly robust (DR) version of the main estimator D22 (d38). Everything of D22 is kept: KRB 3-4 population, comparator
cells province x outcome status at F-2, overlap >= 30, the 13 2005 covariates (units with any missing covariate
excluded), the outcome regression m0 of D22 (OLS on comparators with cell fixed effects and a common beta), the d34
time redraws with conditional RI (+-25% of observed switchers), t16 intervals, CV3 beside.
Added: a propensity score P(switcher | X, cell) per cohort F and horizon sample, logit with cell fixed effects and
the 13 standardized covariates (IRLS, ridge 1e-6); comparators with p >= 0.995 get weight zero (drdid default trim;
as in DRDID::drdid_panel the outcome regression uses all comparators); odds weights p/(1-p) are normalized within
cell to the number of switchers of the cell, so the dCdH cell weights are unchanged.
  DR  (Sant'Anna and Zhao 2020, panel, traditional form): mean of (dy - m0) over switchers minus the weighted mean
      of (dy - m0) over comparators of the same cell.
  IPW : the same with dy in place of dy - m0.
  OR  : D22 itself (identity check against d38).
Balance after weighting: weighted switcher - comparator gap of each covariate (l = 0 sample) in SD of x, observed vs
the conditional redraws; the unweighted gap reproduces d41. Comparator Kish effective sample size and the largest
single weight share of a cell are logged.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet,
        d24_kovariat2005_v3.dta}, 5. output/tables/{d38_gabungan_v4.csv, d41_keseimbangan_kolom2_v4.csv}
Output: 5. output/tables/{d58_dr_v4.csv, d58_keseimbangan_dr_v4.csv, d58_tarikan_v4.csv}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d58_doubly_robust_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d58_doubly_robust_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TRIM, RIDGE, MAXIT = 0.995, 1e-6, 100
TQ = stats.t.ppf(0.975, ESTAR - 1)
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
EST = ("dr", "ipw", "or")
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
Yraw, Y0, D0 = wide("y"), wide("y_fe"), wide("d_fe").astype(int)
ti = np.arange(T)[None, :]
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
xok = np.isfinite(X).all(1)
assert int(xok.sum()) == 45980
sdx = X[xok].std(axis=0, ddof=1)
XS = np.where(xok[:, None], (X - np.nanmean(X[xok], 0)) / sdx, 0.0)
log.info(f"A1 population {n:,}; units with all 13 covariates {int(xok.sum()):,}")
DIAG: dict = {"nonconv": 0, "fits": 0, "trimmed": 0, "cells_all_trimmed": 0}


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    """province x status of Y at F-2 (column t holds Y[:, t-1]); 2 = none (identical to d38)."""
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def logit_fe(cidx: np.ndarray, Xs: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Logit of d on cell dummies and Xs by Newton-Raphson with a small ridge; returns fitted probabilities."""
    k = int(cidx.max()) + 1
    A = np.hstack([np.eye(k)[cidx], Xs])
    b = np.zeros(A.shape[1])
    cm = np.bincount(cidx, weights=d) / np.bincount(cidx)
    b[:k] = np.log(np.clip(cm, 1e-6, 1 - 1e-6) / (1 - np.clip(cm, 1e-6, 1 - 1e-6)))
    conv = False
    for _ in range(MAXIT):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        g = A.T @ (d - p) - RIDGE * b
        H = (A * (p * (1 - p))[:, None]).T @ A + RIDGE * np.eye(A.shape[1])
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            conv = True
            break
    DIAG["fits"] += 1
    DIAG["nonconv"] += int(not conv)
    return 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))


def dr_est(Y: np.ndarray, D: np.ndarray, minc: int = MINC, L_: int = 2, P_: int = 1, diag: bool = False) -> dict:
    """D22 sample and outcome regression; DR, IPW and OR effects; balance before/after weighting for l = 0."""
    Y = np.where(xok[:, None], Y, np.nan)
    cell2 = cell_fm2(Y)
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1)
    base0 = D1 == 0
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        ca = cell2[:, f - 1]
        cs = np.unique(ca[sw & (F == f) & ok])
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out: dict = {}
    bal_u, bal_w, ess, ncomp, wmax = np.zeros(len(COV)), np.zeros(len(COV)), 0.0, 0, 0.0
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = {e: 0.0 for e in EST}
            den = 0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell2[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (F > lim) & ok & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                # outcome regression of D22
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                Xc = X[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                js = np.searchsorted(uc, ca[s_i])
                r_s = dy[s_i] - (my[js] + (X[s_i] - mx[js]) @ beta)
                r_c = dy[c_i] - (my[inv] + (Xc - mx[inv]) @ beta)
                # propensity score within cell
                smp = s_i | c_i
                _, cidx = np.unique(ca[smp], return_inverse=True)
                p = logit_fe(cidx, XS[smp], s_i[smp].astype(float))
                pc = p[c_i[smp]]
                w = np.where(pc < TRIM, pc / (1 - pc), 0.0)
                DIAG["trimmed"] += int((pc >= TRIM).sum())
                ns_c = np.bincount(js, minlength=len(uc))
                sw_c = np.bincount(inv, weights=w, minlength=len(uc))
                dead = (ns_c > 0) & (sw_c <= 0)
                DIAG["cells_all_trimmed"] += int(dead.sum())
                wn = np.where(sw_c[inv] > 0, w * ns_c[inv] / np.where(sw_c[inv] > 0, sw_c[inv], 1), 0.0)
                keep_s = ~dead[js]
                num["dr"] += r_s[keep_s].sum() - (wn * r_c).sum()
                num["ipw"] += dy[s_i][keep_s].sum() - (wn * dy[c_i]).sum()
                num["or"] += r_s.sum()
                den += int(keep_s.sum())
                if kind == "Effect" and l == 1:
                    bal_w += X[s_i][keep_s].sum(0) - (wn[:, None] * Xc).sum(0)
                    bal_u += X[s_i].sum(0) - (ns_c[inv][:, None] / cnt[inv][:, None] * Xc).sum(0)
                    if diag:
                        for q in range(len(uc)):
                            wq = wn[inv == q]
                            if wq.sum() > 0:
                                ess += wq.sum() ** 2 / (wq ** 2).sum()
                                wmax = max(wmax, wq.max() / wq.sum())
                        ncomp += int(c_i.sum())
            for e in EST:
                out[f"{e}|{kind}_{l}"] = num[e] / den if den else np.nan
            out[f"N|{kind}_{l}"] = den
            if kind == "Effect" and l == 1:
                out["bal_u"], out["bal_w"] = bal_u / den / sdx, bal_w / den / sdx
                out["ess"], out["ncomp"], out["wmax"] = ess, ncomp, wmax
    return out


def stat(Y: np.ndarray, D: np.ndarray, diag: bool = False) -> dict:
    r = dr_est(Y, D, diag=diag)
    o = {}
    for e in EST:
        for k, h in KEYS:
            o[f"{e}|{h}"] = 100 * r[f"{e}|{k}"]
        n0, n1 = r["N|Effect_1"], r["N|Effect_2"]
        o[f"{e}|ATT"] = (n0 * o[f"{e}|l=0"] + n1 * o[f"{e}|l=1"]) / (n0 + n1)
    for k, h in KEYS:
        o[f"N|{h}"] = r[f"N|{k}"]
    for j, c in enumerate(COV):
        o[f"bu|{c}"], o[f"bw|{c}"] = r["bal_u"][j], r["bal_w"][j]
    o.update(ess=r["ess"], ncomp=r["ncomp"], wmax=r["wmax"])
    return o


obs = stat(Y0, D0, diag=True)
log.info("observed: " + str({k: round(float(v), 4) for k, v in obs.items()}))
log.info(f"diagnostics observed: {DIAG}; comparators l=0 {obs['ncomp']:,}, Kish ESS {obs['ess']:,.0f}, "
         f"largest weight share in a cell {obs['wmax']:.3f}")

# identity checks: OR = D22 (d38), unweighted gap = d41
M38 = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M38 = M38[M38.aturan_overlap == MINC].set_index("horizon")
for h in ("k=-2", "l=0", "l=1", "ATT"):
    assert abs(obs[f"or|{h}"] - M38.loc[h, "tau_hat"]) < 1e-9, (h, obs[f"or|{h}"], M38.loc[h, "tau_hat"])
M41 = pd.read_csv(K.TAB / "d41_keseimbangan_kolom2_v4.csv")
M41 = M41[M41.ri == "bersyarat"].set_index("kovariat")
for c in COV:
    assert abs(obs[f"bu|{c}"] - M41.loc[c, "teramati"]) < 1e-9, (c, obs[f"bu|{c}"], M41.loc[c, "teramati"])
log.info("check: OR reproduces D22 (d38, overlap 30) and the unweighted gap reproduces d41")

Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = np.where((nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW))[0]
log.info(f"conditional redraws: {len(sel)}")
draws = []
for i, b in enumerate(sel):
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    draws.append(stat(Y, Dd) | {"tarikan": int(b)})
    if (i + 1) % 50 == 0:
        log.info(f"  {i + 1}/{len(sel)} draws; {DIAG}")
DR = pd.DataFrame(draws)
DR.to_csv(K.TAB / "d58_tarikan_v4.csv", index=False)

eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
reps = []
for e in eps:
    Yk = Y0.copy()
    Yk[ep == e] = np.nan
    reps.append(stat(Yk, D0))
RP = pd.DataFrame(reps, index=eps)

rows = []
for e in EST:
    for h in ("k=-2", "l=0", "l=1", "ATT"):
        key = f"{e}|{h}"
        v = obs[key]
        loo = RP[key].to_numpy(float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - v) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum()))
        d = DR[key].to_numpy(float)
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rc = v - m
        rows.append(dict(estimator=e, horizon=h, tau_hat=v, rata_tarikan=m, rc=rc, sd_ri=sd, lo=rc - TQ * sd,
                         hi=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()),
                         se_cv3=se, lo_cv3=v - TQ * se, hi_cv3=v + TQ * se, tarikan=len(d),
                         N=obs[f"N|{h if h != 'ATT' else 'l=0'}"]))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d58_dr_v4.csv", index=False)
log.info("DR / IPW / OR (pp; rc = recentred on conditional redraws, t16 interval):\n" + R.round(3).to_string(index=False))

brows = []
for tag, nm in (("bu", "sebelum_bobot"), ("bw", "sesudah_bobot")):
    o = np.array([obs[f"{tag}|{c}"] for c in COV])
    d = DR[[f"{tag}|{c}" for c in COV]].to_numpy(float)
    m, sd = d.mean(0), d.std(0, ddof=1)
    z, zb = (o - m) / sd, (d - m) / sd
    for j, c in enumerate(COV):
        brows.append(dict(bobot=nm, kovariat=c, teramati=o[j], rata_tarikan=m[j], sd_tarikan=sd[j], z=z[j],
                          p_ri=float((np.abs(d[:, j] - m[j]) >= abs(o[j] - m[j]) - 1e-12).mean())))
    jo = float((z ** 2).sum())
    brows.append(dict(bobot=nm, kovariat="gabungan (jumlah z^2)", teramati=jo,
                      p_ri=float(((zb ** 2).sum(1) >= jo - 1e-12).mean())))
B = pd.DataFrame(brows)
B.to_csv(K.TAB / "d58_keseimbangan_dr_v4.csv", index=False)
log.info("balance before/after weighting (SD of x, l = 0 sample):\n" + B.round(3).to_string(index=False))

# reading rule of D36
g = R.set_index(["estimator", "horizon"])
for h in ("k=-2", "l=0"):
    dr, orr = g.loc[("dr", h)], g.loc[("or", h)]
    ok = (orr.lo <= dr.rc <= orr.hi) and (dr.lo <= orr.rc <= dr.hi)
    log.info(f"D36 rule {h}: DR {dr.rc:.2f} [{dr.lo:.2f}; {dr.hi:.2f}] vs D22 {orr.rc:.2f} [{orr.lo:.2f}; {orr.hi:.2f}]"
             f" -> {'sejalan' if ok else 'BERBEDA'}")
log.info(f"final diagnostics: {DIAG}")
log.info("# done")
