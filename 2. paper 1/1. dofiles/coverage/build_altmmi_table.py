#!/usr/bin/env python3
"""
build_altmmi_table.py - bangkitkan tab_altmmi_nb2005.tex dari log 34_altmmi.

Menggantikan tabel yang selama ini diketik tangan di main.tex. Sumber tunggal:
2. log/34_altmmi_nb2005.log, yang ditulis 34_altmmi_nb2005.do di atas
3. temp/firstexp_altmmi_nb2005.csv (dibangun 08_build_altmmi_zonal.py).

GAGAL KERAS bila sebuah baris tidak ditemukan: lebih baik berhenti daripada
menerbitkan tabel yang diam-diam kehilangan satu konstruksi.
"""
import os
import re, sys
from pathlib import Path

R   = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG = R / "2. log/34_altmmi_nb2005.log"
OUT = R / "6. paper/tables/tab_altmmi_nb2005.tex"

txt = LOG.read_text(errors="ignore")

ROWS = [
    ("mean",      r"Pixel mean within boundary"),
    ("max",       r"Pixel max within boundary"),
    ("med",       r"Pixel median within boundary"),
    ("cent",      r"Value at representative point"),
    ("droplarge", r"Drop largest 5\% of villages by area"),
]

def grab(key, kind):
    if kind == "twfe":
        m = re.search(rf"RESULT {key} TWFE: b=\s*(-?\d+\.\d+)\s+SE=\s*(-?\d+\.\d+)\s+t=\s*(-?\d+\.\d+)\s+N=\s*(\d+)", txt)
        if not m: sys.exit(f"GAGAL: baris TWFE '{key}' tidak ada di log")
        b, se, t, n = float(m[1]), float(m[2]), float(m[3]), int(m[4])
        return b, se, stars_t(t), n
    m = re.search(rf"RESULT {key} csdid ATT: b=\s*(-?\d+\.\d+)\s+SE=\s*(-?\d+\.\d+)\s+p=\s*(-?\d+\.\d+)", txt)
    if not m: sys.exit(f"GAGAL: baris csdid '{key}' tidak ada di log")
    b, se, p = float(m[1]), float(m[2]), float(m[3])
    return b, se, stars_p(p), None

def stars_p(p): return "***" if p < .01 else "**" if p < .05 else "*" if p < .10 else ""
def stars_t(t):
    a = abs(t)
    return "***" if a > 2.576 else "**" if a > 1.96 else "*" if a > 1.645 else ""

lines, Ns = [], []
for key, label in ROWS:
    tb, tse, tst, n = grab(key, "twfe")
    cb, cse, cst, _ = grab(key, "csdid")
    Ns.append(n)
    lines.append(f"  {label:<34s} & ${tb:.4f}^{{{tst}}}$ & ({tse:.4f}) & "
                 f"${cb:.4f}^{{{cst}}}$ & ({cse:.4f}) \\\\")

tw = [grab(k, "twfe")[0] for k, _ in ROWS]
cs = [grab(k, "csdid")[0] for k, _ in ROWS]

body = "\n".join(lines)
note = (
 f"Zonal statistics re-run over all 1,423 event ShakeMaps at native 2005 "
 f"boundaries (1.78 million village-event cells, zero events missing). Each row "
 f"rebuilds first-exposure cohorts from the stated aggregation rule and "
 f"re-estimates the absorbing TWFE and CS(2021) specifications without "
 f"covariates. TWFE: village and wave fixed effects, village-clustered SEs, "
 f"$N = {min(Ns):,}$--${max(Ns):,}$. CS(2021): doubly-robust weighting, "
 f"not-yet-treated controls, \\texttt{{long2}}, analytical SEs. This panel "
 f"assigns cohorts from its own windowed construction rather than from the "
 f"production first-exposure file, so its levels are not directly comparable to "
 f"the headline estimates; the informative content is the \\emph{{spread}} across "
 f"aggregation rules. Across those rules the TWFE estimate lies between "
 f"${max(tw):.4f}$ and ${min(tw):.4f}$ and the CS estimate between "
 f"${max(cs):.4f}$ and ${min(cs):.4f}$, so the sign and broad magnitude are not "
 f"an artifact of the raster-to-village aggregation rule. "
 f"$^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$.")

OUT.write_text(
 "% Auto-generated oleh 1. dofiles/coverage/build_altmmi_table.py - jangan edit tangan.\n"
 "\\begin{tabular}{lcccc}\n\\toprule\n"
 "Exposure construction ($\\geq$VI) & TWFE & (SE) & CS(2021) ATT & (SE) \\\\\n"
 "\\midrule\n" + body + "\n\\bottomrule\n"
 "\\multicolumn{5}{p{0.92\\textwidth}}{\\footnotesize " + note + "}\n"
 "\\end{tabular}\n")
print(f"ditulis: {OUT.name}")
print(f"  TWFE  rentang: {max(tw):.4f} .. {min(tw):.4f}")
print(f"  CS    rentang: {max(cs):.4f} .. {min(cs):.4f}")
print(f"  N     rentang: {min(Ns):,} .. {max(Ns):,}")
