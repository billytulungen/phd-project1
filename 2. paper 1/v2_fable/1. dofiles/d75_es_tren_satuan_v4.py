"""
d75_es_tren_satuan_v4.py  (v2_fable; deviation D43, logged in log_deviasi_v3.md before this code)
------------------------
Event studies with unit-specific linear trends in the wave order n = 0..6 (the grid-cell trends of Nian 2023,
J. Dev. Econ. 161), descriptive; D22 stays the main estimator.
Population and sample rules as d72 (45,980 units; shaken units of the West Sumatra 2011 cell are comparison units
only before their shaking). Outcome y_fe; province x wave fixed effects in every specification.
  S1  TWFE: unit and province x wave effects, relative-time dummies -6..+5, reference -1.
  S2  S1 + unit-specific linear trend; references -1 and the bin <= -5 (a unit trend is collinear with a linear
      function of relative time, so a second normalization is needed; Borusyak, Jaravel and Spiess 2024).
  S3  Sun-Abraham interaction-weighted with the never-shaken control cohort and unit trends; each cohort needs a
      second reference (its earliest relative wave), so the 2008 cohort (one pre-shock wave) is not identified.
Regressions solved exactly by normal equations of the unit-residualized design (chunks of units).
  S4  imputation: unit effect + unit trend + province x wave effects fitted on untreated observations only
      (did_imputation with fe(i i#c.t)); units need two untreated waves; pre-shock coefficients by holding out
      F-1..F-k jointly (units then need two other untreated waves).
Inference: delete-one-earthquake jackknife (CV3), t16 (mode "penuh"); mode "titik" gives point estimates only.
Input : as d72 (via the d72 module)
Output: 5. output/tables/d75_es_tren_satuan_v4.csv, 5. output/figures/fig_F18_es_tren_satuan_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d75_es_tren_satuan_v4.py" [titik|penuh]
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
import d72_cpt_v4 as M  # noqa: E402

T = M.T
TQ = stats.t.ppf(0.975, 16)
TOL = 1e-8


def unit_trend_resid(V: np.ndarray, g: np.ndarray, t: np.ndarray, S: tuple) -> np.ndarray:
    """Residuals of each column of V on a unit-specific intercept and slope in t (single-wave units: intercept)."""
    n, S1, S2 = S
    det = n * S2 - S1 ** 2
    out = np.empty_like(V)
    for j in range(V.shape[1]):
        v = V[:, j]
        Sv = np.bincount(g, weights=v, minlength=len(n))
        Stv = np.bincount(g, weights=t * v, minlength=len(n))
        b = np.where(det > 1e-12, (n * Stv - S1 * Sv) / np.where(det > 1e-12, det, 1), 0.0)
        a = (Sv - b * S1) / np.maximum(n, 1)
        out[:, j] = v - a[g] - b[g] * t
    return out


def absorb(V: np.ndarray, gi: np.ndarray, gp: np.ndarray, t: np.ndarray, trend: bool) -> np.ndarray:
    """Residualize the columns of V on unit effects (and unit trends) and province x wave effects."""
    V = V.copy()
    ni, np_ = gi.max() + 1, gp.max() + 1
    n = np.bincount(gi, minlength=ni).astype(float)
    S = (n, np.bincount(gi, weights=t, minlength=ni), np.bincount(gi, weights=t * t, minlength=ni))
    cp = np.maximum(np.bincount(gp, minlength=np_), 1).astype(float)
    for _ in range(3000):
        step = 0.0
        if trend:
            new = unit_trend_resid(V, gi, t, S)
        else:
            new = V.copy()
            for j in range(V.shape[1]):
                new[:, j] -= (np.bincount(gi, weights=V[:, j], minlength=ni) / np.maximum(n, 1))[gi]
        step = max(step, float(np.abs(new - V).max()))
        V = new
        for j in range(V.shape[1]):
            mu = np.bincount(gp, weights=V[:, j], minlength=np_) / cp
            V[:, j] -= mu[gp]
            step = max(step, float(np.abs(mu).max()))
        if step < 1e-9:
            break
    return V


def panel(Y, D):
    F, sw, base0 = M.first_switch(D)
    drp = M.overlap_drop(Y, F, sw, base0)
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    ok = np.isfinite(Y) & base0[:, None] & ~(drp[:, None] & (tt >= F[:, None]))
    i, t, y = ii[ok], tt[ok], Y[ok]
    G = np.where(sw & ~drp, F, -1)[i]
    rel = np.where(G >= 0, t - G, -999)
    gi = np.unique(i, return_inverse=True)[1]
    gp = M.PCODE[i] * T + t
    gp = np.unique(gp, return_inverse=True)[1]
    return i, t.astype(float), y, G, rel, gi, gp


def reg_exact(y, Xev, gi, gp, t, trend: bool) -> np.ndarray:
    """Coefficients on Xev in y = unit effect (+ unit trend) + province x wave effects + Xev b, by the normal
    equations of the unit-residualized design accumulated over chunks of units (exact; pinv for the redundant
    province x wave columns, which are collinear with the unit terms)."""
    order = np.argsort(gi, kind="stable")
    gi_s, gp_s, t_s, y_s, X_s = gi[order], gp[order], t[order], y[order], Xev[order]
    P = gp.max() + 1
    k = Xev.shape[1]
    A = np.zeros((k + P, k + P))
    c = np.zeros(k + P)
    bounds = np.searchsorted(gi_s, np.arange(0, gi_s.max() + 1, 4000))
    bounds = np.append(bounds, len(gi_s))
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        if hi <= lo:
            continue
        g = gi_s[lo:hi] - gi_s[lo]
        W = np.zeros((hi - lo, k + P))
        W[:, :k] = X_s[lo:hi]
        W[np.arange(hi - lo), k + gp_s[lo:hi]] = 1.0
        V = np.column_stack([y_s[lo:hi], W])
        n = np.bincount(g).astype(float)
        if trend:
            tt = t_s[lo:hi]
            S = (n, np.bincount(g, weights=tt), np.bincount(g, weights=tt * tt))
            V = unit_trend_resid(V, g, tt, S)
        else:
            V = V - np.vstack([np.bincount(g, weights=V[:, j]) / n for j in range(V.shape[1])]).T[g]
        A += V[:, 1:].T @ V[:, 1:]
        c += V[:, 1:].T @ V[:, 0]
    b = np.linalg.pinv(A, rcond=1e-10) @ c
    return b[:k]


def es_reg(Y, D) -> dict:
    i, t, y, G, rel, gi, gp = panel(Y, D)
    out = {}
    for spec, trend in (("S1", False), ("S2", True)):
        es = [e for e in range(-6, 6) if e != -1 and (rel == e).any() and not (trend and e <= -5)]
        Xd = np.column_stack([(rel == e).astype(float) for e in es])
        b = reg_exact(y, Xd, gi, gp, t, trend)
        for k, e in enumerate(es):
            out[(spec, e)] = b[k]
    # S3: Sun-Abraham with unit trends; every cohort needs a second reference (its earliest relative wave),
    # so cohorts with a single pre-shock wave (2008) are not identified and are left out
    coh = sorted(set(G[G >= 0]))
    cols, keys = [], []
    for g in coh:
        rs = sorted(set(rel[G == g]))
        if min(rs) >= -1:
            continue
        for e in rs:
            if e in (-1, min(rs)):
                continue
            cols.append(((G == g) & (rel == e)).astype(float))
            keys.append((g, e))
    b = reg_exact(y, np.column_stack(cols), gi, gp, t, True)
    dd = dict(zip(keys, b))
    for e in range(-6, 6):
        w = {g: ((G == g) & (rel == e)).sum() for g in coh if (g, e) in dd}
        tot = sum(w.values())
        if tot:
            out[("S3", e)] = sum(w[g] / tot * dd[(g, e)] for g in w)
    return out


def imputation_trend(Y, D, H=6, KP=4) -> dict:
    """S4: unit effect + unit trend + province x wave effects from untreated observations (backfitting)."""
    n = Y.shape[0]
    F, sw, base0 = M.first_switch(D)
    keep = ~M.overlap_drop(Y, F, sw, base0)
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    use = base0[:, None] & np.isfinite(Y)
    unt = use & (D == 0)
    rel = np.where(sw[:, None], tt - F[:, None], -999)
    pt = M.PCODE[:, None] * T + tt
    np_ = M.NP * T

    def fit_pred(fit, pred):
        i_, t_, p_, y_ = ii[fit], tt[fit].astype(float), pt[fit], Y[fit]
        nn = np.bincount(i_, minlength=n).astype(float)
        S1 = np.bincount(i_, weights=t_, minlength=n)
        S2 = np.bincount(i_, weights=t_ * t_, minlength=n)
        det = nn * S2 - S1 ** 2
        cp = np.bincount(p_, minlength=np_).astype(float)
        lam = np.zeros(np_)
        a = b = None
        for _ in range(20000):
            r = y_ - lam[p_]
            Sv = np.bincount(i_, weights=r, minlength=n)
            Stv = np.bincount(i_, weights=t_ * r, minlength=n)
            b = np.where(det > 1e-12, (nn * Stv - S1 * Sv) / np.where(det > 1e-12, det, 1), 0.0)
            a = (Sv - b * S1) / np.maximum(nn, 1)
            new = np.bincount(p_, weights=y_ - a[i_] - b[i_] * t_, minlength=np_) / np.maximum(cp, 1)
            if np.max(np.abs(new - lam)) < 1e-12:
                lam = new
                break
            lam = new
        ident = nn >= 2
        lam[cp == 0] = np.nan
        i2, t2, p2 = ii[pred], tt[pred], pt[pred]
        yhat = np.where(ident[i2], a[i2] + b[i2] * t2 + lam[p2], np.nan)
        okk = np.isfinite(yhat)
        return (Y[pred] - yhat)[okk], rel[pred][okk]

    out = {}
    tr = use & (D == 1) & (sw & keep)[:, None] & (rel >= 0) & (rel < H)
    r, rl = fit_pred(unt, tr)
    for h in range(H):
        s = rl == h
        if s.any():
            out[("S4", h)] = float(r[s].mean())
            out[("S4n", h)] = int(s.sum())
    for k in range(1, KP + 1):
        held = unt & (sw & keep)[:, None] & (rel <= -1) & (rel >= -k)
        target = unt & (sw & keep)[:, None] & (rel == -k)
        if target.any():
            r, _ = fit_pred(unt & ~held, target)
            if len(r):
                out[("S4", -k)] = float(r.mean())
                out[("S4n", -k)] = len(r)
    return out


def run(drop_ep: int = 0) -> dict:
    Y = M.Y0.copy()
    if drop_ep:
        Y[M.EP == drop_ep] = np.nan
    r = es_reg(Y, M.D0)
    r.update(imputation_trend(Y, M.D0))
    return r


def _w(e):
    return e, run(e)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "titik"
    log = K.get_log(f"d75_es_tren_satuan_v4_{mode}")
    obs = run(0)
    log.info("point estimates (pp): " + str({f"{k[0]}@{k[1]}": round(100 * v, 3) if k[0] != "S4n" else v
                                            for k, v in sorted(obs.items())}))
    F0, sw0, _ = M.first_switch(M.D0)
    eps = sorted(int(e) for e in np.unique(M.EP[sw0]) if e > 0)
    reps = {}
    if mode == "penuh":
        with ProcessPoolExecutor(max_workers=6) as ex:
            for e, r in ex.map(_w, eps):
                reps[e] = r
                log.info(f"  jackknife without earthquake {e} done")
    rows = []
    for k, b in obs.items():
        if k[0] == "S4n":
            continue
        se = np.nan
        E = 0
        if reps:
            loo = np.array([reps[e].get(k, np.nan) for e in eps], float)
            c = loo[np.isfinite(loo) & (np.abs(loo - b) > TOL)]
            E = len(c)
            se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        rows.append(dict(spesifikasi=k[0], e=int(k[1]), b=100 * b, se=100 * se, lo=100 * (b - TQ * se),
                         hi=100 * (b + TQ * se), E=E, n_imputasi=obs.get(("S4n", k[1])) if k[0] == "S4" else np.nan))
    R = pd.DataFrame(rows).sort_values(["spesifikasi", "e"])
    R.to_csv(K.TAB / f"d75_es_tren_satuan_v4{'_titik' if mode == 'titik' else ''}.csv", index=False)
    log.info("\n" + R.round(3).to_string(index=False))

    LAB = {"S1": ("TWFE, no unit trends", "o", "0.55"), "S2": ("TWFE + unit trends", "s", "#1B3A5C"),
           "S3": ("Sun-Abraham + unit trends", "v", "#8c6d31"),
           "S4": ("Imputation, unit trends from untreated waves", "P", "#b5739d")}
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4), gridspec_kw=dict(width_ratios=[1.45, 1]), sharey=True)
    off = np.linspace(-0.2, 0.2, 3)
    for (spec, o) in zip(("S1", "S2", "S3"), off):
        lab, m, c = LAB[spec]
        s = R[(R.spesifikasi == spec) & (R.e >= -4)]
        ax = axes[0]
        if reps:
            ax.errorbar(s.e + o, s.b, yerr=[s.b - s.lo, s.hi - s.b], fmt=m, color=c, ms=4.5, capsize=2, lw=1,
                        label=lab)
        else:
            ax.plot(s.e + o, s.b, m, color=c, ms=5, label=lab)
        ax.plot([-1 + o], [0], m, color=c, ms=4.5, mfc="white")
        if spec == "S2":
            ax.plot([-5 + o], [0], m, color=c, ms=4.5, mfc="white")
    axes[0].set_title("A. Regressions; reference $-$1 (second reference with unit trends: see notes)", fontsize=9,
                  loc="left")
    s = R[R.spesifikasi == "S4"]
    lab, m, c = LAB["S4"]
    for part, mf in ((s[s.e < 0], "white"), (s[s.e >= 0], c)):
        if reps:
            axes[1].errorbar(part.e, part.b, yerr=[part.b - part.lo, part.hi - part.b], fmt=m, color=c, mfc=mf,
                             ms=5, capsize=2, lw=1)
        else:
            axes[1].plot(part.e, part.b, m, color=c, mfc=mf, ms=5)
    axes[1].set_title("B. " + lab, fontsize=9, loc="left")
    for a_ in axes:
        a_.axhline(0, color="0.3", lw=0.7)
        a_.axvline(-0.5, color="0.6", lw=0.7, ls="--")
        XT = list(range(-5, 6))
        a_.set_xticks(XT)
        a_.set_xticklabels([str(x) for x in XT], fontsize=7.5)
        for sp in ("top", "right"):
            a_.spines[sp].set_visible(False)
    axes[0].set_ylabel("Percentage points")
    axes[0].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    fig.supxlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above)",
                  fontsize=9)
    fig.tight_layout()
    out = K.FIG / f"fig_F18_es_tren_satuan_v4{'_titik' if mode == 'titik' else ''}.pdf"
    fig.savefig(out)
    log.info(f"wrote {out}")
    log.info("# done")
