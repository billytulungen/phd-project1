"""
d57_tabel_keseimbangan_v4.py  (v2_fable; table for the randomization balance of D18(b) and D25(a); logged in
log_deviasi_v3.md 2026-11-16 06:40 before this code; reads existing CSVs only, computes nothing new)
-----------------------------
Balance of the 13 2005 covariates against the redrawn earthquake dates (Borusyak and Hull 2023), in two
comparisons: (1) within province, slope of x on recentred exposure (d34b, all 1,000 draws); (2) inside the comparison
cells of the main estimator, province x outcome status at F-2, overlap 30 (d41, draws conditional on +-25% of the
observed switchers). Columns: observed statistic, mean over draws, recentred imbalance (observed minus mean), RI p.
Input : 5. output/tables/{d34b_keseimbangan_acak_v4.csv, d41_keseimbangan_kolom2_v4.csv}
Output: 5. output/tables/tab_A24_keseimbangan_acak_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d57_tabel_keseimbangan_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d57_tabel_keseimbangan_v4")
A = pd.read_csv(K.TAB / "d34b_keseimbangan_acak_v4.csv").set_index("kovariat")
B = pd.read_csv(K.TAB / "d41_keseimbangan_kolom2_v4.csv")
B = B[B.ri == "bersyarat"].set_index("kovariat")
JOINT = "gabungan (jumlah z^2)"
LAB = [("conf_any", "Mass fight reported"), ("crime_theft", "Theft reported"),
       ("crime_assault", "Assault reported"), ("multi_ethnic", "Multi-ethnic"), ("coastal", "Borders the sea"),
       ("agri_main", "Agriculture main income source"), ("st_kel", "Urban ward (kelurahan)"),
       ("urban", "Urban classification"), ("fac_pusk", "Health centre"), ("fac_market", "Market"),
       ("fac_sd_n", "Primary schools (number)"), ("log_pop", "Log population"), ("n_vil", "Member villages")]
assert set(k for k, _ in LAB) | {JOINT} == set(A.index) == set(B.index)


def num(x: float) -> str:
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"


def pv(p: float, n: int) -> str:
    """RI p-value; a p of zero is shown as below one over the number of redraws."""
    return f"$<${1 / n:.3f}" if p == 0 else f"{p:.3f}"


L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Balance of 2005 village characteristics against redrawn earthquake dates: villages actually shaken "
     r"and villages that earthquakes at other dates would have shaken}", r"\label{tab:A24}",
     r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
     r" & \multicolumn{4}{c}{(1) Within province} & \multicolumn{4}{c}{(2) Within comparison cells of the main estimator} \\",
     r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
     r"Variable (2005) & Observed & Redraws & Imbalance & $p$ & Observed & Redraws & Imbalance & $p$ \\", r"\midrule"]
for k, lab in LAB:
    a, b = A.loc[k], B.loc[k]
    L.append(f"{lab} & {num(a.teramati)} & {num(a.rata_tarikan)} & {num(a.teramati - a.rata_tarikan)} & {pv(a.p_ri, 1000)}"
             f" & {num(b.teramati)} & {num(b.rata_tarikan)} & {num(b.teramati - b.rata_tarikan)} & {pv(b.p_ri, 285)} \\\\")
L += [r"\midrule",
      f"Joint test, $\\sum z^2$ & {A.loc[JOINT, 'teramati']:.1f} & & & {pv(A.loc[JOINT, 'p_ri'], 1000)}"
      f" & {B.loc[JOINT, 'teramati']:.1f} & & & {pv(B.loc[JOINT, 'p_ri'], 285)} \\\\",
      r"Number of redraws & \multicolumn{4}{c}{1,000} & \multicolumn{4}{c}{285 (switchers within $\pm$25\% of observed)} \\",
      r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Units in hazard classes 3--4. All statistics are in standard deviations of the "
      r"characteristic. Redraws: the 1,000 redraws of earthquake dates of Section~\ref{sec:handling}, which keep each "
      r"earthquake's footprint and move its date; each redraw is evaluated on its own assignment. Column (1): "
      r"within-province slope of the characteristic on recentred exposure, $\mathbf 1[G_i > 0] - \mu_i$, on the "
      r"37,296 units that are not excluded for an earthquake close to an enumeration. Column (2): mean of the "
      r"characteristic among shaken villages minus that among the comparison villages of their cell (province "
      r"$\times$ mass-fight report two waves before the shock) and cohort, weighted by shaken villages per cell, in "
      r"the first-wave sample of the main estimator (overlap rule, 45,980 units with all characteristics). "
      r"Imbalance: observed minus mean over redraws. $p$: share of redraws whose absolute deviation from the redraw "
      r"mean is at least the observed one. Joint test: sum over the thirteen characteristics of the squared "
      r"standardized deviations, compared with the same sum in each redraw. The main estimator adjusts for all "
      r"thirteen characteristics.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
out = K.TAB / "tab_A24_keseimbangan_acak_v4.tex"
out.write_text("\n".join(L) + "\n")
log.info(f"wrote {out}")
log.info("\n".join(L))
