"""
09b_raw_rainfed_a3.py
---------------------
Rain dependence of village farmland in 2005 (pre-period), for the heterogeneity term of the rainfall positive control
(PAP v3). Built from the PODES 2005 land-use block; no outcome data are read.

Input:  00. input/PODES/PODES 2005/podes05.dta (r1002a1/a2 irrigated sawah, r1002b1/b2 non-irrigated sawah,
        r1003b1/b2 cultivated dry fields "ladang yg diusahakan"; each item = whole hectares + tenths),
        4. cleandata/crosswalk_trace2005_a3.csv, panel_poly2005_a3.dta
Output: 4. cleandata/rainfed2005_unit_a3.csv (id_parent_2005, ha_sawah_irr05, ha_sawah_rainfed05, ha_ladang05,
        rainfed_sh05, irr_sh_sawah05)

Definitions:
  rainfed_sh05   = (non-irrigated sawah + cultivated ladang) / (irrigated sawah + non-irrigated sawah + cultivated ladang)
                   in hectares summed over member villages; missing when the denominator is 0 (no annual cropland).
  irr_sh_sawah05 = irrigated sawah / (irrigated + non-irrigated sawah); missing without sawah.
Notes:
  - Tree crops, fish ponds and community forest (r1003a1) are excluded: within-season rainfall matters less for them.
  - Item check: total sawah r10021/r10022 equals irrigated + non-irrigated + idle sawah within 1 ha for every village.
  - A unit is missing if any member village is missing, as in 09_raw_mech_extra_a3.py.
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
SRC = PROJECT_ROOT / "00. input" / "PODES" / "PODES 2005" / "podes05.dta"

ITEMS = {"sawah_irr": ("r1002a1", "r1002a2"), "sawah_rainfed": ("r1002b1", "r1002b2"),
         "sawah_idle": ("r1002c1", "r1002c2"), "sawah_tot": ("r10021", "r10022"), "ladang": ("r1003b1", "r1003b2")}
cols = ["id"] + [c for pair in ITEMS.values() for c in pair]
d = pd.read_stata(SRC, columns=cols, convert_categoricals=False)
log.info(f"PODES 2005 villages: {len(d):,}")
for c in cols[1:]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
for k, (ha, tenth) in ITEMS.items():
    assert d[tenth].dropna().between(0, 9).all(), f"{tenth}: tenths outside 0-9"
    d[k] = d[ha] + d[tenth] / 10
gap = (d.sawah_tot - d.sawah_irr - d.sawah_rainfed - d.sawah_idle).abs()
assert (gap.dropna() <= 1).all(), "sawah components do not add up to the total"
d["id"] = d["id"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d = d.drop_duplicates("id")

C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)
C = C[C.wave == "2005"].copy()
C["id"] = C.id_raw.str.zfill(10)
panel = set(pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
C = C[C.unit_id2005.isin(panel)]
m = C.merge(d[["id", "sawah_irr", "sawah_rainfed", "ladang"]], on="id", how="left")
log.info(f"2005 member villages of panel units: {len(m):,}; not found in podes05: {m.sawah_irr.isna().sum():,}")
V = ["sawah_irr", "sawah_rainfed", "ladang"]
g = m.groupby("unit_id2005")
A = g[V].sum(min_count=1)
A = A.mask(m[V].isna().groupby(m.unit_id2005).any())
den = A.sawah_irr + A.sawah_rainfed + A.ladang
A["rainfed_sh05"] = np.where(den > 0, (A.sawah_rainfed + A.ladang) / den, np.nan)
sw = A.sawah_irr + A.sawah_rainfed
A["irr_sh_sawah05"] = np.where(sw > 0, A.sawah_irr / sw, np.nan)
A = A.rename(columns={"sawah_irr": "ha_sawah_irr05", "sawah_rainfed": "ha_sawah_rainfed05", "ladang": "ha_ladang05"})
A = A.reindex(sorted(panel)).rename_axis("id_parent_2005").reset_index()
assert len(A) == len(panel)
log.info(f"units: {len(A):,}; rainfed_sh05 non-missing {A.rainfed_sh05.notna().mean():.1%}, "
         f"mean {A.rainfed_sh05.mean():.3f}, median {A.rainfed_sh05.median():.3f}, share > 0.5 {(A.rainfed_sh05 > .5).mean():.1%}; "
         f"irr_sh_sawah05 non-missing {A.irr_sh_sawah05.notna().mean():.1%}, mean {A.irr_sh_sawah05.mean():.3f}")
op = CD / "rainfed2005_unit_a3.csv"
A.to_csv(op, index=False)
assert op.exists()
log.info(f"saved {op}")
