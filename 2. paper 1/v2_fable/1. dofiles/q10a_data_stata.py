"""
q10a_data_stata.py  (v2_fable; deviation D126; DIAGNOSTIC)
------------------
Writes the index-3 and index-5 panel (q06 output) with anonymised integer ids, for the Stata cross-check of the
Borusyak-Hull recentred IV with standard commands (q10b_stata_cek.do: reghdfe / ivreghdfe).
Input : 4. cleandata/q06_indeks_2011.parquet, q01_satuan_2011.parquet
Output: 4. cleandata/q10_panel_stata.dta (restricted folder; integer ids only, no village codes)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN = V2 / "4. cleandata"
log = K.get_log("q10a_data_stata")
Q = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet")
S = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"])
D = Q[["unit11_id", "wave", "y"]].copy()
for k, s in (("PGA_R", "3"), ("PGA_RT", "5")):
    sd = Q[f"G_{k}"].std(ddof=1)                                     # SD over all unit-waves, as q06
    D[f"x{s}"] = Q[f"G_{k}"] / sd
    D[f"z{s}"] = (Q[f"G_{k}"] - Q[f"mu_G_{k}"]) / sd
    D[f"mu{s}"] = Q[f"mu_G_{k}"] / sd
D = D.merge(S, on="unit11_id", how="left", validate="m:1")
assert D.prov.notna().all() and D.kab.notna().all()
D["uid"] = pd.factorize(D.unit11_id, sort=True)[0] + 1
D["prov_id"] = pd.factorize(D.prov, sort=True)[0] + 1
D["kab_id"] = pd.factorize(D.kab, sort=True)[0] + 1
D = D.drop(columns=["unit11_id", "prov", "kab"]).astype({"uid": np.int32, "prov_id": np.int16, "kab_id": np.int16, "wave": np.int16})
assert len(D) == 94095 and D.groupby("uid").size().eq(5).all()
out = CLEAN / "q10_panel_stata.dta"
D.to_stata(out, write_index=False, version=118)
log.info(f"written {out.name}: {len(D):,} rows, {D.uid.nunique():,} units, {D.prov_id.nunique()} provinces, {D.kab_id.nunique()} districts")
