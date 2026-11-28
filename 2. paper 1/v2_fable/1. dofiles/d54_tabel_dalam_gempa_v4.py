"""
d54_tabel_dalam_gempa_v4.py  (v2_fable; table for D34; reads d53 output only, computes nothing new)
Output: 5. output/tables/tab_A22_dalam_gempa_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d54_tabel_dalam_gempa_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d54_tabel_dalam_gempa_v4")
R = pd.read_csv(K.TAB / "d53_dalam_gempa_v4.csv")
LAB = {"Strong (>= 6.5) vs felt (4.5-5.5), adjusted": r"Strong ($\geq$ 6.5) against felt (4.5--5.5), adjusted (fixed in advance)",
       "Strong (>= 6.5) vs felt (4.5-5.5), unadjusted": r"Strong ($\geq$ 6.5) against felt (4.5--5.5), unadjusted",
       "Placebo contour: 5.0-5.5 vs 4.0-4.5, adjusted": r"Placebo contour: 5.0--5.5 against 4.0--4.5, adjusted"}


def num(x):
    return f"$-${abs(x):.2f}" if x < 0 else f"{x:.2f}"


L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{A counterfactual from the same earthquake: strongly shaken against felt villages of the same earthquake "
     r"and province}", r"\label{tab:A22}", r"\begin{tabular}{p{5.0cm}lllrrrr}", r"\toprule",
     r"Comparison & Placebo ($k=-2$) & $\ell = 0$ & $\ell = 1$ & Treated & Comparison & Earthquakes & $E^*$ \\",
     r"\midrule"]
for d, g in R.groupby("desain", sort=False):
    g = g.set_index("horizon")
    cells = [f"{num(g.loc[h, 'b'])} [{num(g.loc[h, 'lo'])}; {num(g.loc[h, 'hi'])}]" for h in ("k=-2", "l=0", "l=1")]
    r0 = g.loc["l=0"]
    L.append(f"{LAB[d]} & " + " & ".join(cells) + f" & {int(r0.N_T):,} & {int(r0.N_C):,} & {int(r0.gempa)} & "
             f"{int(r0.E_star)} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} Percentage points, 95 percent intervals from the delete-one-earthquake jackknife with "
      r"$t_{E^*-1}$, $E^*$ = earthquakes with at least 20 treated villages. Within each defining earthquake, province and "
      r"cohort, villages first shaken by that earthquake at MMI $\geq$ 6.5 are compared with villages that felt it at "
      r"4.5 to 5.5 and were not yet shaken at VI or above by the contrast wave; villages between 5.5 and 6.5 are left out "
      r"because modelled intensity is least certain there; cells need at least 10 comparison villages. Adjustment: "
      r"outcome regression on the thirteen 2005 characteristics, coefficients per earthquake among comparison villages "
      r"with cell effects. Weights: treated villages. Counts refer to the first wave after the earthquake. Placebo "
      r"contour: villages that felt the earthquake at 5.0 to 5.5 against 4.0 to 4.5, both never shaken at VI or above by "
      r"the contrast wave. Written to the deviation log before it was run (D34); it does not replace the main estimate.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A22_dalam_gempa_v4.tex").write_text("\n".join(L) + "\n")
log.info("wrote tab_A22_dalam_gempa_v4.tex")
