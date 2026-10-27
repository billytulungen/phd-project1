"""60b_mech_extra_combine.py (2026-10-04)
Merges the parallel chunks of 60_poly_a3_mech_extra.do and adds Benjamini-Hochberg q-values across candidates for
the plain TWFE e0 and for the mean of e0-e2.
Input : 3. temp/mech_extra_battery_a3_*.dta, 4. cleandata/mech_extra_vars_a3.csv
Output: 5. output/tables/mech_extra_battery_a3.csv
"""
import glob
import numpy as np
import pandas as pd
from scipy.stats import norm

R0 = "/Users/billytulungen/PhD Project/2. paper 1"
D = pd.concat([pd.read_stata(f) for f in sorted(glob.glob(f"{R0}/3. temp/mech_extra_battery_a3_*.dta"))], ignore_index=True)
D["p0"] = 2 * norm.sf(np.abs(D.e0 / D.se0))
D["pavg"] = 2 * norm.sf(np.abs(D.avg02 / D.seavg))


def bh(p: pd.Series) -> pd.Series:
    """Benjamini-Hochberg adjusted p-values."""
    o = p.sort_values()
    q = (o * len(o) / np.arange(1, len(o) + 1))[::-1].cummin()[::-1].clip(upper=1)
    return q.reindex(p.index)


pl = D[D.spec == "plain"].set_index("y")
q = pd.DataFrame({"q0": bh(pl.p0.dropna()), "qavg": bh(pl.pavg.dropna())})
D = D.merge(q, left_on="y", right_index=True, how="left")
V = pd.read_csv(f"{R0}/4. cleandata/mech_extra_vars_a3.csv")
D = D.merge(V.rename(columns={"name": "y"}), on="y", how="left")
D = D.sort_values(["y", "spec"])
D.to_csv(f"{R0}/5. output/tables/mech_extra_battery_a3.csv", index=False)
print(f"{D.y.nunique()} candidates, {len(D)} rows")
