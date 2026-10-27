"""
88_ri_pretrend_exploratory.py
-----------------------------
EXPLORATORY (not in PAP v3; added after freezing, 2026-10-19, see quality_reports/PAP_v3_deviations.md).
Placebo-in-space versions of the pre-trend tests and of the equal-weighted estimate, using the 1,000 placebo-footprint
draws of 28_placebo_footprints_v3.py. Motivation: the district-clustered joint Wald test of pre-shock coefficients rejects
at p < 1e-15 even for outcomes that cannot respond to earthquakes (e.g. village head female, 86_), which suggests that
it over-rejects with few treated districts per episode.

Input:  4. cleandata/placebo_null_v3_a3.csv, placebo_null_agg_v3_a3.csv; 5. output/tables/h1_stack_detail_v3.csv (real
        per-stack coefficients from 87_), h1_main_v3.csv
Output: 5. output/tables/ri_pretrend_v3.csv (statistic, real value, placebo mean/SD, two-sided p) and
        5. output/tables/ri_pretrend_stack_v3.csv (per stack: real k=-2 and k=-3 coefficients and placebo p)

Statistics:
  - bm2w, bm3w: n-weighted averages of the k=-2 and k=-3 coefficients over the stacks that have them (same weights in
    real and placebo draws).
  - joint: sum over stacks and pre-shock bins of (b / SD_placebo)^2, where SD_placebo is the placebo SD of that bin;
    compared with the same statistic in each placebo draw (one-sided, large values reject).
  - b0eq: equal-weighted k=0 average.
  p-values: two-sided = 2 x min(share of draws <= real, share >= real); one-sided for the joint statistic.
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
OUT = PROJECT_ROOT / "5. output" / "tables"

R = pd.read_csv(CD / "placebo_null_v3_a3.csv")
A = pd.read_csv(CD / "placebo_null_agg_v3_a3.csv")
S = pd.read_csv(OUT / "h1_stack_detail_v3.csv")
S["w"] = S.n_treated / S.n_treated.sum()
real = S.set_index("stack")
assert set(R["stack"].unique()) == set(real.index), "stack ids differ between placebo and real results"
log.info(f"placebo draws: {R.draw.nunique()}, stacks: {R['stack'].nunique()}")


def p2(x, v):
    return float(min(1.0, 2 * min((x <= v).mean(), (x >= v).mean())))


rows = []
for kn, col_r, col_p in [("m2", "bm2", "b_km2"), ("m3", "bm3", "b_km3")]:
    st = [s for s in real.index if pd.notna(real.at[s, col_r])]
    w = real.loc[st, "w"] / real.loc[st, "w"].sum()
    rv = float((w * real.loc[st, col_r]).sum())
    piv = R.pivot(index="draw", columns="stack", values=col_p)[st]
    assert piv.notna().all().all(), f"missing placebo {col_p}"
    pv = piv.to_numpy() @ w.to_numpy()
    rows.append({"statistic": f"b{kn}w (n-weighted k=-{kn[1]})", "real": rv, "placebo_mean": pv.mean(),
                 "placebo_sd": pv.std(ddof=1), "p": p2(pv, rv), "n_stacks": len(st)})
# joint statistic
terms_real, terms_pl = [], []
for col_r, col_p in [("bm2", "b_km2"), ("bm3", "b_km3")]:
    for s in real.index:
        if pd.isna(real.at[s, col_r]):
            continue
        x = R[R["stack"] == s].set_index("draw")[col_p]
        sd = x.std(ddof=1)
        terms_real.append((real.at[s, col_r] / sd) ** 2)
        terms_pl.append((x / sd) ** 2)
jr = float(np.sum(terms_real))
jp = pd.concat(terms_pl, axis=1).sum(axis=1)
rows.append({"statistic": "joint pre-trend (sum of squared standardized bins)", "real": jr, "placebo_mean": jp.mean(),
             "placebo_sd": jp.std(ddof=1), "p": float((jp >= jr).mean()), "n_stacks": len(terms_real)})
b0eq = pd.read_csv(OUT / "h1_main_v3.csv").query("spec == 'A primary' and stat == 'b0eq'").b.iloc[0]
rows.append({"statistic": "b0eq (equal-weighted k=0)", "real": b0eq, "placebo_mean": A.b0_eq.mean(),
             "placebo_sd": A.b0_eq.std(ddof=1), "p": p2(A.b0_eq, b0eq), "n_stacks": 11})
O = pd.DataFrame(rows)
O.to_csv(OUT / "ri_pretrend_v3.csv", index=False)
log.info("RI pre-trend and equal-weight results (EXPLORATORY):\n" + O.round(5).to_string(index=False))

per = []
for s in real.index:
    rec = {"stack": s, "label": real.at[s, "label"]}
    for col_r, col_p in [("bm2", "b_km2"), ("bm3", "b_km3")]:
        rec[col_r] = real.at[s, col_r]
        if pd.notna(real.at[s, col_r]):
            x = R[R["stack"] == s][col_p]
            rec[f"p_{col_r}"] = p2(x, real.at[s, col_r])
    per.append(rec)
P = pd.DataFrame(per)
P.to_csv(OUT / "ri_pretrend_stack_v3.csv", index=False)
log.info("per-stack placebo p-values (EXPLORATORY):\n" + P.round(4).to_string(index=False))

# LaTeX table (generated here; not edited by hand)
lab = {"bm2w": "Average \\(k=-2\\) coefficient (n-weighted)", "bm3w": "Average \\(k=-3\\) coefficient (n-weighted)",
       "joint": "Joint statistic, all pre-shock bins", "b0eq": "Equal-weighted \\(k=0\\) estimate"}
lines = ["\\begin{tabular}{lcccc}", "\\toprule", "Statistic & Estimate & Placebo mean & Placebo SD & Placebo \\(p\\) \\\\", "\\midrule"]
for r in O.itertuples(index=False):
    key = r.statistic.split(" ")[0]
    key = "joint" if key == "joint" else key
    lines.append(f"{lab[key]} & {r.real:.4f} & {r.placebo_mean:.4f} & {r.placebo_sd:.4f} & {r.p:.3f} \\\\")
lines.append("\\midrule")
lines.append("\\multicolumn{5}{l}{\\emph{Per episode, \\(k=-2\\) coefficient and placebo \\(p\\)}} \\\\")
for r in P.itertuples(index=False):
    if pd.notna(r.bm2):
        lines.append(f"\\quad {r.label} & {r.bm2:.4f} & & & {r.p_bm2:.3f} \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_ri_pretrend_v3.tex").write_text("\n".join(lines) + "\n")
log.info("saved tab_ri_pretrend_v3.tex")
