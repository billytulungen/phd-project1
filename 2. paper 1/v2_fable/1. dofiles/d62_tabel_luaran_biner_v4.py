"""
d62_tabel_luaran_biner_v4.py  (v2_fable; table for deviation D37; reads CSVs only)
----------------------------
Table A26: the main estimator with the outcome of D22 (share of member villages reporting a mass fight in a
multi-village unit) and with two purely binary outcomes (any member village reports; single-village units only).
Input : 5. output/tables/{d61_luaran_biner_v4.csv, d38_gabungan_v4.csv}
Output: 5. output/tables/tab_A26_luaran_biner_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d62_tabel_luaran_biner_v4.py"
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d62_tabel_luaran_biner_v4")
R = pd.read_csv(K.TAB / "d61_luaran_biner_v4.csv").set_index(["varian", "horizon"])
M = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M = M[M.aturan_overlap == 30].set_index("horizon")
HOR = ["k=-2", "l=0", "l=1", "ATT"]


def num(x: float) -> str:
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"




T43 = pd.read_csv(K.TAB / "d43_tren_paralel_v4.csv").set_index(["kolom", "horizon"])
rows = [("(1) Share of member villages reporting (main estimate)",
         [(M.loc[h, "rc_bersyarat"], M.loc[h, "lo_bersyarat"], M.loc[h, "hi_bersyarat"]) for h in HOR],
         100 * float(T43.loc[("R2", "l=0"), "dasar"]) if T43.loc[("R2", "l=0"), "dasar"] < 1
         else float(T43.loc[("R2", "l=0"), "dasar"]), int(M.loc["l=0", "N"]))]
for v, lab in (("any", "(2) Any member village reports"), ("single", "(3) Units that are one village in every wave")):
    rows.append((lab, [(R.loc[(v, h), "rc"], R.loc[(v, h), "lo"], R.loc[(v, h), "hi"]) for h in HOR],
                 float(R.loc[(v, "l=0"), "base"]), int(R.loc[(v, "l=0"), "N"])))
assert round(M.loc["l=0", "rc_bersyarat"], 2) == 0.04 and int(M.loc["l=0", "N"]) == 2419
L = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", r"\begin{threeparttable}",
     r"\caption{Main estimator with a binary outcome: whether a mass fight is reported}", r"\label{tab:A26}",
     r"\setlength{\tabcolsep}{4pt}", r"\begin{tabular}{p{4.1cm}cccccc}", r"\toprule",
     r"Outcome of a unit & Placebo & First wave & Second wave & Average & Baseline (\%) & Shaken units \\",
     r"\midrule"]
for lab, cells, base, n in rows:
    L.append(f"{lab} & " + " & ".join(num(b) for b, _, _ in cells) + f" & {base:.2f} & {n:,} \\\\")
    L.append(" & " + " & ".join(f"[{num(lo)}; {num(hi)}]" for _, lo, hi in cells) + " & & \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Main estimator of Table~\ref{tab:T7}, column (3): comparison cells province $\times$ "
      r"outcome two waves before the shock (computed from the outcome of each row), overlap rule, adjustment for the "
      r"thirteen 2005 characteristics, recentred on the redraws of earthquake dates; percentage points with 95 "
      r"percent intervals from the 285 conditional redraws ($t_{16}$). A unit is a group of villages that can be "
      r"traced through splits and mergers; most are one village. Row (1): for a unit of several villages, the share "
      r"of member villages whose head reports a mass fight (the outcome of the pre-analysis plan). Row (2): 1 if the "
      r"head of any member village reports a mass fight, 0 otherwise; as in row (1), the outcome is missing unless "
      r"every member village answered. Row (3): only units that consist of one village in every wave (5,810 of "
      r"46,882 units are dropped), so the outcome is the yes-or-no answer of one village head. Baseline: reporting "
      r"rate of the shaken units in the wave before first shaking, first-wave sample.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
out = K.TAB / "tab_A26_luaran_biner_v4.tex"
out.write_text("\n".join(L) + "\n")
log.info(f"wrote {out}")
log.info("\n".join(L))
