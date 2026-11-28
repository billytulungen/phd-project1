"""
d66_tabel_adopsi_situs_v4.py  (v2_fable; table for deviation D38; reads the d65 CSV only)
----------------------------
Table A27: composition of reported disorder, gotong royong and the 2005 signal moderator under the main estimator.
Input : 5. output/tables/d65_adopsi_situs_v4.csv
Output: 5. output/tables/tab_A27_adopsi_situs_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d66_tabel_adopsi_situs_v4.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d66_tabel_adopsi_situs_v4")
R = pd.read_csv(K.TAB / "d65_adopsi_situs_v4.csv").set_index(["analisis", "luaran", "horizon"])
assert round(R.loc[("A", "conf_any", "l=0"), "rc"], 2) == 0.04


def num(x: float) -> str:
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"


def cells(a: str, o: str) -> tuple[list[str], list[str]]:
    est, ci = [], []
    for h in ("k=-2", "l=0", "l=1"):
        if (a, o, h) in R.index:
            r = R.loc[(a, o, h)]
            est.append(num(r.rc))
            ci.append(f"[{num(r.lo)}; {num(r.hi)}]")
        else:
            est.append("--")
            ci.append("")
    return est, ci


PANELS = [
    ("A", "Outcomes with their own comparison cells", [
        ("conf_any", "Mass fight (main estimate)"), ("conf_warga", "Fight between groups of residents"),
        ("crime_theft", "Theft"), ("crime_robbery", "Robbery"), ("crime_assault", "Assault")]),
    ("B", "Common sample and cells (mass-fight report two waves before)", [
        ("conf_any", "Mass fight"), ("conf_warga", "Fight between groups of residents"), ("crime_theft", "Theft"),
        ("crime_robbery", "Robbery"), ("crime_assault", "Assault"), ("theft-massfight", "Theft minus mass fight"),
        ("theft-warga", "Theft minus fight between groups of residents")]),
    ("C", "Gotong royong, 2018--2024 (cohorts of 2021 and 2024)", [
        ("gr_pub_hi", "Most residents take part: public purposes"),
        ("gr_help_hi", "Most residents take part: a resident's misfortune")]),
    ("D", "Mass fight by strong hand-phone signal in 2005", [
        ("strong", "Strong signal"), ("other", "Weak or no signal"), ("strong-other", "Difference")]),
]
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\begin{threeparttable}",
     r"\caption{Composition of reported disorder, gotong royong and mobile signal under the main estimator}",
     r"\label{tab:A27}", r"\setlength{\tabcolsep}{4pt}", r"\begin{tabular}{p{4.3cm}cccrr}", r"\toprule",
     r" & Placebo & First wave & Second wave & Baseline (\%) & Shaken units \\", r"\midrule"]
for p, title, rows in PANELS:
    L.append(rf"\multicolumn{{6}}{{l}}{{\textit{{Panel {p}. {title}}}}} \\")
    for o, lab in rows:
        est, ci = cells(p, o)
        r0 = R.loc[(p, o, "l=0")]
        base = "" if not np.isfinite(r0.base) else f"{r0.base:.2f}"
        nn = "" if not np.isfinite(r0.N) else f"{int(r0.N):,}"
        L.append(f"{lab} & " + " & ".join(est) + f" & {base} & {nn} \\\\")
        L.append(" & " + " & ".join(ci) + " & & \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Exploratory; the analyses were written to the deviation log before they were run. "
      r"Main estimator of Table~\ref{tab:T7}, column (3) (overlap rule, adjustment for the thirteen 2005 "
      r"characteristics, recentred on the redraws of earthquake dates), applied to each outcome on the unit-waves "
      r"where the mass-fight outcome is observed; percentage points with 95 percent intervals from the 285 "
      r"conditional redraws ($t_{16}$). Panel A: comparison cells province $\times$ the outcome's own report two "
      r"waves before the shock. Panel B: unit-waves where all five outcomes are observed, cells from the mass-fight "
      r"report; the differences are estimated with the same cells and sample, in the observed data and in every "
      r"redraw. Fight between groups of residents: from 2008 the village reports at least one mass fight of that "
      r"type; in 2005 it is the most frequent type, a different definition. Panel C: the item is asked with the same "
      r"wording only in 2018, 2021 and 2024, so only the cohorts of 2021 and 2024 enter and the placebo uses the 2024 "
      r"cohort alone. Panel D: units whose member villages mostly report a strong hand-phone signal in PODES 2005, "
      r"with cells formed within each group; the interval of the difference comes from the redrawn differences. "
      r"Shaken units: first-wave sample.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
out = K.TAB / "tab_A27_adopsi_situs_v4.tex"
out.write_text("\n".join(L) + "\n")
log.info(f"wrote {out}")
log.info("\n".join(L))
