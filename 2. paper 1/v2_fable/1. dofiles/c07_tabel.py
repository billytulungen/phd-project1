"""
c07_tabel.py  (v2_fable, Stage C2)
----------------------------------
Paper-ready LaTeX tables (booktabs, threeparttable) from the actual-mode outputs. No number is computed here beyond
unit conversion (shares -> percentage points; M-D meetings), the +100%-of-baseline HonestDiD breakdown read off the
fine grid that c03 exported (logged in log_deviasi_v2.md), and sums of per-episode unit counts.

  tab_T1_episode_keseimbangan.tex   episodes, sample sizes, pre-period shares; 2005 covariate balance
  tab_T2_utama.tex                  main results: tau, tau^A, v1 specification on CW2, n_T-weighted
  tab_T3_diagnostik.tex             leads, joint Wald test, pre-trend power, HonestDiD (RM, SD), breakdown
  tab_T4_mekanisme.tex              M-A, M-B, M-C with BH q; descriptive M-D, M-B', M-B'', M-A', H
  tab_T5_heterogenitas.tex          prior conflict, multi-ethnic (BH family); KRB hazard zone (descriptive)
  tab_A1_ketahanan.tex              R1-R12, one row each
  tab_A2_tahap_pertama.tex          first stage by MMI band, validation, per-episode
  tab_A3_atrisi_crosswalk.tex       Stage A attrition of the eight crosswalks
  tab_A4_dosis.tex                  dose bands VI, VII, VIII+ and the per-episode band contrasts
  tab_A5_lead_per_episode.tex       exploratory (Stage F, c10): per-episode leads and group levels by wave
  tab_A6_sel_plasebo.tex            exploratory (Stage F, c10): placebo pairs per episode, before/after the quake,
                                    and the reversal slope of pre-period gaps
Stage F (12 Nov 2026): the sample note is printed once (T1) and the inference note once (T2); T2 lists the primary
estimand, the pre-specified secondary estimands and the inference procedures side by side.

Input:  5. output/tables/{c02_estimasi, c02_per_episode, c02_keseimbangan, c02_pratren_wald, c02_daya_pratren,
        c02_mde, c03_honestdid, c03_honestdid_titik_patah, c04_boottest, c06_bh, C1_tabel_episode,
        A_atrisi_crosswalk, c09_dekomposisi_v1, c09_v1_per_episode, c02_honestdid_bV, c10_lead_per_episode,
        c10_level_per_gelombang, c10_sel_plasebo, c10_kemiringan_pembalikan, c10_ri_varian, c10_batas_inferensi}.csv
Output: 5. output/tables/tab_*.tex; log 2. log/c07_tabel.log
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB, LOG = V2 / "5. output/tables", V2 / "2. log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "c07_tabel.log", mode="w"), logging.StreamHandler(sys.stdout)],
                    force=True)
log = logging.getLogger("c07")
MAIN_EPS = [64, 84, 121, 128, 129, 148, 149]
NAME = {64: "Yogyakarta 2006", 84: "West Sumatra 2009", 121: "Pidie Jaya 2016", 128: "Lombok 2018",
        129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023", 150: "North Sumatra 2023"}


# ── formatting ─────────────────────────────────────────────────────────────────────────────────────────────────
def f(x, d: int = 2) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "--"
    s = f"{x:,.{d}f}"
    return s.replace("-", "$-$")


def ci(lo, hi, d: int = 2) -> str:
    if pd.isna(lo) or pd.isna(hi):
        return "--"
    return f"[{f(lo, d)}; {f(hi, d)}]"


def n(x) -> str:
    return "--" if pd.isna(x) else f"{int(x):,}"


def table(body: str, caption: str, label: str, colspec: str, notes: str, size: str = "\\small",
          landscape: bool = False, header: str = "", colsep: str = "") -> str:
    env = "sidewaystable" if landscape else "table"
    sep = f"\\setlength{{\\tabcolsep}}{{{colsep}}}\n" if colsep else ""
    return (f"\\begin{{{env}}}[htbp]\n\\centering\n{size}\n{sep}\\begin{{threeparttable}}\n\\caption{{{caption}}}\n"
            f"\\label{{{label}}}\n\\begin{{tabular}}{{{colspec}}}\n\\toprule\n{header}{body}\\bottomrule\n"
            f"\\end{{tabular}}\n\\begin{{tablenotes}}[flushleft]\n\\footnotesize\n\\item \\textit{{Notes:}} {notes}\n"
            f"\\end{{tablenotes}}\n\\end{{threeparttable}}\n\\end{{{env}}}\n")


def write(name: str, tex: str) -> None:
    p = TAB / name
    p.write_text(tex, encoding="utf-8")
    log.info(f"Output: {p.name} ({p.stat().st_size:,} bytes)")


INFER = ("Inference is at the episode level, the level of treatment assignment, by placebo-in-time randomization: "
         "every episode is re-assigned to an eligible placebo pair of adjacent census waves (2,000 draws, seed 20261111), "
         "the contamination rule is re-applied and the estimand recomputed. Eight of the 30 eligible placebo pairs of the "
         "seven episodes lie after the episode's earthquake (Appendix Table~\\ref{tab:A6}). The two-sided $p$-value is the "
         "share of draws at least as far from the placebo mean as the estimate; the 95\\% interval is the estimate less "
         "the placebo mean, plus or minus the 0.95 quantile of the absolute centred placebo deviations. CV3 is the "
         "delete-one-episode jackknife standard error. LOO range = range of the estimate when each episode is dropped "
         "in turn.")
SAMPLE = ("Sample: units are village lineages of the 2005 census frame in the footprint of the seven earthquake "
          "episodes of 2005--2024 with at least ten treated units. Treated: area-weighted ShakeMap MMI $\\geq$ VII; "
          "comparison: IV $\\leq$ MMI $<$ VI in a province that holds a treated unit; units at VI $\\leq$ MMI $<$ VII are "
          "excluded, as are Jakarta and units shaken at MMI $\\geq$ VI by another episode between 36 months before the "
          "pre-wave's recall window and the post-wave enumeration. Outcome: share of member villages whose head reports "
          "at least one mass fight in the 12 months before enumeration. Episodes are weighted equally.")
REF = "Sample as in the notes to Table~\\ref{tab:T1}; inference as in the notes to Table~\\ref{tab:T2}."


def pf(x) -> str:
    """p-value with three decimals; values below 0.0005 are printed as < 0.001."""
    if pd.isna(x):
        return "--"
    return "$<$0.001" if x < 0.0005 else f"{x:.3f}"


# ── T1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t1(E, PE, C1, BAL, DEC):
    rows = []
    for ep in MAIN_EPS:
        c = C1.loc[ep]; p = PE.loc[ep]; d = DEC.loc[ep]
        rows.append(" & ".join([NAME[ep], f"{pd.Timestamp(c.main_date):%d %b %Y}", f"{c.mag:.1f}",
                                f"{int(c.pra)}$\\to${int(c.sesudah)}", f"{c.h_e:.1f}", n(p.n_T_bersih), n(p.n_C_bersih),
                                n(c.n_VI), n(c.n_VIII), n(c.K_lead), "yes" if c.tahap1_teramati else "no",
                                f(d.T_pra_pp, 1), f(d.C_prov_pra_pp, 1)]) + " \\\\\n")
    PE = PE.loc[MAIN_EPS]
    tot = " & ".join(["All seven", "", "", "", "", n(PE.n_T_bersih.sum()), n(PE.n_C_bersih.sum()),
                      n(C1.loc[MAIN_EPS].n_VI.sum()), n(C1.loc[MAIN_EPS].n_VIII.sum()), "", "4 of 7",
                      f(E.loc["tau", "dasar_pra_pp"], 1), f(DEC.loc[MAIN_EPS].C_prov_pra_pp.mean(), 1)]) + " \\\\\n"
    headA = ("Episode & Main shock & $M_w$ & Waves & $h_e$ & $N_T$ & $N_C$ & VI & VIII+ & Leads & First & "
             "$\\bar Y^{T}_{\\mathrm{pre}}$ & $\\bar Y^{C}_{\\mathrm{pre}}$ \\\\\n"
             " & & & & & & & excl. & & & stage & & \\\\\n\\midrule\n")
    lab = {"pesisir_2005": "Coastal village (2005)", "pertanian_2005": "Agriculture main income (2005)",
           "multietnis_2005": "More than one ethnic group (2005)", "kelurahan_2005": "Urban ward (kelurahan, 2005)",
           "perkotaan_2005": "Urban classification (2005)", "SD_per_desa_2005": "Primary schools per village (2005)",
           "puskesmas_2005": "Health centre in village (2005)", "pasar_2005": "Market in village (2005)",
           "log_penduduk_2005": "Log population (2005)", "jarak_hiposentral_km": "Hypocentral distance (km)",
           "zona_KRB_tinggi": "High seismic-hazard zone (national hazard map)",
           "perkelahian_pra": "Mass fight reported, pre-wave", "riwayat_perkelahian": "Any mass fight before the pre-wave"}
    rowsB = "".join(f"{lab[r.variabel]} & {f(r.rata_T, 3)} & {f(r.rata_C, 3)} & {f(r.beda_standar, 2)} & {n(r.n_T)} & "
                    f"{n(r.n_C)} \\\\\n" for r in BAL.itertuples())
    notes = (SAMPLE + " Panel A: $h_e$ = months from the main shock to the start of the post-wave's 12-month recall window; "
             "$N_T$, $N_C$ = treated and comparison units with a non-missing outcome in both waves; VI excl. = units at "
             "VI $\\leq$ MMI $<$ VII; VIII+ = treated units at MMI $\\geq$ VIII; Leads = waves available before the "
             "pre-wave; First stage = main shock inside the post-wave's disaster recall period; $\\bar Y_{\\mathrm{pre}}$ "
             "= percent of units reporting a mass fight in the pre-wave; the last row gives equal-weight means over "
             "episodes. Panel B: equal-weight means over episodes of the within-episode means; standardized difference = "
             "(mean T $-$ mean C) / pooled SD, averaged over episodes; the last two rows use the outcome in the pre-wave "
             "and in all earlier waves (the 2003 census for Yogyakarta). Hypocentral distance is unbalanced by construction.")
    tex = ("\\begin{table}[htbp]\n\\centering\n\\scriptsize\n\\setlength{\\tabcolsep}{3.5pt}\n"
           "\\caption{Earthquake episodes, estimation sample, and pre-period balance of treated and comparison units, "
           "village census 2005--2024}\n\\label{tab:T1}\n"
           "\\begin{minipage}{\\textwidth}\\centering\n"
           "\\textit{Panel A. Episodes and estimation sample}\\\\[3pt]\n"
           "\\begin{tabular}{llrlrrrrrrlrr}\n\\toprule\n" + headA + "".join(rows) + "\\midrule\n" + tot +
           "\\bottomrule\n\\end{tabular}\\\\[8pt]\n"
           "\\textit{Panel B. Pre-period balance, treated against same-province comparison units}\\\\[3pt]\n"
           "\\begin{tabular}{lrrrrr}\n\\toprule\nVariable & Mean, treated & Mean, comparison & Std.\\ difference & $N_T$ & $N_C$ "
           "\\\\\n\\midrule\n" + rowsB + "\\bottomrule\n\\end{tabular}\\\\[4pt]\n"
           "\\end{minipage}\n\\begin{minipage}{\\textwidth}\\footnotesize\n\\textit{Notes:} " + notes +
           "\n\\end{minipage}\n\\end{table}\n")
    write("tab_T1_episode_keseimbangan.tex", tex)


# ── T2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t2(E, PE, B4, V1, RV, BT):
    PE = PE.loc[MAIN_EPS]

    def pct(lo, hi, base):
        return f"[{f(100 * lo / base, 0)}; {f(100 * hi / base, 0)}]"

    def row(lab, nm):
        r = E.loc[nm]
        return (f"{lab} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {f(r.sd_ri_pp)} & {pf(r.p_ri)} & "
                f"{ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                f"{pct(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp, r.dasar_pra_pp)} & "
                f"{f(r.se_cv3_pp)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} \\\\\n")
    body = ("\\multicolumn{10}{l}{\\textit{Panel A. Estimands}} \\\\\n"
            "\\multicolumn{10}{l}{Primary estimand (the one confirmatory test)} \\\\\n"
            + row("(1) $\\tau$, eq.~(\\ref{eq:tau}): first difference", "tau")
            + "\\addlinespace\n\\multicolumn{10}{l}{Pre-specified secondary estimands (reported to interpret $\\tau$; "
              "not confirmatory)} \\\\\n"
            + row("(2) $\\tau^{A}$, eq.~(\\ref{eq:ancova}): conditional estimator", "tau_A")
            + row("(3) Baseline = mean of all pre-waves", "R11_baseline_rata")
            + row("(4) Inverse-variance episode weights", "R6_bobot_invers_varians")
            + row("(5) Treated-unit episode weights", "tau_bobot_T")
            + row("(6) Treated at MMI $\\geq$ VI, eleven episodes", "R4_perluasan_VI")
            + row("(7) Earlier specification, eight episodes", "tau_v1_cw2"))
    t = E.loc["tau"]; b7 = t.dasar_pra_pp
    rv = RV[RV.estimand == "tau"].set_index("varian")
    fz = rv.loc["semua pasangan layak, 2.000 undian beku (c02)"]
    en = rv.loc["semua pasangan layak, enumerasi penuh"]
    pq = rv[rv.index.str.startswith("hanya pasangan sebelum gempa")].iloc[0]

    def rowB(lab, est, base, p, lo, hi, E_):
        return f"{lab} & {f(est)} & {f(base)} & & {p} & {ci(lo, hi)} & {pct(lo, hi, base)} & & & {n(E_)} \\\\\n"
    body += ("\\addlinespace\n\\multicolumn{10}{l}{\\textit{Panel B. Inference procedures for $\\tau$}} \\\\\n"
             "\\multicolumn{10}{l}{Pre-specified} \\\\\n"
             + rowB("Placebo-in-time (primary, as row 1)", t.estimasi_pp, b7, pf(t.p_ri),
                    t.ci95_fisher_lo_pp, t.ci95_fisher_hi_pp, 7)
             + rowB("Normal, $\\pm 1.96$ placebo SD", t.estimasi_pp, b7, "--", t.ci95_normal_lo_pp, t.ci95_normal_hi_pp, 7)
             + rowB("Jackknife over episodes (CV3), $t_6$", t.estimasi_pp, b7, "--", t.ci95_cv3_lo_pp, t.ci95_cv3_hi_pp, 7)
             + rowB("Restricted wild cluster bootstrap", B4.tau_pp, b7, pf(B4.p_wcr_c), B4.ci_wcr_c_lo_pp, B4.ci_wcr_c_hi_pp, 7)
             + "\\addlinespace\n\\multicolumn{10}{l}{Exploratory (requested in review; not in the plan)} \\\\\n"
             + rowB("Placebo-in-time, interval not centred", fz.estimasi_pp, b7, pf(fz.p_u2), fz.lo_u1_pp, fz.hi_u1_pp, 7)
             + rowB("Placebo-in-time, 25,600 combinations", en.estimasi_pp, b7, pf(en.p_terpusat), en.lo_terpusat_pp,
                    en.hi_terpusat_pp, 7)
             + rowB("Pre-earthquake pairs only, centred", pq.estimasi_pp, pq.dasar_pp, pf(pq.p_terpusat),
                    pq.lo_terpusat_pp, pq.hi_terpusat_pp, pq.n_episode)
             + rowB("Pre-earthquake pairs only, not centred", pq.estimasi_pp, pq.dasar_pp, pf(pq.p_u2), pq.lo_u1_pp,
                    pq.hi_u1_pp, pq.n_episode))
    header = ("& Estimate & Baseline & Placebo & $p$ & 95\\% interval & Interval, \\% & CV3 & LOO range & $E$ \\\\\n"
              "& (pp) & (pp) & SD (pp) & & (pp) & of baseline & SE (pp) & (pp) & \\\\\n\\midrule\n")
    x6 = BT[BT.prosedur.str.startswith("R4 VI expansion")].iloc[0]
    notes = ("Sample as in the notes to Table~\\ref{tab:T1}. Each estimate is a mean over episodes, with equal weights except in rows (4) and (5), of a "
             "treated minus comparison contrast, in percentage points; no covariates. Baseline = treated pre-wave mean "
             "of the outcome. Row (1): OLS coefficient on treatment in the linear probability model on the first "
             "difference, eq.~(\\ref{eq:lpm}). Row (2): post-wave difference in levels within strata of the pre-wave "
             "report, weighted by the treated share of each stratum. Row (3): change from the mean of all pre-waves. "
             "Rows (4) and (5): row (1) with other episode weights; under treated-unit weights the inverse Herfindahl of "
             "treated-unit shares is 3.59 effective episodes, against seven under equal weights. Row (6): treated "
             f"threshold lowered to VI and four further episodes added ({n(x6.lo_pp)} treated, {n(x6.hi_pp)} comparison "
             "units). Row (7): the specification of the earlier analysis (adds North Sumatra 2023; comparison units from "
             "the whole footprint; maximum over member villages; contamination window of 1,080 days; "
             f"{n(V1.n_T_v1.sum())} treated, {n(V1.n_C_v1.sum())} comparison units). Rows (1), (2), (4) and (5) use the "
             f"{n(PE.n_T_bersih.sum())} treated and {n(PE.n_C_bersih.sum())} comparison units of Table~\\ref{{tab:T1}}. "
             + INFER + " Panel B: the wild cluster bootstrap (Webb weights, 9,999 draws, seven episode clusters) is run on "
             "the stacked regression with weights that reproduce row (1). The enumeration row replaces the 2,000 draws by "
             "all combinations of eligible placebo pairs. The last two rows keep only placebo pairs that lie entirely "
             "before the episode's earthquake: Yogyakarta has none and drops, and West Sumatra has one, so six episodes "
             f"and 1,200 combinations remain, with a placebo mean of {f(pq.rata_plasebo_pp)} points. The $p$-values of the "
             "two rows that are not centred compare the estimate with the placebo distribution as it is.")
    write("tab_T2_utama.tex", table(body, "Effect of damaging shaking (MMI $\\geq$ VII against IV--V) on the probability "
                                        "that a village unit reports a mass fight: first-difference linear probability "
                                        "model by episode, seven earthquake episodes, village census 2005--2024",
                                  "tab:T2", "p{4.5cm}rrrrllrlr", notes, header=header, size="\\scriptsize", colsep="2.5pt"))


# ── T3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t3(E, W, PW, H, HP, BV):
    rowsA = []
    for k in (-5, -4, -3, -2):
        r = E.loc[f"lead_m{-k}"]
        rowsA.append(f"$k = {k}$ & {f(r.estimasi_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & {pf(r.p_ri)} & "
                     f"{f(r.sd_ri_pp)} & {f(r.se_cv3_pp)} & {n(r.n_episode)} \\\\\n")
    r = E.loc["tau_lead7"]
    rowsA.append(f"$k = 0$, same six episodes & {f(r.estimasi_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                 f"{f(r.p_ri, 3)} & {f(r.sd_ri_pp)} & {f(r.se_cv3_pp)} & {n(r.n_episode)} \\\\\n")
    p50, p100 = PW.loc[50], PW.loc[100]
    rowsA.append("\\addlinespace\n\\multicolumn{7}{l}{Joint Wald test $H_0$: $\\bar\\beta_{-4} = \\bar\\beta_{-3} = "
                 f"\\bar\\beta_{{-2}} = 0$ (placebo covariance, {n(W.n_undian)} draws): $W = {W.nilai:.3f}$, $p = {W.p:.3f}$}} \\\\\n")
    b7 = E.loc["tau", "dasar_pra_pp"]
    for pw in (p50, p100):
        rowsA.append(f"\\multicolumn{{7}}{{l}}{{Power against a linear differential trend that biases $\\tau$ by "
                     f"{pw.gamma_pp:.2f} pp ({100 * pw.gamma_pp / b7:.0f}\\% of the {b7:.2f} baseline): {pw.daya:.2f}; "
                     f"$E[\\hat\\tau \\mid \\text{{pass}}] = {pw.E_tau_bersyarat_lolos_pp:.2f}$ pp}} \\\\\n")
    headA = ("\\multicolumn{7}{l}{\\textit{Panel A. Leads of the stacked event study, eq.~(4): $\\bar\\beta_k$, equal "
             "weights over episodes with the lead}} \\\\\n"
             "Lead & Estimate (pp) & 95\\% interval & $p$ & Placebo SD & CV3 SE & $E$ \\\\\n\\midrule\n")
    # panel B HonestDiD
    base6 = E.loc["tau_lead7", "dasar_pra_pp"]
    hri = H[(H.kovarians == "ri") & (H.delta == "rm") & H.mbar.notna()].set_index("mbar")
    hjk = H[(H.kovarians == "jk") & (H.delta == "rm") & H.mbar.notna()].set_index("mbar")
    sri = H[(H.kovarians == "ri") & (H.delta == "sd") & H.mbar.notna()].set_index("mbar")
    sjk = H[(H.kovarians == "jk") & (H.delta == "sd") & H.mbar.notna()].set_index("mbar")
    rowsB = []
    for m in hri.index:
        rowsB.append(f"Relative magnitudes, $\\bar M = {m:g}$ & \\multicolumn{{2}}{{l}}{{{ci(100 * hri.loc[m, 'lb'], 100 * hri.loc[m, 'ub'])}}} & "
                     f"\\multicolumn{{3}}{{l}}{{{ci(100 * hjk.loc[m, 'lb'], 100 * hjk.loc[m, 'ub'])}}} & \\\\\n")
    for m in sri.index:
        rowsB.append(f"Smoothness, $M = {100 * m:g}$ pp per wave$^2$ & \\multicolumn{{2}}{{l}}{{{ci(100 * sri.loc[m, 'lb'], 100 * sri.loc[m, 'ub'])}}} & "
                     f"\\multicolumn{{3}}{{l}}{{{ci(100 * sjk.loc[m, 'lb'], 100 * sjk.loc[m, 'ub'])}}} & \\\\\n")
    fine = H[(H.kovarians == "ri") & (H.delta == "rm_halus") & H.mbar.notna()].sort_values("mbar")
    bd100 = fine[100 * fine.ub >= base6].mbar.min()
    finej = H[(H.kovarians == "jk") & (H.delta == "rm_halus") & H.mbar.notna()].sort_values("mbar")
    bd100j = finej[100 * finej.ub >= base6].mbar.min()
    rowsB.append(f"Breakdown $\\bar M$: interval contains 0 & \\multicolumn{{2}}{{l}}{{{HP.loc['ri', 'mbar_patah_nol']:g}}} & "
                 f"\\multicolumn{{3}}{{l}}{{{HP.loc['jk', 'mbar_patah_nol']:g}}} & \\\\\n")
    rowsB.append(f"Breakdown $\\bar M$: interval contains $+$100\\% of baseline ({f(base6)} pp) & \\multicolumn{{2}}{{l}}{{{bd100:g}}} & "
                 f"\\multicolumn{{3}}{{l}}{{{bd100j:g}}} & \\\\\n")
    bc = BV.loc["tau_lead7"]
    headB = ("\\addlinespace\n\\multicolumn{7}{l}{\\textit{Panel B. Robust 95\\% intervals for $\\tau$ on the six episodes "
             f"with leads (estimate {f(100 * bc.b)} pp; less its placebo mean, {f(100 * bc.b_terpusat_ri)} pp)}}}} \\\\\n"
             " & \\multicolumn{2}{l}{Placebo covariance} & \\multicolumn{3}{l}{Jackknife covariance} & \\\\\n\\midrule\n")
    body = headA + "".join(rowsA) + headB + "".join(rowsB)
    notes = (REF + " Panel A: $\\bar\\beta_k$ is the equal-weight mean over episodes of the treated minus comparison "
             "difference in $Y_{w^- + k + 1} - Y_{w^-}$, so $k = -1$ is the reference and $k = 0$ the post-wave; "
             "Yogyakarta has no lead, West Sumatra one; per-episode leads are in Appendix Table~\\ref{tab:A5}. A lead wave "
             "is dropped for a unit that another episode shook at MMI $\\geq$ VI in that wave's window, and leads never "
             "cross the main shock. The Wald statistic uses the covariance of the lead vector across placebo draws that "
             "contain all three leads and is centred on the placebo mean; power is for a linear trend "
             "$\\delta_k = \\gamma(k+1)$ at the 5\\% level \\citep{Roth2022}, with the expected estimate conditional on "
             "passing; the two trends are 50 and 100 percent of the placebo-pair baseline of 4.55 percent. Panel B: "
             "\\citet{RambachanRoth2023} intervals computed on the coefficients less their placebo means; relative "
             "magnitudes bound the post-earthquake violation by $\\bar M$ times the largest pre-period change, "
             "smoothness bounds the change in slope by $M$. The breakdown value is the smallest grid value (step 0.1) "
             "at which the interval contains the stated point; 0 means the $\\bar M = 0$ interval already contains it.")
    write("tab_T3_diagnostik.tex", table(body, "Pre-trend diagnostics and sensitivity to violations of parallel trends: "
                                              "leads of the stacked event study and robust intervals, six episodes with "
                                              "pre-waves", "tab:T3", "lrlrrrr", notes, size="\\scriptsize", colsep="3pt"))


# ── T4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t4(E, BH):
    q = BH.set_index("estimand")
    fam = [("M-A", "Opportunity cost: $\\Delta$(theft) $-$ $\\Delta$(assault)", "MA_pencurian_minus_penganiayaan", "+"),
           ("M-B", "Contest over aid: fight with property or policy cause", "MB_sebab_harta_kebijakan", "+"),
           ("M-C", "Displacement: $\\Delta$ fights, near vs far comparison units", "MC_C_dekat_vs_jauh", "+")]
    rows = ["\\multicolumn{9}{l}{\\textit{Panel A. Pre-specified mechanism family (Benjamini--Hochberg, $q < 0.10$)}} \\\\\n"
            "Code & Mechanism and outcome & Pred. & Estimate (pp) & Baseline & 95\\% interval & $p$ & BH $q$ & LOO range \\\\\n\\midrule\n"]
    for code, lab, nm, pr in fam:
        r = E.loc[nm]
        rows.append(f"{code} & {lab} & {pr} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & "
                    f"{ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & {pf(r.p_ri)} & {f(q.loc[nm, 'q_bh'], 3)} & "
                    f"{ci(r.loo_min_pp, r.loo_max_pp)} \\\\\n")
    rows.append("\\addlinespace\n\\multicolumn{9}{l}{\\textit{Panel B. Descriptive mechanism outcomes (no confirmatory "
                "$p$-value; placebo-in-time interval shown where defined)}} \\\\\n"
                "Code & Outcome & Pred. & Estimate & Baseline & 95\\% interval & $p$ & CV3 SE & $E$ \\\\\n\\midrule\n")
    md = E.loc["MD_musyawarah"]
    rows.append(f"M-D & Cohesion: $\\Delta$ village meetings per village (count, 2018+) & + & {f(md.estimasi_pp / 100)} & "
                f"{f(md.dasar_pra_pp / 100)} & {ci(md.ci95_fisher_lo_pp / 100, md.ci95_fisher_hi_pp / 100)}\\tnote{{a}} & "
                f"{pf(md.p_ri)} & {f(md.se_cv3_pp / 100)} & {n(md.n_episode)} \\\\\n")
    desc = [("M-B$'$", "Aid received from central government, post wave (level, pp)", "+", "MBp_bantuan_pusat"),
            ("M-B$'$", "Aid received from district government, post wave (level, pp)", "+", "MBp_bantuan_kab"),
            ("M-B$''$", "$\\Delta$ fight between residents and government officers (pp)", "+", "MBpp_perkelahian_aparat"),
            ("M-A$'$", "$\\Delta$ theft reported (pp)", "+", "MAp_pencurian"),
            ("M-A$'$", "$\\Delta$ assault reported (pp)", "", "MAp_penganiayaan"),
            ("M-A$'$", "$\\Delta$(theft) $-$ $\\Delta$(mass fight) (pp)", "+", "MAp_pencurian_minus_perkelahian"),
            ("H", "Phase: window starts $\\leq$ 12 months after the shock (pp)", "$-$", "H_fase_awal"),
            ("H", "Phase: window starts $>$ 18 months after the shock (Lombok, Palu) (pp)", "+", "H_fase_akhir")]
    for code, lab, pr, nm in desc:
        r = E.loc[nm]
        tn = "\\tnote{b}" if nm.startswith("MBp_") else ""
        rows.append(f"{code} & {lab} & {pr} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & "
                    f"{ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & {pf(r.p_ri)}{tn} & "
                    f"{f(r.se_cv3_pp)} & {n(r.n_episode)} \\\\\n")
    body = "".join(rows)
    notes = (REF + " Each row is the treated minus comparison contrast of eq.~(\\ref{eq:tau}) on the stated outcome. Panel A: "
             "M-A uses the change in the share of villages reporting theft minus the change for assault (assault wording "
             "changed in 2011, which the West Sumatra 2008$\\to$2011 pair spans); M-B uses the indicator of a fight whose "
             "main cause is property or policy dissatisfaction (policy code only in pairs with both waves $\\geq$ 2011; "
             "episodes with pre wave $\\geq$ 2008); M-C contrasts changes among comparison units in the same province with "
             "comparison units in other provinces of the footprint (episodes with $\\geq$ 10 far units: West Sumatra, "
             "Lombok, Palu; 64 distinct placebo values). Baseline = treated pre-wave mean of the outcome's base item (theft for "
             "M-A; the near-comparison mean for M-C). BH $q$ = Benjamini--Hochberg adjusted $p$ within the three-test "
             "family; a mechanism is counted as supported only if $q < 0.10$, the sign matches the prediction, and the "
             "leave-one-out range keeps the sign. Panel B: M-D is in meetings per village (PODES 2018+, four episodes); "
             "aid rows are post-wave levels for Yogyakarta and West Sumatra (post waves 2008 and 2011) with the "
             "comparison post mean as baseline; H splits $\\tau_e$ by the delay from shock to the post recall window. "
             "\\item[a] The placebo distribution for M-D is formed from placebo pairs of episodes other than the four M-D "
             "episodes (71 distinct values) and is shown only as a complement; the CV3 SE over four episodes is the reported "
             "uncertainty. \\item[b] The aid rows rest on two episodes whose placebo pairs are limited to the two waves "
             "that record aid by source; the $p$-value is the share of those placebo draws beyond the estimate and is "
             "not a test at the level of seven episodes.")
    write("tab_T4_mekanisme.tex", table(body, "Mechanism tests: treated minus comparison contrasts on crime composition, "
                                             "fight causes, displacement, cohesion and aid, seven episodes", "tab:T4",
                                       "llcrrlrrr", notes, size="\\scriptsize", landscape=True))


# ── T5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t5(E, BH):
    q = BH.set_index("estimand")
    mods = [("Prior conflict (any mass fight before the pre wave)", "riwayat", "+", True),
            ("More than one ethnic group (pre wave)", "multietnis", "+", True),
            ("High seismic-hazard zone (national hazard map; descriptive, vintage unverified)", "krb", "$|\\tau|$ smaller", False)]
    rows = []
    for lab, key, pr, infam in mods:
        rows.append(f"\\multicolumn{{8}}{{l}}{{\\textit{{{lab}}}; predicted sign of the difference: {pr}}} \\\\\n")
        for sub, nm in (("$\\tau$ for $Z = 1$", f"HET_{key}_1"), ("$\\tau$ for $Z = 0$", f"HET_{key}_0"),
                        ("Difference $Z=1$ $-$ $Z=0$", f"HET_{key}_selisih")):
            r = E.loc[nm]
            qq = f(q.loc[nm, "q_bh"], 3) if (infam and nm.endswith("selisih")) else "--"
            rows.append(f"\\quad {sub} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                        f"{pf(r.p_ri)} & {qq} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} \\\\\n")
    body = "".join(rows)
    header = ("Subgroup & Estimate (pp) & Baseline & 95\\% interval & $p$ & BH $q$ & LOO range & $E$ \\\\\n\\midrule\n")
    notes = (REF + " Each moderator $Z$ is fixed before the earthquake; $\\tau$ is estimated separately within $Z = 1$ "
             "and $Z = 0$ units of each episode (T and C both restricted to the stratum) and the difference is averaged "
             "over episodes that have both strata. Prior conflict for Yogyakarta 2006 uses PODES 2003 linked to the 2005 "
             "lineage; units without the 2003 link do not contribute. BH $q$ is computed within the "
             "two-moderator family (prior conflict, multi-ethnic); the hazard-zone moderator is descriptive because the "
             "vintage of the hazard map could not be shown to precede the episodes. The pre-specified rule counts a "
             "moderator as supported only if $q < 0.10$, the sign matches, and the leave-one-out range keeps the sign. "
             "Multi-ethnic status is unbalanced at baseline (treated 0.54, comparison 0.69).")
    write("tab_T5_heterogenitas.tex", table(body, "Heterogeneity of the effect of damaging shaking on mass-fight "
                                                 "reporting by pre-determined village characteristics, seven episodes",
                                           "tab:T5", "lrrlrrlr", notes, size="\\scriptsize", header=header))


# ── A1 robustness ──────────────────────────────────────────────────────────────────────────────────────────────
def a1(E, EC):
    rows = [("", "Main estimate $\\tau$ (Table~\\ref{tab:T2}, row 1)", "tau"),
            ("R1", "Without West Sumatra 2009 (nagari form 2011; assault wording)", "R1_tanpa_sumbar"),
            ("R2", "Without urban wards (kelurahan) in T and C", "R2_tanpa_kelurahan"),
            ("R3", "Only episodes with both windows outside Mar 2020--Dec 2021 (Yogyakarta, W. Sumatra, Pidie Jaya)", "R3_bebas_covid"),
            ("R3", "Direct COVID test: T $-$ C on the 2018$\\to$2021 pair, episodes whose actual pair differs", "R3_uji_langsung_2018_2021"),
            ("R3", "Direct COVID test: T $-$ C on the 2021$\\to$2024 pair, episodes whose actual pair differs", "R3_uji_langsung_2021_2024"),
            ("R4", "Treated threshold MMI $\\geq$ VI (C IV--V)", "R4_T6"),
            ("R4", "Treated threshold MMI $\\geq$ 7.5", "R4_T75"),
            ("R4", "MMI $\\geq$ VI with the VI-only expansion episodes (11 episodes)", "R4_perluasan_VI"),
            ("R5", "Certain classification: T if MMI $-$ SD $\\geq$ 7, C if MMI $+$ SD $<$ 6", "R5_pasti"),
            ("R5", "Alternative ShakeMap version (episodes with one)", "R5_alt_shakemap"),
            ("R5", "Point MMI at the unit centroid instead of the area mean", "R5_mmi_titik"),
            ("R6", "Without the two largest episodes (W. Sumatra, Pidie Jaya)", "R6_tanpa_dua_terbesar"),
            ("R6", "Inverse-variance episode weights", "R6_bobot_invers_varians"),
            ("R6", "Treated-unit-count episode weights", "tau_bobot_T"),
            ("R7", "Second-best crosswalk (cumulative attrition 1.64\\%)", "R7_crosswalk_b12"),
            ("R7", "Maximum over member villages (earlier aggregation rule)", "R7_maks_anggota"),
            ("R7", "Mean over members that answered (lenient)", "R7_longgar_anggota"),
            ("R7", "Only single-village units in both waves", "R7_anggota_tunggal"),
            ("R7", "Earlier specification on the second-best crosswalk (8 episodes)", "tau_v1_b12"),
            ("R8", "Comparison units from the whole footprint (no province restriction)", "R8_C_seluruh_jejak"),
            ("R8", "Matched comparison (province, prior conflict, log population; 3 nearest)", "R8_dicocokkan"),
            ("R8", "Contrast within coastal strata", "R8_strata_pesisir"),
            ("R9", "Contamination window 24 months", "R9_pencemaran_24"),
            ("R9", "Contamination window 48 months", "R9_pencemaran_48"),
            ("R10", "Outcome: item non-response (missing mass-fight answer)", "R10_isian_kosong"),
            ("R10", "Outcome: death in a mass fight", "R10_kematian"),
            ("R11", "Baseline = mean of all available pre waves", "R11_baseline_rata")]
    body = ""
    for code, lab, nm in rows:
        r = E.loc[nm]
        body += (f"{code} & {lab} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                 f"{pf(r.p_ri)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} \\\\\n")
        if nm == "R7_crosswalk_b12":
            # exploratory row (log_deviasi_v2.md, 13 Nov 2026): main estimand recomputed on the CAS26 partition (c11)
            r = EC.loc["tau"]
            body += (f"--- & Alternative crosswalk: \\citet{{CassidyMerdikawatiVelayudhan2026}} lineage (exploratory) & "
                     f"{f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                     f"{pf(r.p_ri)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} \\\\\n")
    body += ("R12 & Robust intervals with the jackknife covariance & \\multicolumn{6}{l}{see Table~\\ref{tab:T3}, Panel B} \\\\\n")
    header = ("Code & Change & Estimate (pp) & Baseline & 95\\% interval & $p$ & LOO range & $E$ \\\\\n\\midrule\n")
    notes = (REF + " Each row changes one element of the main specification and answers one threat; codes follow item 12 "
             "of the pre-analysis plan (Appendix~\\ref{app:pap}); the sample is the one defined by the row. The direct COVID tests hold the wave pair fixed and use "
             "the treated and comparison units of episodes whose actual pair is a different one; their $p$-values are "
             "taken against the placebo distribution of $\\tau$. Baseline = treated pre-wave mean of the row's outcome. "
             "The certain-classification row keeps four episodes with at least one certain treated and comparison unit; "
             "the alternative-ShakeMap row keeps the five episodes whose member events have a second published grid. "
             "The alternative-crosswalk row is not in the plan: it recomputes units, exposure, episodes and the placebo "
             "distribution on a village lineage released after the plan was frozen (Appendix~\\ref{app:cas26}).")
    write("tab_A1_ketahanan.tex", table(body, "Robustness of the effect of damaging shaking on mass-fight reporting: one "
                                             "change per row, first-difference linear probability model, village census 2005--2024", "tab:A1",
                                       "lp{8.6cm}rrlrlr", notes, size="\\scriptsize", landscape=True, header=header))


# ── A2 first stage ─────────────────────────────────────────────────────────────────────────────────────────────
def a2(E, PE):
    rows = ["\\multicolumn{7}{l}{\\textit{Panel A. Pooled over the observed episodes (equal weights)}} \\\\\n"
            "Contrast & Outcome & Estimate (pp) & Comparison mean & CV3 SE & CV3 95\\% $t$ interval & $E$ \\\\\n\\midrule\n"]
    items = [("VI $\\leq$ MMI $<$ VII vs IV--V", "Earthquake with losses reported, post wave", "F_VI"),
             ("VII $\\leq$ MMI $<$ VIII vs IV--V", "Earthquake with losses reported, post wave", "F_VII"),
             ("MMI $\\geq$ VIII vs IV--V", "Earthquake with losses reported, post wave", "F_VIII"),
             ("MMI $\\geq$ VII (treated) vs IV--V", "Earthquake with losses reported, post wave", "F_T"),
             ("IV--V (comparison) vs $<$ IV", "Earthquake with losses reported, post wave", "F_C_vs_R"),
             ("MMI $\\geq$ VII vs IV--V", "Earthquake deaths reported, post wave", "F_korban_T"),
             ("MMI $\\geq$ VIII vs IV--V", "Earthquake deaths reported, post wave", "F_korban_VIII")]
    for lab, out, nm in items:
        r = E.loc[nm]
        rows.append(f"{lab} & {out} & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {f(r.se_cv3_pp)} & "
                    f"{ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp)} & {n(r.n_episode)} \\\\\n")
    r = E.loc["CR_konflik"]
    rows.append(f"IV--V (comparison) vs $<$ IV & $\\Delta$ mass fight (placebo dose, pp) & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & "
                f"{f(r.se_cv3_pp)} & placebo {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)}, $p$ = {pf(r.p_ri)} & {n(r.n_episode)} \\\\\n")
    rows.append("\\addlinespace\n\\multicolumn{7}{l}{\\textit{Panel B. By episode: share reporting an earthquake with losses, "
                "band minus comparison (pp)}} \\\\\n"
                "Episode & Post wave & VI & VII & VIII+ & $\\geq$ VII & \\\\\n\\midrule\n")
    for ep in MAIN_EPS:
        p = PE.loc[ep]
        if pd.isna(p.F_T_pp):
            rows.append(f"{NAME[ep]} & {int(p.sesudah)} & \\multicolumn{{4}}{{l}}{{not observed: shock outside the post wave's disaster window}} & \\\\\n")
        else:
            rows.append(f"{NAME[ep]} & {int(p.sesudah)} & {f(p.F_VI_pp, 1)} & {f(p.F_VII_pp, 1)} & {f(p.F_VIII_pp, 1)} & {f(p.F_T_pp, 1)} & \\\\\n")
    body = "".join(rows)
    notes = ("Sample as in the notes to Table~\\ref{tab:T1}. First stage: the post-wave share of units whose head reports an earthquake with "
             "losses (level, not change, because the disaster recall window differs across waves), band minus the "
             "same-province comparison, for the four episodes whose main shock falls inside the post wave's disaster "
             "window (Yogyakarta 2006 in PODES 2008, West Sumatra 2009 in 2011, Pidie Jaya 2016 in 2018, Maluku 2023 in "
             "2024). A placebo distribution cannot be formed for these contrasts because placebo pairs never contain "
             "the shock in their disaster window; the reported uncertainty is the delete-one-episode jackknife (CV3) with a "
             "$t_3$ interval. Bands with fewer than ten units in an episode are left blank. Comparison mean = post-wave "
             "mean among same-province IV--V units. The last row of Panel A is the placebo dose contrast on the main "
             "outcome (felt against barely felt units), with the placebo-in-time interval of Table~\\ref{tab:T2}.")
    write("tab_A2_tahap_pertama.tex", table(body, "First stage and validation: village-reported earthquake losses by "
                                                 "ShakeMap intensity band, four episodes observed in the post wave's "
                                                 "disaster questionnaire", "tab:A2", "llrrrlr", notes, size="\\footnotesize", colsep="4pt",
                                           landscape=True))


# ── A3 attrition ───────────────────────────────────────────────────────────────────────────────────────────────
def a3(A):
    lab = {"CW2": "A (selected): 2005 parents", "IND03": "B: same chain, 2003 parents",
           "B12": "C (second-best)", "P14": "D: earlier panel units",
           "C13": "E: earlier lineage build", "A3": "F: first chain", "S1": "G: alternative chain to 2005",
           "CAS": "H: external chain, 2005--2014"}
    rows = ""
    for r in A.itertuples():
        guard = "yes" if r.lolos_guard is True or str(r.lolos_guard) == "True" else ("n/a" if r.crosswalk == "CAS" else "no")
        nt = "--" if pd.isna(r.nt_pass) else f"{100 * r.nt_pass:.1f} / {100 * r.nt_split_off:.1f} / {100 * r.nt_lumped:.1f}"
        cum = "--" if pd.isna(r.atrisi_kumulatif) else f(100 * r.atrisi_kumulatif)
        rows += (f"{lab[r.crosswalk]} & {nt} & {guard} & {f(100 * r.A_2008)} & {f(100 * r.A_2011)} & {f(100 * r.A_2014)} & "
                 f"{f(100 * r.A_2018) if not pd.isna(r.A_2018) else '--'} & {f(100 * r.A_2021) if not pd.isna(r.A_2021) else '--'} & "
                 f"{f(100 * r.A_2024) if not pd.isna(r.A_2024) else '--'} & {cum} & {n(r.n_base_tanpa_satuan)} & "
                 f"{r.base_per_satuan:.3f} & {f(100 * r.share_base_sendiri, 1)} & "
                 f"{f(100 * r.C_2024, 1) if not pd.isna(r.C_2024) else '--'} \\\\\n")
    header = ("Crosswalk & Name test & Guard & \\multicolumn{6}{c}{Attrition by wave (\\% of 69,955 base villages)} & "
              "$1-R$ & No unit & Base/unit & Alone & $C_{2024}$ \\\\\n"
              " & pass / split / lumped (\\%) & & 2008 & 2011 & 2014 & 2018 & 2021 & 2024 & (\\%) & (n) & & (\\%) & (\\%) \\\\\n\\midrule\n")
    notes = ("Computed before any outcome was read. Candidate A is candidate C with gaps in the chain filled; candidate H "
             "covers the waves to 2014 only. Base "
             "population: the 69,955 villages with a PODES 2005 record. Attrition in wave $t$ = share of base villages "
             "whose unit contains no village with a PODES $t$ record (villages given no unit count as attrition); $1-R$ = "
             "share not observed in at least one of the six later waves (the selection metric). Name test: share of "
             "46,669 test villages whose lineage is correct, split, or lumped, from the archived acceptance test "
             "(candidate B from a proxy frame). Guard: pass $\\geq$ 98\\%, split $\\leq$ 1\\%, lumped $\\leq$ 3\\%. Base/unit = "
             "base villages per unit; Alone = share of base villages alone in their unit; $C_{2024}$ = share of PODES 2024 "
             "villages mapped to a unit with a base village. Selection rule, fixed in advance: lowest $1-R$ among crosswalks "
             "that pass the guard, ties within 0.10 points broken by the lower lumped share.")
    write("tab_A3_atrisi_crosswalk.tex", table(rows, "Panel attrition of eight village crosswalks from the PODES 2005 "
                                                    "frame to 2024 and the pre-set selection rule", "tab:A3",
                                              "llcrrrrrrrrrrr", notes, size="\\scriptsize", landscape=True, header=header, colsep="4pt"))


# ── A4 dose ────────────────────────────────────────────────────────────────────────────────────────────────────
def a4(E, PE):
    rows = ["\\multicolumn{8}{l}{\\textit{Panel A. Band contrasts, eq.~(6), equal weights over episodes with $\\geq$ 10 units in the band}} \\\\\n"
            "Band vs IV--V & & Estimate (pp) & Baseline & 95\\% interval & $p$ & LOO range & $E$ \\\\\n\\midrule\n"]
    for lab, nm in (("VI $\\leq$ MMI $<$ VII", "dosis_VI"), ("VII $\\leq$ MMI $<$ VIII", "dosis_VII"), ("MMI $\\geq$ VIII", "dosis_VIII")):
        r = E.loc[nm]
        rows.append(f"{lab} & & {f(r.estimasi_pp)} & {f(r.dasar_pra_pp)} & {ci(r.ci95_fisher_lo_pp, r.ci95_fisher_hi_pp)} & "
                    f"{pf(r.p_ri)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} \\\\\n")
    s = E.loc["dosis_kemiringan_per_MMI"]
    rows.append(f"Linear slope of $\\Delta Y$ on MMI (descriptive, pp per MMI unit) & & {f(s.estimasi_pp)} & -- & "
                f"{ci(s.ci95_fisher_lo_pp, s.ci95_fisher_hi_pp)} & {pf(s.p_ri)} & -- & 7 \\\\\n")
    rows.append("\\addlinespace\n\\multicolumn{8}{l}{\\textit{Panel B. By episode (pp)}} \\\\\n"
                "Episode & & VI & VII & VIII+ & $\\geq$ VII ($\\tau_e$) & & \\\\\n\\midrule\n")
    for ep in MAIN_EPS:
        p = PE.loc[ep]
        rows.append(f"{NAME[ep]} & & {f(p.dosis_VI_pp)} & {f(p.dosis_VII_pp)} & {f(p.dosis_VIII_pp)} & {f(p.tau_pp)} & & \\\\\n")
    body = "".join(rows)
    notes = (REF + " Panel A replaces the treated group by one intensity band at a time against the same comparison "
             "group; VIII+ has at least ten units in four episodes. The slope pools all same-province units at MMI "
             "$\\geq$ IV with episode fixed effects and weights $1/n_e$ and is descriptive. "
             "Blank cells: fewer than ten units in the band.")
    write("tab_A4_dosis.tex", table(body, "Dose--response by ShakeMap intensity band: T $-$ C contrasts in the change in "
                                         "mass-fight reporting, seven episodes", "tab:A4", "llrrlrlr", notes,
                                   size="\\footnotesize", landscape=True))


# ── A5, A6 exploratory (Stage F) ───────────────────────────────────────────────────────────────────────────────
def a5(L, LV):
    lv = LV.set_index(["episode", "gelombang", "kelompok"]).rata_pp
    rows = ""
    for ep in MAIN_EPS:
        d = L[L.episode == NAME[ep]].sort_values("k")
        pre = LV[(LV.episode == NAME[ep]) & (LV.k == -1)].set_index("kelompok")
        first = True
        for r in d.itertuples():
            if r.k == 0:
                rows += (f"{NAME[ep] if first else ''} & $-1$ (pre-wave) & {int(pre.gelombang.iloc[0])} & "
                         f"{f(pre.loc['T', 'rata_pp'], 1)} & {f(pre.loc['C', 'rata_pp'], 1)} & 0 & & reference & "
                         f"{n(pre.loc['T', 'n'])} & {n(pre.loc['C', 'n'])} \\\\\n")
                first = False
            klab = "0 (post-wave)" if r.k == 0 else f"${r.k}$"
            rows += (f"{NAME[ep] if first else ''} & {klab} & {r.gelombang} & "
                     f"{f(lv[(NAME[ep], r.gelombang, 'T')], 1)} & {f(lv[(NAME[ep], r.gelombang, 'C')], 1)} & "
                     f"{f(r.kontras_pp)} & {f(r.se_neyman_pp)} & {ci(r.lo_pp, r.hi_pp)} & {n(r.n_T)} & {n(r.n_C)} \\\\\n")
            first = False
        rows += "\\addlinespace\n"
    header = ("Episode & $k$ & Wave & $\\bar Y^T$ (\\%) & $\\bar Y^C$ (\\%) & Contrast (pp) & SE (pp) & 95\\% interval & "
              "$N_T$ & $N_C$ \\\\\n\\midrule\n")
    notes = ("Exploratory; not in the pre-analysis plan. Sample as in the notes to Table~\\ref{tab:T1}. For each episode "
             "and wave: the percent of treated and comparison units reporting a mass fight, and the treated minus "
             "comparison difference in $Y_{w} - Y_{w^-}$, where $w^-$ is the pre-wave; a positive lead at $k \\leq -2$ "
             "means that the treated--comparison gap was larger in that wave than in the pre-wave. The equal-weight mean "
             "of the contrasts over episodes gives the leads of Table~\\ref{tab:T3} and, at $k = 0$, $\\hat\\tau$. SE: "
             "unit-level difference-in-means standard error within the episode, with a normal 95\\% interval; it "
             "measures sampling variation among the units of one earthquake and not uncertainty at the level of the "
             "shock, for which a single episode offers no reference distribution (at most five placebo pairs; "
             "Table~\\ref{tab:A6}). Levels at $k \\leq -2$ are computed on the units observed in both that wave and the "
             "pre-wave and not shaken at MMI $\\geq$ VI by another episode in that wave's window, so $N$ varies by row.")
    write("tab_A5_lead_per_episode.tex",
          table(rows, "Per-episode leads: share of units reporting a mass fight by wave and treated minus comparison "
                      "contrasts relative to the pre-wave, seven episodes", "tab:A5", "llrrrrrlrr", notes,
                size="\\scriptsize", header=header, colsep="3.5pt"))


def a6(CL, SL):
    rows = ""
    for ep in MAIN_EPS:
        d = CL[CL.episode == NAME[ep]]
        first = True
        for r in d.itertuples():
            pair = r.pasangan.replace("-", "$\\to$")
            rows += (f"{NAME[ep] if first else ''} & {pair} & "
                     f"{'before' if r.letak == 'sebelum gempa' else 'after'} & {n(r.n_T)} & {n(r.n_C)} & {f(r.beda_pra_pp)} & "
                     f"{f(r.kontras_pp)} & {f(r.kontras_A_pp)} \\\\\n")
            first = False
        rows += "\\addlinespace\n"
    lab = {"semua sel plasebo layak, efek tetap episode": "All placebo pairs, episode fixed effects",
           "hanya sel sebelum gempa, efek tetap episode": "Pre-earthquake pairs, episode fixed effects",
           "semua sel plasebo layak, tanpa efek tetap episode": "All placebo pairs, no fixed effects",
           "pasangan aktual, lintas tujuh episode (deskriptif)": "Actual pairs, across episodes"}
    rows += ("\\multicolumn{8}{l}{\\textit{Slope of the contrast on the pre-period gap ($-1$: the gap reverses within the "
             "pair; 0: the gap persists)}} \\\\\n")
    for r in SL.itertuples():
        rows += (f"\\multicolumn{{5}}{{l}}{{{lab[r.varian]} ({n(r.n_sel)} cells)}} & "
                 f"{f(r.kemiringan)} & ({f(r.se_jk)}) & {ci(r.lo, r.hi)} \\\\\n")
    header = ("Episode & Placebo pair & Position & $N_T$ & $N_C$ & Pre gap (pp) & Contrast (pp) & Conditional (pp) \\\\\n\\midrule\n")
    n_post = int((CL.letak == "sesudah gempa").sum())
    notes = ("Exploratory; not in the pre-analysis plan. Sample as in the notes to Table~\\ref{tab:T1}. Each row is one "
             f"eligible placebo pair of an episode: {len(CL)} in all, of which {n_post} lie after the episode's earthquake. "
             "Position is relative to the episode's earthquake. Pre gap = treated minus comparison difference in the "
             "percent reporting a mass fight in the first wave of the pair; Contrast = treated minus comparison difference "
             "in the change over the pair, the placebo analogue of $\\tau_e$; Conditional = the placebo analogue of "
             "$\\tau^A_e$. The placebo-in-time distribution of Table~\\ref{tab:T2} draws one pair per episode from these "
             "rows. Slope rows: weighted least squares of the contrast on the pre gap across cells, weights one over the "
             "number of cells of the episode, with the delete-one-episode jackknife standard error in parentheses and a "
             "$t$ interval in the last column; with episode fixed effects the slope uses deviations of a pair's pre gap "
             "from the episode's mean gap, and episodes with a single cell drop (seven episodes contribute to the first and "
             "third rows, five to the second).")
    write("tab_A6_sel_plasebo.tex",
          table(rows, "Placebo wave pairs by episode, their position relative to the earthquake, and the reversal of "
                      "pre-period gaps", "tab:A6", "lllrrrrr", notes, size="\\scriptsize", header=header, colsep="4pt"))


def main() -> None:
    E = pd.read_csv(TAB / "c02_estimasi.csv").set_index("estimand")
    EC = pd.read_csv(TAB / "c02_estimasi_CAS26.csv").set_index("estimand")     # exploratory CAS26 run (c11)
    PE = pd.read_csv(TAB / "c02_per_episode.csv").set_index("ep")
    C1 = pd.read_csv(TAB / "C1_tabel_episode.csv").set_index("ep")
    BAL = pd.read_csv(TAB / "c02_keseimbangan.csv")
    W = pd.read_csv(TAB / "c02_pratren_wald.csv").iloc[0]
    PW = pd.read_csv(TAB / "c02_daya_pratren.csv").set_index("tren_pct_dasar")
    H = pd.read_csv(TAB / "c03_honestdid.csv")
    HP = pd.read_csv(TAB / "c03_honestdid_titik_patah.csv").set_index("kovarians")
    B4 = pd.read_csv(TAB / "c04_boottest.csv").iloc[0]
    BH = pd.read_csv(TAB / "c06_bh.csv")
    A = pd.read_csv(TAB / "A_atrisi_crosswalk.csv")
    DEC = pd.read_csv(TAB / "c09_dekomposisi_v1.csv").set_index("ep")
    V1 = pd.read_csv(TAB / "c09_v1_per_episode.csv")
    BV = pd.read_csv(TAB / "c02_honestdid_bV.csv").set_index("koef")
    RV = pd.read_csv(TAB / "c10_ri_varian.csv")
    BT = pd.read_csv(TAB / "c10_batas_inferensi.csv")
    L = pd.read_csv(TAB / "c10_lead_per_episode.csv")
    LV = pd.read_csv(TAB / "c10_level_per_gelombang.csv")
    CL = pd.read_csv(TAB / "c10_sel_plasebo.csv")
    SL = pd.read_csv(TAB / "c10_kemiringan_pembalikan.csv")
    t1(E, PE, C1, BAL, DEC)
    t2(E, PE, B4, V1, RV, BT)
    t3(E, W, PW, H, HP, BV)
    t4(E, BH)
    t5(E, BH)
    a1(E, EC)
    a2(E, PE)
    a3(A)
    a4(E, PE)
    a5(L, LV)
    a6(CL, SL)
    # test document that compiles every table
    doc = ("\\documentclass[11pt]{article}\n\\usepackage[margin=2cm]{geometry}\n\\usepackage{booktabs,threeparttable,"
           "rotating,amsmath,natbib}\n\\begin{document}\n" +
           "".join(f"\\input{{{t}}}\n\\clearpage\n" for t in ["tab_T1_episode_keseimbangan", "tab_T2_utama", "tab_T3_diagnostik",
                                                              "tab_T4_mekanisme", "tab_T5_heterogenitas", "tab_A1_ketahanan",
                                                              "tab_A2_tahap_pertama", "tab_A3_atrisi_crosswalk", "tab_A4_dosis",
                                                              "tab_A5_lead_per_episode", "tab_A6_sel_plasebo"]) +
           "\\end{document}\n")
    (TAB / "uji_kompilasi_tabel.tex").write_text(doc, encoding="utf-8")
    log.info("Output: uji_kompilasi_tabel.tex (compile with pdflatex from 5. output/tables)")


if __name__ == "__main__":
    main()
