"""
p11_data_contdid.py  (v2_fable; deviation D50)
----------------------------------------------
Panels for contdid (Callaway, Goodman-Bacon & Sant'Anna 2025): time-invariant dose, staggered adoption, balanced.
  G (wave index t)  = first wave after the baseline whose new market-access component MA_baru > 0 (a new quake
                      reaching the unit at predicted I >= 5, ide 3 v3 kernel, p08)
  D                 = MA_baru at G (sum of discounted amplitudes of the quakes in that interval: distance, depth and
                      number of quakes); 0 for never-treated units; set in every period (package convention)
  excluded          = units with MA_baru > 0 at the baseline wave (treated at baseline) and units with missing y
Input (read only): 4. cleandata/p08_paparan_ma_bh.parquet, p04_ide3_krb_B*.dta
Output: 4. cleandata/p11_contdid_B{05,08,11}.csv; 2. log/p11_data_contdid.log
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN = V2 / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p11_data_contdid.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p11")
P = pd.read_parquet(CLEAN / "p08_paparan_ma_bh.parquet", columns=["uid", "wave", "MA_baru"])
for nm, b in {"B05": 2005, "B08": 2008, "B11": 2011}.items():
    S = pd.read_stata(CLEAN / f"p04_ide3_krb_{nm}.dta", columns=["uid", "t", "wave", "kabn", "prov", "y"])
    S = S.merge(P, on=["uid", "wave"], how="left", validate="1:1")
    assert S.MA_baru.notna().all()
    n0 = S.uid.nunique()
    base_tr = S[(S.wave == b) & (S.MA_baru > 0)].uid
    miss_y = S[S.y.isna()].uid.unique()
    S = S[~S.uid.isin(base_tr) & ~S.uid.isin(miss_y)].copy()        # drop: treated at baseline; incomplete y
    pos = S[S.MA_baru > 0].sort_values("t").drop_duplicates("uid").set_index("uid")
    S["G"] = S.uid.map(pos.t).fillna(0).astype(int)
    S["D"] = S.uid.map(pos.MA_baru).fillna(0.0)
    n_later = S[(S.G > 0) & (S.t > S.G) & (S.MA_baru > 0)].uid.nunique()
    u = S.drop_duplicates("uid")
    log.info(f"{nm}: units {n0:,}; dropped treated at baseline {len(base_tr):,}, missing y {len(miss_y):,}; kept "
             f"{len(u):,}; cohorts (t) {u.G.value_counts().sort_index().to_dict()}; dose among treated: "
             f"p10/p50/p90/max {np.quantile(u.D[u.G > 0], [.1, .5, .9, 1]).round(3).tolist()}; treated units hit "
             f"again after G (ignored by contdid) {n_later:,}")
    S[["uid", "t", "wave", "kabn", "prov", "y", "G", "D"]].to_csv(CLEAN / f"p11_contdid_{nm}.csv", index=False)
log.info("# done")
