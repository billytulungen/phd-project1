#!/usr/bin/env python3
"""
build_comp_preferred_table.py
Tabel divergensi komposisi tingkat-gempa DI BAWAH counterfactual preferensi.
Dibaca dari dua log:
  2. log/71_composition_preferred_shocklevel_nb2005.log   (Panel A)
  2. log/71b_composition_withinquake_nb2005.log           (Panel B)
Keluaran: 6. paper/tables/tab_comp_preferred_nb2005.tex
Jangan sunting tabelnya; jalankan ulang skrip ini.
"""
import os, re, sys
from pathlib import Path
R = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
A = (R / "2. log/71_composition_preferred_shocklevel_nb2005.log").read_text()
B = (R / "2. log/71b_composition_withinquake_nb2005.log").read_text()

def g(txt, key, cast=float):
    # sebagian baris log memuat dua kunci sekaligus, mis. "A_ci_lo = x  A_ci_hi = y"
    m = re.search(r"\b" + re.escape(key) + r"\s*=\s*(-?[\d.]+)", txt)
    if not m: sys.exit(f"GAGAL: {key} tidak ada")
    return cast(m.group(1))
def coef(txt, key):
    m = re.search(r"AUDIT\s+"+re.escape(key)+r"\s*=\s*(-?[\d.]+)\s*\(\s*(-?[\d.]+)\)\s*p\s*=\s*([\d.]+)", txt)
    if not m: sys.exit(f"GAGAL: {key}")
    return tuple(float(x) for x in m.groups())

L=[]
L.append(r"\setlength{\tabcolsep}{4pt}\footnotesize")
L.append(r"\begin{tabular}{@{}p{0.44\textwidth}cc@{}}")
L.append(r"\toprule")
L.append(r" & Panel A & Panel B \\")
L.append(r" & \small Province$\times$wave & \small Within-earthquake \\")
L.append(r"\midrule")
rows = [
 ("Earthquakes with support", f"{int(g(A,'A_nevents'))}", f"{int(g(B,'B_nevents'))}"),
 ("Earthquakes dropped for lack of support", "2", f"{int(g(B,'B_events_dropped'))}"),
 (r"\addlinespace", None, None),
 ("Treated-village-weighted mean $D_e$", f"${g(A,'A_tvw_mean'):+.4f}$", f"${g(B,'B_tvw_mean'):+.4f}$"),
 ("\\quad bootstrap standard error", f"({g(A,'A_boot_se'):.4f})", f"({g(B,'B_boot_se'):.4f})"),
 ("\\quad bootstrap 95\\% CI",
  f"$[{g(A,'A_ci_lo'):+.4f},\\,{g(A,'A_ci_hi'):+.4f}]$",
  f"$[{g(B,'B_ci_lo'):+.4f},\\,{g(B,'B_ci_hi'):+.4f}]$"),
 ("\\quad leave-one-earthquake-out range",
  f"$[{g(A,'A_loo_min'):+.4f},\\,{g(A,'A_loo_max'):+.4f}]$",
  f"$[{g(B,'B_loo_min'):+.4f},\\,{g(B,'B_loo_max'):+.4f}]$"),
 (r"\addlinespace", None, None),
 ("Equal-event mean $D_e$", f"${g(A,'A_eq_mean'):+.4f}$", f"${g(B,'B_eq_mean'):+.4f}$"),
 ("\\quad two-sided $p$", f"{g(A,'A_eq_p'):.2f}", f"{g(B,'B_eq_p'):.2f}"),
 ("\\quad events with $D_e>0$", f"{int(g(A,'A_positive'))} of {int(g(A,'A_nevents'))}",
                                 f"{int(g(B,'B_positive'))} of {int(g(B,'B_nevents'))}"),
]
for lab, a, b in rows:
    if a is None: L.append(r"\addlinespace"); continue
    L.append(rf"{lab} & {a} & {b} \\")
bp, bs, bpv = coef(B, "B_pooled")
ep, es, epv = coef(B, "B_pooled_eqcluster")
L.append(r"\addlinespace")
L.append(rf"Pooled over all stacks, village-clustered & --- & ${bp:+.4f}$ ({bs:.4f}), $p={bpv:.2f}$ \\")
L.append(rf"\quad earthquake-clustered & --- & ${ep:+.4f}$ ({es:.4f}), $p={epv:.2f}$ \\")
L.append(r"\bottomrule")
L.append(r"\multicolumn{3}{p{0.95\textwidth}}{\footnotesize " + (
 "The paper's headline composition result estimates the divergence "
 "$D_e = ATT^{\\text{theft}}_e - ATT^{\\text{warga}}_e$ earthquake by earthquake under village and "
 "wave fixed effects, and obtains $+0.076$ with a bootstrap standard error of $0.033$. This table "
 "imposes the counterfactual the paper prefers elsewhere. Panel A repeats the event-by-event "
 "estimation with province-by-wave rather than wave fixed effects; because the median earthquake "
 "reaches only one or two provinces, the fixed effects absorb most of the within-event variation and "
 "two earthquakes lose support entirely. Panel B avoids that problem by comparing, within the same "
 "earthquake, villages shaken at MMI$\\geq$VI against villages that felt the same shock at MMI in "
 "$[4,6)$, with the differenced outcome (theft minus \\emph{warga}) as the dependent variable, so "
 "province-specific trajectories difference out by construction; earthquakes with fewer than twenty "
 "treated or twenty felt-control villages are dropped. The divergence stays positive in sign in "
 "every column and under both weightings. The treated-village-weighted intervals contain zero in both "
    "panels. Within earthquake the equal-event mean and the village-clustered pooled estimate do reach "
    "conventional significance, but the earthquake is the unit of assignment, and clustering there "
    "returns $p=0.47$. We therefore report this as a limit on "
 "the composition result, not as support for it.") + r"}\\")
L.append(r"\end{tabular}")
dst = R / "6. paper/tables/tab_comp_preferred_nb2005.tex"
dst.write_text("% Auto-generated oleh build_comp_preferred_table.py dari log 71 dan 71b.\n"
               "% Jangan diedit tangan.\n" + "\n".join(L) + "\n")
print(f"  ditulis: {dst}")
print(f"    A: tvw {g(A,'A_tvw_mean'):+.4f} CI [{g(A,'A_ci_lo'):+.4f},{g(A,'A_ci_hi'):+.4f}]  eq p {g(A,'A_eq_p'):.2f}")
print(f"    B: tvw {g(B,'B_tvw_mean'):+.4f} CI [{g(B,'B_ci_lo'):+.4f},{g(B,'B_ci_hi'):+.4f}]  eq p {g(B,'B_eq_p'):.2f}")
print(f"    B pooled: {bp:+.4f} ({bs:.4f}) p={bpv:.2f}")
