"""
d69_audit_event_study_v4.py  (v2_fable; deviation D40, logged in log_deviasi_v3.md before this code)
---------------------------
Independent re-implementation, in long format with pandas, of the event-study coefficients of the main estimator
D22 (not recentred): placebo k = -3 and -2, effects l = 0 and 1. It does not use dcdh_x or cell_fm2.
Definition (event time relative to F, the first wave that sees first shaking at MMI >= VI; reference F-1):
  coefficient(e) = mean over switchers of [ (Y_{F+e} - Y_{F-1}) - m0(X) ], m0 = comparison-cell mean change plus a
  linear adjustment for the 13 2005 covariates fitted on comparison units with cell fixed effects;
  comparison units: not yet shaken at wave max(F+e, F) (for a placebo, not yet shaken at the first wave after the
  matching effect horizon, as in did_multiplegt_dyn), same province and same mass-fight status at F-2 (0, 1, none);
  units need Y at both waves and, for a placebo -1-p, also at F-1+p; cells with fewer than 30 comparison units at
  l = 0 are dropped for every horizon. Sign: Y_{F+e} - Y_{F-1}, so a positive placebo means the switchers stood
  higher before the shock.
Checks: equals d38 tau_hat (k=-2, l=0, l=1) and d43 R2 tau_hat (k=-3) to 1e-9.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta},
        5. output/tables/{d38_gabungan_v4.csv, d43_tren_paralel_v4.csv}
Output: log 2. log/d69_audit_event_study_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d69_audit_event_study_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d69_audit_event_study_v4")
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
MINC = 30

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "t", "prov", "y_fe", "d_fe"])
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)]
Xc = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
Xc = Xc[Xc.notna().all(1)]
L = L[L.uid.isin(Xc.index)]
log.info(f"units with all covariates: {L.uid.nunique():,}")

# unit attributes: first treated wave F (t index, 1..7), province
first = L[L.d_fe == 1].groupby("uid").t.min()
base_untreated = L[L.t == 1].set_index("uid").d_fe == 0
U = pd.DataFrame({"prov": L[L.t == 1].set_index("uid").prov})
U["F"] = first.reindex(U.index).fillna(99).astype(int)
U = U[base_untreated.reindex(U.index)]
Y = L.pivot(index="uid", columns="t", values="y_fe")
Y = Y.reindex(U.index)


def yv(u: pd.Index, t: int) -> pd.Series:
    return Y[t].reindex(u) if 1 <= t <= 7 else pd.Series(np.nan, index=u)


def status_fm2(u: pd.Index, F: int) -> pd.Series:
    v = yv(u, F - 2)
    return pd.Series(np.where(v.isna(), 2, (v > 0).astype(int)), index=u)


def contrast(F: int, e: int, excl: set) -> tuple[float, int]:
    """sum over switchers of cohort F of (dy - m0) and their count, for event time e (e != -1)."""
    a = F - 1
    b = F + e
    lim = F + e if e >= 0 else F + (-1 - e) - 1          # placebo -1-p pairs with effect p-1 (horizon wave F-1+p)
    if b < 1 or b > 7 or lim > 7:
        return 0.0, 0
    sw = U.index[U.F == F]
    co = U.index[U.F > lim]
    def ok(u):
        m = yv(u, b).notna() & yv(u, a).notna()
        if e < 0:
            m &= yv(u, lim).notna()
        return u[m.to_numpy()]
    sw, co = ok(sw), ok(co)
    cs = pd.Series(U.prov.reindex(sw).to_numpy() * 3 + status_fm2(sw, F).to_numpy(), index=sw)
    cc = pd.Series(U.prov.reindex(co).to_numpy() * 3 + status_fm2(co, F).to_numpy(), index=co)
    cs = cs[~cs.isin(excl)]
    cc = cc[cc.isin(set(cs))]
    cs = cs[cs.isin(set(cc))]
    if cs.empty:
        return 0.0, 0
    dys = yv(cs.index, b) - yv(cs.index, a)
    dyc = yv(cc.index, b) - yv(cc.index, a)
    Xs, Xco = Xc.reindex(cs.index), Xc.reindex(cc.index)
    mx = Xco.groupby(cc.to_numpy()).transform("mean")
    my = dyc.groupby(cc.to_numpy()).transform("mean")
    beta = np.linalg.lstsq((Xco - mx).to_numpy(), (dyc - my).to_numpy(), rcond=None)[0]
    cm_y = dyc.groupby(cc.to_numpy()).mean()
    cm_x = Xco.groupby(cc.to_numpy()).mean()
    pred = cm_y.reindex(cs.to_numpy()).to_numpy() + ((Xs.to_numpy() - cm_x.reindex(cs.to_numpy()).to_numpy()) @ beta)
    return float((dys.to_numpy() - pred).sum()), len(cs)


def excluded_cells(F: int) -> set:
    sw = U.index[U.F == F]
    co = U.index[U.F > F]
    okf = lambda u: u[(yv(u, F).notna() & yv(u, F - 1).notna()).to_numpy()]
    sw, co = okf(sw), okf(co)
    cs = U.prov.reindex(sw).to_numpy() * 3 + status_fm2(sw, F).to_numpy()
    cc = pd.Series(U.prov.reindex(co).to_numpy() * 3 + status_fm2(co, F).to_numpy())
    n = cc.value_counts()
    return {c for c in np.unique(cs) if n.get(c, 0) < MINC}


cohorts = sorted(c for c in U.F.unique() if 2 <= c <= 7)
EX = {F: excluded_cells(F) for F in cohorts}
log.info(f"cohorts (t index) {cohorts}; excluded cells per cohort {{F: len}} {({F: len(v) for F, v in EX.items()})}")
res = {}
for e in (-3, -2, 0, 1):
    num = den = 0
    for F in cohorts:
        s, n_ = contrast(F, e, EX[F])
        num += s
        den += n_
    res[e] = (100 * num / den, den)
    log.info(f"independent e={e:+d}: {res[e][0]:.6f} pp on {den:,} switchers")

M = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M = M[M.aturan_overlap == MINC].set_index("horizon")
T43 = pd.read_csv(K.TAB / "d43_tren_paralel_v4.csv").set_index(["kolom", "horizon"])
ref = {-2: M.loc["k=-2", "tau_hat"], 0: M.loc["l=0", "tau_hat"], 1: M.loc["l=1", "tau_hat"],
       -3: T43.loc[("R2", "k=-3"), "tau_hat"]}
nref = {-2: M.loc["k=-2", "N"], 0: M.loc["l=0", "N"], 1: M.loc["l=1", "N"], -3: T43.loc[("R2", "k=-3"), "N"]}
for e in (-3, -2, 0, 1):
    d = abs(res[e][0] - ref[e])
    log.info(f"e={e:+d}: independent {res[e][0]:.6f} vs production {ref[e]:.6f} (diff {d:.2e}); "
             f"N {res[e][1]} vs {int(nref[e])}")
    assert d < 1e-9 and res[e][1] == int(nref[e]), f"mismatch at e={e}"
log.info("check passed: independent long-format code reproduces the event-study coefficients of the main estimator")
log.info("# done")
