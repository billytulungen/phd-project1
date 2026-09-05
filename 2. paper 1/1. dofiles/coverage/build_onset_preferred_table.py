#!/usr/bin/env python3
"""
build_onset_preferred_table.py
Onset di bawah counterfactual preferensi, pasangan simetris dari
tab_comp_preferred. Dibaca dari 2. log/72_onset_preferred_nb2005.log.
Keluaran: 6. paper/tables/tab_onset_preferred_nb2005.tex
"""
import os, re, sys
from pathlib import Path
R = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
L = (R / "2. log/72_onset_preferred_nb2005.log").read_text()

def c(key):
    m = re.search(r"\b" + re.escape(key) + r"\s*=\s*(-?[\d.]+)\s*\(\s*(-?[\d.]+)\)\s*p\s*=\s*([\d.]+)\s*(?:N|klaster)\s*=\s*(\d+)", L)
    if not m: sys.exit(f"GAGAL: {key}")
    return float(m.group(1)), float(m.group(2)), float(m.group(3)), int(m.group(4))
def g(key):
    m = re.search(r"\b" + re.escape(key) + r"\s*=\s*(-?[\d.]+)", L)
    if not m: sys.exit(f"GAGAL: {key}")
    return m.group(1)

def stars(p):
    return "^{***}" if p < .01 else "^{**}" if p < .05 else "^{*}" if p < .10 else ""

rows = [
 ("Matched within-earthquake design (baseline)", c("O_base"), "villages"),
 ("\\quad adding province$\\times$wave effects", c("O_provwave"), "villages"),
 ("\\quad\\quad earthquake-clustered", c("O_provwave_eqcl"), "earthquakes"),
 ("Matching restricted to the same province", c("O_withinprov"), "villages"),
 ("\\quad earthquake-clustered", c("O_withinprov_eqcl"), "earthquakes"),
]
out=[r"\setlength{\tabcolsep}{4pt}\footnotesize",
     r"\begin{tabular}{@{}p{0.44\textwidth}ccc@{}}", r"\toprule",
     r" & Estimate & (SE) & $p$ \\", r"\midrule"]
for lab,(b,s,p,n),unit in rows:
    out.append(rf"{lab} & ${b:+.4f}{stars(p)}$ & $({s:.4f})$ & {p:.3f} \\")
out.append(r"\addlinespace")
out.append(rf"Observations, baseline and province$\times$wave & \multicolumn{{3}}{{l}}{{{c('O_base')[3]:,}}} \\")
out.append(rf"Observations, same-province matching & \multicolumn{{3}}{{l}}{{{c('O_withinprov')[3]:,} across {g('O_withinprov_events')} earthquakes}} \\")
out.append(r"\bottomrule")
out.append(r"\multicolumn{4}{p{0.95\textwidth}}{\footnotesize " + (
 "The onset estimate is the effect of first exposure at MMI$\\geq$VI on the probability that a "
 "village with no prior communal-conflict episode reports one, against villages that felt the same "
 "earthquake at sub-damaging intensity. The design is already within-earthquake, so province-specific "
 "trajectories are largely differenced out by construction; this table asks what remains when they "
 "are removed explicitly. Adding province-by-wave effects on top of the stack-by-village and "
 "stack-by-wave effects the design already carries absorbs much of the remaining identifying "
 "variation and the estimate weakens. Restricting the matched cells so that treated and comparison "
 "villages share a province is the more informative test of the same concern, and it leaves the "
 "estimate essentially unchanged, including when the earthquake rather than the village is the "
 "cluster. Standard errors are clustered at the village level except where stated. "
 "$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.") + r"}\\")
out.append(r"\end{tabular}")
dst = R / "6. paper/tables/tab_onset_preferred_nb2005.tex"
dst.write_text("% Auto-generated oleh build_onset_preferred_table.py dari log 72.\n% Jangan diedit tangan.\n" + "\n".join(out) + "\n")
print(f"  ditulis: {dst}")
for lab,(b,s,p,n),_ in rows: print(f"    {lab[:44]:<46} {b:+.5f} ({s:.5f}) p={p:.4f}")
