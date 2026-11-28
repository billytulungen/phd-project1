"""
z_audit_05_estimator_alternatif.py  (v2_fable, independent estimator audit, 13 Nov 2026)
-----------------------------------
Task 7 (descriptive checks of the design, NOT replacements of the primary estimand) and task 2 (estimand-estimator
alignment):
  (0) eq. (3) OLS = difference in means; eq. (4) with unit and wave fixed effects on the episode stack: beta_0 vs
      tau_e, beta_k vs the pairwise long differences, on the unbalanced and on the balanced stack;
  (a) stacked event study with the weights of Wing, Freedman and Hollingsworth (2024): trimmed aggregate ATT
      (treated-unit weights) next to the equal-episode average, same clean T/C sets;
  (b) staggered panel, treatment = first damaging shaking (MMI >= 7) after the 2005 enumeration:
      Callaway-Sant'Anna-type ATT(g, g) with not-yet-treated controls (three control definitions) and a
      Borusyak-Jaravel-Spiess-type imputation estimator (unit + wave, unit + province x wave);
  (c) continuous dose: within-episode slope of the change on MMI.

Input:  z_audit_00_inti (lowest-level inputs); pipeline c02_estimasi{suf}.csv for side-by-side numbers
Output: 5. output/tables/z_audit_05_alternatif_{CW}.csv, z_audit_05_kohort_{CW}.csv, z_audit_05_pers4_{CW}.csv;
        log 2. log/z_audit_05_estimator_alternatif_{CW}.log
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

WHICH = sys.argv[1] if len(sys.argv) > 1 else "CAS26"
suf = Z.SRC[WHICH]["suf"]
log = Z.get_log(f"z_audit_05_estimator_alternatif_{WHICH}")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)

D = Z.Desain(WHICH, log)
U = D.utama()
eps = U[U.utama].ep.tolist()
ja = {ep: int(D.E.j_act[ep]) for ep in eps}
Y = D.Ystrict
W = D.waves
ES = pd.read_csv(Z.TAB / f"c02_estimasi{suf}.csv").set_index("estimand")
OUT = []


def jk_se(v: np.ndarray, w: np.ndarray | None = None) -> float:
    """Delete-one jackknife SE of a (weighted) mean over clusters."""
    v = np.asarray(v, float)
    w = np.ones(len(v)) if w is None else np.asarray(w, float)
    n = len(v)
    if n < 3:
        return np.nan
    loo = np.array([np.average(np.delete(v, i), weights=np.delete(w, i)) for i in range(n)])
    return float(np.sqrt((n - 1) / n * ((loo - loo.mean()) ** 2).sum()))


def add(name, estimand, est, se=np.nan, n_cl=np.nan, nT=np.nan, nC=np.nan, note=""):
    OUT.append(dict(estimator=name, estimand=estimand, estimasi_pp=100 * est, se_jackknife_pp=100 * se, n_klaster=n_cl,
                    n_T=nT, n_C=nC, catatan=note))


# ── (0) eq. (3) and eq. (4) ───────────────────────────────────────────────────────────────────────────────────
def fe_event_study(d: pd.DataFrame, waves_idx: list[int], jpre: int) -> dict:
    """Y_iw = mu_i + lambda_w + sum_{w != pre} beta_w D_i 1[w] + e on the rows given (long format), by least squares
    with unit dummies swept out by iterated demeaning (exact on balanced data, converged on unbalanced)."""
    L = []
    for w in waves_idx:
        y = d.unit_id.map(Y[W[w]])
        ok = y.notna() & d[f"ok{w}"]
        L.append(pd.DataFrame({"u": d.unit_id[ok], "w": w, "T": d["T"][ok].astype(float), "y": y[ok]}))
    L = pd.concat(L, ignore_index=True)
    L = L[L.groupby("u").w.transform("size") >= 2]
    cols = {}
    for w in waves_idx:
        if w != jpre:
            cols[f"l{w}"] = (L.w == w).astype(float)          # wave dummies
            cols[f"b{w}"] = ((L.w == w) & (L["T"] == 1)).astype(float)
    X = pd.DataFrame(cols)
    ui = pd.factorize(L.u)[0]
    def dm(v):
        s = np.bincount(ui, weights=v); n = np.bincount(ui)
        return v - (s / n)[ui]
    Xd = np.column_stack([dm(X[c].to_numpy()) for c in X])
    yd = dm(L.y.to_numpy())
    beta = np.linalg.lstsq(Xd, yd, rcond=None)[0]
    return {c: b for c, b in zip(X.columns, beta) if c.startswith("b")} | {"n_obs": len(L), "n_unit": L.u.nunique()}


rows4 = []
for ep in eps:
    j = ja[ep]
    d = D.sel(ep, j)
    d = d[d["T"] | d["C"]].copy()
    # eq. (3): OLS of dY on a constant and D
    dy = d.unit_id.map(Y[W[j + 1]]) - d.unit_id.map(Y[W[j]])
    ok = dy.notna()
    X = np.column_stack([np.ones(ok.sum()), d["T"][ok].astype(float)])
    b3 = np.linalg.lstsq(X, dy[ok].to_numpy(), rcond=None)[0][1]
    dm = dy[ok & d["T"]].mean() - dy[ok & d["C"]].mean()
    # eq. (4): waves from the earliest lead to the post wave; single-wave contamination mask for lead waves
    widx = list(range(0, j + 2))
    for w in widx:
        if w >= j:
            d[f"ok{w}"] = True
        else:
            lo = pd.Timestamp(D.win[w]) - pd.DateOffset(months=36)
            bad = D.SH[(D.SH.date >= lo) & (D.SH.date <= pd.Timestamp(D.enum[w]))].unit_id.unique()
            d[f"ok{w}"] = ~d.unit_id.isin(bad)
    fe = fe_event_study(d, widx, j)
    # balanced stack: units observed and clean at every wave of the stack
    full = np.ones(len(d), bool)
    for w in widx:
        full &= (d.unit_id.map(Y[W[w]]).notna() & d[f"ok{w}"]).to_numpy()
    feb = fe_event_study(d[full], widx, j) if (full & d["T"]).sum() >= 2 and (full & d["C"]).sum() >= 2 else {}
    r = dict(label=Z.MAIN_LABEL[ep], tau_e_pp=100 * dm, ols3_pp=100 * b3, beta0_fe_pp=100 * fe[f"b{j + 1}"],
             beta0_fe_seimbang_pp=100 * feb.get(f"b{j + 1}", np.nan), n_obs=fe["n_obs"], n_unit=fe["n_unit"],
             nT_seimbang=int((full & d["T"]).sum()), nT=int((ok & d["T"]).sum()))
    for k in (-2, -3, -4, -5):
        w = j + k + 1
        if w >= 0:
            r[f"lead{k}_pasangan_pp"] = 100 * D.lead(ep, j, k)["lead"]
            r[f"lead{k}_fe_pp"] = 100 * fe[f"b{w}"]
    rows4.append(r)
R4 = pd.DataFrame(rows4)
R4.to_csv(Z.TAB / f"z_audit_05_pers4_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] (0) eq. (3) OLS vs difference in means: max |diff| {np.abs(R4.ols3_pp - R4.tau_e_pp).max():.2e} pp")
log.info(f"[{WHICH}] (0) eq. (4) two-way FE on each episode stack (all waves up to post; unit and wave FE; reference = pre wave):\n"
         + R4.round(3).to_string(index=False))
log.info(f"[{WHICH}] equal-weight means: tau {R4.tau_e_pp.mean():.4f}; beta_0 FE unbalanced {R4.beta0_fe_pp.mean():.4f}; "
         f"beta_0 FE balanced {R4.beta0_fe_seimbang_pp.mean():.4f} (episodes {int(R4.beta0_fe_seimbang_pp.notna().sum())}); "
         f"lead -2: pairwise {R4['lead-2_pasangan_pp'].mean():.4f}, FE {R4['lead-2_fe_pp'].mean():.4f}")
add("PAP eq. (2), pairwise first difference", "equal-episode mean of T-C change, 7 episodes", R4.tau_e_pp.mean() / 100,
    jk_se(R4.tau_e_pp.to_numpy() / 100), 7, int(R4.nT.sum()))
add("eq. (4) two-way FE per episode, unbalanced stack", "beta_0, equal-episode mean", R4.beta0_fe_pp.mean() / 100,
    jk_se(R4.beta0_fe_pp.to_numpy() / 100), 7, note="unit-waves missing or contaminated at lead waves change beta_0")

# ── (a) stacked DiD, Wing-Freedman-Hollingsworth weights ──────────────────────────────────────────────────────
st = []
for ep in eps:
    j = ja[ep]
    d = D.sel(ep, j)
    d = d[d["T"] | d["C"]]
    y0, y1 = d.unit_id.map(Y[W[j]]), d.unit_id.map(Y[W[j + 1]])
    ok = y0.notna() & y1.notna()
    st.append(pd.DataFrame({"ep": ep, "T": d["T"][ok].to_numpy(), "y0": y0[ok].to_numpy(), "y1": y1[ok].to_numpy()}))
ST = pd.concat(st, ignore_index=True)
g = ST.groupby("ep")
nT = g["T"].sum(); nC = g.size() - nT
tau_e = pd.Series({ep: (x.y1 - x.y0)[x["T"]].mean() - (x.y1 - x.y0)[~x["T"]].mean() for ep, x in g})
wfh = float((tau_e * nT / nT.sum()).sum())
# the same number from the weighted stacked regression with corrective weights Q
ST["Q"] = np.where(ST["T"], 1.0, ST.ep.map((nT / nT.sum()) / (nC / nC.sum())))
L = pd.concat([ST.assign(post=0, y=ST.y0), ST.assign(post=1, y=ST.y1)], ignore_index=True)
X = np.column_stack([np.ones(len(L)), L["T"].astype(float), L.post, L["T"].astype(float) * L.post])
sw = np.sqrt(L.Q.to_numpy())
bq = np.linalg.lstsq(X * sw[:, None], L.y.to_numpy() * sw, rcond=None)[0][3]
unw = np.linalg.lstsq(X, L.y.to_numpy(), rcond=None)[0][3]
log.info(f"[{WHICH}] (a) stacked 2x2: WFH trimmed aggregate ATT (treated-unit weights) closed form {100 * wfh:.4f} pp; weighted stacked "
         f"regression with Q {100 * bq:.4f} pp; pipeline tau_bobot_T {ES.loc['tau_bobot_T', 'estimasi_pp']:.4f}; UNWEIGHTED stacked "
         f"regression (no episode x group / episode x wave terms) {100 * unw:.4f} pp; equal-episode {100 * tau_e.mean():.4f} pp; "
         f"treated shares {(nT / nT.sum()).round(3).to_dict()}; effective episodes {1 / ((nT / nT.sum()) ** 2).sum():.2f}")
add("Stacked DiD, Wing et al. (2024) corrective weights", "trimmed aggregate ATT: episode ATTs weighted by treated units",
    wfh, jk_se(tau_e.to_numpy(), nT.to_numpy()), 7, int(nT.sum()), int(nC.sum()),
    "same clean T/C sets; differs from tau only by episode weights")
# event window (-2, -1, 0), six episodes, units observed and clean at all three waves
st3 = []
for ep in eps:
    j = ja[ep]
    if j < 1:
        continue
    d = D.sel(ep, j)
    d = d[d["T"] | d["C"]]
    lo = pd.Timestamp(D.win[j - 1]) - pd.DateOffset(months=36)
    bad = D.SH[(D.SH.date >= lo) & (D.SH.date <= pd.Timestamp(D.enum[j - 1]))].unit_id.unique()
    d = d[~d.unit_id.isin(bad)]
    ym, y0, y1 = (d.unit_id.map(Y[W[w]]) for w in (j - 1, j, j + 1))
    ok = ym.notna() & y0.notna() & y1.notna()
    x = pd.DataFrame({"ep": ep, "T": d["T"][ok].to_numpy(), "ym": ym[ok].to_numpy(), "y0": y0[ok].to_numpy(), "y1": y1[ok].to_numpy()})
    st3.append(dict(ep=ep, nT=int(x["T"].sum()), nC=int((~x["T"]).sum()),
                    b0=(x.y1 - x.y0)[x["T"]].mean() - (x.y1 - x.y0)[~x["T"]].mean(),
                    bm2=(x.ym - x.y0)[x["T"]].mean() - (x.ym - x.y0)[~x["T"]].mean()))
S3 = pd.DataFrame(st3)
wT = S3.nT / S3.nT.sum()
log.info(f"[{WHICH}] (a) balanced window (-2, -1, 0), six episodes:\n" + S3.assign(b0=100 * S3.b0, bm2=100 * S3.bm2).round(3).to_string(index=False)
         + f"\nequal-episode: e=0 {100 * S3.b0.mean():.3f}, e=-2 {100 * S3.bm2.mean():.3f}; WFH weights: e=0 {100 * (wT * S3.b0).sum():.3f}, "
         f"e=-2 {100 * (wT * S3.bm2).sum():.3f}")
add("Stacked event study, balanced window (-2,-1,0), equal-episode", "e = 0, six episodes", S3.b0.mean(), jk_se(S3.b0.to_numpy()), 6,
    int(S3.nT.sum()), int(S3.nC.sum()), f"e=-2: {100 * S3.bm2.mean():.2f} pp")
add("Stacked event study, balanced window (-2,-1,0), Wing et al. weights", "e = 0, six episodes", float((wT * S3.b0).sum()),
    jk_se(S3.b0.to_numpy(), S3.nT.to_numpy()), 6, int(S3.nT.sum()), int(S3.nC.sum()), f"e=-2: {100 * (wT * S3.bm2).sum():.2f} pp")

# ── (b) staggered panel: first damaging shaking ───────────────────────────────────────────────────────────────
P = D.P[(D.P.geo_src != "none") & (D.P.adm1 != Z.DKI)]
units = Y.index.intersection(P.index)
Yp = Y.loc[units]
adm = P.adm1.reindex(units)
enum = pd.to_datetime(D.enum)
BASE_LO = pd.Timestamp(D.win[0]) - pd.DateOffset(months=36)          # 36 months before the 2005 recall window
sh = D.SH[D.SH.unit_id.isin(units)]
in_panel = (sh.date > enum[0]) & (sh.date < enum[-1])
f7 = sh[(sh.mmi >= Z.T_MIN) & in_panel].groupby("unit_id").date.min()
base7 = set(sh[(sh.mmi >= Z.T_MIN) & (sh.date >= BASE_LO) & (sh.date <= enum[0])].unit_id)
g_idx = pd.Series(np.searchsorted(enum.to_numpy(), f7.to_numpy(), side="left"), index=f7.index)   # first wave enumerated after
G = pd.Series(99, index=units)
G.loc[g_idx.index] = g_idx.to_numpy()
keepu = ~pd.Series(units.isin(list(base7)), index=units)
# earliest VI+ date from the baseline window on (for the "never/not-yet shaken" control definition)
f6 = sh[sh.date >= BASE_LO].groupby("unit_id").date.min().reindex(units)
log.info(f"[{WHICH}] (b) staggered panel: units {len(units):,}; first treated (MMI>=7) by post-wave cohort "
         f"{G[keepu & (G < 99)].map(lambda i: W[i]).value_counts().sort_index().to_dict()}; dropped for MMI>=7 in the 36 months "
         f"before the 2005 window {int((~keepu).sum()):,}; episodes behind the cohorts "
         f"{sh[(sh.mmi >= Z.T_MIN) & in_panel].ep.nunique()}")
coh = []
for gi in range(1, len(W)):
    tr = keepu & (G == gi)
    dy = Yp[W[gi]] - Yp[W[gi - 1]]
    dpre = (Yp[W[gi - 2]] - Yp[W[gi - 1]]) if gi >= 2 else pd.Series(np.nan, index=units)
    nyt = keepu & (G > gi)                                             # not yet treated at wave g
    unsh = nyt & ~(f6 <= enum[gi]).fillna(False)                       # and never VI+ up to wave g
    provT = set(adm[tr & dy.notna()])
    r = dict(g=W[gi], nT=int((tr & dy.notna()).sum()), ybar_pre_T=Yp[W[gi - 1]][tr & dy.notna()].mean())
    if r["nT"] == 0:
        continue
    for nm, c in (("nyt", nyt), ("unshaken", unsh), ("unshaken_prov", unsh & adm.isin(provT))):
        cc = c & dy.notna()
        if nm == "unshaken_prov":      # province-by-province contrasts weighted by treated counts
            num = den = nump = denp = 0.0
            for p_ in provT:
                t_, c_ = tr & dy.notna() & (adm == p_), cc & (adm == p_)
                if t_.sum() and c_.sum() >= 10:
                    num += t_.sum() * (dy[t_].mean() - dy[c_].mean()); den += t_.sum()
                    tp, cp = t_ & dpre.notna(), c_ & dpre.notna()
                    if tp.sum() and cp.sum():
                        nump += tp.sum() * (dpre[tp].mean() - dpre[cp].mean()); denp += tp.sum()
            r[f"att_{nm}"] = num / den if den else np.nan
            r[f"pre_{nm}"] = nump / denp if denp else np.nan
            r[f"nC_{nm}"] = int(cc.sum())
        else:
            r[f"att_{nm}"] = dy[tr & dy.notna()].mean() - dy[cc].mean()
            tp, cp = tr & dpre.notna(), c & dpre.notna()
            r[f"pre_{nm}"] = (dpre[tp].mean() - dpre[cp].mean()) if tp.sum() and cp.sum() else np.nan
            r[f"nC_{nm}"] = int(cc.sum())
    coh.append(r)
CH = pd.DataFrame(coh)
CH.to_csv(Z.TAB / f"z_audit_05_kohort_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] (b) cohort ATT(g, g), base period g-1, by control group (pp x 100 below):\n"
         + CH.assign(**{c: 100 * CH[c] for c in CH if c.startswith(("att_", "pre_", "ybar"))}).round(3).to_string(index=False))
for nm, lab in (("nyt", "not-yet-treated (MMI < 7 so far), all Indonesia"), ("unshaken", "never/not-yet shaken (no MMI >= 6 so far), all Indonesia"),
                ("unshaken_prov", "never/not-yet shaken, same province as the cohort's treated units")):
    v = CH[f"att_{nm}"].to_numpy(); w = CH.nT.to_numpy(); okc = ~np.isnan(v)
    pv = CH[f"pre_{nm}"].to_numpy(); okp = ~np.isnan(pv)
    add(f"Callaway-Sant'Anna-type ATT(g,g), controls: {lab}", "event time 0, cohort-size weights",
        float(np.average(v[okc], weights=w[okc])), jk_se(v[okc], w[okc]), int(okc.sum()), int(w[okc].sum()), int(CH[f"nC_{nm}"].max()),
        f"equal-cohort {100 * v[okc].mean():.2f} pp; e=-2 (long difference) {100 * np.average(pv[okp], weights=w[okp]):.2f} pp")


def imputasi(prov_wave: bool) -> tuple[float, float, int, np.ndarray, np.ndarray]:
    """BJS-type imputation: Y(0) = alpha_i + lambda_t (or lambda_{province,t}) fitted on untreated observations
    (never-treated units and treated units before their cohort wave); effect at event time 0 = Y - Y_hat(0)."""
    M = Yp[keepu.to_numpy()]
    Gk = G[keepu].to_numpy()
    yy = M.to_numpy()
    nU, nW = yy.shape
    untreated = np.isfinite(yy) & (np.arange(nW)[None, :] < Gk[:, None])
    pc = pd.factorize(adm[keepu].fillna("tanpa_provinsi"))[0] if prov_wave else np.zeros(nU, int)
    nP = pc.max() + 1
    a = np.zeros(nU); lam = np.zeros((nP, nW))
    y0 = np.where(untreated, yy, 0.0)
    cnt_u = untreated.sum(axis=1)
    for it in range(500):
        a_new = np.where(cnt_u > 0, (y0 - np.where(untreated, lam[pc], 0.0)).sum(axis=1) / np.maximum(cnt_u, 1), 0.0)
        res = np.where(untreated, yy - a_new[:, None], 0.0)
        lam_new = np.zeros((nP, nW))
        for w in range(nW):
            s = np.bincount(pc, weights=res[:, w], minlength=nP); n = np.bincount(pc, weights=untreated[:, w].astype(float), minlength=nP)
            lam_new[:, w] = np.where(n > 0, s / np.maximum(n, 1), np.nan)
        if np.nanmax(np.abs(lam_new - lam)) < 1e-10 and np.max(np.abs(a_new - a)) < 1e-10:
            a, lam = a_new, lam_new
            break
        a, lam = a_new, np.nan_to_num(lam_new)
    eff, gg = [], []
    for i in np.flatnonzero((Gk < 99) & (cnt_u > 0)):
        w = Gk[i]
        if np.isfinite(yy[i, w]) and np.isfinite(lam[pc[i], w]):
            eff.append(yy[i, w] - a[i] - lam[pc[i], w]); gg.append(w)
    eff, gg = np.array(eff), np.array(gg)
    cm = np.array([eff[gg == w].mean() for w in np.unique(gg)]); cn = np.array([(gg == w).sum() for w in np.unique(gg)])
    return float(eff.mean()), jk_se(cm, cn), len(eff), cm, cn


for pw, lab in ((False, "unit + wave FE"), (True, "unit + province x wave FE")):
    est, se, n, cm, cn = imputasi(pw)
    add(f"Borusyak-Jaravel-Spiess-type imputation, {lab}", "event time 0, treated-unit weights", est, se, len(cm), n,
        note=f"equal-cohort {100 * cm.mean():.2f} pp; cohort effects {np.round(100 * cm, 2).tolist()}")
    log.info(f"[{WHICH}] (b) imputation, {lab}: {100 * est:.4f} pp, n treated obs {n}, cohort means {np.round(100 * cm, 3).tolist()}, sizes {cn.tolist()}")

# ── (c) continuous dose within episode ────────────────────────────────────────────────────────────────────────
sl = []
for ep in eps:
    j = ja[ep]
    d = D.sel(ep, j)
    provT = set(d.loc[d["T"], "adm1"]) | set(d.loc[d["C"], "adm1"])
    d = d[(d.mmi >= Z.C_LO) & d.adm1.isin(provT)].copy()
    d["dy"] = d.unit_id.map(Y[W[j + 1]]) - d.unit_id.map(Y[W[j]])
    d = d.dropna(subset=["dy"])
    x, y = d.mmi.to_numpy(float), d.dy.to_numpy()
    b_all = np.cov(x, y, bias=True)[0, 1] / x.var()
    tc = (d["T"] | d["C"]).to_numpy()
    b_tc = np.cov(x[tc], y[tc], bias=True)[0, 1] / x[tc].var()
    sl.append(dict(label=Z.MAIN_LABEL[ep], n=len(d), sxx=x.var(), slope_all=b_all, slope_TC=b_tc, mmi_T=x[d["T"].to_numpy()].mean(),
                   mmi_C=x[d["C"].to_numpy()].mean(), tau_e=tau_e[ep]))
SL = pd.DataFrame(sl)
SL["tau_per_MMI"] = SL.tau_e / (SL.mmi_T - SL.mmi_C)
pooled = float((SL.slope_all * SL.sxx).sum() / SL.sxx.sum())          # weights 1/n_e in the pooled within regression
log.info(f"[{WHICH}] (c) within-episode slope of the change on MMI (same province, MMI >= 4, clean), pp per MMI unit:\n"
         + SL.assign(slope_all=100 * SL.slope_all, slope_TC=100 * SL.slope_TC, tau_e=100 * SL.tau_e, tau_per_MMI=100 * SL.tau_per_MMI).round(3).to_string(index=False)
         + f"\nequal-episode mean slope {100 * SL.slope_all.mean():.4f}; pooled with 1/n_e weights {100 * pooled:.4f} (pipeline "
         f"dosis_kemiringan_per_MMI {ES.loc['dosis_kemiringan_per_MMI', 'estimasi_pp']:.4f}); T and C only {100 * SL.slope_TC.mean():.4f}; "
         f"tau_e per MMI gap {100 * SL.tau_per_MMI.mean():.4f}")
add("Continuous dose: within-episode OLS slope on MMI (all bands >= IV)", "pp per MMI unit, equal-episode mean of slopes",
    SL.slope_all.mean(), jk_se(SL.slope_all.to_numpy()), 7, note=f"pooled 1/n_e weights {100 * pooled:.2f}; x mean T-C MMI gap "
    f"{(SL.mmi_T - SL.mmi_C).mean():.2f} = {100 * SL.slope_all.mean() * (SL.mmi_T - SL.mmi_C).mean():.2f} pp")
add("Continuous dose: slope on MMI, T and C units only", "pp per MMI unit, equal-episode mean", SL.slope_TC.mean(),
    jk_se(SL.slope_TC.to_numpy()), 7)

O = pd.DataFrame(OUT)
O.insert(0, "crosswalk", WHICH)
O.to_csv(Z.TAB / f"z_audit_05_alternatif_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] alternative estimators (descriptive):\n" + O.round(3).to_string(index=False))
log.info("done")
