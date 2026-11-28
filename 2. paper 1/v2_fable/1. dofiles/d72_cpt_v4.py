"""
d72_cpt_v4.py  (v2_fable; deviation D42 with amendment D42a, both logged in log_deviasi_v3.md before this code;
                plan: quality_reports/plans/2026-11-16_tren_paralel_bersyarat_D42.md)
-------------
Conditional parallel trends (CPT) with time-invariant covariates. Every estimator re-estimated with the same
covariates and the diagnostics of the plan. Recentring of the primary estimator: d72b. HonestDiD and pre-test power:
d73. Validation against Stata (drdid, did_imputation): d72_validasi.do. Tables and figures: d74.

Population: KRB 3-4 units with all 13 2005 covariates (45,980). Outcome y_fe (first exposure at MMI >= VI, later
shaking censored). Shaken units of province x cohort cells with fewer than 30 not-yet-shaken comparison units
observed at F and F-1 are not used as treated units (West Sumatra, 2011 cohort); they stay available as not-yet
comparisons before their shaking. X = 13 characteristics of 2005, fixed before treatment for every unit (all units
are unshaken in 2005); XnoY drops the three 2005 outcome items (conf_any, crime_theft, crime_assault).
Province enters as exact strata: comparisons only within the provinces of the cohort, province effects in every
regression.

PRIMARY (fixed in D42a): dCdH-X = first switchers vs not-yet switchers within province, long differences from F-1,
outcome regression of the comparison units' change on X with province effects (no propensity score, no F-2 cells).

Sensitivity estimators (same long differences from F-1 before and after the shock):
  dCdH-X variants   comparison: not yet shaken / later shaken only (shaken by 2024); covariates X / XnoY / none.
  CS-DR, IPW, OR    Callaway-Sant'Anna group-time ATT with the panel DR estimator of Sant'Anna and Zhao (2020)
                    (logit PS with province effects, ridge 1e-6, p >= 0.995 trimmed; OLS outcome regression),
                    comparison not yet shaken at max(t, g) / never shaken / later shaken only; covariate sets
                    none / X / XnoY / X + status of Y at F-2. Event-time weights = shaken units of each cohort.
  BJS-X, BJS        imputation with unit and province x wave effects (and X x wave), fitted on untreated
                    observations; pre-shock coefficients by holding out waves F-1..F-k jointly (Liu, Wang and Xu
                    2024; k <= 4 with X, for run time); units with no untreated observation left are not imputed.
  SA-X, TWFE-X      Sun-Abraham (never-shaken control cohort) and TWFE event study with X x wave.
  PPML-prov         multiplicative parallel trends within province (D42a: with X the Poisson fit explodes):
                    Y_{F+e}(0) = Y_{F-1} * (comparison mean at F+e)/(comparison mean at F-1), provinces with a zero comparison mean dropped.
  D22               main estimator of the paper (F-2 cells), not recentred, for reference (identity check d38/d43).
  LDV-X             lagged-outcome adjustment (Y_{F-1}, Y_{F-2}, X, province) beside DiD-OR on the same units:
                    bracketing in the sense of Ding and Li (2019), read as sensitivity only.
Balanced cohorts: the primary estimator on cohorts 2011-2021 (F-2, F, F+1) and 2014-2021 (F-3, F-2, F, F+1).
Mean-reversion benchmark: transition model of Y_t on Y_{t-1}, Y_{t-2}, X and province x wave fitted on never-shaken
units; predicted change from F-2 to F-1 of the shaken units minus that of their not-yet comparisons.
Inference: delete-one-earthquake jackknife (CV3), t16, effective earthquakes E beside each coefficient; joint
placebo test by Hotelling F(k, G-k) with the jackknife covariance; equivalence of placebos: 90% interval inside
+-0.87 pp.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta},
        5. output/tables/{d38_gabungan_v4.csv, d43_tren_paralel_v4.csv} (identity checks)
Output: 5. output/tables/{d72_cpt_v4.csv, d72_jk_vektor_v4.csv, d72_uji_gabungan_v4.csv, d72_keseimbangan_v4.csv}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d72_cpt_v4.py"
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

T, MINC, TOL = 7, 30, 1e-8
TQ = stats.t.ppf(0.975, 16)
TQ90 = stats.t.ppf(0.95, 16)
DELTA = 0.87
TRIM, RIDGE, MAXIT = 0.995, 1e-6, 100
LMAX, PMAX = 5, 5
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
XCOLS = {"none": [], "X": list(range(13)), "XnoY": list(range(10)), "X+F2": list(range(13))}

# ── data (module level so that worker processes load it as well) ─────────────────────────────────────────────
_L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "t", "prov", "y_fe", "d_fe", "ep_fe"])
_KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
_L = _L[_L.uid.isin(_KRB[_KRB == 1].index)]
_X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
_X = _X[_X.notna().all(axis=1)]
_L = _L[_L.uid.isin(_X.index)]
UIDS = np.sort(_L.uid.unique())
N = len(UIDS)


def _wide(c: str) -> np.ndarray:
    return _L.pivot(index="uid", columns="t", values=c).reindex(index=UIDS, columns=range(1, T + 1)).to_numpy(float)


_U1 = _L[_L.t == 1].set_index("uid").reindex(UIDS)
PROV = _U1.prov.to_numpy(int)
EP = _U1.ep_fe.to_numpy(int)
Y0 = _wide("y_fe")
D0 = _wide("d_fe").astype(int)
XR = _X.reindex(UIDS).to_numpy(float)
XS = (XR - XR.mean(0)) / XR.std(0, ddof=1)
PCODE = np.unique(PROV, return_inverse=True)[1]
NP = int(PCODE.max()) + 1


def first_switch(D: np.ndarray):
    """0-based column of first treatment F (T+99 if never), switchers sw (untreated at the first wave), base0."""
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    base0 = D1 == 0
    sw = base0 & (F < T) & (F >= 1)
    return F, sw, base0


def overlap_drop(Y: np.ndarray, F: np.ndarray, sw: np.ndarray, base0: np.ndarray) -> np.ndarray:
    """Switchers in province x cohort cells with fewer than MINC not-yet comparison units observed at F and F-1."""
    out = np.zeros(len(F), bool)
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        cnt = np.bincount(PCODE[base0 & (F > f) & ok], minlength=NP)
        out |= sw & (F == f) & (cnt[PCODE] < MINC)
    return out


def comp_mask(F: np.ndarray, base0: np.ndarray, lim: int, ctrl: str) -> np.ndarray:
    """Comparison units: not yet shaken at wave lim (notyet), never shaken (never), or shaken later only (later)."""
    if ctrl == "notyet":
        return base0 & (F > lim)
    if ctrl == "never":
        return base0 & (F > T)
    return base0 & (F > lim) & (F < T)


def pdum(idx: np.ndarray) -> np.ndarray:
    up, inv = np.unique(PCODE[idx], return_inverse=True)
    return np.eye(len(up))[inv]


def design(idx: np.ndarray, xset: str, extra: np.ndarray | None = None) -> np.ndarray:
    A = [pdum(idx)]
    if XCOLS[xset]:
        A.append(XS[idx][:, XCOLS[xset]])
    if extra is not None:
        A.append(extra)
    return np.hstack(A)


def logit(A: np.ndarray, d: np.ndarray) -> tuple[np.ndarray, bool]:
    """Logit of d on A by Newton-Raphson with ridge RIDGE; fitted probabilities and convergence flag."""
    b = np.zeros(A.shape[1])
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
    return 1 / (1 + np.exp(-np.clip(A @ b, -30, 30))), conv


# ── CS group-time ATT (DR / IPW / OR) ────────────────────────────────────────────────────────────────────────
def cs_cell(Y, F, sw, base0, keep, f, b, ctrl, xset, f2col=None, bal=False):
    a = f - 1
    if b < 0 or b >= T or b == a:
        return None
    dy = Y[:, b] - Y[:, a]
    ok = np.isfinite(dy)
    tr = sw & (F == f) & ok & keep
    if not tr.any():
        return None
    co = comp_mask(F, base0, max(b, f), ctrl) & ok
    co &= np.isin(PCODE, np.unique(PCODE[tr]))
    tr &= np.isin(PCODE, np.unique(PCODE[co]))
    if not tr.any():
        return None
    idx = np.where(tr | co)[0]
    d = tr[idx].astype(float)
    extra = None
    if xset == "X+F2":
        s2 = f2col[idx]
        extra = np.column_stack([(s2 == 1).astype(float), (s2 == 2).astype(float)])
    A = design(idx, xset, extra)
    p, conv = logit(A, d)
    c = d == 0
    t = ~c
    yi = dy[idx]
    m = A @ np.linalg.lstsq(A[c], yi[c], rcond=None)[0]
    w = np.where(c & (p < TRIM), p / (1 - p), 0.0)
    nT, sw_ = int(t.sum()), w.sum()
    out = dict(n=nT, conv=conv, ncomp=int(c.sum()),
               dr=(yi[t] - m[t]).sum() - nT * (w * (yi - m)).sum() / sw_,
               ipw=yi[t].sum() - nT * (w * yi).sum() / sw_,
               orr=(yi[t] - m[t]).sum(),
               ess=float(sw_ ** 2 / (w ** 2).sum()), wmax=float(w.max() / sw_))
    if bal:
        Xi = XS[idx]
        sd = Xi.std(0, ddof=1)
        out["bu"] = (Xi[t].mean(0) - Xi[c].mean(0)) / sd
        out["bw"] = (Xi[t].mean(0) - (w[:, None] * Xi).sum(0) / sw_) / sd
    return out


def cs_es(Y, D, ctrl="notyet", xset="X", horizons=None, bal=False, cohorts=None):
    F, sw, base0 = first_switch(D)
    keep = ~overlap_drop(Y, F, sw, base0)
    f2 = np.full(Y.shape, 2, int)
    f2[:, 1:] = np.where(np.isfinite(Y[:, :-1]), (Y[:, :-1] > 0).astype(int), 2)
    horizons = horizons if horizons is not None else [e for e in range(-PMAX - 1, LMAX + 1) if e != -1]
    res, bals = {}, []
    for e in horizons:
        acc = {"dr": 0.0, "ipw": 0.0, "orr": 0.0, "n": 0}
        for f in np.unique(F[sw & keep]):
            if cohorts is not None and f not in cohorts:
                continue
            r = cs_cell(Y, F, sw, base0, keep, f, f + e, ctrl, xset, f2[:, f - 1], bal=bal and e == 0)
            if r is None:
                continue
            for k in ("dr", "ipw", "orr", "n"):
                acc[k] += r[k]
            if bal and e == 0:
                bals.append(dict(f=int(f), **{k: r[k] for k in ("n", "ncomp", "ess", "wmax", "conv", "bu", "bw")}))
        if acc["n"]:
            for k in ("dr", "ipw", "orr"):
                res[(k, e)] = acc[k] / acc["n"]
            res[("n", e)] = acc["n"]
    return (res, bals) if bal else res


# ── dCdH with outcome regression within province (PRIMARY), PPML version, and D22 ───────────────────────────
def dcdh_or(Y, D, cells="prov", ctrl="notyet", xset="X", L_=LMAX + 1, P_=PMAX, cohorts=None, ppml=False):
    F, sw, base0 = first_switch(D)
    keep = ~overlap_drop(Y, F, sw, base0)
    if cells == "prov":
        cellm = np.repeat(PCODE[:, None], T, 1)
    else:
        s = np.full(Y.shape, 2, int)
        s[:, 1:] = np.where(np.isfinite(Y[:, :-1]), (Y[:, :-1] > 0).astype(int), 2)
        cellm = PCODE[:, None] * 3 + s
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        ca = cellm[:, f - 1]
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in np.unique(ca[sw & (F == f) & ok]) if cnt.get(c, 0) < MINC]
    xc = XCOLS[xset]
    out = {}
    for kind, rng in (("E", range(1, L_ + 1)), ("P", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(F[sw]):
                if cohorts is not None and f not in cohorts:
                    continue
                a = f - 1
                b = f - 1 + l if kind == "E" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T or lim >= T:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "P":
                    ok &= np.isfinite(Y[:, lim])
                ca = cellm[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                if cells == "prov":
                    s_i &= keep
                c_i = comp_mask(F, base0, lim, ctrl) & ok & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                if ppml:
                    # multiplicative trends are undefined where the comparison mean is zero at a or b: such
                    # provinces are dropped for this cohort and horizon
                    pos = [p_ for p_ in np.unique(PCODE[c_i])
                           if Y[c_i & (PCODE == p_), a].mean() > 0 and Y[c_i & (PCODE == p_), b].mean() > 0]
                    c_i &= np.isin(PCODE, pos)
                    s_i &= np.isin(PCODE, pos)
                    if not s_i.any():
                        continue
                    # D42a deviation logged: with X the Poisson predictions explode for units with extreme
                    # covariates, so the ratio of comparison means is taken within province (no X)
                    idx_s = np.where(s_i)[0]
                    mb = pd.Series(Y[c_i, b]).groupby(PCODE[c_i]).mean()
                    ma = pd.Series(Y[c_i, a]).groupby(PCODE[c_i]).mean()
                    ratio = (mb / ma).reindex(PCODE[idx_s]).to_numpy()
                    num += (Y[idx_s, b] - Y[idx_s, a] * ratio).sum()
                    den += len(idx_s)
                    continue
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                js = np.searchsorted(uc, ca[s_i])
                adj = my[js]
                if xc:
                    Xc = XR[c_i][:, xc]
                    mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                    beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                    adj = adj + (XR[s_i][:, xc] - mx[js]) @ beta
                num += (dy[s_i] - adj).sum()
                den += int(s_i.sum())
            e = l - 1 if kind == "E" else -1 - l
            if den:
                out[("est", e)] = num / den
                out[("n", e)] = int(den)
    return out


# ── BJS imputation with (or without) X x wave; joint leave-out placebos ──────────────────────────────────────
def demean2(M, gi, gp, ni, np_):
    M = M.copy()
    ci = np.maximum(np.bincount(gi, minlength=ni), 1).astype(float)
    cp = np.maximum(np.bincount(gp, minlength=np_), 1).astype(float)
    for _ in range(5000):
        step = 0.0
        for g, c, k in ((gi, ci, ni), (gp, cp, np_)):
            for j in range(M.shape[1]):
                mu = np.bincount(g, weights=M[:, j], minlength=k) / c
                M[:, j] -= mu[g]
                step = max(step, float(np.abs(mu).max()))
        if step < 1e-10:
            break
    return M


def fe_fit(y, gi, gp, ni, np_):
    ci = np.bincount(gi, minlength=ni).astype(float)
    cp = np.bincount(gp, minlength=np_).astype(float)
    a, lam = np.zeros(ni), np.zeros(np_)
    for _ in range(20000):
        a = np.bincount(gi, weights=y - lam[gp], minlength=ni) / np.maximum(ci, 1)
        new = np.bincount(gp, weights=y - a[gi], minlength=np_) / np.maximum(cp, 1)
        if np.max(np.abs(new - lam)) < 1e-13:
            lam = new
            break
        lam = new
    a[ci == 0] = np.nan
    lam[cp == 0] = np.nan
    return a, lam


def zmat(ii, tt):
    Z = np.zeros((len(ii), XS.shape[1] * (T - 1)))
    for s in range(1, T):
        m = tt == s
        Z[m, (s - 1) * XS.shape[1]:s * XS.shape[1]] = XS[ii[m]]
    return Z


def bjs(Y, D, withx=True, H=LMAX + 1, KP=PMAX + 1):
    n = Y.shape[0]
    F, sw, base0 = first_switch(D)
    keep = ~overlap_drop(Y, F, sw, base0)
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    use = base0[:, None] & np.isfinite(Y)
    pt = PCODE[:, None] * T + tt
    unt = use & (D == 0)
    rel = np.where(sw[:, None], tt - F[:, None], -999)
    np_ = NP * T

    def resid(fitmask, predmask):
        i_, t_, p_ = ii[fitmask], tt[fitmask], pt[fitmask]
        y_ = Y[fitmask]
        if withx:
            Z = zmat(i_, t_)
            M = demean2(np.column_stack([y_, Z]), i_, p_, n, np_)
            gam = np.linalg.lstsq(M[:, 1:], M[:, 0], rcond=None)[0]
            y_ = y_ - Z @ gam
        a, lam = fe_fit(y_, i_, p_, n, np_)
        i2, t2, p2 = ii[predmask], tt[predmask], pt[predmask]
        yhat = a[i2] + lam[p2] + (zmat(i2, t2) @ gam if withx else 0.0)
        okk = np.isfinite(yhat)
        return Y[predmask] - yhat, okk

    out = {}
    post = use & (D == 1) & (sw & keep)[:, None] & (rel >= 0) & (rel < H)
    r, okk = resid(unt, post)
    relp = rel[post]
    for h in range(H):
        s = (relp == h) & okk
        if s.any():
            out[("bjs", h)] = float(r[s].mean())
            out[("n", h)] = int(s.sum())
    for k in range(1, KP + 1):
        held = unt & (sw & keep)[:, None] & (rel <= -1) & (rel >= -k)
        target = unt & (sw & keep)[:, None] & (rel == -k)
        if not target.any():
            continue
        r, okk = resid(unt & ~held, target)
        if okk.any():
            out[("bjs", -k)] = float(r[okk].mean())
            out[("n", -k)] = int(okk.sum())
    return out


# ── Sun-Abraham and TWFE with X x wave ───────────────────────────────────────────────────────────────────────
def fe_ols(y, Xd, gi, gp):
    keep = np.ones(len(y), bool)
    while True:
        ci = np.bincount(gi[keep], minlength=gi.max() + 1)
        cp = np.bincount(gp[keep], minlength=gp.max() + 1)
        bad = keep & ((ci[gi] == 1) | (cp[gp] == 1))
        if not bad.any():
            break
        keep &= ~bad
    y, Xd, gi, gp = y[keep], Xd[keep], gi[keep], gp[keep]
    gi = np.unique(gi, return_inverse=True)[1]
    gp = np.unique(gp, return_inverse=True)[1]
    M = demean2(np.column_stack([y, Xd]), gi, gp, gi.max() + 1, gp.max() + 1)
    return np.linalg.lstsq(M[:, 1:], M[:, 0], rcond=None)[0]


def sa_twfe_x(Y, D):
    F, sw, base0 = first_switch(D)
    drp = overlap_drop(Y, F, sw, base0)
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    ok = np.isfinite(Y) & base0[:, None] & ~(drp[:, None] & (tt >= F[:, None]))
    i, t, y = ii[ok], tt[ok], Y[ok]
    G = np.where(sw & ~drp, F, -1)[i]
    rel = np.where(G >= 0, t - G, -999)
    Z = zmat(i, t)
    gp = PCODE[i] * T + t
    es = [e for e in range(-6, 6) if e != -1 and (rel == e).any()]
    out = {}
    b = fe_ols(y, np.column_stack([np.column_stack([(rel == e).astype(float) for e in es]), Z]), i, gp)
    for k, e in enumerate(es):
        out[("twfe", e)] = b[k]
    coh = sorted(set(G[G >= 0]))
    cols, keys = [], []
    for g in coh:
        for e in es:
            m = (G == g) & (rel == e)
            if m.any():
                cols.append(m.astype(float))
                keys.append((g, e))
    b = fe_ols(y, np.column_stack([np.column_stack(cols), Z]), i, gp)
    dd = dict(zip(keys, b[:len(keys)]))
    for e in es:
        w = {g: ((G == g) & (rel == e)).sum() for g in coh if (g, e) in dd}
        tot = sum(w.values())
        out[("sa", e)] = sum(w[g] / tot * dd[(g, e)] for g in w)
    return out


# ── lagged-outcome adjustment beside DiD-OR on the same units (bracketing, sensitivity only) ─────────────────
def ldv_bracket(Y, D, horizons=(0, 1)):
    F, sw, base0 = first_switch(D)
    keep = ~overlap_drop(Y, F, sw, base0)
    out = {}
    for e in horizons:
        acc = {"ldv": 0.0, "did": 0.0, "n": 0}
        for f in np.unique(F[sw & keep]):
            b, a = f + e, f - 1
            if b >= T:
                continue
            lags = [a] + ([a - 1] if a - 1 >= 0 else [])
            ok = np.isfinite(Y[:, b]) & np.all(np.isfinite(Y[:, lags]), 1)
            tr = sw & (F == f) & ok & keep
            co = base0 & ok & (F > b) & np.isin(PCODE, np.unique(PCODE[tr]))
            tr &= np.isin(PCODE, np.unique(PCODE[co]))
            if not tr.any():
                continue
            idx = np.where(tr | co)[0]
            A = design(idx, "X", Y[idx][:, lags])
            Ad = design(idx, "X")
            c = ~tr[idx]
            t_ = ~c
            yb, dy = Y[idx, b], Y[idx, b] - Y[idx, a]
            bl = np.linalg.lstsq(A[c], yb[c], rcond=None)[0]
            bd = np.linalg.lstsq(Ad[c], dy[c], rcond=None)[0]
            acc["ldv"] += (yb[t_] - A[t_] @ bl).sum()
            acc["did"] += (dy[t_] - Ad[t_] @ bd).sum()
            acc["n"] += int(t_.sum())
        if acc["n"]:
            out[("ldv", e)] = acc["ldv"] / acc["n"]
            out[("didor", e)] = acc["did"] / acc["n"]
            out[("n", e)] = acc["n"]
    return out


# ── mean-reversion benchmark ─────────────────────────────────────────────────────────────────────────────────
def mean_reversion(Y, D):
    """Transition model on never-shaken units: Y_t on Y_{t-1}, Y_{t-2}, X, province x wave (t >= 2). Predicted change
    from F-2 to F-1 for shaken units minus their not-yet comparisons (same province), aggregated over cohorts, and
    the observed counterpart; sign convention of the placebo k = -2: (Y_{F-2} - Y_{F-1})."""
    F, sw, base0 = first_switch(D)
    keep = ~overlap_drop(Y, F, sw, base0)
    never = base0 & (F > T)
    rows_y, rows_A, rows_pt = [], [], []
    for t in range(2, T):
        ok = never & np.isfinite(Y[:, t]) & np.isfinite(Y[:, t - 1]) & np.isfinite(Y[:, t - 2])
        rows_y.append(Y[ok, t])
        rows_A.append(np.column_stack([Y[ok, t - 1], Y[ok, t - 2], XS[ok]]))
        rows_pt.append(PCODE[ok] * T + t)
    y = np.concatenate(rows_y)
    A = np.vstack(rows_A)
    pt = np.concatenate(rows_pt)
    up, inv = np.unique(pt, return_inverse=True)
    M = np.column_stack([y, A])
    cnt = np.bincount(inv).astype(float)
    mu = np.vstack([np.bincount(inv, weights=M[:, j]) for j in range(M.shape[1])]).T / cnt[:, None]
    Md = M - mu[inv]
    beta = np.linalg.lstsq(Md[:, 1:], Md[:, 0], rcond=None)[0]
    lam = mu[:, 0] - mu[:, 1:] @ beta
    lamd = dict(zip(up, lam))
    pred_num = obs_num = 0.0
    n = 0
    for f in np.unique(F[sw & keep]):
        a = f - 1
        if a - 2 < 0:
            continue
        ok = np.isfinite(Y[:, a]) & np.isfinite(Y[:, a - 1]) & np.isfinite(Y[:, a - 2])
        tr = sw & keep & (F == f) & ok
        co = base0 & (F > f) & ok & np.isin(PCODE, np.unique(PCODE[tr]))
        tr &= np.isin(PCODE, np.unique(PCODE[co]))
        if not tr.any():
            continue
        lt = np.array([lamd.get(p * T + a, np.nan) for p in PCODE])

        def pred(m):
            yhat = lt[m] + np.column_stack([Y[m, a - 1], Y[m, a - 2], XS[m]]) @ beta
            return (Y[m, a - 1] - yhat)
        cp = pd.Series(pred(co)).groupby(PCODE[co]).mean()
        co_obs = pd.Series(Y[co, a - 1] - Y[co, a]).groupby(PCODE[co]).mean()
        pt_ = pred(tr) - cp.reindex(PCODE[tr]).to_numpy()
        ot_ = (Y[tr, a - 1] - Y[tr, a]) - co_obs.reindex(PCODE[tr]).to_numpy()
        pred_num += np.nansum(pt_)
        obs_num += np.nansum(ot_)
        n += int(tr.sum())
    return {("pred", -2): pred_num / n, ("obs", -2): obs_num / n, ("n", -2): n, ("rho1", 0): beta[0],
            ("rho2", 0): beta[1]}


# ── one full run (observed data or a jackknife replicate) ────────────────────────────────────────────────────
def run_all(drop_ep: int = 0) -> dict:
    Y = Y0.copy()
    if drop_ep:
        Y[EP == drop_ep] = np.nan
    D = D0
    R = {}
    for ctrl in ("notyet", "later"):
        for xset in ("X", "XnoY", "none"):
            for (m, e), v in dcdh_or(Y, D, "prov", ctrl, xset).items():
                R[(f"dCdH-{m}|{ctrl}|{xset}", e)] = v
    for nm, coh, P_ in (("2011-2021", (2, 3, 4, 5), 1), ("2014-2021", (3, 4, 5), 2)):
        for (m, e), v in dcdh_or(Y, D, "prov", "notyet", "X", L_=2, P_=P_, cohorts=coh).items():
            R[(f"dCdH-{m}|notyet|X|{nm}", e)] = v
    for (m, e), v in dcdh_or(Y, D, "prov", "notyet", "none", ppml=True).items():
        R[(f"PPML-{m}|notyet|prov", e)] = v
    for ctrl in ("notyet", "never", "later"):
        for (m, e), v in cs_es(Y, D, ctrl, "X").items():
            R[(f"CS-{m}|{ctrl}|X", e)] = v
    for xset in ("none", "XnoY", "X+F2"):
        for (m, e), v in cs_es(Y, D, "notyet", xset, horizons=[-3, -2, 0, 1]).items():
            if m in ("dr", "orr", "n"):
                R[(f"CS-{m}|notyet|{xset}", e)] = v
    for wx in (True, False):
        for (m, e), v in bjs(Y, D, withx=wx, KP=4 if wx else PMAX + 1).items():
            R[(f"BJS{'-X' if wx else ''}|{m}", e)] = v
    for (m, e), v in sa_twfe_x(Y, D).items():
        R[(f"{m.upper()}-X", e)] = v
    for (m, e), v in dcdh_or(Y, D, "fm2", "notyet", "X", L_=2, P_=2).items():
        R[(f"D22|{m}", e)] = v
    for (m, e), v in ldv_bracket(Y, D).items():
        R[(f"LDV|{m}", e)] = v
    for (m, e), v in mean_reversion(Y, D).items():
        R[(f"MR|{m}", e)] = v
    return R


def _worker(e: int) -> tuple[int, dict]:
    return e, run_all(e)


if __name__ == "__main__":
    log = K.get_log("d72_cpt_v4")
    log.info(f"population: {N:,} units with all 13 covariates; provinces {NP}")
    F0, sw0, b00 = first_switch(D0)
    drp = overlap_drop(Y0, F0, sw0, b00)
    log.info(f"overlap rule: {int(drp.sum())} shaken units not used as treated; switchers used "
             f"{int((sw0 & ~drp).sum()):,}; by cohort (0-based wave index): "
             f"{pd.Series(F0[sw0 & ~drp]).value_counts().sort_index().to_dict()}")
    obs = run_all(0)
    _, bals = cs_es(Y0, D0, "notyet", "X", horizons=[0], bal=True)

    M38 = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
    M38 = M38[M38.aturan_overlap == MINC].set_index("horizon").tau_hat
    T43 = pd.read_csv(K.TAB / "d43_tren_paralel_v4.csv").set_index(["kolom", "horizon"]).tau_hat
    for e, r in {-2: M38["k=-2"], 0: M38["l=0"], 1: M38["l=1"], -3: T43[("R2", "k=-3")]}.items():
        v = 100 * obs[("D22|est", e)]
        assert abs(v - r) < 1e-9, (e, v, r)
    log.info("check passed: D22 inside d72 reproduces d38/d43 at k=-3, k=-2, l=0, l=1")

    eps = sorted(int(e) for e in np.unique(EP[sw0]) if e > 0)
    nproc = 6   # 8 GB RAM: seven workers with the old demean swapped (16 Nov 12:16); ~330 MB per worker now
    log.info(f"jackknife over {len(eps)} earthquakes on {nproc} processes")
    reps = {}
    with ProcessPoolExecutor(max_workers=nproc) as ex:
        for e, r in ex.map(_worker, eps):
            reps[e] = r
            log.info(f"  jackknife without earthquake {e} done")

    rows, jk = [], []
    counts = {}
    for k, b in sorted(obs.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        est, e_ = k
        if est.startswith(("dCdH-n", "CS-n", "PPML-n", "BJS|n", "BJS-X|n", "D22|n", "LDV|n")):
            counts[f"{est}@{e_}"] = b
            continue
        if est.startswith("MR|n"):
            counts[f"{est}@{e_}"] = b
            continue
        if not np.isfinite(b):
            continue
        loo = np.array([reps[ep].get(k, np.nan) for ep in eps], float)
        valid = np.isfinite(loo) & (np.abs(loo - b) > TOL)
        c = loo[valid]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        sc = 1 if est.startswith("MR|rho") else 100
        rows.append(dict(estimator=est, e=int(e_), b=sc * b, se=sc * se, lo=sc * (b - TQ * se),
                         hi=sc * (b + TQ * se), lo90=sc * (b - TQ90 * se), hi90=sc * (b + TQ90 * se), E=E))
        for ep_, v in zip(eps, loo):
            jk.append(dict(estimator=est, e=int(e_), ep=ep_, v=sc * v if np.isfinite(v) else np.nan))
    R = pd.DataFrame(rows)
    R["ekuivalen"] = np.where(R.e <= -2, (R.lo90 > -DELTA) & (R.hi90 < DELTA), np.nan)
    R.to_csv(K.TAB / "d72_cpt_v4.csv", index=False)
    J = pd.DataFrame(jk)
    J.to_csv(K.TAB / "d72_jk_vektor_v4.csv", index=False)
    log.info("shaken units behind coefficients: " + str(counts))
    with pd.option_context("display.max_rows", 2000, "display.width", 200):
        log.info("estimates (pp, CV3 t16; lo90/hi90 for equivalence, delta 0.87):\n" + R.round(3).to_string(index=False))

    trows = []
    for est in sorted(R.estimator.unique()):
        sub = R[(R.estimator == est) & (R.e <= -2) & (R.E >= 10)]
        if len(sub) == 0:
            continue
        es_ = sorted(sub.e)
        th = sub.set_index("e").loc[es_, "b"].to_numpy()
        Wm = J[(J.estimator == est) & J.e.isin(es_)].pivot(index="ep", columns="e", values="v")[es_].dropna()
        Wm = Wm[(np.abs(Wm.to_numpy() - th[None, :]) > 100 * TOL).any(1)]
        G, k_ = len(Wm), len(es_)
        if G <= k_ + 1:
            continue
        dev = Wm.to_numpy() - Wm.to_numpy().mean(0)
        V = (G - 1) / G * dev.T @ dev
        W = float(th @ np.linalg.pinv(V) @ th)
        Fst = W * (G - k_) / (k_ * (G - 1))
        trows.append(dict(estimator=est, horizons=",".join(map(str, es_)), k=k_, G=G, wald=W, F=Fst,
                          p=float(stats.f.sf(Fst, k_, G - k_))))
    TT = pd.DataFrame(trows)
    TT.to_csv(K.TAB / "d72_uji_gabungan_v4.csv", index=False)
    with pd.option_context("display.max_rows", 500, "display.width", 200):
        log.info("joint placebo tests (Hotelling F, jackknife covariance; descriptive, not a gate):\n"
                 + TT.round(4).to_string(index=False))

    brow = []
    for bb in bals:
        for j, cname in enumerate(COV):
            brow.append(dict(cohort_col=bb["f"], n=bb["n"], ncomp=bb["ncomp"], ess=bb["ess"], wmax=bb["wmax"],
                             conv=bb["conv"], kovariat=cname, d_tanpa_bobot=bb["bu"][j], d_berbobot=bb["bw"][j]))
    B = pd.DataFrame(brow)
    B.to_csv(K.TAB / "d72_keseimbangan_v4.csv", index=False)
    g = B.assign(wu=B.d_tanpa_bobot * B.n, ww=B.d_berbobot * B.n).groupby("kovariat")[["wu", "ww", "n"]].sum()
    log.info("balance (CS-DR not-yet l=0; SD units, pooled with shaken-unit weights):\n"
             + pd.DataFrame({"unweighted": g.wu / g.n, "weighted": g.ww / g.n}).round(3).to_string())
    log.info("by cohort:\n" + B.groupby("cohort_col").agg(
        n=("n", "first"), ncomp=("ncomp", "first"), ess=("ess", "first"), wmax=("wmax", "first"),
        conv=("conv", "first"), maxd_u=("d_tanpa_bobot", lambda s: s.abs().max()),
        maxd_w=("d_berbobot", lambda s: s.abs().max())).round(3).to_string())
    log.info("# done")
