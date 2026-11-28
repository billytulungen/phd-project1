"""
d74_tabel_gambar_cpt_v4.py  (v2_fable; deviation D42/D42a; reads CSVs only)
--------------------------
Table A29 (conditional parallel trends: estimates under time-invariant covariates), Table A30 (HonestDiD for the
primary conditional estimator) and Figure F17 (event studies of the primary conditional estimator).
Input : 5. output/tables/{d72_cpt_v4.csv, d72b_rekentering_cpt_v4.csv, d72_uji_gabungan_v4.csv,
        d03_honestdid_D42_l0.csv, d03_honestdid_D42_l1.csv, d73_pretrends_cpt_v4.csv}
Output: 5. output/tables/{tab_A29_cpt_v4.tex, tab_A30_honestdid_cpt_v4.tex}, 5. output/figures/fig_F17_cpt_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d74_tabel_gambar_cpt_v4.py"
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d74_tabel_gambar_cpt_v4")
R = pd.read_csv(K.TAB / "d72_cpt_v4.csv")
RC = pd.read_csv(K.TAB / "d72b_rekentering_cpt_v4.csv")
TT = pd.read_csv(K.TAB / "d72_uji_gabungan_v4.csv").set_index("estimator")


def num(x: float) -> str:
    if not np.isfinite(x):
        return "--"
    return f"$-${abs(x):.2f}" if x < -0.005 else f"{abs(x):.2f}" if abs(x) < 0.005 else f"{x:.2f}"


def cell(est: str, e: int):
    s = R[(R.estimator == est) & (R.e == e)]
    if s.empty:
        return "--", ""
    r = s.iloc[0]
    return num(r.b), f"[{num(r.lo)}; {num(r.hi)}]"


def cell_rc(sample: str, e: int):
    s = RC[(RC.sampel == sample) & (RC.e == e)]
    if s.empty:
        return "--", ""
    r = s.iloc[0]
    return num(r.rc), f"[{num(r.lo)}; {num(r.hi)}]"


def pjoint(est: str) -> str:
    return f"{TT.loc[est, 'p']:.2f}" if est in TT.index else "--"


H = (-3, -2, 0, 1)
PANELS = [
    ("A", "Primary conditional estimator", [
        ("dCdH-est|notyet|X", "All cohorts", None),
        ("rc:all", "All cohorts, recentred", None),
        ("dCdH-est|notyet|X|2011-2021", "Cohorts 2011--2021", None),
        ("rc:2011-2021", "Cohorts 2011--2021, recentred", None),
        ("dCdH-est|notyet|X|2014-2021", "Cohorts 2014--2021", None),
        ("rc:2014-2021", "Cohorts 2014--2021, recentred", None)]),
    ("B", "Comparison units", [
        ("dCdH-est|later|X", "Shaken later only", None),
        ("CS-dr|never|X", "Callaway--Sant'Anna DR, never shaken", None),
        ("CS-dr|later|X", "Callaway--Sant'Anna DR, shaken later only", None)]),
    ("C", "Covariates", [
        ("dCdH-est|notyet|none", "Province only", None),
        ("dCdH-est|notyet|XnoY", "Without the 2005 outcome items", None),
        ("CS-dr|notyet|X+F2", "Callaway--Sant'Anna DR, with report two waves before", None),
        ("D22|est", "Main estimator (cells on report two waves before)", None)]),
    ("D", "Estimator, not-yet-shaken units, 2005 characteristics", [
        ("CS-dr|notyet|X", "Callaway--Sant'Anna doubly robust", None),
        ("CS-ipw|notyet|X", "Callaway--Sant'Anna inverse probability weighting", None),
        ("BJS-X|bjs", "Imputation, characteristics $\\times$ wave", None),
        ("SA-X", "Sun--Abraham, characteristics $\\times$ wave", None),
        ("TWFE-X", "Two-way fixed effects, characteristics $\\times$ wave", None),
        ("PPML-est|notyet|prov", "Proportional trends within province", None)]),
]
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\begin{threeparttable}",
     r"\caption{Conditional parallel trends: event-study estimates with characteristics fixed before the shock}",
     r"\label{tab:A29}", r"\setlength{\tabcolsep}{2.2pt}",
     r"\begin{tabular}{p{3.9cm}ccccc}", r"\toprule",
     r" & \multicolumn{2}{c}{Placebo} & First & Second & Joint \\",
     r" & F$-$3 & F$-$2 & wave & wave & pre-test $p$ \\", r"\midrule"]
for p, title, rows in PANELS:
    L.append(rf"\multicolumn{{6}}{{l}}{{\textit{{Panel {p}. {title}}}}} \\")
    for est, lab, _ in rows:
        if est.startswith("rc:"):
            cs = [cell_rc(est[3:], e) for e in H]
            pj, eq = "", ""
        else:
            cs = [cell(est, e) for e in H]
            pj = pjoint(est)
            s = R[(R.estimator == est) & (R.e == -2)]
            eq = "" if s.empty else ("yes" if bool(s.iloc[0].ekuivalen) else "no")
        L.append(f"{lab} & " + " & ".join(c[0] for c in cs) + f" & {pj} \\\\")
        L.append(" & " + " & ".join(c[1] for c in cs) + " & \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Panel A: first-time shaken units against not-yet-shaken units of the same province, "
      r"with the outcome regression on the thirteen 2005 characteristics. Percentage points; every coefficient is a long difference from the wave before first "
      r"shaking (F$-$1), so a positive placebo means that shaken units stood higher than their comparison units "
      r"before the earthquake. Hazard classes 3--4, first shaking at MMI VI or above, the 45,980 units with all "
      r"thirteen 2005 characteristics; shaken units of province-by-cohort cells with fewer than 30 not-yet-shaken "
      r"comparison units are not used as treated units. Comparisons are within province. The 2005 characteristics "
      r"are fixed before the shock for every unit. Intervals: 95 percent, delete-one-earthquake jackknife with "
      r"$t_{16}$; recentred rows: the 285 conditional redraws of earthquake dates. Joint pre-test: Hotelling $F$ "
      r"on all identified placebos with the jackknife covariance. No F$-$2 placebo has a 90 percent interval inside "
      r"$\pm 0.87$ points, the equivalence margin fixed before estimation. Imputation placebos hold "
      r"out waves F$-$1 to F$-k$ jointly and are measured against the imputed untreated level.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A29_cpt_v4.tex").write_text("\n".join(L) + "\n")
log.info("wrote tab_A29_cpt_v4.tex")

# ── HonestDiD table ──────────────────────────────────────────────────────────────────────────────────────────
rows = []
for post in (0, 1):
    f = K.TAB / f"d03_honestdid_D42_l{post}.csv"
    if not f.exists():
        continue
    Hd = pd.read_csv(f)
    Hd = Hd[(Hd.delta == "rm")]
    for hs, lab in (("L1", "2011--2021; F$-$2"), ("L3", "2014--2021; F$-$3, F$-$2")):
        h = Hd[Hd.himpunan == hs]
        if h.empty:
            continue
        orig = h[h.selang_asli == 1]
        cells = []
        for mb in (None, 0.5, 1.0, 1.5, 2.0):
            r = orig.iloc[0] if mb is None else h[(h.selang_asli == 0) & np.isclose(h.mbar, mb)].iloc[0]
            cells.append(f"[{num(r.lb)}; {num(r.ub)}]")
        rows.append((("First" if post == 0 else "Second") + " wave", lab, cells))
HL = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\begin{threeparttable}",
      r"\caption{Sensitivity of the primary conditional estimator to violations of parallel trends}",
      r"\label{tab:A30}", r"\setlength{\tabcolsep}{3pt}", r"\begin{tabular}{llccccc}", r"\toprule",
      r" & & Original & \multicolumn{4}{c}{Relative magnitudes, $\bar M$} \\ \cmidrule(lr){4-7}",
      r"Effect & Cohorts; placebos & interval & 0.5 & 1 & 1.5 & 2 \\", r"\midrule"]
for eff, lab, cells in rows:
    HL.append(f"{eff} & {lab} & " + " & ".join(cells) + r" \\")
HL += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
       r"\item \textit{Notes:} 95 percent intervals in percentage points from \citet{RambachanRoth2023} for the "
       r"primary conditional estimator of Table~\ref{tab:A29}, Panel A, on cohorts for which the placebos and the "
       r"effect come from the same shaken units. $\bar M$ bounds the post-shock violation of parallel trends by "
       r"$\bar M$ times the largest violation between consecutive pre-shock waves. Covariance: delete-one-"
       r"earthquake jackknife, scaled by $(t_{16,0.975}/1.96)^2$, so the intervals are approximations.",
       r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A30_honestdid_cpt_v4.tex").write_text("\n".join(HL) + "\n")
log.info("wrote tab_A30_honestdid_cpt_v4.tex:\n" + "\n".join(HL))

# ── figure ───────────────────────────────────────────────────────────────────────────────────────────────────
S = [("dCdH-est|notyet|X", "s", "#1B3A5C", "All cohorts"),
     ("dCdH-est|notyet|X|2011-2021", "^", "#6b6ecf", "Cohorts 2011-2021"),
     ("dCdH-est|notyet|X|2014-2021", "o", "#b5739d", "Cohorts 2014-2021"),
     ("D22|est", "D", "0.55", "Main estimator (cells on report at wave -2)")]
fig, ax = plt.subplots(figsize=(7.4, 4.4))
off = np.linspace(-0.24, 0.24, len(S))
for (est, m, c, lab), o in zip(S, off):
    s = R[(R.estimator == est) & (R.E >= 3) & (R.e >= -4) & (R.e <= 3)].sort_values("e")
    ax.errorbar(s.e + o, s.b, yerr=[s.b - s.lo, s.hi - s.b], fmt=m, color=c, ms=4.5, capsize=2, lw=1, label=lab)
    ax.plot([-1 + o], [0], m, color=c, ms=4.5, mfc="white")
ax.axhspan(-0.87, 0.87, color="0.92", zorder=0, label="Equivalence margin ($\\pm$0.87)")
ax.axhline(0, color="0.3", lw=0.7)
ax.axvline(-0.5, color="0.6", lw=0.7, ls="--")
XT = list(range(-4, 4))
ax.set_xticks(XT)
ax.set_xticklabels(["$-$1\n(ref.)" if x == -1 else "0" if x == 0 else (f"$-${-x}" if x < 0 else f"+{x}")
                    for x in XT])
ax.set_xlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above)", fontsize=8.5)
ax.set_ylabel("Percentage points")
ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.tight_layout()
out = K.FIG / "fig_F17_cpt_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
