"""
d72_ekspor_validasi.py  (v2_fable; D42 validation, logged before running)
----------------------
Writes two small validation files for d72_validasi.do, outside the project (session scratch, deleted afterwards):
  v_drdid.dta  2x2 data of the 2021 cohort at l = 0 (waves 2018 -> 2021) with its not-yet comparison units of the
               same provinces, standardized X and province dummies, for Stata drdid (dripw);
  v_bjs.dta    long panel used by the BJS imputation of d72 (with X x wave columns), for Stata did_imputation.
Also writes the Python values to compare: v_python.csv.
Run: /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d72_ekspor_validasi.py" <outdir>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d72_cpt_v4 as M  # noqa: E402

out = Path(sys.argv[1])
Y, D = M.Y0, M.D0
F, sw, base0 = M.first_switch(D)
keep = ~M.overlap_drop(Y, F, sw, base0)
f, b, a = 5, 5, 4
dy = Y[:, b] - Y[:, a]
ok = np.isfinite(dy)
tr = sw & (F == f) & ok & keep
co = base0 & (F > max(b, f)) & ok & np.isin(M.PCODE, np.unique(M.PCODE[tr]))
tr &= np.isin(M.PCODE, np.unique(M.PCODE[co]))
idx = np.where(tr | co)[0]
r = M.cs_cell(Y, F, sw, base0, keep, f, b, "notyet", "X", None)
py = {"drdid_dripw_2021_l0": 100 * r["dr"] / r["n"], "or_2021_l0": 100 * r["orr"] / r["n"], "n": r["n"]}
rows = []
P = M.pdum(idx)
for t, col in ((0, a), (1, b)):
    df = pd.DataFrame({"id": idx, "t": t, "y": Y[idx, col], "treat": tr[idx].astype(int)})
    for j in range(13):
        df[f"x{j + 1}"] = M.XS[idx, j]
    for j in range(1, P.shape[1]):
        df[f"p{j}"] = P[:, j]
    rows.append(df)
pd.concat(rows).to_stata(out / "v_drdid.dta", write_index=False)

n = Y.shape[0]
ii, tt = np.meshgrid(np.arange(n), np.arange(M.T), indexing="ij")
rel = np.where(sw[:, None], tt - F[:, None], -999)
use = base0[:, None] & np.isfinite(Y) & ((D == 0) | ((sw & keep)[:, None] & (rel >= 0) & (rel < M.LMAX + 1)))
i_, t_ = ii[use], tt[use]
dfl = pd.DataFrame({"id": i_, "t": t_, "y": Y[use], "provt": M.PCODE[i_] * M.T + t_,
                    "Ei": np.where((sw & keep)[i_], F[i_], np.nan)})
Zm = M.zmat(i_, t_)
for j in range(Zm.shape[1]):
    dfl[f"z{j + 1}"] = Zm[:, j]
dfl.to_stata(out / "v_bjs.dta", write_index=False)
bx = M.bjs(Y, D, withx=True, KP=0)
b0 = M.bjs(Y, D, withx=False, KP=0)
py.update({"bjs_x_h0": 100 * bx[("bjs", 0)], "bjs_x_h1": 100 * bx[("bjs", 1)],
           "bjs_h0": 100 * b0[("bjs", 0)], "bjs_h1": 100 * b0[("bjs", 1)]})
pd.Series(py).to_csv(out / "v_python.csv")
print(py)
