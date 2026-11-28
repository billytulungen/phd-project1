"""
d07_tabel_v3.py  (v2_fable, PAP v3)
-----------------------------------
Paper-ready LaTeX tables (booktabs, threeparttable) from the PAP v3 actual-mode outputs. Derived from c07_tabel.py,
which is left untouched; every file written here ends in _v3.tex so that no v2 table is overwritten.
No estimand is computed here. The only arithmetic is unit conversion (shares -> percentage points), interval ends as
a percent of the baseline, sums of unit counts, simple means of columns that d02 wrote (tau^A decomposition), the
minimum detectable effect at the realised CV3 standard error (PAP v3 section 13 factor times d02's SE), and the
HonestDiD breakdown value read off the fine grid that d03 exported (deviation D2 in log_deviasi_v3.md).

  tab_T1_episode_keseimbangan_v3   episodes, sample sizes, pre-wave shares; 2005 covariate balance
  tab_T2_utama_v3                  tau with CV3 t(6); tau^A (secondary), earlier specification, treated-unit weights;
                                   inference procedures for tau; placebo-in-time reference distribution with coverage
  tab_T3_diagnostik_v3             leads, tests T1 and T3, pre-trend power, HonestDiD on L1 and L3 (descriptive)
  tab_T4_mekanisme_v3              M-A, M-B, M-C with CV3 p, BH q, WCR-C; descriptive complements
  tab_T5_heterogenitas_v3          prior conflict, multi-ethnic (BH family); hazard zone (descriptive)
  tab_A1_ketahanan_v3              R1-R12
  tab_A2_tahap_pertama_v3          first stage by band and validation
  tab_A3_atrisi_crosswalk_v3       attrition: CW2, published lineage (CAS26), re-run lineage (final)
  tab_A4_dosis_v3                  dose bands and slopes
  tab_A5_lead_per_episode_v3       per-episode leads and lead composition; fixed-composition rows (R12)
  tab_A6_sel_plasebo_v3            the 30 placebo cells
  tab_A7_ancova_v3                 tau^A and its decomposition, eq. (5a)
  tab_A8_alternatif_v3             alternative estimators (descriptive)
  tab_A9_daya_cakupan_v3           minimum detectable effects and measured coverage

Input:  5. output/tables/{d02_estimasi, d02_per_episode, d02_keseimbangan, d02_pratren, d02_daya_pratren, d02_mde,
        d02_bh, d02_komposisi_lead, d02_sel_plasebo, d02_ancova_dekomposisi, d02_alternatif, d03_honestdid,
        d03_honestdid_titik_patah, d04_boottest, D1_tabel_episode, d09_level_per_gelombang}_v3.csv,
        d02_cakupan_v3_PLASEBO.csv; v3_kerja/tabel/A4_atrisi_crosswalk.csv, A4_uji_nama_proxy.csv
Output: 5. output/tables/tab_*_v3.tex, d07_angka_naskah_v3.csv (numbers quoted in the text); log 2. log/d07_tabel_v3.log
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB, LOG, A4 = V2 / "5. output/tables", V2 / "2. log", V2 / "v3_kerja/tabel"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "d07_tabel_v3.log", mode="w"), logging.StreamHandler(sys.stdout)],
                    force=True)
log = logging.getLogger("d07")
MAIN_EPS = [64, 84, 121, 128, 129, 148, 149]
NAME = {64: "Yogyakarta 2006", 84: "West Sumatra 2009", 121: "Pidie Jaya 2016", 128: "Lombok 2018",
        129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023"}
EN = {"Yogyakarta 2006": "Yogyakarta 2006", "Sumatera Barat 2009": "West Sumatra 2009", "Pidie Jaya 2016": "Pidie Jaya 2016",
      "Lombok 2018": "Lombok 2018", "Palu 2018": "Palu 2018", "Cianjur 2022": "Cianjur 2022", "Maluku 2023": "Maluku 2023"}
ANGKA: list[dict] = []          # number-trace rows: every number the text quotes that is not printed in a table


def f(x, d: int = 2) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "--"
    s = f"{x:,.{d}f}"
    if float(s.replace(",", "")) == 0:
        s = s.replace("-", "")
    return s.replace("-", "$-$")


def ci(lo, hi, d: int = 2) -> str:
    return "--" if pd.isna(lo) or pd.isna(hi) else f"[{f(lo, d)}; {f(hi, d)}]"


def n(x) -> str:
    return "--" if pd.isna(x) else f"{int(x):,}"


def pf(x) -> str:
    if pd.isna(x):
        return "--"
    return "$<$0.001" if x < 0.0005 else f"{x:.3f}"


def table(body: str, caption: str, label: str, colspec: str, notes: str, header: str, size: str = "\\footnotesize",
          colsep: str = "3pt", landscape: bool = False) -> str:
    env = "sidewaystable" if landscape else "table"
    return (f"\\begin{{{env}}}[htbp]\n\\centering\n{size}\n\\setlength{{\\tabcolsep}}{{{colsep}}}\n"
            f"\\begin{{threeparttable}}\n\\caption{{{caption}}}\n\\label{{{label}}}\n\\begin{{tabular}}{{{colspec}}}\n"
            f"\\toprule\n{header}\\midrule\n{body}\\bottomrule\n\\end{{tabular}}\n\\begin{{tablenotes}}[flushleft]\n"
            f"\\footnotesize\n\\item \\textit{{Notes:}} {notes}\n\\end{{tablenotes}}\n\\end{{threeparttable}}\n\\end{{{env}}}\n")


def write(name: str, tex: str) -> None:
    assert name.endswith("_v3.tex")
    p = TAB / name
    p.write_text(tex, encoding="utf-8")
    log.info(f"Output: {p.name} ({p.stat().st_size:,} bytes)")


def note(key: str, value, source: str) -> None:
    ANGKA.append(dict(kunci=key, nilai=value, sumber=source))


SAMPLE = ("Sample: units are villages of the 2005 census frame grouped with their successors under the crosswalk method "
          "of \\citet{CassidyMerdikawatiVelayudhan2026}, in the footprint of the seven earthquake episodes of 2005--2024 "
          "with at least ten treated units. Treated: area-weighted ShakeMap MMI $\\geq$ VII; comparison: IV $\\leq$ MMI "
          "$<$ VI in a province that holds a treated unit; units at VI $\\leq$ MMI $<$ VII are excluded, as are Jakarta "
          "and units shaken at MMI $\\geq$ VI by another episode between 36 months before the pre-wave's recall window "
          "and the post-wave enumeration. Outcome: share of member villages whose head reports at least one mass fight "
          "in the 12 months before enumeration. Episodes are weighted equally.")
INFER = ("Inference is at the episode level, the level of treatment assignment. CV3 SE = delete-one-episode jackknife "
         "standard error; the 95\\% interval is the estimate $\\pm\\, t_{0.975,E-1}$ times that standard error and the "
         "$p$-value is two-sided from $t_{E-1}$, with $E$ the number of contributing episodes. LOO range = range of the "
         "estimate when each episode is dropped in turn. Baseline = pre-wave mean of the outcome among treated units, "
         "equal-weight mean over the episodes of the row.")
REF = "Sample as in the notes to Table~\\ref{tab:T1}; inference as in the notes to Table~\\ref{tab:T2}."
HEAD = ("& Estimate & CV3 SE & 95\\% interval & $p$ & LOO range & $E$ & Baseline \\\\\n"
        "& (pp) & (pp) & $t_{E-1}$ (pp) & & (pp) & & (pp) \\\\\n")
SPEC = "p{5.6cm}rrlrlrr"


def row(E: pd.DataFrame, key: str, label: str, d: int = 2, base: bool = True) -> str:
    r = E.loc[key]
    se = f"({f(r.se_cv3_pp, d)})" if pd.notna(r.se_cv3_pp) else "--"
    return (f"{label} & {f(r.estimasi_pp, d)} & {se} & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp, d)} & {pf(r.p_cv3)} & "
            f"{ci(r.loo_min_pp, r.loo_max_pp, d)} & {n(r.n_episode)} & {f(r.dasar_pp, d) if base else ''} \\\\\n")


def sec(text: str, ncol: int = 8) -> str:
    return f"\\multicolumn{{{ncol}}}{{l}}{{\\textit{{{text}}}}} \\\\\n"


# ── T1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t1(E, PE, D1, BAL, LV):
    rows = []
    pre = LV[LV.k == -1].set_index(["episode", "kelompok"]).rata_pp
    cpre = []
    for ep in MAIN_EPS:
        c, p = D1.loc[ep], PE.loc[ep]
        yT, yC = pre[(p.label, "T")], pre[(p.label, "C")]
        cpre.append(yC)
        rows.append(" & ".join([NAME[ep], f"{pd.Timestamp(c.main_date):%d %b %Y}", f"{c.mag:.1f}",
                                f"{int(c.pra)}$\\to${int(c.sesudah)}", f"{c.h_e:.1f}", n(p.n_T_bersih), n(p.n_C_bersih),
                                n(c.n_VI), n(c.n_VIII), n(c.K_lead), "yes" if c.tahap1_teramati else "no",
                                f(yT, 1), f(yC, 1)]) + " \\\\\n")
    P7 = PE.loc[MAIN_EPS]
    tot = " & ".join(["All seven", "", "", "", "", n(P7.n_T_bersih.sum()), n(P7.n_C_bersih.sum()),
                      n(D1.loc[MAIN_EPS].n_VI.sum()), n(D1.loc[MAIN_EPS].n_VIII.sum()), "", "4 of 7",
                      f(E.loc["tau", "dasar_pp"], 1), f(float(np.mean(cpre)), 1)]) + " \\\\\n"
    note("N_T total", int(P7.n_T_bersih.sum()), "d02_per_episode_v3.csv n_T_bersih")
    note("N_C total", int(P7.n_C_bersih.sum()), "d02_per_episode_v3.csv n_C_bersih")
    note("C pre mean, equal-weight", float(np.mean(cpre)), "d09_level_per_gelombang_v3.csv k=-1, C")
    sT = P7.n_T_bersih / P7.n_T_bersih.sum()
    note("share of treated units in Pidie Jaya + West Sumatra", float(sT.loc[[84, 121]].sum()), "d02_per_episode_v3.csv")
    note("effective episodes 1/sum s_e^2 (estimation sample)", float(1 / (sT ** 2).sum()), "d02_per_episode_v3.csv")
    lab = {"pesisir_2005": "Coastal village (2005)", "pertanian_2005": "Agriculture main income (2005)",
           "multietnis_2005": "More than one ethnic group (2005)", "kelurahan_2005": "Urban ward (kelurahan, 2005)",
           "perkotaan_2005": "Urban classification (2005)", "SD_per_desa_2005": "Primary schools per village (2005)",
           "puskesmas_2005": "Health centre in village (2005)", "pasar_2005": "Market in village (2005)",
           "log_penduduk_2005": "Log population (2005)", "jarak_hiposentral_km": "Hypocentral distance (km)",
           "zona_KRB_tinggi": "High seismic-hazard zone (national hazard map)",
           "perkelahian_pra": "Mass fight reported, pre-wave", "riwayat_perkelahian": "Any mass fight before the pre-wave"}
    rowsB = "".join(f"{lab[r.variabel]} & {f(r.rata_T, 3)} & {f(r.rata_C, 3)} & {f(r.beda_standar, 2)} & {n(r.n_T)} & "
                    f"{n(r.n_C)} \\\\\n" for r in BAL.itertuples())
    notes = (SAMPLE + " Panel A: $h_e$ = months from the main shock to the start of the post-wave's 12-month recall "
             "window; $N_T$, $N_C$ = treated and comparison units with a non-missing outcome in both waves; VI excl. = "
             "units at VI $\\leq$ MMI $<$ VII; VIII+ = treated units at MMI $\\geq$ VIII; Leads = census waves "
             "available before the pre-wave (leads are reported to $k = -5$); First stage = main shock inside the post-wave's disaster recall "
             "period; $\\bar Y_{\\mathrm{pre}}$ = percent of units reporting a mass fight in the pre-wave; the last row gives "
             "sums of units and equal-weight means over episodes. Panel B: equal-weight means over episodes of the "
             "within-episode means; standardized difference = (mean T $-$ mean C) / pooled SD, averaged over episodes; the "
             "last two rows use the outcome in the pre-wave and in all earlier waves (the 2003 census for Yogyakarta). "
             "Hypocentral distance is unbalanced by construction.")
    tex = ("\\begin{table}[htbp]\n\\centering\n\\scriptsize\n\\setlength{\\tabcolsep}{3.5pt}\n\\begin{threeparttable}\n"
           "\\caption{Earthquake episodes, estimation sample and balance of treated (MMI $\\geq$ VII) and comparison "
           "(IV--V, same province) village units}\n\\label{tab:T1}\n"
           "\\begin{tabular}{lllcrrrrrccrr}\n\\toprule\n\\multicolumn{13}{l}{\\textit{Panel A. Episodes}} \\\\\n"
           "Episode & Main shock & $M_w$ & Waves & $h_e$ & $N_T$ & $N_C$ & VI & VIII+ & Leads & First & "
           "$\\bar Y^{T}_{\\mathrm{pre}}$ & $\\bar Y^{C}_{\\mathrm{pre}}$ \\\\\n & & & & & & & excl. & & & stage & & \\\\\n"
           "\\midrule\n" + "".join(rows) + "\\midrule\n" + tot + "\\bottomrule\n\\end{tabular}\n\n\\vspace{0.6em}\n"
           "\\begin{tabular}{p{7.2cm}rrrrr}\n\\toprule\n\\multicolumn{6}{l}{\\textit{Panel B. Balance, equal-weight means "
           "over the seven episodes}} \\\\\n & Treated & Comparison & Std. diff. & $N_T$ & $N_C$ \\\\\n\\midrule\n" + rowsB +
           "\\bottomrule\n\\end{tabular}\n\\begin{tablenotes}[flushleft]\n\\scriptsize\n\\item \\textit{Notes:} " + notes +
           "\n\\end{tablenotes}\n\\end{threeparttable}\n\\end{table}\n")
    write("tab_T1_episode_keseimbangan_v3.tex", tex)


# ── T2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t2(E, BT, COV, AN):
    t = E.loc["tau"]
    b = t.dasar_pp
    pct = lambda lo, hi: f"[{f(100 * lo / b, 0)}; {f(100 * hi / b, 0)}]"  # noqa: E731

    def rowA(key, label):
        r = E.loc[key]
        return (f"{label} & {f(r.estimasi_pp)} & ({f(r.se_cv3_pp)}) & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp)} & "
                f"{pf(r.p_cv3)} & [{f(100 * r.ci95_cv3_lo_pp / r.dasar_pp, 0)}; {f(100 * r.ci95_cv3_hi_pp / r.dasar_pp, 0)}] & "
                f"{ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} & {f(r.dasar_pp)} \\\\\n")
    A = (sec("Panel A. Estimands, with jackknife (CV3) inference over episodes", 9) +
         "\\multicolumn{9}{l}{Primary estimand (the one confirmatory test)} \\\\\n" +
         rowA("tau", "(1) $\\tau$, eq.~(\\ref{eq:tau}): first difference") + "\\addlinespace\n"
         "\\multicolumn{9}{l}{Pre-specified secondary estimands (not confirmatory)} \\\\\n" +
         rowA("tau_A", "(2) $\\tau^{A}$, eq.~(\\ref{eq:ancova}): post-wave level given the pre-wave report") +
         rowA("tau_v1", "(3) Earlier specification, eight episodes") +
         rowA("tau_bobot_T", "(4) $\\tau$ with treated-unit episode weights"))
    bt = BT.loc["tau"]
    Bp = (sec("Panel B. Inference procedures for $\\tau$ (row 1)", 9) +
          f"Jackknife over episodes (CV3), $t_6$ (primary) & {f(t.estimasi_pp)} & ({f(t.se_cv3_pp)}) & "
          f"{ci(t.ci95_cv3_lo_pp, t.ci95_cv3_hi_pp)} & {pf(t.p_cv3)} & {pct(t.ci95_cv3_lo_pp, t.ci95_cv3_hi_pp)} & & 7 & \\\\\n"
          f"Wild cluster bootstrap (WCR-C), Webb weights & {f(bt.tau_pp)} & & {ci(bt.ci_wcrc_webb_lo_pp, bt.ci_wcrc_webb_hi_pp)} & "
          f"{pf(bt.p_wcrc_webb)} & {pct(bt.ci_wcrc_webb_lo_pp, bt.ci_wcrc_webb_hi_pp)} & & 7 & \\\\\n"
          f"Wild cluster bootstrap (WCR-C), Rademacher, 128 sign vectors & {f(bt.tau_pp)} & & "
          f"{ci(bt.ci_wcrc_rad_lo_pp, bt.ci_wcrc_rad_hi_pp)} & {pf(bt.p_wcrc_rademacher)} & "
          f"{pct(bt.ci_wcrc_rad_lo_pp, bt.ci_wcrc_rad_hi_pp)} & & 7 & \\\\\n")
    c = COV[(COV.buang_sel_berikutnya)].set_index("estimand")

    def rowC(key, label):
        r = E.loc[key]
        return (f"{label} & {f(r.acuan_rata_plasebo_pp)} & {f(r.acuan_sd_plasebo_pp)} & "
                f"{ci(r.acuan_fisher_lo_pp, r.acuan_fisher_hi_pp)} & {pf(r.acuan_p)} & "
                f"{f(c.loc[key, 'cakupan_fisher'], 2)} & {f(c.loc[key, 'cakupan_cv3_t'], 2)} & 7 & \\\\\n")
    C = (sec("Panel C. Placebo-in-time reference distribution (25,600 assignments; not a basis for claims)", 9) +
         "& Placebo & Placebo & Inverted 95\\% & Centred & \\multicolumn{2}{l}{Measured coverage of a nominal} & & \\\\\n"
         "& mean (pp) & SD (pp) & interval (pp) & $p$ & \\multicolumn{2}{l}{95\\% interval: reference; CV3 $t_6$} & $E$ & \\\\\n"
         "\\cmidrule(lr){2-7}\n" + rowC("tau", "$\\tau$") + rowC("tau_A", "$\\tau^{A}$"))
    head = ("& Estimate & CV3 SE & 95\\% interval & $p$ & Interval, \\% & LOO range & $E$ & Baseline \\\\\n"
            "& (pp) & (pp) & (pp) & & of baseline & (pp) & & (pp) \\\\\n")
    Pmin, Pmax = np.minimum(AN.tau_pp, AN.tauA_pp).mean(), np.maximum(AN.tau_pp, AN.tauA_pp).mean()
    notes = (SAMPLE + " " + INFER + " Row (2) compares post-wave levels of treated and comparison units within strata "
             "of the pre-wave report; it retains most of the persistent level difference between the two groups "
             f"(Appendix Table~\\ref{{tab:A7}}): less its placebo mean per episode it is {f(AN.tauA_terpusat_pp.mean())} points, "
             f"and the means over episodes of the smaller and of the larger of $\\tau_e$ and $\\tau^A_e$ are {f(Pmin)} and "
             f"{f(Pmax)}. Row (3) uses comparison units from the whole footprint, the maximum over member villages and the "
             "episode rules of the earlier analysis (Appendix~\\ref{app:informed}). Under treated-unit weights the inverse "
             "Herfindahl index of treated shares is 3.6 episodes. Panel B: the wild cluster bootstrap is the restricted "
             "bootstrap on the stacked regression~(\\ref{eq:lpm}) with episode clusters, 9,999 Webb draws (seed 20261111) or "
             "all 128 Rademacher sign vectors. Panel C: each episode is assigned to every eligible placebo pair of adjacent "
             "census waves and the estimand recomputed on all 25,600 combinations; the interval inverts the centred test "
             "under a constant shift. Coverage is measured by treating each combination of placebo pairs in turn as the "
             "actual one; the placebo cells are few and dependent, so the coverage figures are imprecise "
             "(Appendix Table~\\ref{tab:A9}).")
    write("tab_T2_utama_v3.tex", table(
        A + "\\addlinespace\n" + Bp + "\\addlinespace\n" + C,
        "Effect of damaging shaking (MMI $\\geq$ VII against IV--V) on the probability that a village unit reports a mass "
        "fight: first-difference linear probability model by episode, seven earthquake episodes, village census 2005--2024",
        "tab:T2", "p{4.2cm}rrlrlllr", notes, head, size="\\scriptsize", colsep="2.5pt"))
    note("tau upper CV3 as % baseline", 100 * t.ci95_cv3_hi_pp / b, "d02_estimasi_v3.csv tau")
    note("tau upper WCR Webb / Rademacher as % baseline",
         f"{100 * bt.ci_wcrc_webb_hi_pp / b:.1f} / {100 * bt.ci_wcrc_rad_hi_pp / b:.1f}", "d04_boottest_v3.csv tau")
    note("tau lower CV3 as % baseline", 100 * t.ci95_cv3_lo_pp / b, "d02_estimasi_v3.csv tau")
    note("tau^A centred; mean min; mean max", f"{AN.tauA_terpusat_pp.mean():.3f}; {Pmin:.3f}; {Pmax:.3f}",
         "d02_ancova_dekomposisi_v3.csv (also d02_estimasi_v3.log)")
    note("additional unit reports at the CV3 upper end (N_T x upper)", "see N_T total", "d02_estimasi_v3.csv; d02_per_episode_v3.csv")


# ── T3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t3(E, W, PW, H, HP, PE):
    A = sec("Panel A. Leads, equal-weight means over the episodes that have them, eq.~(\\ref{eq:es})")
    for k in (5, 4, 3, 2):
        A += row(E, f"lead_m{k}", f"$\\bar\\beta_{{-{k}}}$: {k - 1} wave{'s' if k > 2 else ''} before the pre-wave")
    A += row(E, "tau_L1", "$\\tau^{L1}$: post-wave contrast, six episodes with a lead")
    A += row(E, "tau_L3", "$\\tau^{L3}$: post-wave contrast, five episodes with three leads")
    w1, w3 = W.loc["L1"], W.loc["L3"]
    B = (sec("Panel B. Pre-trend tests (jackknife covariance over episodes)") +
         f"\\multicolumn{{8}}{{l}}{{T1: $\\bar\\beta_{{-2}} = 0$ on L1 (six episodes): $t^2 = {w1.wald:.2f}$, "
         f"$p = {w1.p_hotelling_F:.3f}$ from $t_5$ ({w1.p_chi2:.3f} from $\\chi^2_1$)}} \\\\\n"
         f"\\multicolumn{{8}}{{l}}{{T3: $\\bar\\beta_{{-4}} = \\bar\\beta_{{-3}} = \\bar\\beta_{{-2}} = 0$ on L3 (five episodes): "
         f"Hotelling $T^2 = {w3.wald:.2f}$, $p = {w3.p_hotelling_F:.3f}$ from $F_{{3,2}}$ ({w3.p_chi2:.3f} from $\\chi^2_3$)}} \\\\\n")
    P = PW[PW.dasar.str.contains("7 episode")]
    C = sec("Panel C. Power of the two tests against a linear differential trend (simulation calibrated to placebo cells)")
    C += ("\\multicolumn{8}{l}{\\begin{tabular}{@{}llrrrrr@{}}Model of the level gap & Trend, bias in $\\tau$ & T1 & T3 & "
          "Either & $\\mathrm{E}[\\hat\\tau \\mid$ pass both$]$ \\\\\n")
    mod = {"iid_level": "independent across waves", "random_walk": "persistent (independent contrasts)"}
    for r in P.itertuples():
        C += (f"{mod[r.model]} & {int(r.tren_pct_dasar)}\\% of baseline = {r.gamma_pp:.2f} pp & {r.daya_T1_lead_m2:.2f} & "
              f"{r.daya_T3_hotelling:.2f} & {r.daya_salah_satu:.2f} & {f(r.E_tau_bersyarat_lolos_pp, 1)} pp \\\\\n")
    C += "\\end{tabular}} \\\\\n"
    D = sec("Panel D. Sensitivity to violations of parallel trends (relative magnitudes; descriptive)")
    D += ("\\multicolumn{8}{l}{\\begin{tabular}{@{}lllll@{}}& $\\bar M = 0$ & $\\bar M = 0.5$ & $\\bar M = 1$ & $\\bar M = 2$ \\\\\n")
    for s, lab in (("L1", "L1: six episodes, one lead"), ("L3", "L3: five episodes, three leads")):
        h = H[(H.himpunan == s) & (H.delta == "rm") & (H.selang_asli == 0)].set_index("mbar")
        D += lab + "".join(f" & {ci(100 * h.loc[m, 'lb'], 100 * h.loc[m, 'ub'])}" for m in (0, 0.5, 1, 2)) + " \\\\\n"
    D += "\\end{tabular}} \\\\\n"
    # breakdown values: zero from d03's file; +100% of the set's baseline from the fine grid (deviation D2)
    bd = {}
    for s in ("L1", "L3"):
        g = H[(H.himpunan == s) & (H.delta == "rm_halus") & (H.selang_asli == 0)].sort_values("mbar")
        base = E.loc[f"tau_{s}", "dasar_pp"]
        hit = g[100 * g.ub >= base]
        bd[s] = (HP.loc[s, "mbar_patah_nol"], hit.mbar.iloc[0] if len(hit) else np.nan, base)
        note(f"HonestDiD {s}: breakdown Mbar for zero; for +100% of the set baseline ({base:.2f} pp)",
             f"{bd[s][0]:g}; {bd[s][1]:g}", "d03_honestdid_titik_patah_v3.csv; d03_honestdid_v3.csv rm_halus (D2)")
    sd = H[(H.himpunan == "L3") & (H.delta == "sd") & (H.selang_asli == 0)].sort_values("mbar")
    for r in sd.itertuples():
        note(f"HonestDiD L3 smoothness M={r.mbar:g}", f"[{100 * r.lb:.2f}; {100 * r.ub:.2f}]", "d03_honestdid_v3.csv sd")
    notes = (REF + " Each lead is the treated minus comparison difference in $Y_{w^- + k + 1} - Y_{w^-}$ on the units "
             "that pass the lead rule and are observed in both waves, so each lead has its own sample (Appendix "
             "Table~\\ref{tab:A5}). L1 is the set of six episodes with a lead at $k = -2$; L3 the five with leads at "
             "$k = -4, -3, -2$. Panel C: 20,000 replications per row; the baseline is 3.11 percent; `Either' is the "
             "probability that T1 or T3 rejects at 5 percent. Panel D: \\citet{RambachanRoth2023} 95 percent intervals "
             "for $\\tau^{L1}$ and $\\tau^{L3}$ when the post-earthquake violation is at most $\\bar M$ times the largest "
             "change between consecutive pre-period coefficients, with uncentred coefficients and the jackknife covariance. "
             "Their coverage guarantee is asymptotic in the number of clusters; with five or six episodes they are a "
             f"descriptive sensitivity analysis. The interval contains zero from $\\bar M = {bd['L1'][0]:g}$ on both sets and "
             f"contains an increase equal to the set's baseline ({bd['L1'][2]:.2f} and {bd['L3'][2]:.2f} percent) from "
             f"$\\bar M = {bd['L1'][1]:g}$ on L1 and $\\bar M = {bd['L3'][1]:g}$ on L3.")
    write("tab_T3_diagnostik_v3.tex", table(
        A + "\\addlinespace\n" + B + "\\addlinespace\n" + C + "\\addlinespace\n" + D,
        "Pre-period diagnostics for the effect of damaging shaking on mass-fight reporting: leads, pre-trend tests, their "
        "power, and sensitivity intervals", "tab:T3", SPEC, notes, HEAD, size="\\scriptsize", colsep="2.5pt"))
    return bd


# ── T4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t4(E, BH, BT):
    q = BH[BH.keluarga == "mekanisme"].set_index("estimand").q_bh
    body = sec("Panel A. Mechanism tests (one Benjamini--Hochberg family)", 9)
    for key, lab in (("MA_pencurian_minus_penganiayaan", "M-A: change in theft minus change in assault (predicted $+$)"),
                     ("MB_sebab_harta_kebijakan", "M-B: fight caused by property or policy (predicted $+$)"),
                     ("MC_C_dekat_vs_jauh", "M-C: same-province felt minus other-province felt (predicted $+$)")):
        r = E.loc[key]
        b = BT.loc[key]
        body += (f"{lab} & {f(r.estimasi_pp)} & ({f(r.se_cv3_pp)}) & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp)} & {pf(r.p_cv3)} & "
                 f"{pf(q[key])} & {pf(b.p_wcrc_webb)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} & {f(r.dasar_pp)} \\\\\n")
    body += "\\addlinespace\n" + sec("Panel B. Descriptive complements (no confirmatory $p$-value)", 9)

    def rd(key, lab, scale=1.0, d=2):
        r = E.loc[key]
        se = f"({f(scale * r.se_cv3_pp, d)})" if pd.notna(r.se_cv3_pp) else "--"
        return (f"{lab} & {f(scale * r.estimasi_pp, d)} & {se} & {ci(scale * r.ci95_cv3_lo_pp, scale * r.ci95_cv3_hi_pp, d)} & & & & "
                f"{ci(scale * r.loo_min_pp, scale * r.loo_max_pp, d)} & {n(r.n_episode)} & {f(scale * r.dasar_pp, d)} \\\\\n")
    body += rd("MAp_pencurian", "Change in theft reports")
    body += rd("MAp_penganiayaan", "Change in assault reports")
    body += rd("MAp_pencurian_minus_perkelahian", "Change in theft minus change in mass fights")
    body += rd("MBp_bantuan_pusat", "Central-government disaster aid received, post-wave level")
    body += rd("MBp_bantuan_kab", "District-government disaster aid received, post-wave level")
    body += rd("MBpp_perkelahian_aparat", "Fight between residents and government officers")
    body += rd("MD_musyawarah", "M-D: village meetings per year (number, not pp)", scale=0.01)
    body += rd("CR_konflik", "Felt (IV--V) minus barely felt ($<$ IV) units, mass fights")
    body += rd("H_fase_awal", "Phase: post-window opens within 12 months (five episodes)")
    body += rd("H_fase_akhir", "Phase: post-window opens after 18 months (Lombok, Palu)")
    head = ("& Estimate & CV3 SE & 95\\% interval & $p$ & BH $q$ & WCR-C & LOO range & $E$ & Baseline \\\\\n"
            "& (pp) & (pp) & $t_{E-1}$ (pp) & CV3 & & $p$ & (pp) & & (pp) \\\\\n")
    notes = (REF + " Each row applies the contrast of equation~(\\ref{eq:tau}) to another census item. BH $q$ = "
             "Benjamini--Hochberg adjusted $p$-value within the three-test family; a mechanism counts as supported only if "
             "$q < 0.10$, the sign matches the prediction and the LOO range keeps the sign. WCR-C $p$ = restricted wild "
             "cluster bootstrap with Webb weights. M-B uses the six episodes whose pre-wave is 2008 or later; the policy "
             "code exists from 2011. M-C uses the three episodes with at least ten felt units in other provinces. Aid rows "
             "are post-wave levels for Yogyakarta and West Sumatra, the two episodes whose post-wave records aid by source; "
             "with two episodes no standard error is computed. Baselines: theft for M-A and the theft rows, the row's own "
             "outcome otherwise; for aid rows and the felt-versus-barely-felt row, the mean of the reference group. The "
             "meetings item exists from 2018 (four episodes).")
    write("tab_T4_mekanisme_v3.tex", table(body, "Mechanisms: contrasts between treated and comparison village units on other "
          "census items, seven earthquake episodes", "tab:T4", "p{4.9cm}rrlrrrlrr", notes, head, size="\\scriptsize", colsep="2.5pt"))


# ── T5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def t5(E, BH):
    q = BH[BH.keluarga == "heterogenitas"].set_index("estimand").q_bh
    body = ""
    for stem, lab, fam in (("riwayat", "Prior reported mass fight", True), ("multietnis", "More than one ethnic group", True),
                           ("krb", "High seismic-hazard zone (descriptive)", False)):
        body += sec(lab + (f": difference predicted {'$+$' if fam else 'smaller in absolute value'}"), 9)
        for suf, l2 in (("1", "\\quad $Z = 1$"), ("0", "\\quad $Z = 0$"), ("selisih", "\\quad Difference")):
            r = E.loc[f"HET_{stem}_{suf}"]
            qq = pf(q[f"HET_{stem}_selisih"]) if (fam and suf == "selisih") else ""
            body += (f"{l2} & {f(r.estimasi_pp)} & ({f(r.se_cv3_pp)}) & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp)} & "
                     f"{pf(r.p_cv3)} & {qq} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} & {f(r.dasar_pp)} \\\\\n")
    head = ("& Estimate & CV3 SE & 95\\% interval & $p$ & BH $q$ & LOO range & $E$ & Baseline \\\\\n"
            "& (pp) & (pp) & $t_{E-1}$ (pp) & CV3 & & (pp) & & (pp) \\\\\n")
    notes = (REF + " Each block gives the contrast of equation~(\\ref{eq:tau}) within the two values of a moderator fixed "
             "before the earthquake, and the equal-weight mean over episodes of the within-episode difference; an episode "
             "contributes to a row only if it has treated and comparison units in that group, so the difference need not "
             "equal the gap between the two rows above it. Prior fight: the unit reported a mass fight in some wave before "
             "the pre-wave; it is zero only if every earlier wave is observed, and missing otherwise. The two differences "
             "with a verified pre-earthquake vintage form one Benjamini--Hochberg family. The hazard-zone split is "
             "descriptive because the vintage of the hazard map could not be shown to precede every episode.")
    write("tab_T5_heterogenitas_v3.tex", table(body, "Heterogeneity of the effect of damaging shaking on mass-fight reporting "
          "by three pre-determined moderators", "tab:T5", "p{5.2cm}rrlrrlrr", notes, head, size="\\scriptsize", colsep="3pt"))


# ── A1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a1(E):
    G = [("Main estimate", [("tau", "$\\tau$, Table~\\ref{tab:T2} row (1)")]),
         ("R1--R2. Questionnaire breaks", [("R1_tanpa_sumbar", "R1: without West Sumatra 2009"),
                                           ("R2_tanpa_kelurahan", "R2: without urban wards")]),
         ("R3. COVID-19", [("R3_bebas_covid", "Episodes with both windows outside the pandemic"),
                           ("R3_uji_langsung_2018_2021", "Direct test: placebo contrast on the 2018$\\to$2021 pair"),
                           ("R3_uji_langsung_2021_2024", "Direct test: placebo contrast on the 2021$\\to$2024 pair")]),
         ("R4--R5. Thresholds and exposure measurement", [
             ("R4_T6", "R4: treated at MMI $\\geq$ VI"), ("R4_T75", "R4: treated at MMI $\\geq$ 7.5"),
             ("R4_perluasan_VI", "R4: treated at MMI $\\geq$ VI, twelve episodes"),
             ("R5_pasti", "R5: certain classification (MMI $\\pm$ its SD)"),
             ("R5_alt_shakemap", "R5: alternative published ShakeMap"), ("R5_mmi_titik", "R5: MMI at the unit point")]),
         ("R6. Episode weights", [("R6_tanpa_dua_terbesar", "Without the two largest episodes"),
                                  ("tau_bobot_T", "Treated-unit weights"), ("R6_bobot_invers_varians", "Inverse-variance weights")]),
         ("R7. Crosswalk and aggregation", [
             ("R7_crosswalk_cw2", "Second-best crosswalk (own lineage of the 2005 frame)"),
             ("R7_v1_cw2", "Second-best crosswalk, earlier specification"),
             ("R7_maks_anggota", "Maximum over member villages"), ("R7_longgar_anggota", "Mean over members that answered"),
             ("R7_anggota_tunggal", "Single-village units only")]),
         ("R8. Comparison group", [("R8_C_seluruh_jejak", "Felt units of the whole footprint"),
                                   ("R8_dicocokkan", "Matched comparison units"), ("R8_strata_pesisir", "Within coastal strata")]),
         ("R9. Contamination window", [("R9_pencemaran_24", "24 months"), ("R9_pencemaran_48", "48 months")]),
         ("R10. Recording", [("R10_isian_kosong", "Outcome: mass-fight item left blank"),
                             ("R10_kematian", "Outcome: death in a mass fight")]),
         ("R11--R12. Pre-wave", [("R11_baseline_rata", "R11: baseline = mean of all clean pre-waves"),
                                 ("R12_seimbang_tau", "R12: fixed composition, five episodes, post-wave"),
                                 ("R12_seimbang_lead_m2", "R12: fixed composition, lead $k=-2$"),
                                 ("R12_seimbang_lead_m3", "R12: fixed composition, lead $k=-3$"),
                                 ("R12_seimbang_lead_m4", "R12: fixed composition, lead $k=-4$")])]
    body = ""
    for g, rows in G:
        body += sec(g, 9)
        for key, lab in rows:
            r = E.loc[key]
            body += (f"\\quad {lab} & {f(r.estimasi_pp)} & ({f(r.se_cv3_pp)}) & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp)} & "
                     f"{pf(r.p_cv3)} & {pf(r.acuan_p)} & {ci(r.loo_min_pp, r.loo_max_pp)} & {n(r.n_episode)} & {f(r.dasar_pp)} \\\\\n")
    head = ("& Estimate & CV3 SE & 95\\% interval & $p$ & Ref. & LOO range & $E$ & Baseline \\\\\n"
            "& (pp) & (pp) & $t_{E-1}$ (pp) & CV3 & $p$ & (pp) & & (pp) \\\\\n")
    notes = (REF + " Each row changes one element of the design. Ref.\\ $p$ = centred $p$-value against the placebo-in-time "
             "reference distribution of that row, whose intervals undercover (Table~\\ref{tab:T2}, Panel C); for the two "
             "direct COVID-19 tests it is the share of combinations of eligible placebo pairs whose mean contrast is at "
             "least as far from the placebo mean as the contrast on the named pair. R3 direct tests average the treated "
             "minus comparison contrast on the named pair over the main episodes for which that pair is an eligible placebo "
             "pair. R4 with twelve episodes adds five episodes that have units at VI and fewer than ten at VII; its reference "
             "distribution uses 200,000 sampled combinations. R5 certain classification keeps treated units with MMI minus "
             "its ShakeMap standard deviation of at least 7 and comparison units with MMI plus its standard deviation below "
             "6. R7 second-best crosswalk uses the sample and exposure of the earlier version of this paper. R8 matched: "
             "three nearest neighbours on province, prior fight and 2005 population. R11 replaces the pre-wave by the mean "
             "of all pre-waves that pass the lead rule. R12 restricts the five L3 episodes to units that pass the lead rule "
             "and are observed in all five waves, so that leads and post-wave contrast use the same units.")
    write("tab_A1_ketahanan_v3.tex", table(body, "Robustness of the effect of damaging shaking on mass-fight reporting: one "
          "change per row", "tab:A1", "p{6.0cm}rrlrrlrr", notes, head, size="\\scriptsize", colsep="2.5pt"))


# ── A2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a2(E, PE):
    body = sec("Panel A. Pooled over the observed episodes, band minus comparison (IV--V), post-wave level",8)
    for key, lab in (("F_T", "Treated (MMI $\\geq$ VII)"), ("F_VI", "VI $\\leq$ MMI $<$ VII"), ("F_VII", "VII $\\leq$ MMI $<$ VIII"),
                     ("F_VIII", "MMI $\\geq$ VIII"), ("F_C_vs_R", "Felt (IV--V) minus barely felt ($<$ IV)"),
                     ("F_korban_T", "Earthquake deaths reported, treated"), ("F_korban_VIII", "Earthquake deaths reported, MMI $\\geq$ VIII")):
        r = E.loc[key]
        se = f"({f(r.se_cv3_pp, 1)})" if pd.notna(r.se_cv3_pp) else "--"
        body += (f"{lab} & {f(r.estimasi_pp, 1)} & {se} & {ci(r.ci95_cv3_lo_pp, r.ci95_cv3_hi_pp, 1)} & {pf(r.p_cv3_kanan)} & "
                 f"{ci(r.loo_min_pp, r.loo_max_pp, 1)} & {n(r.n_episode)} & {f(r.dasar_pp, 1)} \\\\\n")
    body += "\\addlinespace\n" + sec("Panel B. By episode (pp)",8)
    body += "& Treated & VI & \\multicolumn{1}{r}{VII} & VIII+ & & & \\\\\n"
    for ep in MAIN_EPS:
        p = PE.loc[ep]
        if pd.notna(p.F_T_pp):
            body += (f"{NAME[ep]} & {f(p.F_T_pp, 1)} & {f(p.F_VI_pp, 1)} & \\multicolumn{{1}}{{r}}{{{f(p.F_VII_pp, 1)}}} & "
                     f"{f(p.F_VIII_pp, 1)} & & & \\\\\n")
    head = ("& Estimate & CV3 SE & 95\\% interval & One-sided & LOO range & $E$ & Reference \\\\\n"
            "& (pp) & (pp) & $t_{E-1}$ (pp) & $p$ & (pp) & & mean (pp) \\\\\n")
    notes = ("Equation~(\\ref{eq:fs}): post-wave share of units whose head reports an earthquake with losses (or deaths "
             "from an earthquake), band minus reference group, for the four episodes whose main shock falls inside the "
             "disaster recall period of the post-wave. Lombok, Palu and Cianjur are not observed. One-sided $p$ = right "
             "tail of the $t_{E-1}$ distribution of estimate over CV3 SE; rows with two episodes have no standard error. "
             "Bands with fewer than ten units in an episode are left blank. " + REF)
    write("tab_A2_tahap_pertama_v3.tex", table(body, "First stage: village heads' reports of an earthquake with losses by "
          "intensity band, four observed episodes", "tab:A2", "p{5.6cm}rrlrlrr", notes, head))


# ── A3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a3(A, NT):
    A = A.set_index("crosswalk")
    own = NT[(NT.uji == "2005->2024") & NT.kerangka.str.startswith("hanya")].set_index("crosswalk")
    cols = ["CW2", "CAS26", "CAS26-R"]
    R = [("PODES 2005 villages (base)", lambda c: n(A.loc[c, "n_base"])),
         ("Base villages without a unit", lambda c: n(A.loc[c, "n_base_tanpa_satuan"]))]
    for w in (2008, 2011, 2014, 2018, 2021, 2024):
        R.append((f"Base villages in a unit not observed in {w}", lambda c, w=w: n(A.loc[c, f"n_atrisi_{w}"])))
    R += [("Cumulative attrition, villages", lambda c: n(A.loc[c, "n_atrisi_kumulatif"])),
          ("Cumulative attrition, percent", lambda c: f(100 * A.loc[c, "atrisi_kumulatif"], 2)),
          ("Units that hold a base village", lambda c: n(A.loc[c, "n_satuan_base"])),
          ("Base villages alone in their unit, percent", lambda c: f(100 * A.loc[c, "share_base_sendiri"], 2)),
          ("Largest unit, base villages", lambda c: n(A.loc[c, "maks_base_per_satuan"])),
          ("Name test 2005$\\to$2024: kept together, percent", lambda c: f(100 * own.loc[c, "pass"], 2)),
          ("Name test: split off, percent", lambda c: f(100 * own.loc[c, "split_off"], 2)),
          ("Name test: lumped with another village, percent", lambda c: f(100 * own.loc[c, "lumped"], 2))]
    body = "".join(lab + "".join(f" & {fn(c)}" for c in cols) + " \\\\\n" for lab, fn in R)
    head = ("& Own lineage of the & Published & Method re-run on \\\\\n"
            "& 2005 frame (second-best) & lineage & the author's files (this paper) \\\\\n")
    notes = ("Attrition is defined on the 69,957 villages with a PODES 2005 record in the author's files: a base village is lost in "
             "a wave if its unit has no record in that wave, and cumulatively if that happens in any wave from 2008 to "
             "2024. The published lineage is that of \\citet{CassidyMerdikawatiVelayudhan2026}. Units are connected components of lineage rows that share a census record. The name test follows "
             f"{n(own.loc['CAS26-R', 'n'])} base villages whose normalised name is unique within its group of "
             "provinces in both 2005 and 2024, and asks whether the crosswalk keeps the 2005 and 2024 records in one unit, "
             "splits them, or places them in a unit with another such village. The comparison used no outcome variable. The published lineage "
             "includes the separate Nias enumeration of 2005 (656 villages), which the author's files lack; on the author's records the "
             "re-run and the published lineage are identical.")
    write("tab_A3_atrisi_crosswalk_v3.tex", table(body, "Village crosswalks: attrition of the 2005 census frame and a "
          "name-matching test, by crosswalk", "tab:A3", "p{6.6cm}rrr", notes, head, colsep="4pt"))


# ── A4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a4(E, PE):
    body = sec("Panel A. Band minus comparison (IV--V), equal-weight mean over episodes with at least ten units in the band")
    body += row(E, "dosis_VI", "VI $\\leq$ MMI $<$ VII") + row(E, "dosis_VII", "VII $\\leq$ MMI $<$ VIII") + row(E, "dosis_VIII", "MMI $\\geq$ VIII")
    body += "\\addlinespace\n" + sec("Panel B. Slope of the change in reporting on MMI (pp per MMI unit; descriptive)")
    body += row(E, "dosis_kemiringan_rata_episode", "Within episode, bands IV and above, equal-weight mean", base=False)
    body += row(E, "dosis_kemiringan_per_MMI", "Pooled with episode effects, weights $1/n_e$", base=False)
    body += row(E, "dosis_kemiringan_T_dan_C", "Within episode, treated and comparison units only", base=False)
    body += "\\addlinespace\n" + sec("Panel C. Band contrasts by episode (pp)") + "& VI & VII & \\multicolumn{1}{r}{VIII+} & & & & \\\\\n"
    for ep in MAIN_EPS:
        p = PE.loc[ep]
        body += (f"{NAME[ep]} & {f(p.dosis_VI_pp)} & {f(p.dosis_VII_pp)} & \\multicolumn{{1}}{{r}}{{{f(p.dosis_VIII_pp)}}} & "
                 f"& & & \\\\\n")
    notes = ("Equation~(\\ref{eq:dose}). Bands with fewer than ten units in an episode are left blank and do not enter "
             "the mean. " + REF)
    write("tab_A4_dosis_v3.tex", table(body, "Dose--response: change in mass-fight reporting by intensity band relative to "
          "comparison units", "tab:A4", SPEC, notes, HEAD))


# ── A5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a5(K, PE):
    L = K[K.gelombang_lead != "R12 komposisi tetap"].copy()
    R = K[K.gelombang_lead == "R12 komposisi tetap"].set_index("label")
    body = ""
    for ep in MAIN_EPS[1:]:
        lab = PE.loc[ep, "label"]
        d = L[L.label == lab].sort_values("k", ascending=False)
        for i, r in enumerate(d.itertuples()):
            body += (f"{NAME[ep] if i == 0 else ''} & ${r.k}$ & {r.gelombang_lead} & {f(r.lead_pp)} & {n(r.nT_lead)} & "
                     f"{n(r.nC_lead)} & {n(r.nT_tau)} & {n(r.nC_tau)} & {f(100 * r.pangsa_T, 0)} \\\\\n")
        if lab in R.index:
            r = R.loc[lab]
            body += (f" & \\multicolumn{{2}}{{l}}{{fixed composition (R12)}} & {f(PE.loc[ep, 'R12_seimbang_tau_pp'])}$^{{a}}$ & "
                     f"{n(r.nT_lead)} & {n(r.nC_lead)} & {n(r.nT_tau)} & {n(r.nC_tau)} & {f(100 * r.pangsa_T, 0)} \\\\\n")
        body += "\\addlinespace\n"
    head = ("Episode & $k$ & Lead & Lead & \\multicolumn{2}{c}{Units in the lead} & \\multicolumn{2}{c}{Units in $\\tau_e$} & "
            "Treated \\\\\n & & wave & (pp) & Treated & Comparison & Treated & Comparison & share (\\%) \\\\\n")
    notes = ("Per-episode lead $\\beta^e_k$: treated minus comparison difference in $Y_{w^- + k + 1} - Y_{w^-}$, on the "
             "units of the episode that are not shaken at MMI $\\geq$ VI by any episode between 36 months before the start "
             "of the lead wave's recall window and the start of the pre-wave enumeration, and that are observed in both "
             "waves. Yogyakarta 2006 has no wave before its pre-wave. In Pidie Jaya the leads at $k = -3$ and $-4$ rest on "
             "17 of 538 treated units, because the 2004 Indian Ocean earthquake shook the others inside the window. "
             "Treated share = units in the lead as a percent of the treated units in $\\tau_e$. $^{a}$ Post-wave contrast on the units that pass the lead rule for $k = -4, -3, -2$ and are observed in all "
             "five waves (R12).")
    write("tab_A5_lead_per_episode_v3.tex", table(body, "Leads by episode and the composition of the lead samples",
          "tab:A5", "llcrrrrrr", notes, head, colsep="3.5pt"))


# ── A6 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a6(S):
    body = ""
    for lab, d in S.groupby("label", sort=False):
        for i, r in enumerate(d.itertuples()):
            body += (f"{EN[lab] if i == 0 else ''} & {r.pra}$\\to${r.sesudah} & {'after' if r.sesudah_gempa else 'before'} & "
                     f"{'yes' if r.berbagi_gelombang_dgn_aktual else ''} & {n(r.nT)} & {n(r.nC)} & {f(r.tau_pp)} & {f(r.tauA_pp)} & "
                     f"{f(r.L1_plasebo)} & {f(r.L0_plasebo)} & {f(r.rho_C_plasebo)} \\\\\n")
        body += "\\addlinespace\n"
    note("placebo cells: total; after the earthquake; sharing the actual pre-wave",
         f"{len(S)}; {int(S.sesudah_gempa.sum())}; {int(S.berbagi_gelombang_dgn_aktual.sum())}", "d02_sel_plasebo_v3.csv")
    note("mean rho_C over placebo cells", float(S.rho_C_plasebo.mean()), "d02_sel_plasebo_v3.csv")
    head = ("Episode & Placebo & Relative to & Shares & $N_T$ & $N_C$ & $\\tau_e$ & $\\tau^A_e$ & $L_1$ & $L_0$ & $\\rho_C$ \\\\\n"
            "& pair & earthquake & pre-wave & & & (pp) & (pp) & (pp) & (pp) & \\\\\n")
    notes = ("The 30 eligible placebo pairs of adjacent census waves of the seven episodes: pairs other than the actual "
             "one, whose post-window does not contain the episode's earthquake, and which keep at least ten treated and ten "
             "comparison units after the contamination rule is re-applied with the episode's own earthquake as a "
             "contaminant. `Shares pre-wave' marks pairs whose post-wave is the actual pre-wave. $L_1$ and $L_0$ are the "
             "treated minus comparison differences in the level of the outcome in the pair's second and first wave; "
             "$\\rho_C$ is the difference in the second-wave outcome between comparison units that did and did not report a "
             f"fight in the first wave (mean over cells {S.rho_C_plasebo.mean():.2f}). The reference distribution of "
             "Table~\\ref{tab:T2} combines one pair per episode in all $4^5 \\times 5^2 = 25{,}600$ ways.")
    write("tab_A6_sel_plasebo_v3.tex", table(body, "Placebo wave pairs: contrasts on census pairs that do not contain the "
          "episode's earthquake", "tab:A6", "lllcrrrrrrr", notes, head, size="\\scriptsize", colsep="4pt"))


# ── A7 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a7(AN, E):
    body = ""
    for r in AN.itertuples():
        body += (f"{EN[r.label]} & {f(r.tau_pp)} & {f(r.tauA_pp)} & {f(r.L1_pp)} & {f(r.L0_pp)} & {f(100 * r.pT, 1)} & "
                 f"{f(100 * r.pC, 1)} & {f(r.rho_C, 2)} & {f(r.rata_tauA_plasebo_pp)} & {f(r.tauA_terpusat_pp)} \\\\\n")
    body += ("\\midrule\nEqual-weight mean & " + " & ".join(f(AN[c].mean()) for c in ("tau_pp", "tauA_pp", "L1_pp", "L0_pp")) +
             f" & {f(100 * AN.pT.mean(), 1)} & {f(100 * AN.pC.mean(), 1)} & {f(AN.rho_C.mean(), 2)} & "
             f"{f(AN.rata_tauA_plasebo_pp.mean())} & {f(AN.tauA_terpusat_pp.mean())} \\\\\n")
    assert np.allclose(AN.tauA_pp, AN.tauA_identitas_pp, atol=1e-9)
    note("mean rho_C over actual pairs", float(AN.rho_C.mean()), "d02_ancova_dekomposisi_v3.csv")
    head = ("Episode & $\\tau_e$ & $\\tau^A_e$ & $L_{1e}$ & $L_{0e}$ & $p_{Te}$ & $p_{Ce}$ & $\\rho_{Ce}$ & Placebo mean & "
            "$\\tau^A_e$ less its \\\\\n& (pp) & (pp) & (pp) & (pp) & (\\%) & (\\%) & & of $\\tau^A_e$ (pp) & placebo mean (pp) \\\\\n")
    notes = ("$L_{1e}$ and $L_{0e}$: treated minus comparison difference in the level of the outcome in the post- and "
             "pre-wave; $p_{Te}$, $p_{Ce}$: share of treated and comparison units with a positive pre-wave outcome; "
             "$\\rho_{Ce}$: difference in the post-wave outcome between comparison units with and without a positive pre-wave "
             "outcome. The identity $\\tau^A_e = L_{1e} - (p_{Te} - p_{Ce})\\rho_{Ce}$ holds exactly in all seven episodes, "
             "and $\\tau_e = L_{1e} - L_{0e}$. The placebo mean of $\\tau^A_e$ is its mean over the episode's placebo pairs "
             "(Table~\\ref{tab:A6}). For $\\tau^A$ the jackknife interval is "
             f"{ci(E.loc['tau_A', 'ci95_cv3_lo_pp'], E.loc['tau_A', 'ci95_cv3_hi_pp'])}.")
    write("tab_A7_ancova_v3.tex", table(body, "The secondary estimand $\\tau^A$ and its decomposition by episode", "tab:A7",
          "lrrrrrrrrr", notes, head, colsep="4pt"))


# ── A8 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a8(AL):
    lab = ["Equation~(\\ref{eq:tau}): pairwise first difference, same-province comparison",
           "Stacked difference-in-differences, corrective weights of \\citet{WingFreedmanHollingsworth2024}",
           "Stacked event study, balanced window $(-2,-1,0)$, equal episode weights",
           "Stacked event study, balanced window $(-2,-1,0)$, corrective weights",
           "Slope on MMI within episode, bands IV and above (pp per MMI unit)",
           "Slope on MMI, pooled with episode effects (pp per MMI unit)",
           "Slope on MMI within episode, treated and comparison units (pp per MMI unit)",
           "\\citet{CallawaySantAnna2021}-type $ATT(g,g)$; not yet shaken at $\\geq$ VII, all Indonesia",
           "\\citet{CallawaySantAnna2021}-type $ATT(g,g)$; not yet shaken at $\\geq$ VI, all Indonesia",
           "\\citet{CallawaySantAnna2021}-type $ATT(g,g)$; not yet shaken at $\\geq$ VI, same province",
           "\\citet{BorusyakJaravelSpiess2024}-type imputation; unit and wave effects",
           "\\citet{BorusyakJaravelSpiess2024}-type imputation; unit and province-by-wave effects"]
    wt = ["equal episodes", "treated units", "equal episodes", "treated units", "equal episodes", "$1/n_e$", "equal episodes",
          "cohort size", "cohort size", "cohort size", "treated units", "treated units"]
    assert len(AL) == len(lab)
    body = ""
    for l, w, r in zip(lab, wt, AL.itertuples()):
        body += (f"{l} & {w} & {f(r.estimasi_pp)} & ({f(r.se_jackknife_pp)}) & {n(r.n_klaster)} & {f(r.em2_pp)} \\\\\n")
    head = "Estimator & Weights & Estimate & Jackknife & Clusters & Coefficient \\\\\n& & (pp) & SE (pp) & & at $e=-2$ (pp) \\\\\n"
    notes = ("Descriptive and pre-specified; none of these rows replaces the estimand of equation~(\\ref{eq:tau}). "
             "Jackknife standard errors are over episodes or treatment cohorts. The staggered rows define treatment as the "
             "first shaking at MMI $\\geq$ VII after the 2005 enumeration, use all units in the panel without the "
             "contamination and recall-window rules, and are written by hand without covariates, hence `type'; cohorts are "
             "census waves. The coefficient at $e = -2$ is the same contrast one wave pair earlier, where the estimator "
             "provides it.")
    write("tab_A8_alternatif_v3.tex", table(body, "Alternative estimators of the effect of damaging shaking on mass-fight "
          "reporting", "tab:A8", "p{7.6cm}lrrrr", notes, head, size="\\scriptsize"))


# ── A9 ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def a9(M, COV, E):
    M = M.set_index("estimand")
    lab = [("tau", "$\\tau$, seven episodes", "tau"), ("tau_A", "$\\tau^A$", "tau_A"), ("tau_L1_desain", "$\\tau$ on L1 (six episodes)", "tau_L1"),
           ("tau_L3_desain", "$\\tau$ on L3 (five episodes)", "tau_L3"), ("tau_bobot_T", "$\\tau$, treated-unit weights", "tau_bobot_T"),
           ("tau_v1", "Earlier specification", "tau_v1"), ("dosis_VI", "Dose VI", "dosis_VI"), ("dosis_VII", "Dose VII", "dosis_VII"),
           ("dosis_VIII", "Dose VIII+", "dosis_VIII"), ("MA_pencurian_minus_penganiayaan", "M-A", "MA_pencurian_minus_penganiayaan"),
           ("MB_sebab_harta_kebijakan", "M-B", "MB_sebab_harta_kebijakan"), ("MC_C_dekat_vs_jauh", "M-C", "MC_C_dekat_vs_jauh"),
           ("CR_konflik", "Felt minus barely felt", "CR_konflik"), ("HET_riwayat_selisih", "Prior fight, difference", "HET_riwayat_selisih"),
           ("HET_multietnis_selisih", "Multi-ethnic, difference", "HET_multietnis_selisih"),
           ("R8_dicocokkan", "Matched comparison", "R8_dicocokkan"), ("R11_baseline_rata", "Baseline = mean of pre-waves", "R11_baseline_rata"),
           ("R7_crosswalk_cw2", "Second-best crosswalk", "R7_crosswalk_cw2")]
    body = sec("Panel A. Minimum detectable effects at 80 percent power and 5 percent size, from placebo assignments", 8)
    for key, l, ek in lab:
        r = M.loc[key]
        act = E.loc[ek, "se_cv3_pp"]
        body += (f"{l} & {n(r.E_modus)} & {f(r.se_cv3_rms_pp)} & {f(r.faktor_t, 3)} & {f(r.mde_pp)} & {f(r.dasar_plasebo_pp)} & "
                 f"{f(r.mde_pct_dasar_plasebo, 0)} & {f(act)} \\\\\n")
    c = COV.set_index(["estimand", "buang_sel_berikutnya"])
    body += "\\addlinespace\n" + sec("Panel B. Measured coverage of nominal 95 percent intervals on placebo assignments", 8)
    body += "& & Reference & $\\pm 1.96$ SD & CV3 $t_6$ & \\multicolumn{3}{l}{Mean width (pp): reference; CV3} \\\\\n"
    for est, l in (("tau", "$\\tau$"), ("tau_A", "$\\tau^A$")):
        for flag, l2 in ((True, "adjacent cell dropped"), (False, "adjacent cell kept")):
            r = c.loc[(est, flag)]
            body += (f"{l}, {l2} & & {f(r.cakupan_fisher, 3)} & {f(r.cakupan_normal, 3)} & {f(r.cakupan_cv3_t, 3)} & "
                     f"\\multicolumn{{3}}{{l}}{{{f(r.lebar_fisher_pp)}; {f(r.lebar_cv3_pp)}}} \\\\\n")
    t = M.loc["tau"]
    mde_act = t.faktor_t * E.loc["tau", "se_cv3_pp"]
    note("MDE tau (plan) pp; % placebo baseline; % actual baseline", f"{t.mde_pp:.2f}; {t.mde_pct_dasar_plasebo:.0f}; "
         f"{100 * t.mde_pp / E.loc['tau', 'dasar_pp']:.0f}", "d02_mde_v3.csv; d02_estimasi_v3.csv")
    note("MDE tau at realised CV3 SE (factor x SE)", mde_act, "d02_mde_v3.csv faktor_t x d02_estimasi_v3.csv se_cv3_pp (D2)")
    head = ("& $E$ & RMS CV3 SE & Factor & MDE & Placebo & MDE, \\% of & Realised \\\\\n"
            "& & (pp) & $t_{.975}+t_{.80}$ & (pp) & baseline (pp) & placebo baseline & CV3 SE (pp) \\\\\n")
    notes = ("Panel A: every combination of one eligible placebo pair per episode is treated as if it were the actual "
             "assignment and its CV3 standard error computed; the minimum detectable effect is $(t_{0.975,E-1} + "
             "t_{0.80,E-1})$ times the root mean square of those standard errors. It was computed before the actual pairs "
             "were estimated. $E$ is the modal number of contributing episodes. The placebo baseline is the pre-wave mean of "
             "treated units in placebo pairs. The last column is the standard error on the actual pairs; for $\\tau$ the "
             f"factor times that standard error is {mde_act:.2f} points. Panel B: each of the 25,600 combinations of placebo "
             "pairs is treated in turn as the actual assignment, and the interval is formed from the "
             "remaining placebo cells; `adjacent cell dropped' removes the cells that overlap the pseudo-actual pair. The "
             "30 cells are dependent, so these figures are imprecise; a calibrated simulation gives 0.84--0.89 for the "
             "reference interval and 0.967--0.977 for CV3.")
    write("tab_A9_daya_cakupan_v3.tex", table(body, "Power and coverage: minimum detectable effects and measured coverage of "
          "the interval procedures", "tab:A9", "p{3.9cm}rrrrrrr", notes, head))


def main() -> None:
    rd = lambda s: pd.read_csv(TAB / f"{s}.csv")  # noqa: E731
    E = rd("d02_estimasi_v3").set_index("estimand")
    PE = rd("d02_per_episode_v3").set_index("ep")
    D1 = rd("D1_tabel_episode_v3").set_index("ep")
    BT = rd("d04_boottest_v3").set_index("estimand")
    AN = rd("d02_ancova_dekomposisi_v3")
    H = rd("d03_honestdid_v3")
    t1(E, PE, D1, rd("d02_keseimbangan_v3"), rd("d09_level_per_gelombang_v3"))
    t2(E, BT, rd("d02_cakupan_v3_PLASEBO"), AN)
    t3(E, rd("d02_pratren_v3").set_index("himpunan"), rd("d02_daya_pratren_v3"), H,
       rd("d03_honestdid_titik_patah_v3").set_index("himpunan"), PE)
    t4(E, rd("d02_bh_v3"), BT)
    t5(E, rd("d02_bh_v3"))
    a1(E)
    a2(E, PE)
    a3(pd.read_csv(A4 / "A4_atrisi_crosswalk.csv"), pd.read_csv(A4 / "A4_uji_nama_proxy.csv"))
    a4(E, PE)
    a5(rd("d02_komposisi_lead_v3"), PE)
    a6(rd("d02_sel_plasebo_v3"))
    a7(AN, E)
    a8(rd("d02_alternatif_v3"))
    a9(rd("d02_mde_v3"), rd("d02_cakupan_v3_PLASEBO"), E)
    pd.DataFrame(ANGKA).to_csv(TAB / "d07_angka_naskah_v3.csv", index=False)
    for r in ANGKA:
        log.info(f"number: {r['kunci']} = {r['nilai']}  [{r['sumber']}]")
    # compile test of the v3 tables
    names = sorted(p.stem for p in TAB.glob("tab_*_v3.tex"))
    (TAB / "uji_kompilasi_tabel_v3.tex").write_text(
        "\\documentclass[11pt]{article}\n\\usepackage[margin=2cm]{geometry}\n\\usepackage[T1]{fontenc}\n"
        "\\usepackage{booktabs,threeparttable,rotating,amsmath,natbib}\n\\begin{document}\n" +
        "".join(f"\\input{{{s}}}\n\\clearpage\n" for s in names) + "\\end{document}\n")
    log.info(f"{len(names)} tables written; compile test uji_kompilasi_tabel_v3.tex")


if __name__ == "__main__":
    main()
