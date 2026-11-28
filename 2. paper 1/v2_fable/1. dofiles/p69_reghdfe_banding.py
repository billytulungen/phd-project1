"""
p69_reghdfe_banding.py  (v2_fable; deviation D100; replication check, no new estimand)
----------------------
Compares the Python estimates of p69_jadwal_v2.py (enumeration schedule v2) with the reghdfe estimates of p69_reghdfe.do.
Input : 5. output/tables/p69_banding_enam.csv, 5. output/tables/p69_reghdfe.csv
Output: 5. output/tables/p69_reghdfe_banding.csv; 2. log/p69_reghdfe_banding.log
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p69_reghdfe_banding")
KODE = {"MMI ShakeMap": "mmi", "Promotor dengan kedalaman": "prom", "Promotor tanpa kedalaman": "epi10",
        "PGA (usulan p59)": "usulan", "Allen V": "allen_V", "Allen VI": "allen_VI"}
A = pd.read_csv(K.TAB / "p69_banding_enam.csv")[["indeks", "spek", "b", "se_kab", "n_satuan", "n_gelombang", "n_kab"]]
A["indeks"] = A.indeks.map(KODE)
assert A.indeks.notna().all()
B = pd.read_csv(K.TAB / "p69_reghdfe.csv").rename(columns={"b": "b_reghdfe", "se": "se_reghdfe"})
M = A.merge(B, on=["indeks", "spek"], how="outer", validate="1:1", indicator=True)
assert (M._merge == "both").all() and len(M) == 12, M._merge.value_counts()
M = M.drop(columns="_merge")
M["selisih_b"] = M.b_reghdfe - M.b
M["selisih_se_pct"] = 100 * (M.se_reghdfe / M.se_kab - 1)
M["n_singleton_dibuang"] = M.n_satuan * M.n_gelombang - M.N
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("Python (p69) vs reghdfe:\n" + M.round(6).to_string(index=False))
log.info(f"max |b_reghdfe - b| {M.selisih_b.abs().max():.2e}; SE difference range {M.selisih_se_pct.min():.3f}% to "
         f"{M.selisih_se_pct.max():.3f}%; singletons dropped by reghdfe {int(M.n_singleton_dibuang.max())} at most")
assert M.selisih_b.abs().max() < 1e-6
M.to_csv(K.TAB / "p69_reghdfe_banding.csv", index=False)
log.info("# done")
