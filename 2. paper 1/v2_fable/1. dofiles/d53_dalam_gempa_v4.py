"""
d53_dalam_gempa_v4.py  (v2_fable; deviation D34, logged in log_deviasi_v3.md 03:30 before this code; exploratory)
---------------------
Counterfactual from the same earthquake (local comparison in the spirit of Harari & Wong 2025): within each defining
earthquake e and province, villages first shaken by e at MMI >= 6.5 (T) against villages that felt e at MMI 4.5-<5.5
and were not yet shaken >= VI by the contrast wave (C); buffer 5.5-6.5 excluded; cells (e x province x cohort) with
>= 10 C. Contrasts F-1 -> F (l=0), F-1 -> F+1 (l=1), placebo F-1 -> F-2. Main D34: outcome-regression adjustment for
13 covariates of 2005 (beta per earthquake and horizon among C, cell fixed effects); unadjusted beside. Weights =
T villages. Inference: delete-one-earthquake jackknife (CV3), t(E*-1), E* = earthquakes with >= 20 T at l=0.
Placebo contour: T' = 5.0-<5.5 vs C' = 4.0-<4.5, both never >= VI by the contrast wave, same cells and rules.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta,
        d01_satuan_episode_v3.parquet}
Output: 5. output/tables/d53_dalam_gempa_v4.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d53_dalam_gempa_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d53_dalam_gempa_v4")
T_, MINC, TOL = 7, 10, 1e-9
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col):
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T_ + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, epfe, unit = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int), U1.unit_id.to_numpy()
Y, D = wide("y_fe"), wide("d_fe").astype(int)
D1 = D[:, 0]
chg = D != D1[:, None]
F = np.where(chg.any(1), chg.argmax(1), 99)                     # 0-based index of the first treated wave
sw = (D1 == 0) & (F < T_) & (F >= 1)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
xok = np.isfinite(X).all(1)
SE = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
SE = SE[SE.unit_id.isin(set(unit))]
upos = pd.Series(np.arange(n), index=unit)
EPS = sorted(int(e) for e in np.unique(epfe[sw]) if e > 0)
MM = {}
for e in EPS:
    s = SE[SE.ep == e]
    v = np.full(n, np.nan)
    v[upos[s.unit_id].to_numpy()] = s.mmi.to_numpy()
    MM[e] = v
log.info(f"KRB units {n:,}; defining earthquakes {len(EPS)}; switchers {int(sw.sum()):,}")
# sanity: every switcher has its defining MMI >= 6
dm = np.array([MM[epfe[i]][i] if sw[i] and epfe[i] in MM else np.nan for i in range(n)])
assert np.nanmin(dm[sw]) >= 6.0 - 1e-9, np.nanmin(dm[sw])


def contrasts(kind: str, h: str, adjust: bool):
    """per-earthquake sums of (dY_T - prediction) and counts; returns dict e -> (num, nT, nC, baseT)"""
    out = {}
    for e in EPS:
        m = MM[e]
        fe_ = np.unique(F[sw & (epfe == e)])
        for f in fe_:
            a = f - 1
            if h == "l=0":
                b, lim = f, f
            elif h == "l=1":
                b, lim = f + 1, f + 1
            else:
                b, lim = f - 2, f
            if b < 0 or b >= T_ or lim >= T_:
                continue
            dy = Y[:, b] - Y[:, a]
            ok = np.isfinite(dy) & xok & np.isfinite(Y[:, lim])
            notyet = (D1 == 0) & (D[:, lim] == 0)
            if kind == "main":
                t_i = sw & (epfe == e) & (F == f) & (m >= 6.5) & ok
                c_i = notyet & (m >= 4.5) & (m < 5.5) & ok
            else:                                                  # placebo contour
                t_i = notyet & (m >= 5.0) & (m < 5.5) & ok
                c_i = notyet & (m >= 4.0) & (m < 4.5) & ok
            if not t_i.any():
                continue
            cells = np.unique(prov[t_i])
            cnt = pd.Series(prov[c_i]).value_counts()
            keep = [c for c in cells if cnt.get(c, 0) >= MINC]
            t_i &= np.isin(prov, keep)
            c_i &= np.isin(prov, keep)
            if not t_i.any():
                continue
            uc, inv = np.unique(prov[c_i], return_inverse=True)
            nc = np.bincount(inv)
            my = np.bincount(inv, weights=dy[c_i]) / nc
            js = np.searchsorted(uc, prov[t_i])
            pred = my[js]
            if adjust:
                Xc = X[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / nc[:, None]
                beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                pred = pred + (X[t_i] - mx[js]) @ beta
            num, nT = float((dy[t_i] - pred).sum()), int(t_i.sum())
            o = out.get(e, (0.0, 0, 0, 0.0))
            out[e] = (o[0] + num, o[1] + nT, o[2] + int(c_i.sum()), o[3] + float(Y[t_i, a].sum()))
    return out


rows = []
for kind, adjust, lab in (("main", True, "Strong (>= 6.5) vs felt (4.5-5.5), adjusted"),
                          ("main", False, "Strong (>= 6.5) vs felt (4.5-5.5), unadjusted"),
                          ("placebo", True, "Placebo contour: 5.0-5.5 vs 4.0-4.5, adjusted")):
    Es = None
    for h in ("k=-2", "l=0", "l=1"):
        o = contrasts(kind, h, adjust)
        if not o:
            continue
        num = sum(v[0] for v in o.values())
        nT = sum(v[1] for v in o.values())
        nC = sum(v[2] for v in o.values())
        b = 100 * num / nT
        if h == "l=0" or Es is None:
            Es = max(int(sum(1 for v in o.values() if v[1] >= 20)), 2)
        reps = []
        for e in o:
            nn = nT - o[e][1]
            if nn > 0:
                reps.append(100 * (num - o[e][0]) / nn)
        r = np.array(reps)
        c = r[np.abs(r - b) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        tq = stats.t.ppf(0.975, Es - 1)
        rows.append(dict(desain=lab, horizon=h, b=b, se=se, lo=b - tq * se, hi=b + tq * se,
                         p=float(2 * stats.t.sf(abs(b / se), Es - 1)) if se > 0 else np.nan, N_T=nT, N_C=nC,
                         gempa=len(o), E_star=Es, dasar_T=100 * sum(v[3] for v in o.values()) / nT,
                         loo_min=c.min() if E else np.nan, loo_max=c.max() if E else np.nan))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d53_dalam_gempa_v4.csv", index=False)
pd.set_option("display.width", 250)
log.info("D34 within-earthquake comparison (pp; CV3 over earthquakes):\n" + R.round(3).to_string(index=False))
log.info("# done")
