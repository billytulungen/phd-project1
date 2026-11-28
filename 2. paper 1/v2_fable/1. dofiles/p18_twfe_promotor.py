"""
p18_twfe_promotor.py  (v2_fable; deviation D56, logged in log_deviasi_v3.md before this code)
--------------------
Data for the continuous TWFE with the promotor's original exposure, on the balanced high-hazard panels B05/B08/B11:
  version a (since 2000) = gempa, baru from p04 (D45) as they are;
  version b (since 1990) = prom, prom_baru from p17 (same formula, full 15-year window), standardized by the SD in
  the set like p04 (x / SD, not demeaned); the new component's lead F1 and lags L1, L2 are taken from the full
  2005-2024 series of the unit (2005: quakes in the 3 years before the enumeration, as p17).
Input : 4. cleandata/{p04_ide3_krb_B05,B08,B11.dta, p17_perlakuan_tiga_v4.parquet}
Output: 4. cleandata/p18_twfe_promotor_B{05,08,11}.dta; 2. log/p18_twfe_promotor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p18_twfe_promotor.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p18_twfe_promotor")
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "prom", "prom_baru"])
P17 = P17.sort_values(["uid", "wave"])
g = P17.groupby("uid").prom_baru
P17["pb_F1"], P17["pb_L1"], P17["pb_L2"] = g.shift(-1), g.shift(1), g.shift(2)
for s in ("B05", "B08", "B11"):
    D = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta")
    n0 = len(D)
    D = D.merge(P17, on=["uid", "wave"], how="left", validate="1:1")
    assert len(D) == n0 and D.prom.notna().all()
    sg, sb = D.prom.std(), D.prom_baru.std()
    D["g90_sd"] = D.prom / sg
    for a, b in (("prom_baru", "b90_sd"), ("pb_F1", "b90_F1_sd"), ("pb_L1", "b90_L1_sd"), ("pb_L2", "b90_L2_sd")):
        D[b] = D[a] / sb
    D["sd_g90"], D["sd_b90"] = sg, sb
    keep = ["uid", "t", "wave", "prov", "kabn", "y", "gempa", "gempa_sd", "baru", "baru_sd", "baru_F1_sd", "baru_L1_sd",
            "baru_L2_sd", "sd_gempa", "sd_baru", "prom", "prom_baru", "g90_sd", "b90_sd", "b90_F1_sd", "b90_L1_sd",
            "b90_L2_sd", "sd_g90", "sd_b90"]
    D[keep].to_stata(K.CLEAN / f"p18_twfe_promotor_{s}.dta", write_index=False)
    r = D[["gempa", "prom"]].corr().iloc[0, 1]
    log.info(f"{s}: {len(D):,} unit-waves, {D.uid.nunique():,} units; mean y {D.y.mean():.3f}; SD gempa(2000) "
             f"{D.sd_gempa.iloc[0]:.4f}, SD prom(1990) {sg:.4f}; corr {r:.3f}")
log.info("# done")
