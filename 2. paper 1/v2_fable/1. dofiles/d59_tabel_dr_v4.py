"""
d59_tabel_dr_v4.py  (v2_fable; table for deviation D36, logged in log_deviasi_v3.md 2026-11-16 05:33 before d58)
------------------
Table A25: doubly robust version of the main estimator (d58). Panel A: recentred estimates and t16 intervals from the
conditional redraws for the outcome-regression estimator (main, = D22), inverse probability weighting and the doubly
robust estimator; CV3 interval of the DR estimate. Panel B: balance of the 13 2005 covariates in the first-wave sample
before and after weighting, observed gap and imbalance against the redraws, RI p. Reads CSVs only.
Input : 5. output/tables/{d58_dr_v4.csv, d58_keseimbangan_dr_v4.csv}
Output: 5. output/tables/tab_A25_doubly_robust_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d59_tabel_dr_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d59_tabel_dr_v4")
R = pd.read_csv(K.TAB / "d58_dr_v4.csv").set_index(["estimator", "horizon"])
B = pd.read_csv(K.TAB / "d58_keseimbangan_dr_v4.csv")
JOINT = "gabungan (jumlah z^2)"
LAB = [("conf_any", "Mass fight reported"), ("crime_theft", "Theft reported"),
       ("crime_assault", "Assault reported"), ("multi_ethnic", "Multi-ethnic"), ("coastal", "Borders the sea"),
       ("agri_main", "Agriculture main income"), ("st_kel", "Urban ward (kelurahan)"),
       ("urban", "Urban classification"), ("fac_pusk", "Health centre"), ("fac_market", "Market"),
       ("fac_sd_n", "Primary schools (number)"), ("log_pop", "Log population"), ("n_vil", "Member villages")]
HOR = [("k=-2", "Placebo"), ("l=0", "First wave"),
       ("l=1", "Second wave"), ("ATT", "Average of both waves")]


def num(x: float) -> str:
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"


def ci(lo: float, hi: float) -> str:
    return f"[{num(lo)}; {num(hi)}]".replace("$-$", "$-$")


def pv(p: float, n: int) -> str:
    return f"$<${1 / n:.3f}" if p == 0 else f"{p:.3f}"


nd = int(R.tarikan.iloc[0])
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Doubly robust version of the main estimator: estimates and balance of 2005 village characteristics "
     r"after reweighting comparison villages}", r"\label{tab:A25}",
     r"\begin{tabular}{lcccccc}", r"\toprule",
     r"\multicolumn{7}{l}{\textit{Panel A. Recentred estimates, percentage points}} \\",
     r" & \multicolumn{2}{c}{(1) Outcome regression} & \multicolumn{2}{c}{(2) Inverse probability}"
     r" & \multicolumn{2}{c}{(3) Doubly robust} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}",
     r" & Estimate & 95\% CI & Estimate & 95\% CI & Estimate & 95\% CI \\", r"\midrule"]
for h, lab in HOR:
    cells = []
    for e in ("or", "ipw", "dr"):
        r = R.loc[(e, h)]
        cells += [num(r.rc), ci(r.lo, r.hi)]
    L.append(f"{lab} & " + " & ".join(cells) + r" \\")
d0 = R.loc[("dr", "l=0")]
L += [f"First wave, jackknife CI & & & & & & {ci(d0.lo_cv3, d0.hi_cv3)} \\\\",
      f"Shaken villages (first wave / placebo) & \\multicolumn{{6}}{{c}}{{{int(R.loc[('dr', 'l=0'), 'N']):,} / "
      f"{int(R.loc[('dr', 'k=-2'), 'N']):,}}} \\\\",
      r"\midrule",
      r"\multicolumn{7}{l}{\textit{Panel B. Balance in the first-wave sample, standard deviations of the characteristic}} \\",
      r" & \multicolumn{3}{c}{Before weighting} & \multicolumn{3}{c}{After weighting} \\",
      r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
      r"Variable (2005) & Gap & Imbalance & $p$ & Gap & Imbalance & $p$ \\", r"\midrule"]
Bu = B[B.bobot == "sebelum_bobot"].set_index("kovariat")
Bw = B[B.bobot == "sesudah_bobot"].set_index("kovariat")
for k, lab in LAB:
    u, w = Bu.loc[k], Bw.loc[k]
    L.append(f"{lab} & {num(u.teramati)} & {num(u.teramati - u.rata_tarikan)} & {pv(u.p_ri, nd)} & "
             f"{num(w.teramati)} & {num(w.teramati - w.rata_tarikan)} & {pv(w.p_ri, nd)} \\\\")
L += [f"Joint test, $\\sum z^2$ & {Bu.loc[JOINT, 'teramati']:.1f} & & {pv(Bu.loc[JOINT, 'p_ri'], nd)} & "
      f"{Bw.loc[JOINT, 'teramati']:.1f} & & {pv(Bw.loc[JOINT, 'p_ri'], nd)} \\\\",
      r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Units in hazard classes 3--4 with all thirteen 2005 characteristics (45,980), comparison "
      r"cells province $\times$ mass-fight report two waves before the shock, overlap rule. Column (1) is the main "
      r"estimator of Table~\ref{tab:T7}, column (3). Placebo: change from two waves to one wave before the shock. Column (2), inverse probability weighting, weights each comparison village by the odds "
      r"$\hat p/(1-\hat p)$ of a logit of being shaken on cell indicators and the thirteen characteristics, fitted "
      r"by cohort and horizon; weights are normalized within each cell to its number of shaken villages, and "
      r"comparison villages with $\hat p \geq 0.995$ receive weight zero. Column (3) applies these weights to the "
      r"residuals of the outcome regression of column (1) \citep{SantAnnaZhao2020}. Jackknife CI: the doubly robust estimate without recentring, leaving out one earthquake at a time ($t_{16}$). Estimates are recentred on the "
      f"{nd} redraws of earthquake dates whose number of shaken villages lies within 25 percent of the observed one; "
      r"intervals are the recentred estimate $\pm\, t_{0.975,16}$ times the standard deviation over these redraws. "
      r"Panel B: Gap, mean of the characteristic among shaken villages minus the (weighted) mean among comparison "
      r"villages of their cell and cohort, weighted by shaken villages per cell; Imbalance, gap minus its mean over "
      r"the redraws; $p$, share of redraws at least as far from their mean; joint test as in "
      r"Table~\ref{tab:A24}. The before-weighting columns repeat column (2) of Table~\ref{tab:A24}.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
out = K.TAB / "tab_A25_doubly_robust_v4.tex"
out.write_text("\n".join(L) + "\n")
log.info(f"wrote {out}")
log.info("\n".join(L))
