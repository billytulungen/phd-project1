"""
d73_input_cpt_v4.py  (v2_fable; deviation D42/D42a, logged before running)
-------------------
Inputs for HonestDiD (d03_honestdid_v3.do run with suffixes _D42_l0 and _D42_l1) and for the pre-test power
(d73_pretrends_cpt_v4.R), from the PRIMARY conditional estimator (dCdH-X, not yet shaken, X) on balanced cohorts:
  L1 = cohorts 2011-2021, b = (placebo F-2, effect),           pre(1/1) post(2/2)
  L3 = cohorts 2014-2021, b = (placebo F-3, placebo F-2, effect), pre(1/2) post(3/3)
Covariance: delete-one-earthquake jackknife over the earthquakes that move the vector, (G-1)/G x sum of outer
products, multiplied by (t16 quantile / 1.96)^2 so that normal critical values mimic t16 (approximation, D42a).
Input : 5. output/tables/{d72_cpt_v4.csv, d72_jk_vektor_v4.csv}
Output: 5. output/tables/{d02_honestdid_bV_D42_l0.csv, d02_honestdid_bV_D42_l1.csv, d73_bV_pretrends_cpt_v4.csv}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d73_input_cpt_v4.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d73_input_cpt_v4")
SC = (stats.t.ppf(0.975, 16) / 1.96) ** 2
R = pd.read_csv(K.TAB / "d72_cpt_v4.csv")
J = pd.read_csv(K.TAB / "d72_jk_vektor_v4.csv")
SETS = {"L1": ("dCdH-est|notyet|X|2011-2021", [-2]), "L3": ("dCdH-est|notyet|X|2014-2021", [-3, -2])}


def bv(est: str, es: list[int]):
    th = R[R.estimator == est].set_index("e").loc[es, "b"].to_numpy(float)
    W = J[(J.estimator == est) & J.e.isin(es)].pivot(index="ep", columns="e", values="v")[es].dropna()
    W = W[(np.abs(W.to_numpy() - th[None, :]) > 1e-6).any(1)]
    G = len(W)
    dev = W.to_numpy() - W.to_numpy().mean(0)
    return th, SC * (G - 1) / G * dev.T @ dev, G


for post in (0, 1):
    rows = []
    for hs, (est, pre) in SETS.items():
        es = pre + [post]
        th, V, G = bv(est, es)
        for i, (e, b) in enumerate(zip(es, th)):
            rows.append(dict(himpunan=hs, urut=i + 1, e=e, b=b, n_episode=G,
                             **{f"v_{j + 1}": V[i, j] for j in range(len(es))}))
    O = pd.DataFrame(rows)
    O.to_csv(K.TAB / f"d02_honestdid_bV_D42_l{post}.csv", index=False)
    log.info(f"HonestDiD input l={post}:\n" + O.round(4).to_string(index=False))
est, pre = SETS["L3"]
es = pre + [0, 1]
th, V, G = bv(est, es)
P = pd.DataFrame({"t": es, "b": th, **{f"V{j + 1}": V[:, j] for j in range(len(es))}, "G": G})
P.to_csv(K.TAB / "d73_bV_pretrends_cpt_v4.csv", index=False)
log.info("pretrends input (pp):\n" + P.round(4).to_string(index=False))
log.info("# done")
