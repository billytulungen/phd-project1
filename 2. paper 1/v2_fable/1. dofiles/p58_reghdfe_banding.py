"""
p58_reghdfe_banding.py  (v2_fable; deviation D92; replication check, no new estimand)
----------------------
Compares the Python estimates of p58_twfe_tiga_indeks.py with the reghdfe estimates of p58_reghdfe.do, cell by cell.
Input : 5. output/tables/p58_twfe.csv, 5. output/tables/p58_reghdfe.csv
Output: 5. output/tables/p58_reghdfe_banding.csv; 2. log/p58_reghdfe_banding.log
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p58_reghdfe_banding")
A = pd.read_csv(K.TAB / "p58_twfe.csv").query("jenis == 'utama'")[["panel", "indeks", "spek", "b", "se_kab", "n_satuan",
                                                                  "n_gelombang", "n_kab"]]
B = pd.read_csv(K.TAB / "p58_reghdfe.csv").rename(columns={"b": "b_reghdfe", "se": "se_reghdfe"})
M = A.merge(B, on=["panel", "indeks", "spek"], how="outer", validate="1:1", indicator=True)
assert (M._merge == "both").all() and len(M) == 27, M._merge.value_counts()
M = M.drop(columns="_merge")
M["selisih_b"] = M.b_reghdfe - M.b
M["selisih_se_pct"] = 100 * (M.se_reghdfe / M.se_kab - 1)
M["n_singleton_dibuang"] = M.n_satuan * M.n_gelombang - M.N
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("Python (p58) vs reghdfe:\n" + M.round(6).to_string(index=False))
log.info(f"max |b_reghdfe - b| {M.selisih_b.abs().max():.2e}; SE difference range {M.selisih_se_pct.min():.3f}% to "
         f"{M.selisih_se_pct.max():.3f}%; clusters equal {bool((M.nclus == M.n_kab).all())}; singletons dropped by reghdfe "
         f"{int(M.n_singleton_dibuang.max())} at most")
assert M.selisih_b.abs().max() < 1e-6
M.to_csv(K.TAB / "p58_reghdfe_banding.csv", index=False)
log.info("# done")
