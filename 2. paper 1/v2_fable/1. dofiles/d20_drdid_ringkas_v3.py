"""
d20_drdid_ringkas_v3.py  (v2_fable, deviation D7, exploratory)
-----------------------
Aggregates the episode-level DR-DiD estimates of d19 (equal-weight mean, delete-one-episode jackknife CV3,
t(E-1)), summarises overlap, and writes Appendix Table A11 of the v4 manuscript from the D7 outputs
(d18_pita_seragam, d18_ekuivalensi, d18_keseimbangan_perubahan, d18_episodik_seimbang, d19_drdid, d19_overlap).
Output: 5. output/tables/d20_drdid_ringkas_v3.csv, 5. output/tables/tab_A11_diagnostik_jel_v3.tex
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d20_drdid_ringkas_v3")
D = pd.read_csv(K.TAB / "d19_drdid_v3.csv")
O = pd.read_csv(K.TAB / "d19_overlap_v3.csv")


def cv3(v: np.ndarray):
    E = len(v)
    loo = np.array([np.delete(v, i).mean() for i in range(E)])
    return v.mean(), np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum()), loo


rows = []
for sp, d in D.groupby("spek", sort=False):
    d = d.dropna(subset=["att"]).sort_values("ep")
    m, se, loo = cv3(d.att.to_numpy())
    E = len(d); tq = stats.t.ppf(0.975, E - 1)
    rows.append(dict(spek=sp, E=E, estimasi_pp=100 * m, se_cv3_pp=100 * se, ci_lo=100 * (m - tq * se),
                     ci_hi=100 * (m + tq * se), loo_min=100 * loo.min(), loo_max=100 * loo.max(),
                     per_episode_pp=str({int(e): round(100 * a, 2) for e, a in zip(d.ep, d.att)})))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d20_drdid_ringkas_v3.csv", index=False)
pd.set_option("display.width", 250)
log.info("DR-DiD aggregates (pp):\n" + R.drop(columns="per_episode_pp").round(3).to_string(index=False))
log.info("per episode:\n" + R[["spek", "per_episode_pp"]].to_string(index=False))
log.info("overlap (logit on X0):\n" + O.round(4).to_string(index=False))


def n(x, d=2):
    return "--" if x is None or not np.isfinite(x) else f"{x:.{d}f}".replace("-", "$-$")


A = pd.read_csv(K.TAB / "d18_pita_seragam_v3.csv")
Q = pd.read_csv(K.TAB / "d18_ekuivalensi_v3.csv")
B = pd.read_csv(K.TAB / "d18_keseimbangan_perubahan_v3.csv")
EB = pd.read_csv(K.TAB / "d18_episodik_seimbang_v3.csv")
tl = {-4: "$k=-4$", -3: "$k=-3$", -2: "$k=-2$", 0: "$\\tau$"}
ra = [f"{r.himpunan} & {tl[r.t]} & {n(r.b_pp)} & [{n(r.titik_lo)}; {n(r.titik_hi)}] & "
      f"[{n(r.seragam_t_lo)}; {n(r.seragam_t_hi)}] \\\\" for r in A.itertuples()]
qn = {"L1 lead t=-2": "L1, lead $k=-2$", "L3 lead t=-4": "L3, lead $k=-4$", "L3 lead t=-3": "L3, lead $k=-3$",
      "L3 lead t=-2": "L3, lead $k=-2$", "D5 menyerap VII, provinsi, plasebo t=-2": "Table A10, same province, placebo",
      "D5 menyerap VII, provinsi x luaran F-1, plasebo t=-2": "Table A10, province $\\times$ outcome, placebo"}
rq = [f"{qn[r.koefisien]} & {n(r.b_pp)} & {n(r.se_pp)} & {n(r.theta_star_pp)} \\\\" for r in Q.itertuples()]
bn = {"perkelahian massal": "Mass fight", "pencurian": "Theft", "penganiayaan": "Assault", "puskesmas": "Health centre",
      "pasar": "Market", "multietnis": "Multi-ethnic", "pertanian": "Agriculture main sector"}
rb = [f"{bn[r.variabel]} & {n(r.nd_rata)} & [{n(r.nd_min)}; {n(r.nd_maks)}] & {int(r.episode_abs_lebih_025)} \\\\"
      for r in B.itertuples()]
sn = {"tanpa X": "No covariates (same sample)", "X0": "2005 covariates",
      "X1 +KRB": "2005 covariates + high-hazard zone$^d$", "X2 +Y pra": "2005 covariates + pre-wave outcome$^c$"}
rd = [f"{sn[r.spek]} & {r.E} & {n(r.estimasi_pp)} & [{n(r.ci_lo)}; {n(r.ci_hi)}] & [{n(r.loo_min)}; {n(r.loo_max)}] \\\\"
      for r in R.itertuples()]
en = {"l=0 (lima episode)": "First post-wave ($k=0$)", "l=+1 (lima episode)": "Second post-wave ($k=+1$)",
      "selisih l=+1 - l=0": "Difference"}
re_ = [f"{en[r.besaran]} & {n(r.estimasi_pp)} & [{n(r.ci_lo)}; {n(r.ci_hi)}] \\\\" for r in EB.itertuples()]
ovC = O.nC_p995.sum(); ovN = O.nC.sum()
tex = r"""\begin{table}[htbp]
\centering
\scriptsize
\setlength{\tabcolsep}{3pt}
\caption{Diagnostics recommended for difference-in-differences designs (exploratory)}
\label{tab:A11}
\begin{tabular}{llrll}
\multicolumn{5}{l}{\textit{Panel A. Event study with pointwise and uniform 95 percent bands (pp)}} \\
\toprule
Set & Coefficient & Estimate & Pointwise & Uniform \\
\midrule
""" + "\n".join(ra) + r"""
\bottomrule
\end{tabular}

