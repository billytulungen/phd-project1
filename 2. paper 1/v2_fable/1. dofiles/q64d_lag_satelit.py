"""
q64d_lag_satelit.py  (v2_fable; deviation D227, logged BEFORE this code)
-------------------
Distributed-lag version of the D226 satellite regressions: separates new from old shaking.
  y_vt = a_v + l_{prov,t} + sum_{k=0..5} b_k S_{v,t-k}/SD(G) + b_L L_{v,t}/SD(G) + sum_{j=1,2} g_j S_{v,t+j}/SD(G) + e
  S_{v,y}: undecayed shaking of quakes dated in calendar year y (q64a); L_{v,t}: stock on 1 January of t-5 (quakes
  before year t-5, decayed); lag length 6 years = half-life of the paper's stock. Years t <= 2022 (leads complete).
  SD(G) as in q64c. CR1 by subdistrict and district; joint lead test g_1 = g_2 = 0 (district CR1 Wald, F(2, G-1)).
Outcomes, coverage rule and samples as q64c (panel q64c_panel_satelit.parquet).
Output: 5. output/tables/q64/q64d_lag.csv; 2. log/q64d_lag_satelit.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q64d_lag_satelit.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, OUT = V2 / "4. cleandata", V2 / "5. output/tables/q64"
log = K.get_log("q64d_lag_satelit")
log.info("# q64d started (D227)")
src = (HERE / "q64c_twfe_satelit.py").read_text()
ns = {"np": np, "pd": pd}
exec(compile(src[src.index("def demean"):src.index("def read_product")], "q64c_helpers", "exec"), ns)
demean, cr1 = ns["demean"], ns["cr1"]
LAGS, LEADS, TMAX, DOMINANT = range(0, 6), (1, 2), 2022, "72"
YV = ["ob_lcnt", "ob_hgt", "glc_imp", "glc_crop", "glc_for", "gfc_loss", "vnl_lrad"]

P = pd.read_parquet(CLEAN / "q64c_panel_satelit.parquet")
A = pd.read_parquet(CLEAN / "q64a_guncangan_tahunan.parquet")
SD = {k: float(pd.read_parquet(CLEAN / "q64a_stok_desa_tahun.parquet", columns=[f"G_{k}"])[f"G_{k}"].std())
      for k in ("MMI_SM", "PGA_SM")}
log.info(f"SD(G) (= q64c): {SD}")
for k in ("MMI_SM", "PGA_SM"):
    s_ = A.set_index(["rid", "year"])[f"S_{k}"]
    j_ = A.set_index(["rid", "year"])[f"J_{k}"]
    for lag in LAGS:
        P[f"S{lag}_{k}"] = s_.reindex(pd.MultiIndex.from_arrays([P.rid, P.year - lag])).to_numpy()
    for ld in LEADS:
        P[f"F{ld}_{k}"] = s_.reindex(pd.MultiIndex.from_arrays([P.rid, P.year + ld])).to_numpy()
    P[f"L_{k}"] = j_.reindex(pd.MultiIndex.from_arrays([P.rid, P.year - 5])).to_numpy()
P = P[P.year <= TMAX]
reg = [c for c in P.columns if c[:2] in {f"S{lag}" for lag in LAGS} | {"F1", "F2"} or c.startswith("L_")]
miss = P[reg].isna().sum()
log.info(f"CHECK R0 lag/lead regressors complete for t <= {TMAX}: missing {int(miss.sum())}")
assert miss.sum() == 0

R = []
for yv in YV:
    for k in ("MMI_SM", "PGA_SM"):
        for samp in ("all", "no72"):
            D = P.dropna(subset=[yv])
            if samp == "no72":
                D = D[D.prov != DOMINANT]
            D = D[D.groupby("rid").year.transform("size") > 1]
            terms = [f"S{lag}_{k}" for lag in LAGS] + [f"L_{k}"] + [f"F{ld}_{k}" for ld in LEADS]
            M = np.column_stack([D[yv].to_numpy(float)] + [D[t].to_numpy(float) / SD[k] for t in terms])
            vi = np.unique(D.rid, return_inverse=True)[1]
            pt = np.unique(D.prov + "|" + D.year.astype(str), return_inverse=True)[1]
            Rr = demean(M, [vi, pt])
            yd, X = Rr[:, 0], Rr[:, 1:]
            keep = (X ** 2).sum(0) > 1e-12                 # a lag with no within variation is dropped and reported
            b = np.full(len(terms), np.nan)
            b[keep] = np.linalg.lstsq(X[:, keep], yd, rcond=None)[0]
            e = yd - X[:, keep] @ b[keep]
            se = {}
            for cn, cl in (("kec", D.kec.to_numpy()), ("kab", D.kab.to_numpy())):
                V, G_ = cr1(X[:, keep], e, cl)
                s_full = np.full(len(terms), np.nan)
                s_full[keep] = np.sqrt(np.diag(V))
                se[cn] = (s_full, G_, V)
            Vk, Gk = se["kab"][2], se["kab"][1]
            idx_l = [i for i, t in enumerate(np.array(terms)[keep]) if t.startswith("F")]
            g = b[keep][idx_l]
            W = float(g @ np.linalg.solve(Vk[np.ix_(idx_l, idx_l)], g)) / len(idx_l)
            p_lead = float(stats.f.sf(W, len(idx_l), Gk - 1))
            for i, t in enumerate(terms):
                R.append(dict(y=yv, idx=k, sampel=samp, term=t.split("_")[0], b=b[i], se_kec=se["kec"][0][i],
                              se_kab=se["kab"][0][i],
                              p_kab=float(2 * stats.t.sf(abs(b[i] / se["kab"][0][i]), Gk - 1)) if keep[i] else np.nan,
                              N=len(D), n_desa=D.rid.nunique(), G_kab=Gk, tahun=f"{D.year.min()}-{D.year.max()}",
                              mean_y=float(D[yv].mean()), F_lead=W, p_lead=p_lead))
            row = " ".join(f"{t.split('_')[0]} {b[i]: .4f}({se['kab'][0][i]:.4f})" for i, t in enumerate(terms))
            log.info(f"{yv:9s} {k} {samp:4s} N {len(D):,} kab {Gk}: {row}; leads F {W:.2f} p {p_lead:.3f}")
pd.DataFrame(R).to_csv(OUT / "q64d_lag.csv", index=False)
log.info(f"output q64d_lag.csv ({len(R)} rows)")
log.info("# done (D227)")
