"""
d24_spesifikasi_utama_v3.py  (v2_fable; amendment A1 + deviation D9, both logged before the run)
---------------------------
Main specification A1 (Billy, 14 Nov 2026, decided after the D8c results were seen):
  population  = CAS26-R units whose member villages are mostly in KRB PVMBG class 3 or 4 (d21b, 46,882 units)
  treatment   = first PODES wave that sees shaking MMI >= VI (panel d10_panel_paparan_v3_vi.dta, D10_THR=6)
  comparison  = units of the same province in the same wave (dCdH trends_nonparam(prov))
  estimator   = dCdH DID_l (hand implementation d13_dcdh.dcdh, validated here against did_multiplegt_dyn d21 output);
                design FE (first exposure, censored at the next >= VI shock) main, AB (absorbing) beside
  inference   = leave-one-earthquake-out jackknife (CV3) over the earthquakes that change the estimate, t(E*-1), E* as
                in d22 (earthquakes with >= 20 treated units observed at G-1 and G)
Diagnostics D9 (all cells reported whatever the result):
  (a1) 2005 covariate balance, units shaken after 2005 (G >= 2) vs never shaken: means, normalized difference,
       within-province difference (OLS on D + province FE, SE clustered by kabupaten), joint Wald test;
  (a2) dCdH-style balance: the dCdH formula with the outcome replaced by a covariate at F-1 (level) and by its change
       F-2 -> F-1 (covariate placebo), in 2005 SD units, CV3;
  (b)  joint pre-trend test of dCdH placebos 1-2 (Wald F(2, E*-1), jackknife V); exports b and V of
       (placebo 2, placebo 1, effect 1, effect 2) for HonestDiD (d25) and Roth pretrends (d26);
  (c)  overlap: province x cohort cells, switchers and observed comparators; estimates excluding switcher cells
       with fewer than 30 (main rule), 10 or 50 observed comparators at the effect-1 sample;
  (d)  weights: share of each province x cohort cell in dCdH (switcher share) and in TWFE static P (FWL residual of
       d on unit and province x wave FE, sample with observed outcome);
  (f)  attrition: dCdH P with outcome = indicator that the raw outcome is missing;
  (g)  sample flow.
Output: 5. output/tables/d24_*_v3.csv, 4. cleandata/d24_kovariat2005_v3.dta; log 2. log/d24_spesifikasi_utama_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d13_dcdh import dcdh  # noqa: E402
from d21c_daftar_episode import episodes  # noqa: E402

log = K.get_log("d24_spesifikasi_utama_v3")
TOL = 1e-8
MINC = 30                       # overlap rule fixed before the run (A1/D9 log entry); 10 and 50 as sensitivity
TAB, CLEAN = K.TAB, K.CLEAN
DES = ("fe", "ab")

# ── data ────────────────────────────────────────────────────────────────────────────────────────────────────
L = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta")
n_all = L.uid.nunique()
cls = KRB.set_index("uid").krb_sedang_tinggi
flow = [("Satuan CAS26-R di panel paparan", n_all),
        ("  kelas KRB 1-2 (rendah)", int((cls == 0).sum())),
        ("  tanpa kelas KRB", int(cls.isna().sum())),
        ("  kelas KRB 3-4 (populasi)", int((cls == 1).sum()))]
L = L[L.uid.isin(cls[cls == 1].index)].copy()
L = L.sort_values(["uid", "t"])
T = 7
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
kabn = U1.kabn.to_numpy()
adm1 = U1.adm1.to_numpy()
Yraw = wide("y")

# covariates (PODES unit panel, by wave) -> arrays (n, T)
XV = {"conf_any": "Perkelahian massal (luaran)", "crime_theft": "Pencurian", "crime_assault": "Penganiayaan",
      "multi_ethnic": "Multietnis", "coastal": "Pesisir", "agri_main": "Pertanian sumber utama",
      "st_kel": "Kelurahan", "urban": "Perkotaan", "fac_pusk": "Ada puskesmas", "fac_market": "Ada pasar",
      "fac_sd_n": "Jumlah SD", "log_pop": "Log penduduk", "n_vil": "Jumlah desa anggota"}
P = pd.read_parquet(CLEAN / "d01_panel_satuan_v3.parquet",
                    columns=["wave", "unit_id"] + [v for v in XV if v != "log_pop"] + ["pop"])
P["log_pop"] = np.log(P["pop"].where(P["pop"] > 0))
P["t"] = P.wave.map({w: i + 1 for i, w in enumerate(K.WAVES)})
uid2unit = U1.unit_id
P = P[P.unit_id.isin(set(uid2unit))]
XW = {}
for v in XV:
    m = P.pivot(index="unit_id", columns="t", values=v).reindex(columns=range(1, T + 1))
    XW[v] = m.reindex(uid2unit.to_numpy()).to_numpy(float)
X05 = pd.DataFrame({v: XW[v][:, 0] for v in XV}, index=uids)
X05.index.name = "uid"
X05.reset_index().to_stata(CLEAN / "d24_kovariat2005_v3.dta", write_index=False, version=118)
log.info(f"KRB 3-4 units: {n:,}; 2005 covariates complete for {int(X05.notna().all(1).sum()):,}")
log.info("2005 covariate missing counts: " + str(X05.isna().sum().to_dict()))

# ── dCdH with optional exclusion of switcher cells (same loop as d13_dcdh.dcdh) ────────────────────────────────


def dcdh_x(Y, D, cell, L_=2, P_=2, minc=0, Xlev=None, Xchg=None):
    """Returns estimates; minc > 0 drops (cell, F) switcher groups whose effect-1 comparators number < minc.
    Xlev / Xchg: covariate array; the 'outcome' becomes X at F-1 (level) or X_{F-1} - X_{F-2} (change), computed on
    the effect-1 sample (Y observed at F-1 and F)."""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1)
    base0 = D1 == 0
    excl = set()
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        for c in np.unique(cell[sw & (F == f) & ok]):
            if (base0 & (F > f) & ok & (cell == c)).sum() < minc:
                excl.add((int(c), int(f)))
    out = {}
    if Xlev is not None or Xchg is not None:
        num = den = 0.0
        for f in np.unique(F[sw]):
            a = f - 1
            if Xchg is not None and a < 1:
                continue
            ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, a])
            x = Xlev[:, a] if Xlev is not None else Xchg[:, a] - Xchg[:, a - 1]
            ok &= np.isfinite(x)
            s_i, c_i = sw & (F == f) & ok, base0 & (F > f) & ok
            for c in np.unique(cell[s_i]):
                if (int(c), int(f)) in excl:
                    continue
                s, cc = s_i & (cell == c), c_i & (cell == c)
                if cc.any():
                    num += s.sum() * (x[s].mean() - x[cc].mean())
                    den += s.sum()
        return {"bal": num / den if den else np.nan, "N_bal": den}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = 0.0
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
                s_i, c_i = sw & (F == f) & ok, base0 & (F > lim) & ok
                for c in np.unique(cell[s_i]):
                    if (int(c), int(f)) in excl:
                        continue
                    s, cc = s_i & (cell == c), c_i & (cell == c)
                    if cc.any():
                        num += s.sum() * (dy[s].mean() - dy[cc].mean())
                        den += int(s.sum())
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
    out["n_sel_dibuang"] = len(excl)
    return out


ARR = {}
for d in DES:
    ARR[d] = dict(Y=wide(f"y_{d}"), D=wide(f"d_{d}").astype(int), ep=U1[f"ep_{d}"].to_numpy(), G=U1[f"G_{d}"].to_numpy())

# validation against did_multiplegt_dyn (d21 D8c, full sample, P)
for d in DES:
    R = pd.read_stata(TAB / "d21" / f"d21_{d}_0_krb_vi.dta")
    r = R[(R.est == "dCdH") & (R.spek == "P")].set_index("koef").b
    o = dcdh(ARR[d]["Y"], ARR[d]["D"], prov, L=3, P=2)
    o2 = dcdh_x(ARR[d]["Y"], ARR[d]["D"], prov, L_=2, P_=2)
    for k in ("Effect_1", "Effect_2", "Placebo_1", "Placebo_2"):
        assert abs(o[k] - r[k]) < 1e-7 and abs(o2[k] - r[k]) < 1e-7, (d, k, o[k], o2[k], r[k])
log.info("check: Python dCdH (d13 and d24 loop) = did_multiplegt_dyn d21 D8c P (|diff| < 1e-7; d21 stores float), FE and AB, effects 1-2, placebos 1-2")

# E* (d22 rule)
Estar = {}
for d in DES:
    Y, G, ep = ARR[d]["Y"], ARR[d]["G"], ARR[d]["ep"]
    ok = np.array([g > 1 and np.isfinite(Y[i, int(g) - 1]) and np.isfinite(Y[i, int(g) - 2]) for i, g in enumerate(G)])
    cnt = pd.Series(ep[ok]).value_counts()
    Estar[d] = max(int((cnt >= 20).sum()), 2)
log.info(f"E*: {Estar}")


def jk(fun, d):
    """fun(mask_keep) -> dict of scalars. Returns full dict and DataFrame of replicates (rows = earthquakes)."""
    full = fun(np.ones(n, bool))
    reps = {}
    for e in episodes(d, "krb", "6"):
        reps[e] = fun(ARR[d]["ep"] != e)
    return full, pd.DataFrame(reps).T


def cv3(full, reps, key, d):
    v = reps[key].to_numpy(float)
    v = v[np.isfinite(v)]
    c = v[np.abs(v - full[key]) > TOL]
    E = len(c)
    se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
    df = Estar[d] - 1
    tq = stats.t.ppf(0.975, df)
    b = full[key]
    return dict(b=b, se=se, lo=b - tq * se, hi=b + tq * se,
                p=float(2 * stats.t.sf(abs(b / se), df)) if se and se > 0 else np.nan,
                loo_min=c.min() if E else np.nan, loo_max=c.max() if E else np.nan,
                tanda_stabil=bool(E > 0 and np.all(np.sign(c) == np.sign(b))), E=E, E_star=Estar[d])


def run_dcdh(d, minc=0, Y=None):
    Yd = ARR[d]["Y"] if Y is None else Y

    def f(keep):
        Yk = Yd.copy()
        Yk[~keep] = np.nan
        return dcdh_x(Yk, ARR[d]["D"], prov, L_=2, P_=2, minc=minc)
    return jk(f, d)


# ── main estimates + overlap sensitivity ──────────────────────────────────────────────────────────────────────
MAP = {"Placebo_2": "k=-3", "Placebo_1": "k=-2", "Effect_1": "l=0", "Effect_2": "l=1"}
rows, BV = [], []
for d in DES:
    base_T = {}
    for minc in (0, 10, MINC, 50):
        full, reps = run_dcdh(d, minc)
        for k, h in MAP.items():
            r = cv3(full, reps, k, d)
            rows.append(dict(desain=d, aturan_overlap=minc, horizon=h, N_berpindah=full[f"N_{k}"],
                             sel_dibuang=full["n_sel_dibuang"], **{x: (100 * y if x in ("b", "se", "lo", "hi", "loo_min",
                                                                                         "loo_max") else y)
                                                                    for x, y in r.items()}))
        # joint placebo test and b, V export (union of contributing earthquakes, all four coefficients jointly)
        keys = ["Placebo_2", "Placebo_1", "Effect_1", "Effect_2"]
        b = np.array([full[k] for k in keys])
        Rm = reps[keys].astype(float)
        contrib = (Rm.sub(b, axis=1).abs() > TOL).any(axis=1)
        Rm = Rm[contrib].dropna()
        E = len(Rm)
        dev = Rm.to_numpy() - Rm.to_numpy().mean(0)
        V = (E - 1) / E * dev.T @ dev
        bp, Vp = b[:2], V[:2, :2]
        W = float(bp @ np.linalg.pinv(Vp) @ bp)
        p_joint = float(1 - stats.f.cdf(W / 2, 2, Estar[d] - 1))
        rows.append(dict(desain=d, aturan_overlap=minc, horizon="gabungan k=-3,-2", b=np.nan, se=np.nan,
                         p=p_joint, E=E, E_star=Estar[d], N_berpindah=np.nan, sel_dibuang=full["n_sel_dibuang"]))
        if minc in (0, MINC):
            for i, k in enumerate(keys):
                BV.append(dict(desain=d, aturan_overlap=minc, t={"Placebo_2": -3, "Placebo_1": -2, "Effect_1": 0,
                                                                  "Effect_2": 1}[k], b=b[i], E_jk=E, E_star=Estar[d],
                               **{f"V{j + 1}": V[i, j] for j in range(4)}))
M = pd.DataFrame(rows)
M.to_csv(TAB / "d24_utama_v3.csv", index=False)
pd.DataFrame(BV).to_csv(TAB / "d24_bV_dcdh_P_v3.csv", index=False)
log.info("(main) dCdH P, KRB 3-4 x >= VI; b, se, CI in pp; overlap rule = minimum observed comparators per "
         "province x cohort (0 = none):\n" + M.round(3).to_string(index=False))

# ── (c) overlap table ───────────────────────────────────────────────────────────────────────────────────────
rows = []
for d in DES:
    Y, D = ARR[d]["Y"], ARR[d]["D"]
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    sw = (D1 == 0) & (F < T) & (F >= 1)
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        for c in np.unique(prov[sw & (F == f) & ok]):
            s = sw & (F == f) & ok & (prov == c)
            cc = (D1 == 0) & (F > f) & ok & (prov == c)
            rows.append(dict(desain=d, prov=int(c), adm1=adm1[prov == c][0], kohort=K.WAVES[f],
                             gempa=",".join(str(int(e)) for e in np.unique(ARR[d]["ep"][s])),
                             n_berpindah=int(s.sum()), n_pembanding=int(cc.sum()),
                             y_pra_T=100 * Y[s, f - 1].mean(), y_pra_C=100 * Y[cc, f - 1].mean() if cc.any() else np.nan,
                             dy_T=100 * (Y[s, f] - Y[s, f - 1]).mean(),
                             dy_C=100 * (Y[cc, f] - Y[cc, f - 1]).mean() if cc.any() else np.nan))
O = pd.DataFrame(rows)
O["kontras_pp"] = O.dy_T - O.dy_C
O["pangsa_dcdh"] = O.n_berpindah / O.groupby("desain").n_berpindah.transform("sum")
log.info("(c) overlap, province x cohort cells of the effect-1 sample (outcome in pp):\n"
         + O[O.desain == "fe"].round(2).to_string(index=False))

# ── (d) TWFE static P implicit weights by cell (FWL) ──────────────────────────────────────────────────────────
for d in DES:
    df_ = L[["uid", "t", "prov", f"y_{d}", f"d_{d}", f"G_{d}"]].dropna(subset=[f"y_{d}"]).copy()
    df_["pt"] = df_.prov.astype(int) * 10 + df_.t.astype(int)
    r = df_[f"d_{d}"].astype(float).to_numpy()
    for it in range(500):
        r0 = r.copy()
        r = r - df_.assign(r=r).groupby("uid").r.transform("mean").to_numpy()
        r = r - df_.assign(r=r).groupby("pt").r.transform("mean").to_numpy()
        if np.abs(r - r0).max() < 1e-12:
            break
    df_["w"] = r * df_[f"d_{d}"].to_numpy() / (r * df_[f"d_{d}"].to_numpy()).sum()   # weight on each treated obs
    neg = df_[(df_[f"d_{d}"] == 1) & (df_.w < 0)]
    log.info(f"(d) TWFE static P weights, {d}: FWL converged after {it + 1} iterations; treated obs {int((df_[f'd_{d}'] == 1).sum()):,}, "
             f"negative weights {len(neg):,} (sum {neg.w.sum():.4f})")
    wc = df_[df_[f"d_{d}"] == 1].groupby(["prov", f"G_{d}"]).w.sum().rename("bobot_twfe").reset_index()
    wc["kohort"] = wc[f"G_{d}"].astype(int).map(lambda g: K.WAVES[g - 1])
    wmap = wc.set_index(["prov", "kohort"]).bobot_twfe
    sel = O.desain == d
    O.loc[sel, "bobot_twfe"] = [wmap.get((p_, k_), np.nan) for p_, k_ in zip(O.loc[sel, "prov"], O.loc[sel, "kohort"])]
O.to_csv(TAB / "d24_overlap_v3.csv", index=False)
log.info("(d) dCdH switcher share vs TWFE static P weight by cell (fe):\n"
         + O[O.desain == "fe"][["adm1", "kohort", "n_berpindah", "n_pembanding", "kontras_pp", "pangsa_dcdh",
                                "bobot_twfe"]].round(3).to_string(index=False))

# ── (a1) 2005 baseline balance ────────────────────────────────────────────────────────────────────────────────
rows = []


def ols_prov_cl(yv: np.ndarray, Xv: np.ndarray, pv: np.ndarray, gv: np.ndarray):
    """OLS of y on X with province FE (within transformation), CR1 cluster-robust V by kabupaten (as Stata)."""
    dfp = pd.DataFrame(np.column_stack([yv, Xv]))
    dm = dfp - dfp.groupby(pv).transform("mean")
    y_, X_ = dm.iloc[:, 0].to_numpy(), dm.iloc[:, 1:].to_numpy()
    XtXi = np.linalg.pinv(X_.T @ X_)
    b = XtXi @ X_.T @ y_
    e = y_ - X_ @ b
    S = pd.DataFrame(X_ * e[:, None]).groupby(gv).sum().to_numpy()
    Gn, N_, k_ = S.shape[0], len(y_), X_.shape[1] + len(np.unique(pv))
    V = Gn / (Gn - 1) * (N_ - 1) / (N_ - k_) * XtXi @ (S.T @ S) @ XtXi
    return b, V, Gn


for d in DES:
    G = ARR[d]["G"]
    grp = np.where(G >= 2, 1, np.where(G == 0, 0, -1))           # G == 1 (shaken by 2005 wave): no pre-period, out
    B = X05.copy()
    B["D"], B["prov"], B["kabn"] = grp, prov, kabn
    B = B[B.D >= 0]
    for v, nm in XV.items():
        s = B[["D", "prov", "kabn", v]].dropna()
        t_, c_ = s[s.D == 1][v], s[s.D == 0][v]
        sd = np.sqrt((t_.var(ddof=1) + c_.var(ddof=1)) / 2)
        b, V, Gn = ols_prov_cl(s[v].to_numpy(float), s[["D"]].to_numpy(float), s.prov.to_numpy(),
                               s.kabn.to_numpy())
        se = float(np.sqrt(V[0, 0]))
        rows.append(dict(desain=d, variabel=nm, n_T=len(t_), n_C=len(c_), rata_T=t_.mean(), rata_C=c_.mean(),
                         nd=(t_.mean() - c_.mean()) / sd if sd > 0 else np.nan,
                         selisih_dlm_prov=float(b[0]), se_kab=se,
                         p_kab=float(2 * stats.t.sf(abs(b[0] / se), Gn - 1)),
                         nd_dlm_prov=float(b[0]) / sd if sd > 0 else np.nan))
    s = B.dropna()
    b, V, Gn = ols_prov_cl(s.D.to_numpy(float), s[list(XV)].to_numpy(float), s.prov.to_numpy(), s.kabn.to_numpy())
    W = float(b @ np.linalg.pinv(V) @ b)
    k = len(XV)
    rows.append(dict(desain=d, variabel="Uji gabungan (D pada semua kovariat + EF provinsi), F", n_T=int((s.D == 1).sum()),
                     n_C=int((s.D == 0).sum()), selisih_dlm_prov=W / k,
                     p_kab=float(1 - stats.f.cdf(W / k, k, Gn - 1))))
A1 = pd.DataFrame(rows)
A1.to_csv(TAB / "d24_keseimbangan_2005_v3.csv", index=False)
log.info("(a1) 2005 balance, shaken after 2005 (G >= 2) vs never shaken, KRB 3-4:\n" + A1.round(3).to_string(index=False))

# ── (a2) dCdH-style balance at F-1 and in F-2 -> F-1 changes, CV3 ───────────────────────────────────────────
rows = []
for d in DES:
    for minc in (0, MINC):
        for v, nm in XV.items():
            sd = float(np.nanstd(XW[v][:, 0], ddof=1))
            for kind in ("level F-1", "perubahan F-2->F-1"):
                def f(keep, v=v, kind=kind, minc=minc):
                    Yk = ARR[d]["Y"].copy()
                    Yk[~keep] = np.nan
                    kw = {"Xlev": XW[v]} if kind.startswith("level") else {"Xchg": XW[v]}
                    return dcdh_x(Yk, ARR[d]["D"], prov, minc=minc, **kw)
                full, reps = jk(f, d)
                r = cv3(full, reps, "bal", d)
                rows.append(dict(desain=d, aturan_overlap=minc, variabel=nm, jenis=kind, N=full["N_bal"],
                                 selisih=r["b"], se=r["se"], p=r["p"], nd=r["b"] / sd if sd > 0 else np.nan,
                                 E=r["E"], E_star=r["E_star"]))
A2 = pd.DataFrame(rows)
A2.to_csv(TAB / "d24_keseimbangan_dcdh_v3.csv", index=False)
log.info("(a2) dCdH-style balance (switchers vs same-province not-yet-treated, effect-1 sample), CV3:\n"
         + A2.round(3).to_string(index=False))

# ── (f) attrition: outcome missing ─────────────────────────────────────────────────────────────────────────────
rows = []
Ymiss = np.where(np.isnan(Yraw), 1.0, 0.0)
for d in DES:
    full, reps = run_dcdh(d, 0, Y=Ymiss)
    for k, h in MAP.items():
        r = cv3(full, reps, k, d)
        rows.append(dict(desain=d, horizon=h, N=full[f"N_{k}"], b_pp=100 * r["b"], se_pp=100 * r["se"], p=r["p"],
                         E=r["E"]))
AT = pd.DataFrame(rows)
AT.to_csv(TAB / "d24_atrisi_v3.csv", index=False)
log.info(f"(f) attrition, outcome = raw outcome missing (share missing in KRB panel {Ymiss.mean():.3%}):\n"
         + AT.round(3).to_string(index=False))

# ── (g) sample flow ───────────────────────────────────────────────────────────────────────────────────────────
for d in DES:
    G = ARR[d]["G"]
    fl = flow + [(f"[{d}] tidak pernah terguncang >= VI", int((G == 0).sum())),
                 (f"[{d}] terguncang pada gelombang 2005 (tanpa gelombang pra, bukan berpindah)", int((G == 1).sum())),
                 (f"[{d}] terguncang 2008-2024 (berpindah)", int((G >= 2).sum()))]
    for g in range(2, T + 1):
        fl.append((f"[{d}]   kohort {K.WAVES[g - 1]}", int((G == g).sum())))
    e1 = M[(M.desain == d) & (M.aturan_overlap == 0) & (M.horizon == "l=0")].N_berpindah.iloc[0]
    e1t = M[(M.desain == d) & (M.aturan_overlap == MINC) & (M.horizon == "l=0")].N_berpindah.iloc[0]
    fl += [(f"[{d}] berpindah dalam sampel efek l=0 (luaran teramati F-1 dan F, ada pembanding)", int(e1)),
           (f"[{d}] ... sesudah aturan overlap >= {MINC} pembanding", int(e1t))]
    if d == "fe":
        flow_fe = fl
    else:
        flow_ab = fl[len(flow):]
FL = pd.DataFrame(flow_fe + flow_ab, columns=["langkah", "n"])
FL.to_csv(TAB / "d24_alur_sampel_v3.csv", index=False)
log.info("(g) sample flow:\n" + FL.to_string(index=False))
log.info("# done")