\medskip
\begin{tabular}{lrrr}
\multicolumn{4}{l}{\textit{Panel B. Smallest pre-trend violation that the data exclude (equivalence bound, pp)}} \\
\toprule
Pre-period coefficient & Estimate & SE & Bound $\theta^*$ \\
\midrule
""" + "\n".join(rq) + r"""
\bottomrule
\end{tabular}

\medskip
\begin{tabular}{lrlr}
\multicolumn{4}{l}{\textit{Panel C. Normalized difference, treated minus comparison, in pre-period changes}} \\
\toprule
Variable & Mean over episodes & Range & Episodes with $|\cdot| > 0.25$ \\
\midrule
""" + "\n".join(rb) + r"""
\bottomrule
\end{tabular}

\medskip
\begin{tabular}{lrlll}
\multicolumn{5}{l}{\textit{Panel D. Doubly robust difference-in-differences with 2005 covariates (pp)}} \\
\toprule
Specification & Episodes & Estimate & 95\% interval & Leave-one-out range \\
\midrule
""" + "\n".join(rd) + r"""
\bottomrule
\end{tabular}

\medskip
\begin{tabular}{lrl}
\multicolumn{3}{l}{\textit{Panel E. First and second post-wave on the same five episodes (pp)}} \\
\toprule
Contrast & Estimate & 95\% interval \\
\midrule
""" + "\n".join(re_) + r"""
\bottomrule
\end{tabular}
\medskip
\begin{minipage}{\textwidth}\scriptsize
\textit{Notes:} Exploratory analyses outside the pre-analysis plan, written to the deviation log before they were run. Intervals are delete-one-episode jackknife intervals with a $t_{E-1}$ distribution. Panel A: L1 and L3 are the fixed episode sets of Section~\ref{sec:pretrends}, with the frozen jackknife covariance; the uniform band uses the 95th percentile of the maximum absolute $t$-statistic across the coefficients of the set, simulated from a multivariate $t$ distribution with $E-1$ degrees of freedom (critical values """ + n(A[A.himpunan == "L1"].c_seragam_t.iloc[0]) + " on L1 and " + n(A[A.himpunan == "L3"].c_seragam_t.iloc[0]) + r""", against pointwise values of """ + n(A[A.himpunan == "L1"].c_titik.iloc[0]) + " and " + n(A[A.himpunan == "L3"].c_titik.iloc[0]) + r"""). Panel B: following \citet{BilinskiHatfield2026}, $\theta^* = |\hat b| + t_{0.95,E-1}\,\mathrm{SE}$ is the smallest bound $\theta$ for which the 90 percent interval of the coefficient lies inside $(-\theta, \theta)$; the data establish that the pre-period violation is smaller than $\theta^*$ and no smaller bound. Panel C: units passing the lead rule, the six episodes with a wave before the pre-wave; normalized difference = difference in means divided by $\sqrt{(s_T^2 + s_C^2)/2}$. Panel D: estimator of \citet{SantAnnaZhao2020} (\texttt{drdid}, inverse probability weighted doubly robust) episode by episode on the sample of equation~(\ref{eq:tau}) with complete 2005 covariates (coastal, agriculture, multi-ethnic, urban ward, urban, health centre, market, number of primary schools, log population); covariates without variation in either arm of an episode are dropped for that episode. In the logit propensity model on the 2005 covariates no comparison unit has a propensity above 0.995 (""" + str(int(ovC)) + " of " + str(int(ovN)) + r"""), but the largest propensity among treated units is """ + n(O.set_index("ep").pT_maks.get(84)) + r""" in West Sumatra and """ + n(O.set_index("ep").pT_maks.get(129)) + " and " + n(O.set_index("ep").pT_maks.get(128)) + r""" in Palu and Lombok, so strong overlap fails for some treated units there. $^d$Adding the hazard zone breaks overlap in West Sumatra, whose episode estimate becomes """ + n(100 * D[(D.spek == "X1 +KRB") & (D.ep == 84)].att.iloc[0], 1) + r""" points on 20 comparison units; the row is reported for completeness and is not interpretable. $^c$Conditioning on a pre-period outcome can produce an apparent effect through regression to the mean \citep{DawHatfield2018}. Panel E: episodic contrasts of equation~(\ref{eq:es}) at $k = 0$ and $k = +1$ on the five episodes with a second post-wave.
\end{minipage}
\end{table}
"""
(K.TAB / "tab_A11_diagnostik_jel_v3.tex").write_text(tex)
log.info("wrote tab_A11_diagnostik_jel_v3.tex")
log.info("# done")
