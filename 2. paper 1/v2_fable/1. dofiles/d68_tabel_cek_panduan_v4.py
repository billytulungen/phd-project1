"""
d68_tabel_cek_panduan_v4.py  (v2_fable; table for deviation D39; reads CSVs only)
---------------------------
Table A28: the main estimator against the design guide of de Chaisemartin and D'Haultfoeuille: no censoring at a
second shaking; units shaken at MMI >= VI before April 2001 dropped.
Input : 5. output/tables/{d67_cek_panduan_did_v4.csv, d38_gabungan_v4.csv}
Output: 5. output/tables/tab_A28_cek_panduan_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d68_tabel_cek_panduan_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d68_tabel_cek_panduan_v4")
R = pd.read_csv(K.TAB / "d67_cek_panduan_did_v4.csv").set_index(["varian", "horizon"])
M = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M = M[M.aturan_overlap == 30].set_index("horizon")
HOR = ["k=-2", "l=0", "l=1", "ATT"]


def num(x: float) -> str:
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"


rows = [("(1) Main estimate: censored at a second shaking",
         [(M.loc[h, "rc_bersyarat"], M.loc[h, "lo_bersyarat"], M.loc[h, "hi_bersyarat"]) for h in HOR],
         int(M.loc["l=0", "N"]), int(M.loc["l=1", "N"]))]
for v, lab in (("nocens", "(2) No censoring at a second shaking"),
               ("nopre01", "(3) Units shaken at VI or above before April 2001 dropped")):
    rows.append((lab, [(R.loc[(v, h), "rc"], R.loc[(v, h), "lo"], R.loc[(v, h), "hi"]) for h in HOR],
                 int(R.loc[(v, "l=0"), "N"]), int(R.loc[(v, "l=1"), "N"])))
assert round(M.loc["l=0", "rc_bersyarat"], 2) == 0.04
L = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", r"\begin{threeparttable}",
     r"\caption{Main estimator in the standard form of a staggered first-switch design}", r"\label{tab:A28}",
     r"\setlength{\tabcolsep}{3pt}", r"\begin{tabular}{p{3.8cm}cccccc}", r"\toprule",
     r" & Placebo & First wave & Second wave & Average & \multicolumn{2}{c}{Shaken units} \\",
     r"\cmidrule(lr){6-7}", r" & & & & & First wave & Second wave \\", r"\midrule"]
for lab, cells, n0, n1 in rows:
    L.append(f"{lab} & " + " & ".join(num(b) for b, _, _ in cells) + f" & {n0:,} & {n1:,} \\\\")
    L.append(" & " + " & ".join(f"[{num(lo)}; {num(hi)}]" for _, lo, hi in cells) + " & & \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Main estimator of Table~\ref{tab:T7}, column (3), recentred on the redraws of "
      r"earthquake dates; percentage points with 95 percent intervals from the 285 conditional redraws ($t_{16}$). "
      r"Shaking at VI or above between two waves is a binary treatment that switches on and off at staggered dates; "
      r"the estimator compares first-time switchers with not-yet-switchers that share the same initial status. Row "
      r"(2): shaken units stay in the panel after a second shaking, so that the effect at each horizon includes any "
      r"later shaking, as in the default of \texttt{did\_multiplegt\_dyn}. Row (3): the 3,002 units of the hazard "
      r"zones shaken at MMI VI or above between 1990 and March 2001, before the window that the main sample "
      r"excludes, are dropped in the observed data and in every redraw. Written to the deviation log before they "
      r"were run.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
out = K.TAB / "tab_A28_cek_panduan_v4.tex"
out.write_text("\n".join(L) + "\n")
log.info(f"wrote {out}")
log.info("\n".join(L))
