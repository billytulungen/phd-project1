"""12_bnpb_kab2005.py (2026-10-05)
Maps the BNPB district-year impact panel (10_bnpb_kab_year.py, codes of the table year) to 2005 district codes, the
codes of the a3 units, and adds 2005 district population from PODES 2005 for per-capita damage rates.
Mapping: 00. input/district_crosswalk.dta gives each present-day district's BPS code in every year; (year, code) ->
code in 2005. Districts split after 2005 map to their 2005 parent and are summed. Codes that do not appear in the
crosswalk for that year are reported and dropped.

Output: 4. cleandata/bnpb_kab2005_year.csv (kab2005, year, impact columns summed, pop05, house_heavy_pc =
        heavily damaged houses per 1,000 residents, displaced_pc = displaced per 1,000 residents)
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
B = pd.read_csv(ROOT / "4. cleandata" / "bnpb_kab_year.csv", dtype={"kab4": str})
X = pd.read_stata(ROOT / "00. input" / "district_crosswalk.dta")
COLS = [c for c in B.columns if c not in ("kab4", "kab_name", "year")]

pairs = []
for y in sorted(B.year.unique()):
    yc = f"bps_{min(max(y, 1970), 2025)}"
    m = pd.DataFrame({"kab4": X[yc], "kab2005": X["bps_2005"]}).dropna().astype(int).astype(str).drop_duplicates()
    m = m[(m.kab4.str[2:] != "00") & (m.kab2005.str[2:] != "00")]       # province rows
    m = m.groupby("kab4").kab2005.agg(lambda s: s.iloc[0] if s.nunique() == 1 else "AMBIG").reset_index()
    pairs.append(m.assign(year=y))
M = pd.concat(pairs, ignore_index=True)
D = B.merge(M, on=["kab4", "year"], how="left")
print("district-years without a 2005 code:", int(D.kab2005.isna().sum()), "| ambiguous:", int((D.kab2005 == "AMBIG").sum()))
print(D[D.kab2005.isna()].groupby("year").size().to_dict())
D = D[D.kab2005.notna() & (D.kab2005 != "AMBIG")]
A = D.groupby(["kab2005", "year"], as_index=False)[COLS].sum()

pod = pd.read_stata(ROOT / "00. input" / "PODES" / "PODES 2005" / "podes05.dta", columns=["id", "r401a", "r401b"],
                    convert_categoricals=False)
pod["kab2005"] = pod.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10).str[:4]
pop = pod.assign(p=pd.to_numeric(pod.r401a, errors="coerce") + pd.to_numeric(pod.r401b, errors="coerce")) \
         .groupby("kab2005").p.sum().rename("pop05")
A = A.merge(pop, on="kab2005", how="left")
A["house_heavy_pc"] = 1000 * A.house_heavy / A.pop05
A["displaced_pc"] = 1000 * A.displaced / A.pop05
A["dead_pc"] = 1000 * A.dead / A.pop05
op = ROOT / "4. cleandata" / "bnpb_kab2005_year.csv"
A.to_csv(op, index=False)
print(f"saved {op}: {len(A):,} district-years, {A.kab2005.nunique()} districts; missing pop05: {int(A.pop05.isna().sum())}")
print(A.sort_values("house_heavy_pc", ascending=False).head(8)[["kab2005", "year", "house_heavy", "pop05",
                                                                "house_heavy_pc", "displaced_pc"]].round(1).to_string())
