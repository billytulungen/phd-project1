"""
d56_tabel_adopsi_v4.py  (v2_fable; table for D35; reads d55 outputs only, computes nothing new)
Output: 5. output/tables/tab_A23_adopsi_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d56_tabel_adopsi_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d56_tabel_adopsi_v4")
S = pd.read_csv(K.TAB / "d55_sdid_v4.csv")
RK = pd.read_csv(K.TAB / "d55_risiko_v4.csv").set_index("horizon")
DS = pd.read_csv(K.TAB / "d55_dosis_v4.csv")


def num(x):
    return "" if pd.isna(x) else (f"$-${abs(x):.2f}" if x < 0 else f"{x:.2f}")


def cell(r):
    return f"{num(r.b)} [{num(r.lo)}; {num(r.hi)}]"


L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Designs adopted from related work: synthetic difference-in-differences, risk strata and intensity "
     r"within earthquake}", r"\label{tab:A23}", r"\begin{tabular}{p{5.2cm}lllrr}", r"\toprule",
     r"Design & Placebo & $\ell = 0$ & $\ell = 1$ & Treated ($\ell=0$) & $E^*$ \\", r"\midrule",
     r"\multicolumn{6}{l}{\textit{A. Synthetic difference-in-differences by cohort (percentage points)}} \\"]
for c in ["2011", "2018", "2021", "2024", "pooled"]:
    g = S[S.kohort.astype(str) == c].set_index("horizon")
    cells = [cell(g.loc[h]) if h in g.index else "--" for h in ("placebo", "l=0", "l=1")]
    lab = "Pooled over cohorts" if c == "pooled" else f"Cohort {c}"
    L.append(f"{lab} & " + " & ".join(cells) + f" & {int(g.loc['l=0','N_T']):,} & {int(g.loc['l=0','E_star'])} \\\\")
L += [r"\addlinespace", r"\multicolumn{6}{l}{\textit{B. Main estimator with cells split by expected shaking (percentage points)}} \\",
      "Province $\\times$ report two waves before $\\times$ stratum of expected shaking & " +
      " & ".join(cell(RK.loc[h]) for h in ("k=-2", "l=0", "l=1")) + f" & {int(RK.loc['l=0','N']):,} & 17 \\\\",
      r"\addlinespace",
      r"\multicolumn{6}{l}{\textit{C. Slope of the outcome change on MMI within earthquake (points per MMI unit)}} \\"]
for adj, lab in ((True, "Adjusted for 2005 characteristics"), (False, "Unadjusted")):
    g = DS[DS.penyesuaian == adj].set_index("horizon")
    L.append(f"{lab} & " + " & ".join(cell(g.loc[h]) for h in ("k=-2", "l=0", "l=1")) +
             f" & {int(g.loc['l=0','N']):,} & {int(g.loc['l=0','E_star'])} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} 95 percent intervals from the delete-one-earthquake jackknife with $t_{E^*-1}$. Panel A: "
      r"synthetic difference-in-differences \citep{ArkhangelskyEtAl2021}, one cohort at a time, with all earlier waves as "
      r"pre-periods; donors are villages of the cohort's provinces not yet shaken at VI or above by the post wave; no "
      r"covariates; the placebo treats the wave before the earthquake as post-period, using the waves before it "
      r"(available for cohorts with at least two earlier waves); the 2008 cohort has one pre-period and the 2014 cohort 19 "
      r"villages, so neither is estimated. Panel B: cells of Table~\ref{tab:T7}, column (3), split by the probability of "
      r"being shaken under redrawn earthquake dates (zero, up to the median, above the median), in the spirit of "
      r"\citet{Bentzen2019}; few cells keep 30 comparison villages. Panel C: within earthquake, province and cohort, "
      r"villages at MMI 4.5 to 8.5 (first shaken by the earthquake, or not yet shaken at VI or above), slope of the "
      r"outcome change on MMI, in the spirit of \citet{HanaokaShigeokaWatanabe2018}; treated column gives villages. "
      r"All rows were written to the deviation log before they were run (D35); none replaces the main estimate.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A23_adopsi_v4.tex").write_text("\n".join(L) + "\n")
log.info("wrote tab_A23_adopsi_v4.tex")
