"""
d50_tabel_diagnostik_v4.py  (v2_fable; tables for D32; reads saved outputs only, computes nothing new)
--------------------------
tab_A19_diagnostik_utama_v4.tex : diagnostics on the main estimator (d48)
tab_A20_validasi_snpk_v4.tex     : PODES mass-fight item against SNPK incidents (d49)
Run : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d50_tabel_diagnostik_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d50_tabel_diagnostik_v4")
R = pd.read_csv(K.TAB / "d48_diagnostik_v4.csv")
S = pd.read_csv(K.TAB / "d49_validasi_snpk_v4.csv")


def num(x: float) -> str:
    return "" if pd.isna(x) else (f"$-${abs(x):.2f}" if x < 0 else f"{x:.2f}")


def cell(r) -> str:
    return f"{num(r.b)} [{num(r.lo)}; {num(r.hi)}]"


PANELS = [("a", "A. Remedies for named threats (jackknife, not recentred)"),
          ("b", "B. Falsification outcomes and first stage (jackknife)"),
          ("c", "C. Balanced event study (conditional redraws, recentred)"),
          ("d", "D. Threshold MMI VII (jackknife, not recentred)"),
          ("e", "E. Main estimate with percentile intervals (conditional redraws)"),
          ("f", "F. Disaster aid as outcome, 2011 cohort only (jackknife)")]
L = [r"\begin{sidewaystable}[p]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Diagnostics on the main estimator: remedies, falsification outcomes, balanced event study, threshold "
     r"VII, percentile intervals and aid}", r"\label{tab:A19}",
     r"\begin{tabular}{p{5.6cm}llllrr}", r"\toprule",
     r"Check & $k=-3$ & Placebo ($k=-2$) & $\ell = 0$ & $\ell = 1$ & Shaken ($\ell=0$) & $E^*$ \\", r"\midrule"]
for code, head in PANELS:
    L.append(rf"\multicolumn{{7}}{{l}}{{\textit{{{head}}}}} \\")
    sub = R[R.bagian == code]
    for v in dict.fromkeys(sub.varian):
        g = sub[sub.varian == v].set_index("horizon")
        cells = [cell(g.loc[h]) if h in g.index else "" for h in ("k=-3", "k=-2", "l=0", "l=1")]
        if code == "e" and "ATT" in g.index:
            v = v + f"; average of both waves {cell(g.loc['ATT'])}"
        nsw = int(g.loc["l=0", "N"]) if "l=0" in g.index else ""
        es = "" if "l=0" not in g.index or pd.isna(g.loc["l=0", "E_star"]) else int(g.loc["l=0", "E_star"])
        lab = v.replace(">=", r"$\geq$").replace("<", "$<$").replace("5.0-5.9", "5.0--5.9")
        L.append(f"{lab} & " + " & ".join(cells) + f" & {nsw:,} & {es} \\\\" if nsw != "" else
                 f"{lab} & " + " & ".join(cells) + f" & & {es} \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} Percentage points, 95 percent intervals in brackets. All rows use the main estimator of "
      r"Table~\ref{tab:T7}, column (3): comparison cells province $\times$ mass-fight report two waves before the "
      r"shock, outcome-regression adjustment for thirteen 2005 characteristics, overlap rule (30 comparison units, "
      r"counted after each row's exclusions), 45,980 units. Jackknife: delete-one-earthquake (CV3) with $t_{E^*-1}$, "
      r"centred on the estimate without recentring (recentring moves the main effect estimates by at most 0.06 "
      r"points). Panel A rows are those of Appendix Table~\ref{tab:A12}, applied to the main estimator; the 2011 "
      r"nagari remedy equals the main row because the overlap rule already drops that cell. Panel B: outcome "
      r"replaced by the item named, on the units and waves where the mass-fight outcome is observed. Panel C: cohorts "
      r"restricted so that every horizon shown uses the same cohorts; $t_{16}$ reference as in Table~\ref{tab:T7}. "
      r"Panel D: first exposure at MMI $\geq$ VII on the threshold-VII panel; baseline 3.37 percent. Panel E: "
      r"interval from the 2.5th and 97.5th percentiles of the 285 conditional redraws. Panel F: aid items exist only "
      r"in 2008 and 2011, so only the 2011 cohort contributes. All rows were written to the deviation log before they "
      r"were run (D32) and none replaces the main estimate.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{sidewaystable}"]
(K.TAB / "tab_A19_diagnostik_utama_v4.tex").write_text("\n".join(L) + "\n")

L = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", r"\begin{threeparttable}",
     r"\caption{Mass-fight reports in the village census against conflict incidents recorded by the national violence "
     r"monitoring system (SNPK) in the same subdistrict and recall window}", r"\label{tab:A20}",
     r"\begin{tabular}{lrrrrr}", r"\toprule",
     r"Census wave & Unit-waves & With SNPK incident & Report if incident & Report if none & "
     r"Difference within province $\times$ wave \\", r"\midrule"]
for r in S.itertuples():
    L.append(f"{r.gelombang} & {r.n:,} & {r.n_S1:,} & {r.p_y_S1:.2f} & {r.p_y_S0:.2f} & "
             f"{num(r.beda_dalam_prov_gel)} [{num(r.lo)}; {num(r.hi)}] \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Hazard-zone units in the SNPK provinces whose coverage spans the census recall window; "
      r"SNPK ends in December 2014. Incident: at least one SNPK conflict incident dated in the recall window in a "
      r"subdistrict (kecamatan) of the unit. Reports in percent; difference in percentage points from a regression "
      r"of the census report on the incident indicator with province-by-wave effects, 95 percent interval with "
      r"standard errors clustered by subdistrict. The two sources are compared, not pooled.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A20_validasi_snpk_v4.tex").write_text("\n".join(L) + "\n")
log.info("wrote tab_A19_diagnostik_utama_v4.tex, tab_A20_validasi_snpk_v4.tex")
log.info("# done")
