"""
d16_tabel_naskah_paparan_v3.py  (v2_fable, D3-D5, exploratory; manuscript table)
------------------------------
Writes Appendix Table A10 of the v4 manuscript (alternative exposure definitions and comparison groups) from the CSV
outputs of d12 (Stata-based, D3) and d14 (grid, D4-D5), the grid counts are printed for the text.
Output: 5. output/tables/tab_A10_paparan_v3.tex
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

S = pd.read_csv(K.TAB / "d12_ringkasan_paparan_v3.csv")
G = pd.read_csv(K.TAB / "d14_gabungan_v3.csv", keep_default_na=False, na_values=[""])


def n(x, d=2):
    if x is None or not np.isfinite(x):
        return "--"
    return f"{x:.{d}f}".replace("-", "$-$")


def ci(lo, hi):
    return f"[{n(lo)}; {n(hi)}]"


def s(desain, spek, hz):
    x = S[(S.desain == desain) & (S.spek == spek) & (S.horizon == hz)]
    return x.iloc[0]


rows_a = []
ep = s("ep", "bobot sama per episode", "l=0"); epl = s("ep", "bobot sama per episode", "EP lead 1 (= plasebo dCdH mundur)")
rows_a.append(f"Episodic (equation~(\\ref{{eq:tau}})) & stacked first differences & {n(ep.b_pp)} & {ci(ep.ci_lo_cv3, ep.ci_hi_cv3)} & "
              f"{n(epl.b_pp)} \\\\")
lab = {"fe": "First exposure", "ab": "Absorbing", "na": "Non-absorbing"}
for d in ("fe", "ab", "na"):
    r = s(d, "dCdH prov", "l=0"); p = s(d, "dCdH prov", "plasebo dCdH mundur 1")
    if d == "na":
        rows_a.append(f"{lab[d]} & dCdH, same province & {n(r.b_pp)} & as absorbing$^a$ & {n(p.b_pp)} \\\\")
    else:
        rows_a.append(f"{lab[d]} & dCdH, same province & {n(r.b_pp)} & {ci(r.ci_lo_cv3, r.ci_hi_cv3)} & {n(p.b_pp)} \\\\")
for d in ("fe", "ab"):
    r = s(d, "dCdH nasional", "l=0"); p = s(d, "dCdH nasional", "plasebo dCdH mundur 1")
    rows_a.append(f"{lab[d]} & dCdH = CS, all Indonesia & {n(r.b_pp)} & cluster$^b$ {ci(r.ci_lo_klaster, r.ci_hi_klaster)} & "
                  f"{n(p.b_pp)} ({n(p.se_klaster_pp)})$^b$ \\\\")
for d in ("fe", "ab"):
    for sp, nm in (("BJS unit+wave", "BJS, unit and wave"), ("BJS unit+prov x wave", "BJS, unit and prov.$\\times$wave")):
        r = s(d, sp, "l=0")
        rows_a.append(f"{lab[d]} & {nm} & {n(r.b_pp)} & cluster$^b$ {ci(r.ci_lo_klaster, r.ci_hi_klaster)} & -- \\\\")

cname = {"provinsi": "Same province", "nasional": "All Indonesia", "C3 kabupaten": "Same district",
         "C4 provinsi x konflik 2005": "Province $\\times$ conflict in 2005",
         "C5 provinsi x luaran F-1": "Province $\\times$ outcome, last pre-wave",
         "C6 hanya yang suatu saat diperlakukan": "Eventually shaken units only",
         "C7 jejak gempa (MMI >= IV)": "Units ever felt at MMI $\\geq$ IV",
         "C8 provinsi x KRB tinggi": "Province $\\times$ high-hazard zone",
         "C9 provinsi x pesisir x perkotaan": "Province $\\times$ coastal $\\times$ urban",
         "C10 dalam 50 km dari satuan diperlakukan": "Within 50 km of a shaken unit"}
B = G[(G.definisi == "AB") & (G.ambang == "VII") & (G.horizon == 0)]
rows_b = []
for r in B.itertuples():
    rows_b.append(f"{cname[r.pembanding]} & {n(r.efek_pp)} & {ci(r.ci_lo, r.ci_hi)} & {n(r.p_efek)} & {n(r.plasebo1_pp)} & "
                  f"{n(r.p_pratren)} & {n(r.mde_pratren_pp, 1)} & {int(r.n_switcher)} \\\\")

m = int(G.p_efek.notna().sum())
num = dict(sel=len(G), selest=m, pfive=int((G.p_efek < 0.05).sum()), expect=int(round(0.05 * m)),
           bh=int((G.p_bh < 0.10).sum()), power=int(G.lolos_ii_daya.sum()), all=int(G.bukti_kausal.sum()))
tex = r"""\begin{table}[htbp]
\centering
\scriptsize
\setlength{\tabcolsep}{2.5pt}
\begin{threeparttable}
\caption{Alternative exposure definitions and comparison groups (exploratory): effect of damaging shaking on mass-fight reporting at the first wave that sees the earthquake}
\label{tab:A10}
\begin{tabular}{llrlr}
\multicolumn{5}{l}{\textit{Panel A. Four exposure definitions, threshold MMI $\geq$ VII}} \\
\toprule
Exposure definition & Estimator, comparison & Estimate (pp) & 95\% interval & Placebo, one wave earlier \\
\midrule
""" + "\n".join(rows_a) + r"""
\bottomrule
\end{tabular}

