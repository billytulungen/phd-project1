"""
p31_status_perlakuan_mmi.py  (v2_fable; descriptive check for D68, no estimation)
---------------------------
Treatment status by wave in the binary MMI >= VI design (D46/D68): balanced units, krb_high = 1, quakes since
1 Jan 2000, event = first wave whose new quakes give the unit a ShakeMap MMI >= 6.0 (absorbing; G_wave, 0 = never).
For each baseline b (2005, 2008, 2011) and each wave w >= b:
  always treated   : G_wave <= b (shaken 2000..baseline; dropped from the binary estimators)
  never treated    : G_wave = 0 (no MMI >= VI 2000-2024)
  not yet treated  : G_wave > w
  treated          : b < G_wave <= w (of which newly treated: G_wave = w)
Checks: d = 1{b < G_wave <= w} among kept units; G (cohort index) consistent with G_wave.
Input : 4. cleandata/p04_mmi_krb_B{05,08,11}.dta
Output: 5. output/tables/p31_status_perlakuan_mmi.csv; 2. log/p31_status_perlakuan_mmi.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p31_status_perlakuan_mmi")
rows = []
for s, b in (("B05", 2005), ("B08", 2008), ("B11", 2011)):
    P = pd.read_stata(K.CLEAN / f"p04_mmi_krb_{s}.dta", columns=["uid", "t", "wave", "G", "G_wave", "drop_bin", "d", "y"])
    gw = P.G_wave
    always = (gw > 0) & (gw <= b)
    assert (always == (P.drop_bin == 1)).all(), "drop_bin differs from G_wave <= baseline"
    keep = ~always
    dd = ((gw > b) & (gw <= P.wave)).astype(int)
    assert (P.loc[keep, "d"] == dd[keep]).all(), "d differs from 1{b < G_wave <= wave}"
    waves = sorted(P.wave.unique())
    gchk = P[keep & (P.G > 0)]
    assert (np.array(waves)[gchk.G.astype(int) - 1] == gchk.G_wave).all(), "G index differs from G_wave"
    for w in waves:
        q = P[P.wave == w]
        g = q.G_wave
        rec = dict(baseline=b, gelombang=w, total=len(q),
                   always_treated=int(((g > 0) & (g <= b)).sum()),
                   never_treated=int((g == 0).sum()),
                   not_yet_treated=int((g > w).sum()),
                   treated=int(((g > b) & (g <= w)).sum()),
                   baru_treated=int(((g > b) & (g == w)).sum()) if w > b else 0)
        assert rec["always_treated"] + rec["never_treated"] + rec["not_yet_treated"] + rec["treated"] == rec["total"]
        for c in ("always_treated", "never_treated", "not_yet_treated", "treated"):
            m = {"always_treated": (g > 0) & (g <= b), "never_treated": g == 0, "not_yet_treated": g > w,
                 "treated": (g > b) & (g <= w)}[c]
            rec[f"y_{c}"] = q.loc[m.values, "y"].mean() if m.any() else np.nan
        rows.append(rec)
T = pd.DataFrame(rows)
T.to_csv(K.TAB / "p31_status_perlakuan_mmi.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("treatment status by wave:\n" + T.round(2).to_string(index=False))
log.info("# done")

# outcome mean (pp) and unit count by first-shaking wave (cohort) x wave, all balanced high-hazard units
P = pd.read_stata(K.CLEAN / "p04_mmi_krb_B05.dta", columns=["uid", "wave", "G_wave", "y"])
P["kohort"] = P.G_wave.map(lambda g: "tidak pernah" if g == 0 else str(int(g)))
Y = P.pivot_table(index="kohort", columns="wave", values="y", aggfunc="mean")
N = P[P.wave == 2005].kohort.value_counts().rename("n_satuan")
Y = Y.join(N)
Y.to_csv(K.TAB / "p31_rerata_kohort_mmi.csv")
with pd.option_context("display.width", 220):
    log.info("mean y (pp) by cohort (first wave with MMI >= VI since 2000) x wave:\n" + Y.round(2).to_string())
log.info("# done (cohort means)")
