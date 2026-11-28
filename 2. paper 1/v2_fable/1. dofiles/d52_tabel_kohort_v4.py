"""
d52_tabel_kohort_v4.py  (v2_fable; table for D33(a); reads d51 output only, computes nothing new)
Output: 5. output/tables/tab_A21_kohort_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d52_tabel_kohort_v4.py"
16 Nov: note corrected after an independent audit (recentred cohort estimates do not add up; unrecentred ones do);
        column 'Placebo, not recentred' added; cohort 2011 label names the villages' provinces (verified from data).
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d52_tabel_kohort_v4")
C = pd.read_csv(K.TAB / "d51_kohort_v4.csv")
EQ = {2008: "Yogyakarta 2006 and others", 2011: "West Sumatra 2009 (villages in Riau), Gorontalo 2008, others",
      2014: "2011--2012 earthquakes", 2018: "Pidie Jaya 2016 and others", 2021: "Lombok and Palu 2018 and others",
      2024: "Cianjur 2022, Maluku 2023 and others"}


def num(x):
    return f"$-${abs(x):.2f}" if x < 0 else f"{x:.2f}"


tot = {}
for h in ("k=-2", "l=0", "l=1"):
    x = C[C.horizon == h]
    tot[h] = (x.b_tanpa_rekentering * x.N).sum() / x.N.sum()
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Main estimator by cohort: placebo and effects of first shaking at MMI $\geq$ VI on mass-fight reporting}",
     r"\label{tab:A21}", r"\begin{tabular}{p{1.4cm}p{3.6cm}llllrr}", r"\toprule",
     r"Cohort (first wave after) & Main earthquakes & Placebo ($k=-2$) & $\ell = 0$ & $\ell = 1$ & "
     r"Placebo, not recentred & Baseline & Shaken \\", r"\midrule"]
for c, g in C.groupby("kohort"):
    g = g.set_index("horizon")
    cell = [f"{num(g.loc[h, 'b'])} [{num(g.loc[h, 'lo'])}; {num(g.loc[h, 'hi'])}]" if h in g.index else "--"
            for h in ("k=-2", "l=0", "l=1")]
    pnr = num(g.loc["k=-2", "b_tanpa_rekentering"]) if "k=-2" in g.index else "--"
    L.append(f"{c} & {EQ[c]} & " + " & ".join(cell) + f" & {pnr} & {g.loc['l=0', 'dasar']:.2f} & "
             f"{int(g.loc['l=0', 'N']):,} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} Percentage points, recentred, with 95 percent intervals from the 285 conditional redraws "
      r"($t_{16}$); estimator and sample of Table~\ref{tab:T7}, column (3), applied to one cohort at a time. Before "
      r"recentring, the cohort estimates weighted by shaken villages add up to the pooled estimate (placebo "
      + f"{num(tot['k=-2'])}, first wave {num(tot['l=0'])}, second wave {num(tot['l=1'])}" +
      r"); recentring is specific to each cohort, so the recentred estimates do not. The 2008 cohort has no wave two "
      r"waves before the shock and the 2024 cohort no wave after the first. The 2014 cohort has 19 shaken villages and is "
      r"reported but not interpreted. Earthquakes named are the largest of each cohort by shaken villages; the overlap "
      r"rule drops the West Sumatra province cell, so the villages shaken by the 2009 West Sumatra earthquake that enter "
      r"lie in Riau and North Sumatra.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A21_kohort_v4.tex").write_text("\n".join(L) + "\n")
log.info(f"wrote tab_A21_kohort_v4.tex; unrecentred weighted totals {tot}")