\medskip
\begin{tabular}{lrlrrrrr}
\multicolumn{8}{l}{\textit{Panel B. Absorbing exposure at MMI $\geq$ VII, dCdH estimator, ten comparison groups}} \\
\toprule
Comparison group & Estimate & 95\% interval & $p$ & Placebo & $p$ pre-trend & Pre-trend MDE & Switchers \\
\midrule
""" + "\n".join(rows_b) + r"""
\bottomrule
\end{tabular}
\begin{tablenotes}[flushleft]
\footnotesize
\item \textit{Notes:} Exploratory analyses outside the pre-analysis plan, written to the deviation log before they were run (Appendix~\ref{app:exposure}). dCdH = estimator of \citet{deChaisemartinDHaultfoeuille2022}; CS = \citet{CallawaySantAnna2021} with not-yet-shaken comparisons; BJS = imputation estimator of \citet{BorusyakJaravelSpiess2024}, which assumes parallel trends in every pre-period as well (PT-GT-ALL in \citet{BakerEtAl2026}); the national placebo coefficients (2.5--3.0 points) sit uneasily with that assumption, although they do not reject it with inference at the level of earthquakes (Panel B, $p$ pre-trend). Intervals without a label are jackknife intervals over earthquakes (all treated units of one earthquake removed at a time, earthquakes that contribute to the estimate only) with a $t$ distribution on $E^*-1$ degrees of freedom, $E^*$ being the seven earthquakes that contribute at least 20 treated units. Placebos are backward differences, so a positive value means treated units were already falling relative to comparison units before the earthquake. Pre-trend MDE: the smallest violation in the first placebo coefficient that a test of that coefficient detects with 80 percent power. Baseline (treated units, wave before the earthquake): 3.30 percent (first exposure), 3.37 percent (absorbing). $^a$Only two units are shaken twice, so the non-absorbing estimate equals the absorbing one. $^b$Standard errors clustered by district; they treat districts shaken by the same earthquake as independent and are too narrow for inference. Full grid (three definitions, three thresholds, ten comparison groups, two horizons, and episodic cells): """ + str(num["selest"]) + r""" estimable cells; $p<0.05$ in """ + str(num["pfive"]) + r""" (about """ + str(num["expect"]) + r""" expected by chance); Benjamini--Hochberg $q<0.10$ in """ + str(num["bh"]) + r"""; pre-trend test able to detect a trend as large as the estimate in """ + str(num["power"]) + r""".
\end{tablenotes}
\end{threeparttable}
\end{table}
"""
(K.TAB / "tab_A10_paparan_v3.tex").write_text(tex)
print(num)
