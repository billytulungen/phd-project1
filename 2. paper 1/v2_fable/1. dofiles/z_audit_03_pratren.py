"""
z_audit_03_pratren.py  (v2_fable, independent estimator audit, 13 Nov 2026)
--------------------
Task 5: pre-trend Wald test, RI covariance, Roth-style power and the (b, V) handed to HonestDiD, rebuilt from the
lowest-level inputs by exact enumeration of the placebo assignments, and compared with the pipeline (c02 -> c03).
Also: composition of each lead (units and episodes), a composition-balanced event-study vector, the RI p-value of
the Wald statistic itself, and plug-in identified sets for the relative-magnitudes restriction.

Input:  z_audit_00_inti; pipeline c02_honestdid_bV{suf}.csv, c02_pratren_wald{suf}.csv, c02_daya_pratren{suf}.csv,
        c03_honestdid{suf}.csv, c02_ri_undian{suf}.parquet
Output: 5. output/tables/z_audit_03_bV_{CW}.csv (b and V for the Stata re-run), z_audit_03_pratren_{CW}.csv,
        z_audit_03_komposisi_lead_{CW}.csv; log 2. log/z_audit_03_pratren_{CW}.log
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

WHICH = sys.argv[1] if len(sys.argv) > 1 else "CAS26"
suf = Z.SRC[WHICH]["suf"]
log = Z.get_log(f"z_audit_03_pratren_{WHICH}")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)
KS = (-4, -3, -2)
COLS = ["lead_m4", "lead_m3", "lead_m2", "tau_lead7"]

D = Z.Desain(WHICH, log)
U = D.utama()
eps = U[U.utama].ep.tolist()
cells = D.sel_plasebo(eps)
ja = {ep: int(D.E.j_act[ep]) for ep in eps}


def vec_for(ep: int, j: int, **kw) -> list[float]:
    """(lead -4, -3, -2, tau) of episode ep under pair j; tau only enters when the pair has a pre-pre wave (j >= 1)."""
    L = [D.lead(ep, j, k, **kw)["lead"] for k in KS]
    t = cells[(cells.ep == ep) & (cells.j == j)].tau.iloc[0]
    return L + [t if j >= 1 else np.nan]


# actual vector
act = np.array([vec_for(ep, ja[ep]) for ep in eps])
b = np.nanmean(act, axis=0)
n_ep = (~np.isnan(act)).sum(axis=0)
log.info(f"[{WHICH}] actual b (pp) {np.round(100 * b, 4).tolist()}; episodes per coefficient {n_ep.tolist()}")

# exact joint placebo distribution of the 4-vector
el = {ep: cells[(cells.ep == ep) & ~cells.aktual & cells.layak].j.tolist() for ep in eps}
V_ep = {ep: np.array([vec_for(ep, j) for j in el[ep]]) for ep in eps}
rows = []
for c in itertools.product(*[range(len(el[ep])) for ep in eps]):
    m = np.array([V_ep[ep][i] for ep, i in zip(eps, c)])
    with np.errstate(invalid="ignore"):
        cnt = (~np.isnan(m)).sum(axis=0)
        rows.append(np.where(cnt > 0, np.nansum(m, axis=0) / np.maximum(cnt, 1), np.nan))
Dx = np.array(rows)
full = ~np.isnan(Dx).any(axis=1)
Vx = np.cov(Dx[full].T)
mux = Dx[full].mean(axis=0)
log.info(f"[{WHICH}] exact placebo distribution: {len(Dx):,} assignments, {int(full.sum()):,} with all four coefficients "
         f"({full.mean():.3f}); pipeline keeps the same subset of its 2,000 draws")
BV = pd.read_csv(Z.TAB / f"c02_honestdid_bV{suf}.csv")
Vp = BV[[f"V_ri_{c}" for c in COLS]].to_numpy()
Vjk = BV[[f"V_jk_{c}" for c in COLS]].to_numpy()
log.info(f"[{WHICH}] b: audit vs pipeline (pp) max |diff| {100 * np.abs(b - BV.b.to_numpy()).max():.6f}")
log.info(f"[{WHICH}] placebo means (pp): exact {np.round(100 * mux, 4).tolist()} vs pipeline draws "
         f"{np.round(100 * (BV.b - BV.b_terpusat_ri).to_numpy(), 4).tolist()}")
log.info(f"[{WHICH}] sd from V (pp): exact {np.round(100 * np.sqrt(np.diag(Vx)), 3).tolist()}, pipeline RI "
         f"{np.round(100 * np.sqrt(np.diag(Vp)), 3).tolist()}, pipeline jackknife {np.round(100 * np.sqrt(np.diag(Vjk)), 3).tolist()}")
cor = lambda V: V / np.sqrt(np.outer(np.diag(V), np.diag(V)))
log.info(f"[{WHICH}] correlation, exact RI:\n{np.round(cor(Vx), 3)}\npipeline RI:\n{np.round(cor(Vp), 3)}\njackknife:\n{np.round(cor(Vjk), 3)}")
# the pipeline's draws: recompute V from the draws file
Dr = pd.read_parquet(Z.NEW / f"c02_ri_undian{suf}.parquet", columns=COLS).dropna()
log.info(f"[{WHICH}] V recomputed from the pipeline's draw file ({len(Dr)} complete draws): max |diff| vs csv "
         f"{np.abs(np.cov(Dr.to_numpy().T) - Vp).max():.2e}")

# Wald: pipeline formula with exact V; RI p-value of the statistic itself
def wald(bv, mu, V):
    d = (bv - mu)[:3]
    return float(d @ np.linalg.pinv(V[:3, :3]) @ d)
W_exact = wald(b, mux, Vx)
W_pipe = wald(BV.b.to_numpy(), (BV.b - BV.b_terpusat_ri).to_numpy(), Vp)
Wp = pd.read_csv(Z.TAB / f"c02_pratren_wald{suf}.csv")
W_null = np.array([wald(x, mux, Vx) for x in Dx[full]])
p_chi = 1 - stats.chi2.cdf(W_exact, 3)
p_ri = float(np.mean(W_null >= W_exact - 1e-12))
size_chi = float(np.mean(W_null > stats.chi2.ppf(0.95, 3)))
W_jk = wald(b, np.zeros(4), Vjk)
log.info(f"[{WHICH}] Wald: pipeline csv {Wp.nilai.iloc[0]:.4f} (p {Wp.p.iloc[0]:.4f}); recomputed from csv b,V {W_pipe:.4f}; exact V "
         f"{W_exact:.4f}, chi2(3) p {p_chi:.4f}, RI p of the statistic {p_ri:.4f}; share of placebo assignments whose own W exceeds the "
         f"chi2(3) 5% critical value {size_chi:.4f}; Wald with the jackknife covariance (uncentred) {W_jk:.3f}, p {1 - stats.chi2.cdf(W_jk, 3):.4f}")
# Roth-style power with the exact V; base as the pipeline (mean placebo T pre-mean) and the actual T pre-mean
Pw = pd.read_csv(Z.TAB / f"c02_daya_pratren{suf}.csv")
base_pl = Wp.dasar_pp.iloc[0] / 100
a6 = cells[cells.aktual & (cells.j >= 1)]
base_act = a6.y0T.mean()
crit = stats.chi2.ppf(0.95, 3)
pr = []
for nm, base in (("placebo T pre-mean (pipeline)", base_pl), ("actual T pre-mean, 6 lead episodes", base_act)):
    for share in (0.5, 1.0):
        g = share * base
        mu = np.array([(k + 1) * g for k in KS])
        for vn, V in (("exact RI", Vx), ("pipeline RI", Vp)):
            ncp = float(mu @ np.linalg.pinv(V[:3, :3]) @ mu)
            pr.append(dict(dasar=nm, dasar_pp=100 * base, tren_pct=int(100 * share), gamma_pp=100 * g, kovarians=vn,
                           daya=1 - stats.ncx2.cdf(crit, 3, ncp)))
PR = pd.DataFrame(pr)
log.info(f"[{WHICH}] power against a linear differential trend (pipeline reports {Pw.daya.round(4).tolist()}):\n" + PR.round(4).to_string(index=False))
# which coefficient gives the power: per-lead noncentrality
g = base_pl
log.info(f"[{WHICH}] t-ratios of the 100%-base trend per lead (mean / sd): " + ", ".join(
    f"k={k}: {(k + 1) * g / np.sqrt(Vx[i, i]):.2f}" for i, k in enumerate(KS)))

# composition of each lead
comp = []
for ep in eps:
    j = ja[ep]
    c0 = cells[(cells.ep == ep) & cells.aktual].iloc[0]
    for k in (-5,) + KS:
        r = D.lead(ep, j, k)
        comp.append(dict(label=Z.MAIN_LABEL[ep], k=k, lead_pp=100 * r["lead"], nT_lead=r["nT"], nC_lead=r["nC"], nT_tau=c0.nT,
                         nC_tau=c0.nC, pangsa_T=r["nT"] / c0.nT if c0.nT else np.nan))
CP = pd.DataFrame(comp)
CP.to_csv(Z.TAB / f"z_audit_03_komposisi_lead_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] lead composition against the tau sample:\n" + CP.round(3).to_string(index=False))

# composition-balanced event study: episodes that have all of k = -4..-2 and units observed and clean at every wave
bal = []
for ep in eps:
    j = ja[ep]
    if j < 3:
        continue
    d = D.sel(ep, j)
    ok = np.ones(len(d), bool)
    for k in KS:
        jl = j + k + 1
        lo = pd.Timestamp(D.win[jl]) - pd.DateOffset(months=36)
        bad = D.SH[(D.SH.date >= lo) & (D.SH.date <= pd.Timestamp(D.enum[j]))].unit_id.unique()
        ok &= ~d.unit_id.isin(bad).to_numpy()
    d = d[ok]
    Yw = {w: d.unit_id.map(D.Ystrict[D.waves[w]]) for w in range(j - 3, j + 2)}
    keep = np.ones(len(d), bool)
    for w in Yw:
        keep &= Yw[w].notna().to_numpy()
    t, c = (d["T"] & keep).to_numpy(), (d["C"] & keep).to_numpy()
    v = [(Yw[j + k + 1][t] - Yw[j][t]).mean() - (Yw[j + k + 1][c] - Yw[j][c]).mean() for k in KS]
    v.append((Yw[j + 1][t] - Yw[j][t]).mean() - (Yw[j + 1][c] - Yw[j][c]).mean())
    bal.append(dict(label=Z.MAIN_LABEL[ep], nT=int(t.sum()), nC=int(c.sum()), **{n: 100 * x for n, x in zip(COLS, v)}))
BL = pd.DataFrame(bal)
log.info(f"[{WHICH}] composition-balanced event study (episodes with all three leads; units clean and observed at all five waves), pp:\n"
         + BL.round(3).to_string(index=False) + f"\nequal-weight mean: {BL[COLS].mean().round(3).to_dict()}")

# plug-in identified set under relative magnitudes (no sampling uncertainty): tau in b_post -/+ Mbar * max pre step
for nm, bb in (("centred on the placebo mean (as c03)", b - mux), ("raw", b)):
    steps = np.abs(np.diff(np.r_[bb[:3], 0.0]))
    log.info(f"[{WHICH}] relative magnitudes, plug-in, b {nm}: pre steps (pp) {np.round(100 * steps, 3).tolist()}, max {100 * steps.max():.3f}; "
             + "; ".join(f"Mbar {m}: [{100 * (bb[3] - m * steps.max()):.2f}; {100 * (bb[3] + m * steps.max()):.2f}]" for m in (0.5, 1, 2)))
H = pd.read_csv(Z.TAB / f"c03_honestdid{suf}.csv")
log.info(f"[{WHICH}] pipeline c03 intervals (pp), RM, RI covariance:\n"
         + H[(H.delta == "rm") & (H.kovarians == "ri")].assign(lb=lambda d: 100 * d.lb, ub=lambda d: 100 * d.ub).round(3).to_string(index=False))

out = pd.DataFrame({"koef": COLS, "b": b, "b_terpusat": b - mux, "b_pipeline": BV.b, "b_terpusat_pipeline": BV.b_terpusat_ri})
for i, c in enumerate(COLS):
    out[f"Vx_{c}"] = Vx[:, i]
    out[f"Vp_{c}"] = Vp[:, i]
out.to_csv(Z.TAB / f"z_audit_03_bV_{WHICH}.csv", index=False)
pd.DataFrame([dict(crosswalk=WHICH, W_pipeline=Wp.nilai.iloc[0], p_pipeline=Wp.p.iloc[0], W_eksak=W_exact, p_chi2=p_chi, p_ri_statistik=p_ri,
                   ukuran_chi2_pada_plasebo=size_chi, n_penugasan=len(Dx), n_lengkap=int(full.sum()))]).to_csv(
    Z.TAB / f"z_audit_03_pratren_{WHICH}.csv", index=False)
log.info("done")
