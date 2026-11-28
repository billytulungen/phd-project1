"""
p77a_reghdfe_banding.py  (v2_fable; deviation D108/D108a part 0f; EXPLORATORY)
----------------------
Independent replication: reghdfe (p77a_reghdfe.do) against the Python estimates of p76_utama.csv for M1 and M2.
Output: 5. output/tables/p77_0f_banding.csv; 2. log/p77a_reghdfe_banding.log
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p77a_reghdfe_banding")
A = pd.read_csv(K.TAB / "p76_utama.csv")
A = A[(A.skema == "S3") & A.model.isin(["M1 G", "M2 N, L"])][["model", "spek", "koef", "b", "se_kab"]]
A["koef"] = A.koef.map({"beta_G": "xG", "gamma_N": "xN", "gamma_L": "xL"})
B = pd.read_csv(K.TAB / "p77_0f_reghdfe.csv").rename(columns={"b": "b_reghdfe", "se": "se_reghdfe"}).drop(columns="model")
M = A.merge(B, on=["spek", "koef"], how="outer", validate="1:1", indicator=True)
assert (M._merge == "both").all() and len(M) == 6
M = M.drop(columns="_merge")
M["selisih_b"], M["selisih_se_pct"] = M.b_reghdfe - M.b, 100 * (M.se_reghdfe / M.se_kab - 1)
with pd.option_context("display.width", 250):
    log.info("p76 (Python) vs reghdfe:\n" + M.round(6).to_string(index=False))
log.info(f"max |b_reghdfe - b| {M.selisih_b.abs().max():.2e}; SE difference {M.selisih_se_pct.min():.3f}% to {M.selisih_se_pct.max():.3f}%")
assert M.selisih_b.abs().max() < 1e-6
M.to_csv(K.TAB / "p77_0f_banding.csv", index=False)
log.info("# done")
