"""
d71_es_jendela_penuh_v4.py  (v2_fable; deviation D41, logged in log_deviasi_v3.md before this code)
--------------------------
Event studies over every horizon the seven census waves support (2005, 2008, 2011, 2014, 2018, 2021, 2024),
on the common sample of d70 (KRB 3-4 units with all 13 2005 covariates, without the shaken units of
province x cohort cells below the overlap rule). Descriptive: the pre-registered horizons stay l = 0, 1 and
placebos k = -2, -3; nothing here replaces D22.
  Panel A (reference F-1 for every coefficient): TWFE (benchmark), Sun-Abraham, Callaway-Sant'Anna long
  differences with never-shaken comparisons, dCdH with not-yet-shaken comparisons, main estimator D22 not
  recentred; effects l = 0..5, placebos p = 1..5 (event time -2..-6) where the data identify them.
  Panel B: BJS imputation, effects h = 0..5 and leave-out placebos k = 1..6 (as in d70, D40b).
The number of shaken unit-waves and of effective earthquakes behind each coefficient is written to the CSV;
coefficients resting on fewer than 3 effective earthquakes are not drawn. The set of cohorts changes across
horizons, so far horizons rest on few cohorts.
Functions copied from d70_es_per_estimator_v4.py (validated there against Stata and d38); only the horizon
arguments and the switcher counts are added.
Inference: leave-one-earthquake-out jackknife (CV3), t16.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta},
        5. output/tables/d70_es_per_estimator_v4.csv (check)
Output: 5. output/tables/d71_es_jendela_penuh_v4.csv, 5. output/figures/fig_F16_es_jendela_penuh_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d71_es_jendela_penuh_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d71_es_jendela_penuh_v4")
T, MINC, TOL = 7, 30, 1e-8
TQ = stats.t.ppf(0.975, 16)
EWIN = [-3, -2, 0, 1]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

L0 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "t", "prov", "y_fe", "d_fe", "G_fe",
                                                                       "ep_fe"])
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L0 = L0[L0.uid.isin(KRB[KRB == 1].index)]
XALL = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]


def arrays(Lx: pd.DataFrame) -> dict:
    uids = np.sort(Lx.uid.unique())
    w = lambda c: Lx.pivot(index="uid", columns="t", values=c).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)
    U1 = Lx[Lx.t == 1].set_index("uid").reindex(uids)
    return dict(uids=uids, Y=w("y_fe"), D=w("d_fe").astype(int), prov=U1.prov.to_numpy(int),
                ep=U1.ep_fe.to_numpy(int), G=U1.G_fe.to_numpy(int))


# ── fixed-effects regression by alternating projections (unit and province x wave) ─────────────────────────
def fe_ols(y: np.ndarray, Xd: np.ndarray, gi: np.ndarray, gp: np.ndarray) -> np.ndarray:
    """OLS of y on Xd after absorbing two sets of fixed effects (codes gi, gp); singletons dropped iteratively."""
    keep = np.ones(len(y), bool)
    while True:
        ci = np.bincount(gi[keep], minlength=gi.max() + 1)
        cp = np.bincount(gp[keep], minlength=gp.max() + 1)
        bad = keep & ((ci[gi] == 1) | (cp[gp] == 1))
        if not bad.any():
            break
        keep &= ~bad
    y, Xd, gi, gp = y[keep], Xd[keep], gi[keep], gp[keep]
    _, gi = np.unique(gi, return_inverse=True)
    _, gp = np.unique(gp, return_inverse=True)
    M = np.column_stack([y, Xd]).astype(float)
    ni, np_ = np.bincount(gi), np.bincount(gp)
    for _ in range(5000):
        M_old = M.copy()
        for g, n in ((gi, ni), (gp, np_)):
            means = np.vstack([np.bincount(g, weights=M[:, j]) for j in range(M.shape[1])]).T / n[:, None]
            M -= means[g]
        if np.max(np.abs(M - M_old)) < 1e-12:
            break
    return np.linalg.lstsq(M[:, 1:], M[:, 0], rcond=None)[0]


def long_obs(A: dict):
    Y, prov, G = A["Y"], A["prov"], A["G"]
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(1, T + 1), indexing="ij")
    ok = np.isfinite(Y)
    rel = np.where(G[:, None] > 0, tt - G[:, None], -999)
    return ii[ok], tt[ok], Y[ok], rel[ok], prov[ii[ok]], G[ii[ok]]


def twfe_es(A: dict) -> dict:
    i, t, y, rel, p, G = long_obs(A)
    es = [e for e in range(-6, 6) if e != -1 and (rel == e).any()]
    Xd = np.column_stack([(rel == e).astype(float) for e in es])
    b = fe_ols(y, Xd, i, p * 10 + t)
    return {e: b[k] for k, e in enumerate(es)}


def sa_iw(A: dict) -> dict:
    i, t, y, rel, p, G = long_obs(A)
    es = [e for e in range(-6, 6) if e != -1 and (rel == e).any()]
    coh = sorted(set(G[G > 0]))
    cols, keys = [], []
    for g in coh:
        for e in es:
            m = (G == g) & (rel == e)
            if m.any():
                cols.append(m.astype(float))
                keys.append((g, e))
    b = fe_ols(y, np.column_stack(cols), i, p * 10 + t)
    d = dict(zip(keys, b))
    out = {}
    for e in es:
        w = {g: ((G == g) & (rel == e)).sum() for g in coh if (g, e) in d}
        tot = sum(w.values())
        out[e] = sum(w[g] / tot * d[(g, e)] for g in w)
    return out


# ── dCdH / CS by hand (from d29, validated there against csdid and did_multiplegt_dyn) ────────────────────────
def groups_excl(Y, D, cell, minc):
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    sw = (D1 == 0) & (F < T) & (F >= 1)
    ex = set()
    if minc > 0:
        for f in np.unique(F[sw]):
            ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
            for c in np.unique(cell[sw & (F == f) & ok]):
                if ((D1 == 0) & (F > f) & ok & (cell == c)).sum() < minc:
                    ex.add((int(c), int(f)))
    return F, sw, ex


def did_long(Y, D, cell, ctrl: str, minc=0, L_=2, P_=2):
    F, sw, ex = groups_excl(Y, D, cell, minc)
    base0 = D[:, 0] == 0
    out = {}
    for kind, rng in (("E", range(1, L_ + 1)), ("P", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "E" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T or (ctrl == "notyet" and lim >= T):
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "P" and ctrl == "notyet":
                    ok &= np.isfinite(Y[:, lim])
                s_i = sw & (F == f) & ok
                c_i = base0 & ok & ((F > lim) if ctrl == "notyet" else (F > T))
                for c in np.unique(cell[s_i]):
                    if (int(c), int(f)) in ex:
                        continue
                    s, cc = s_i & (cell == c), c_i & (cell == c)
                    if cc.any():
                        num += s.sum() * (dy[s].mean() - dy[cc].mean())
                        den += s.sum()
            e = l - 1 if kind == "E" else -1 - l
            out[e] = num / den if den else np.nan
            out[("n", e)] = den
    return out


def fe_fit(y: np.ndarray, gi: np.ndarray, gp: np.ndarray, ni_: int, np__: int):
    """Unit (gi) and province x wave (gp) effects of y by alternating projections; NaN for absent codes."""
    ci = np.bincount(gi, minlength=ni_).astype(float)
    cp = np.bincount(gp, minlength=np__).astype(float)
    a = np.zeros(ni_)
    lam = np.zeros(np__)
    for _ in range(20000):
        a = np.bincount(gi, weights=y - lam[gp], minlength=ni_) / np.maximum(ci, 1)
        lam_new = np.bincount(gp, weights=y - a[gi], minlength=np__) / np.maximum(cp, 1)
        if np.max(np.abs(lam_new - lam)) < 1e-13:
            lam = lam_new
            break
        lam = lam_new
    a[ci == 0] = np.nan
    lam[cp == 0] = np.nan
    return a, lam


def bjs_leaveout(A: dict, K_=3) -> dict:
    """Imputation placebo for event times -1..-K_: observations of shaken units at F-k are held out of the fit,
    unit and province x wave effects are refitted on the remaining untreated observations, and the coefficient
    is the mean of Y - Y_hat at F-k over units whose Y(0) can be imputed. Also returns the number imputed."""
    Y, D, prov, G = A["Y"], A["D"], A["prov"], A["G"]
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    pt = prov[:, None] * 10 + tt
    unt = np.isfinite(Y) & (D == 0)
    rel = np.where(G[:, None] > 0, tt - (G[:, None] - 1), -999)
    out = {}
    for k in range(1, K_ + 1):
        hold = unt & (rel == -k)
        fit = unt & ~hold
        a, lam = fe_fit(Y[fit], ii[fit], pt[fit], n, int(pt.max()) + 1)
        yhat = a[ii[hold]] + lam[pt[hold]]
        ok = np.isfinite(yhat)
        out[-k] = float((Y[hold][ok] - yhat[ok]).mean()) if ok.any() else np.nan
        out[("n", -k)] = int(ok.sum())
    return out


def bjs(A: dict, H=2, K_=2) -> dict:
    """Imputation effects h = 0..H-1; pre-trend coefficients for leads 1..K_ (rel = -1, -2) from the regression of
    untreated outcomes on lead dummies with the same fixed effects."""
    Y, D, prov, G = A["Y"], A["D"], A["prov"], A["G"]
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    pt = prov[:, None] * 10 + tt
    obs = np.isfinite(Y)
    unt = obs & (D == 0)
    df = pd.DataFrame({"i": ii[unt], "pt": pt[unt], "y": Y[unt]})
    lam = pd.Series(0.0, index=np.unique(df.pt))
    a = np.zeros(n)
    for _ in range(5000):
        r = df.y - lam.reindex(df.pt).to_numpy()
        a_new = pd.Series(r).groupby(df.i.to_numpy()).mean()
        a = np.zeros(n)
        a[a_new.index.to_numpy()] = a_new.to_numpy()
        lam_new = (df.y - a[df.i]).groupby(df.pt).mean()
        if np.abs(lam_new - lam).max() < 1e-13:
            lam = lam_new
            break
        lam = lam_new
    out = {}
    tr = obs & (D == 1)
    for h in range(H):
        sel = tr & (tt - (G[:, None] - 1) == h)
        ptv = pt[sel]
        ok = np.isin(ptv, lam.index.to_numpy())
        y1 = Y[sel][ok]
        y0 = a[ii[sel][ok]] + lam.reindex(ptv[ok]).to_numpy()
        out[h] = float((y1 - y0).mean()) if len(y1) else np.nan
        out[("n", h)] = int(len(y1))
    rel = np.where(G[:, None] > 0, tt - (G[:, None] - 1), -999)
    leads = [k for k in range(1, K_ + 1) if (unt & (rel == -k)).any()]
    Xd = np.column_stack([(rel[unt] == -k).astype(float) for k in leads])
    b = fe_ols(Y[unt], Xd, ii[unt], pt[unt])
    for k, bk in zip(leads, b):
        out[("pre", -k)] = bk
    return out


# ── main estimator D22 (functions of d38) ───────────────────────────────────────────────────────────────────
def cell_fm2(Y, prov):
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def d22(A: dict, Xm: np.ndarray, L_=2, P_=2) -> dict:
    Y, D = A["Y"], A["D"]
    cell2 = cell_fm2(Y, A["prov"])
    T_ = Y.shape[1]
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1)
    base0 = D1 == 0
    xok = np.isfinite(Xm).all(1)
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1]) & xok
        ca = cell2[:, f - 1]
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in np.unique(ca[sw & (F == f) & ok]) if cnt.get(c, 0) < MINC]
    out = {}
    for kind, rng in (("E", range(1, L_ + 1)), ("P", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "E" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy) & xok
                if kind == "P":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell2[:, a]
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
                num += (dy[s_i] - (my[js] + (Xm[s_i] - mx[js]) @ beta)).sum()
                den += int(s_i.sum())
            e = l - 1 if kind == "E" else -1 - l
            out[e] = num / den if den else np.nan
            out[("n", e)] = den
    return out



LMAX, PMAX, EMIN = 6, 5, 3

# ── common sample (as in d70) ─────────────────────────────────────────────────────────────────────────────────
Lc = L0[L0.uid.isin(XALL.index[XALL.notna().all(axis=1)])]
Ac = arrays(Lc)
_, _, EXP = groups_excl(Ac["Y"], Ac["D"], Ac["prov"], MINC)
drop = np.array([(int(p), int(f)) in EXP for p, f in zip(Ac["prov"], Ac["G"] - 1)]) & (Ac["G"] > 0)
Lc = Lc[~Lc.uid.isin(Ac["uids"][drop])]
Ac = arrays(Lc)
Xc = XALL.reindex(Ac["uids"]).to_numpy(float)
log.info(f"common sample: {len(Ac['uids']):,} units; shaken {int((Ac['G'] > 0).sum()):,}; shaken units by first "
         "shaken wave (n = 1..7 for 2005..2024): "
         + str(pd.Series(Ac["G"][Ac["G"] > 0]).value_counts().sort_index().to_dict()))
assert len(Ac["uids"]) == 45392


def bjs_full(A: dict, X: np.ndarray) -> dict:
    """BJS effects h = 0..LMAX-1 and leave-out placebos k = 1..LMAX."""
    r = bjs(A, H=LMAX, K_=1)
    r = {k: v for k, v in r.items() if not (isinstance(k, tuple) and k[0] == "pre")}
    r.update(bjs_leaveout(A, K_=LMAX))
    return r


EST = {
    "TWFE": lambda A, X: twfe_es(A),
    "Sun-Abraham": lambda A, X: sa_iw(A),
    "Callaway-Sant'Anna (never shaken)": lambda A, X: did_long(A["Y"], A["D"], A["prov"], "never", 0, LMAX, PMAX),
    "dCdH (not yet shaken)": lambda A, X: did_long(A["Y"], A["D"], A["prov"], "notyet", 0, LMAX, PMAX),
    "Main estimator, not recentred": lambda A, X: d22(A, X, LMAX, PMAX),
    "BJS imputation": bjs_full,
}
full = {k: f(Ac, Xc) for k, f in EST.items()}
CHK = pd.read_csv(K.TAB / "d70_es_per_estimator_v4.csv")
for nm in ("TWFE", "dCdH (not yet shaken)", "Main estimator, not recentred", "BJS imputation"):
    for e in (-2, 0, 1):
        ref = CHK[(CHK.estimator == nm) & (CHK.e == e) & CHK.jenis.isin(["utama", "pra BJS sisih-keluar"])].b
        assert len(ref) == 1 and abs(100 * full[nm][e] - ref.iloc[0]) < 1e-9, (nm, e)
log.info("check passed: horizons shared with d70 reproduce d70 exactly")
eps = sorted(int(e) for e in np.unique(Ac["ep"][Ac["G"] > 0]) if e > 0)
reps = {k: [] for k in EST}
for e in eps:
    Le = Lc[~Lc.uid.isin(Ac["uids"][Ac["ep"] == e])]
    Ae = arrays(Le)
    Xe = XALL.reindex(Ae["uids"]).to_numpy(float)
    for k, f in EST.items():
        reps[k].append(f(Ae, Xe))
    log.info(f"  jackknife without earthquake {e} done")
G_ = Ac["G"]
relw = np.arange(1, T + 1)[None, :] - G_[:, None]
rows = []
for k, v in full.items():
    for key, b in v.items():
        if isinstance(key, tuple) or not np.isfinite(b):
            continue
        loo = np.array([r.get(key, np.nan) for r in reps[k]], float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - b) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        if k in ("TWFE", "Sun-Abraham"):
            n_ = int(((G_ > 0)[:, None] & np.isfinite(Ac["Y"]) & (relw == key)).sum())
        else:
            n_ = v.get(("n", key), np.nan)
        rows.append(dict(estimator=k, panel="B" if k == "BJS imputation" else "A", e=int(key), b=100 * b,
                         lo=100 * (b - TQ * se), hi=100 * (b + TQ * se), se=100 * se, E=E, n_shaken=n_))
R = pd.DataFrame(rows).sort_values(["estimator", "e"])
R.to_csv(K.TAB / "d71_es_jendela_penuh_v4.csv", index=False)
log.info("full-window event studies (pp, CV3 t16; E = effective earthquakes; n_shaken = shaken unit-waves):\n"
         + R.round(2).to_string(index=False))

# ── figure ──────────────────────────────────────────────────────────────────────────────────────────────────
PA = [("TWFE", "o", "0.55", "Two-way fixed effects (benchmark)"),
      ("Sun-Abraham", "v", "#8c6d31", "Sun-Abraham"),
      ("Callaway-Sant'Anna (never shaken)", "^", "#6b6ecf", "Callaway-Sant'Anna (never shaken)"),
      ("dCdH (not yet shaken)", "s", "#4C78A8", "de Chaisemartin-D'Haultfoeuille (not yet shaken)"),
      ("Main estimator, not recentred", "D", "#1B3A5C", "Main estimator, not recentred")]
XT = list(range(-6, 6))
XL = ["$-$1\n(ref.)" if x == -1 else "0" if x == 0 else (f"$-${-x}" if x < 0 else f"+{x}") for x in XT]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw=dict(width_ratios=[1.5, 1]), sharey=True)
off = np.linspace(-0.3, 0.3, len(PA))
for (nm, m, c, lab), o in zip(PA, off):
    s = R[(R.estimator == nm) & (R.E >= EMIN)].sort_values("e")
    ax.errorbar(s.e + o, s.b, yerr=[s.b - s.lo, s.hi - s.b], fmt=m, color=c, ms=4, capsize=1.5, lw=0.9,
                label=lab, zorder=3)
    ax.plot([-1 + o], [0], m, color=c, ms=4, mfc="white", zorder=3)
ax.set_title("A. Reference: the wave before first shaking (F$-$1)", fontsize=9, loc="left")
ax.legend(frameon=False, fontsize=6.6, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
B = R[(R.estimator == "BJS imputation") & (R.E >= EMIN)].sort_values("e")
for d_, mf in ((B[B.e < 0], "white"), (B[B.e >= 0], "#b5739d")):
    bx.errorbar(d_.e, d_.b, yerr=[d_.b - d_.lo, d_.hi - d_.b], fmt="P", color="#b5739d", mfc=mf, ms=5,
                capsize=1.5, lw=0.9, zorder=3)
bx.set_title("B. Imputation (Borusyak-Jaravel-Spiess)", fontsize=9, loc="left")
bx.text(0.02, -0.17, "Open: held-out placebo waves. Filled: effects.\nBoth against the imputed untreated level.",
        transform=bx.transAxes, fontsize=6.6, va="top")
XLB = ["0" if x == 0 else (f"$-${-x}" if x < 0 else f"+{x}") for x in XT]
for a_, lab_ in ((ax, XL), (bx, XLB)):
    a_.set_xticks(XT)
    a_.set_xticklabels(lab_, fontsize=7)
    a_.axhline(0, color="0.3", lw=0.7)
    a_.axvline(-0.5, color="0.6", lw=0.7, ls="--")
    for sp in ("top", "right"):
        a_.spines[sp].set_visible(False)
ax.set_ylabel("Percentage points")
fig.supxlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above); wave order, not calendar years",
              fontsize=9)
fig.tight_layout()
out = K.FIG / "fig_F16_es_jendela_penuh_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
