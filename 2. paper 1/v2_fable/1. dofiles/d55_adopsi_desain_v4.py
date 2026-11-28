"""
d55_adopsi_desain_v4.py  (v2_fable; deviation D35, logged in log_deviasi_v3.md 04:10 before this code; exploratory)
-----------------------
Designs adopted from top journals (quality_reports/literatur_desain_adopsi_2026-11-16.md):
  (a) synthetic difference-in-differences (Arkhangelsky, Athey, Hirshberg, Imbens & Wager 2021, Algorithm 1) by cohort,
      with an in-time placebo; aggregate over cohorts; delete-one-earthquake jackknife;
  (b) risk strata (Bentzen 2019; Borusyak & Hull 2023 control for expected treatment): main estimator with cells
      province x outcome status at F-2 x stratum of expected shaking mu;
  (c) continuous intensity within earthquake (Hanaoka, Shigeoka & Watanabe 2018): slope of the outcome change on MMI.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta, d34_mu_v4.parquet,
        d01_satuan_episode_v3.parquet}
Output: 5. output/tables/d55_{sdid,risiko,dosis}_v4.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d55_adopsi_desain_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d55_adopsi_desain_v4")
T, MINC, TOL = 7, 30, 1e-9
W = K.WAVES
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col):
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, epfe, unit = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int), U1.unit_id.to_numpy()
Y, D = wide("y_fe"), wide("d_fe").astype(int)
D1 = D[:, 0]
chg = D != D1[:, None]
F = np.where(chg.any(1), chg.argmax(1), 99)
sw = (D1 == 0) & (F < T) & (F >= 1)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
xok = np.isfinite(X).all(1)


def cv3_summary(b, reps, Es):
    r = np.array([v for v in reps if np.isfinite(v)])
    c = r[np.abs(r - b) > TOL]
    E = len(c)
    se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
    tq = stats.t.ppf(0.975, max(Es, 2) - 1)
    p = float(2 * stats.t.sf(abs(b / se), max(Es, 2) - 1)) if se and se > 0 else np.nan
    return dict(b=b, se=se, lo=b - tq * se, hi=b + tq * se, p=p, E=E, E_star=Es,
                loo_min=c.min() if E else np.nan, loo_max=c.max() if E else np.nan)


# ── (a) SDID ──────────────────────────────────────────────────────────────────────────────────────────────────
def fw_simplex(A, b, pen, iters=20000, tol=1e-10):
    """min ||A w - b||^2 + pen ||w||^2 over the simplex (columns of A already centred for the intercept)."""
    k = A.shape[1]
    w = np.full(k, 1.0 / k)
    r = A @ w - b
    for _ in range(iters):
        g = 2 * A.T @ r + 2 * pen * w
        i = int(np.argmin(g))
        d = -w.copy()
        d[i] += 1.0
        Ad = A[:, i] - A @ w
        gd = float(g @ d)
        den = 2 * (float(Ad @ Ad) + pen * float(d @ d))
        if den <= 0 or gd >= -tol:
            break
        s = min(1.0, -gd / den)
        w = w + s * d
        r = r + s * Ad
    return w


def sdid(Ytr, Yco, T0):
    """Ytr (N1 x T), Yco (N0 x T); periods 0..T0-1 pre, last column post. Returns tau."""
    N1, N0 = len(Ytr), len(Yco)
    pre_co = Yco[:, :T0]
    dif = np.diff(pre_co, axis=1)
    sigma = float(np.std(dif, ddof=1)) if dif.size > 1 else float(np.std(pre_co))
    zeta = (N1 * 1) ** 0.25 * sigma
    # unit weights: match the treated pre-period mean path (intercept = time-demeaning)
    A = pre_co.T                                            # T0 x N0
    bt = Ytr[:, :T0].mean(0)
    Ac = A - A.mean(0, keepdims=True)
    bc = bt - bt.mean()
    omega = fw_simplex(Ac, bc, zeta ** 2 * T0)
    # time weights: match the post-period mean of controls with pre periods (intercept = unit-demeaning)
    B = pre_co                                              # N0 x T0
    target = Yco[:, -1]
    Bc = B - B.mean(0, keepdims=True)
    tc = target - target.mean()
    lam = fw_simplex(Bc, tc, (1e-6 * sigma) ** 2 * N0)
    tr = Ytr[:, -1].mean() - Ytr[:, :T0].mean(0) @ lam
    co = omega @ (Yco[:, -1] - pre_co @ lam)
    return 100 * (tr - co), omega, lam


SD = []
COHORTS = {2: 2011, 4: 2018, 5: 2021, 6: 2024}


def sdid_cohort(f, h, drop_ep=None):
    """returns (tau, N1, N0) for cohort f at horizon h ('l=0', 'l=1', 'placebo')"""
    if h == "placebo":
        post, T0 = f - 1, f - 1
        last = f - 1
        if T0 < 2:
            return None
    else:
        post = f if h == "l=0" else f + 1
        T0 = f
        last = post
        if post >= T:
            return None
    cols = list(range(T0)) + [post]
    obs = np.isfinite(Y[:, :last + 1]).all(1) & xok
    tr = sw & (F == f) & obs
    if drop_ep is not None:
        tr &= epfe != drop_ep
    if tr.sum() == 0:
        return None
    co = (D1 == 0) & (D[:, max(post, f)] == 0) & obs & np.isin(prov, np.unique(prov[sw & (F == f) & obs]))
    co &= ~sw | (F > max(post, f))
    tau, om, lam = sdid(Y[tr][:, cols], Y[co][:, cols], T0)
    return tau, int(tr.sum()), int(co.sum()), om, lam


for h in ("placebo", "l=0", "l=1"):
    agg_num = agg_den = 0.0
    per = {}
    for f, wv in COHORTS.items():
        r = sdid_cohort(f, h)
        if r is None:
            continue
        tau, n1, n0, om, lam = r
        eps = sorted(int(e) for e in np.unique(epfe[sw & (F == f)]) if e > 0)
        Es = int(sum(1 for e in eps if (sw & (F == f) & (epfe == e)).sum() >= 20))
        reps = []
        for e in eps:
            rr = sdid_cohort(f, h, drop_ep=e)
            reps.append(rr[0] if rr else np.nan)
        per[f] = (tau, n1, reps, eps)
        SD.append(dict(kohort=wv, horizon=h, N_T=n1, N_donor=n0, donor_efektif=float(1 / (om ** 2).sum()),
                       bobot_waktu=";".join(f"{x:.2f}" for x in lam), **cv3_summary(tau, reps, Es)))
        agg_num += tau * n1
        agg_den += n1
    if agg_den:
        b = agg_num / agg_den
        alleps = sorted({e for v in per.values() for e in v[3]})
        reps = []
        for e in alleps:
            num = den = 0.0
            for f, (tau, n1, rp, eps) in per.items():
                if e in eps:
                    rr = sdid_cohort(f, h, drop_ep=e)
                    if rr is None:
                        continue
                    num += rr[0] * rr[1]
                    den += rr[1]
                else:
                    num += tau * n1
                    den += n1
            reps.append(num / den if den else np.nan)
        Es = int(sum(1 for e in alleps if (sw & (epfe == e) & np.isin(F, list(per))).sum() >= 20))
        SD.append(dict(kohort="pooled", horizon=h, N_T=int(agg_den), N_donor=np.nan, donor_efektif=np.nan,
                       bobot_waktu="", **cv3_summary(b, reps, Es)))
S = pd.DataFrame(SD)
S.to_csv(K.TAB / "d55_sdid_v4.csv", index=False)
pd.set_option("display.width", 250)
log.info("(a) SDID by cohort (pp; CV3 over earthquakes):\n" + S.drop(columns="bobot_waktu").round(3).to_string(index=False))
log.info("(a) time weights by cohort/horizon:\n" + S[["kohort", "horizon", "bobot_waktu"]].to_string(index=False))


# ── (b) risk strata ───────────────────────────────────────────────────────────────────────────────────────────
def dcdh_r2(Yv, Dv, cell, Xm, minc=MINC, L_=2, P_=1):
    """copy of d51.dcdh_r2"""
    n_, T_ = Yv.shape
    d1 = Dv[:, 0]
    ch = Dv != d1[:, None]
    Fv = np.where(ch.any(1), ch.argmax(1), T_ + 99)
    s_ = (d1 == 0) & (Fv < T_) & (Fv >= 1)
    base0 = d1 == 0
    xk = np.isfinite(Xm).all(1)
    excl = {}
    for f in np.unique(Fv[s_]):
        ok = np.isfinite(Yv[:, f]) & np.isfinite(Yv[:, f - 1]) & xk
        ca = cell[:, f - 1]
        cs = np.unique(ca[s_ & (Fv == f) & ok])
        cnt = pd.Series(ca[base0 & (Fv > f) & ok]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(Fv[s_]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Yv[:, b] - Yv[:, a]
                ok = np.isfinite(dy) & xk
                if kind == "Placebo":
                    ok &= np.isfinite(Yv[:, lim])
                ca = cell[:, a]
                s_i = s_ & (Fv == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (Fv > lim) & ok & np.isin(ca, np.unique(ca[s_i]))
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
            out[f"{kind}_{l}"] = 100 * num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
    return out


MU = pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").set_index("uid").reindex(uids).mu.to_numpy(float)
med = float(np.median(MU[MU > 0]))
strat = np.where(MU <= 0, 0, np.where(MU <= med, 1, 2))
log.info(f"(b) mu strata: zero {int((strat == 0).sum())}, low {int((strat == 1).sum())}, high {int((strat == 2).sum())} "
         f"(median positive mu {med:.3f}); switchers by stratum "
         f"{pd.Series(strat[sw]).value_counts().sort_index().to_dict()}")


def cell_risk(Yv):
    s = np.full(Yv.shape, 2, int)
    s[:, 1:] = np.where(np.isfinite(Yv[:, :-1]), (Yv[:, :-1] > 0).astype(int), 2)
    return (prov[:, None] * 3 + s) * 3 + strat[:, None]


Es0 = max(int((pd.Series(epfe[sw & (F >= 1)]).value_counts() >= 20).sum()), 2)
RK = []
full = dcdh_r2(Y, D, cell_risk(Y), X)
eps_all = sorted(int(e) for e in np.unique(epfe[sw]) if e > 0)
reps = []
for e in eps_all:
    Yk = Y.copy()
    Yk[epfe == e] = np.nan
    reps.append(dcdh_r2(Yk, D, cell_risk(Yk), X))
for k, h in (("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")):
    RK.append(dict(horizon=h, N=full[f"N_{k}"], **cv3_summary(full[k], [r[k] for r in reps], 17)))
RKd = pd.DataFrame(RK)
RKd.to_csv(K.TAB / "d55_risiko_v4.csv", index=False)
log.info("(b) main estimator with risk strata (pp; CV3, t16, not recentred):\n" + RKd.round(3).to_string(index=False))

# ── (c) continuous intensity within earthquake ───────────────────────────────────────────────────────────────
SE = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
SE = SE[SE.unit_id.isin(set(unit))]
upos = pd.Series(np.arange(n), index=unit)
MM = {}
for e in eps_all:
    s = SE[SE.ep == e]
    v = np.full(n, np.nan)
    v[upos[s.unit_id].to_numpy()] = s.mmi.to_numpy()
    MM[e] = v


def slopes(h, adjust, drop=None):
    """per-earthquake within-cell slope of dY on MMI (pp per MMI unit) and unit counts"""
    out = {}
    for e in eps_all:
        if e == drop:
            continue
        m = MM[e]
        for f in np.unique(F[sw & (epfe == e)]):
            a = f - 1
            b, lim = (f, f) if h == "l=0" else ((f + 1, f + 1) if h == "l=1" else (f - 2, f))
            if b < 0 or b >= T or lim >= T:
                continue
            dy = Y[:, b] - Y[:, a]
            ok = np.isfinite(dy) & xok & np.isfinite(Y[:, lim]) & (m >= 4.5) & (m <= 8.5)
            mem = ok & ((sw & (epfe == e) & (F == f)) | ((D1 == 0) & (D[:, lim] == 0) & (m < 6.0)))
            if mem.sum() < 10:
                continue
            cells = prov[mem]
            keep = [c for c in np.unique(cells) if (cells == c).sum() >= 10 and np.unique(m[mem & (prov == c)]).size > 1]
            mem &= np.isin(prov, keep)
            if mem.sum() < 10:
                continue
            yv, xv, cc = dy[mem], m[mem], prov[mem]
            dfc = pd.DataFrame({"y": yv, "x": xv, "c": cc})
            yd = dfc.y - dfc.groupby("c").y.transform("mean")
            xd = dfc.x - dfc.groupby("c").x.transform("mean")
            if adjust:
                Z = X[mem]
                Zd = Z - pd.DataFrame(Z).groupby(cc).transform("mean").to_numpy()
                by = np.linalg.lstsq(Zd, yd.to_numpy(), rcond=None)[0]
                bx = np.linalg.lstsq(Zd, xd.to_numpy(), rcond=None)[0]
                yd = yd.to_numpy() - Zd @ by
                xd = xd.to_numpy() - Zd @ bx
            sl = 100 * float(np.dot(xd, yd) / np.dot(xd, xd))
            o = out.get(e, (0.0, 0))
            out[e] = (o[0] + sl * int(mem.sum()), o[1] + int(mem.sum()))
    return out


DS = []
for adjust in (True, False):
    for h in ("k=-2", "l=0", "l=1"):
        o = slopes(h, adjust)
        num = sum(v[0] for v in o.values())
        den = sum(v[1] for v in o.values())
        b = num / den
        reps = [(num - o[e][0]) / (den - o[e][1]) for e in o if den - o[e][1] > 0]
        Es = int(sum(1 for e in o if o[e][1] >= 20))
        DS.append(dict(penyesuaian=adjust, horizon=h, N=den, gempa=len(o), **cv3_summary(b, reps, Es)))
DSd = pd.DataFrame(DS)
DSd.to_csv(K.TAB / "d55_dosis_v4.csv", index=False)
log.info("(c) within-earthquake slope of the outcome change on MMI (pp per MMI unit; CV3):\n"
         + DSd.round(3).to_string(index=False))
log.info("# done")
