"""
d72b_rekentering_cpt_v4.py  (v2_fable; deviation D42/D42a, logged in log_deviasi_v3.md before this code)
--------------------------
Borusyak-Hull recentring of the PRIMARY conditional estimator of D42a (dCdH-X: first switchers vs not-yet switchers
within province, outcome regression on the 13 2005 characteristics), on the same 285 conditional redraws of
earthquake dates as D22 (d34 draws; switchers within +-25% of the observed count). The whole estimator, including
the overlap rule, is recomputed on each redraw. Also the balanced-cohort versions (2011-2021; 2014-2021).
Recentred estimate = observed - mean over redraws; interval = recentred +- t16 x SD over redraws (approximate, as
in D22); randomization p = share of redraws at least as far from the redraw mean as the observed value.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet} and the d72 module
Output: 5. output/tables/{d72b_rekentering_cpt_v4.csv, d72b_tarikan_cpt_v4.csv}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d72b_rekentering_cpt_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
import d72_cpt_v4 as M  # noqa: E402

log = K.get_log("d72b_rekentering_cpt_v4")
SEED = 20261115
TQ = stats.t.ppf(0.975, 16)
SPECS = {"all": dict(L_=2, P_=2, cohorts=None), "2011-2021": dict(L_=2, P_=1, cohorts=(2, 3, 4, 5)),
         "2014-2021": dict(L_=2, P_=2, cohorts=(3, 4, 5))}


def stat(Y: np.ndarray, D: np.ndarray) -> dict:
    o = {}
    for nm, kw in SPECS.items():
        r = M.dcdh_or(Y, D, "prov", "notyet", "X", **kw)
        for (m, e), v in r.items():
            if m == "est":
                o[f"{nm}|{e}"] = 100 * v
            else:
                o[f"{nm}|n{e}"] = v
    return o


L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "t", "y"])
L = L[L.uid.isin(M.UIDS)]
Yraw = L.pivot(index="uid", columns="t", values="y").reindex(index=M.UIDS, columns=range(1, M.T + 1)).to_numpy(float)
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert int(Z["seed"]) == SEED
pos = pd.Index(Z["uids"]).get_indexer(M.UIDS)
assert (pos >= 0).all()
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = np.where((nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW))[0]
log.info(f"conditional redraws: {len(sel)} (same rule as D22)")
ti = np.arange(M.T)[None, :]

obs = stat(M.Y0, M.D0)
log.info("observed: " + str({k: round(v, 4) for k, v in obs.items()}))
draws = []
for i, b in enumerate(sel):
    g, c, dd = Gb[b][pos], Cb[b][pos], Db[b][pos]
    Y = np.where((ti < c[:, None]) & ~dd[:, None], Yraw, np.nan)
    D = ((g[:, None] > 0) & (ti >= g[:, None])).astype(int)
    draws.append(stat(Y, D) | {"tarikan": int(b)})
    if (i + 1) % 50 == 0:
        log.info(f"  {i + 1}/{len(sel)} redraws")
DR = pd.DataFrame(draws)
DR.to_csv(K.TAB / "d72b_tarikan_cpt_v4.csv", index=False)
rows = []
for k, v in obs.items():
    if "|n" in k:
        continue
    d = DR[k].to_numpy(float)
    d = d[np.isfinite(d)]
    m, sd = d.mean(), d.std(ddof=1)
    rc = v - m
    nm, e = k.split("|")
    rows.append(dict(sampel=nm, e=int(e), tau_hat=v, rata_tarikan=m, rc=rc, sd_ri=sd, lo=rc - TQ * sd,
                     hi=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()), tarikan=len(d),
                     N=obs.get(f"{nm}|n{e}")))
R = pd.DataFrame(rows).sort_values(["sampel", "e"])
R.to_csv(K.TAB / "d72b_rekentering_cpt_v4.csv", index=False)
log.info("recentred primary conditional estimator (pp; approximate t16 interval from the redraw SD):\n"
         + R.round(3).to_string(index=False))
log.info("# done")
