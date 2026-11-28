"""
d33_tabel_endogenitas_v3.py  (v2_fable; tables for amendment A1 and deviations D9-D17 in the v4 manuscript)
---------------------------
Writes LaTeX tables from saved outputs only; computes nothing new.
  15 Nov 2026 evening: A12 row/column label "main specification" renamed "same-province comparison" (label only); A12 note: exception for row 2 stated (note only).
  tab_T6_utama_bertahap_v3.tex   main specification A1 (overlap rule and all cells; first exposure and absorbing)
  tab_A12_ancaman_v3.tex         one row per remedy for a named identification threat (D10-D12, D15, D16)
  tab_A13_falsifikasi_v3.tex     placebo threshold (D13), falsification outcomes and manipulation check (D14)
  tab_A14_sel_v3.tex             province x cohort cells: switchers, comparators, contrast, weights (D9 c, d)
  tab_A15_sumbar_v3.tex          West Sumatra by 2011 questionnaire form (D10)
  tab_A16_seimbang_v3.tex        2005 covariate balance (D9 a1)
Input : 5. output/tables/{d24_utama, d24_overlap, d24_keseimbangan_2005, d31_hasil, d31_sumbar_formulir,
        d32_ri_waktu}_v3.csv
Output: 5. output/tables/tab_*.tex listed above; log 2. log/d33_tabel_endogenitas_v3.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d33_tabel_endogenitas_v3.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d33_tabel_endogenitas_v3")
TAB = K.TAB
# KEPUTUSAN BILLY: kolom utama overlap vs semua sel. "overlap" puts the overlap rule in column (1).
KOLOM_UTAMA = "overlap"
ORDER = (30, 0) if KOLOM_UTAMA == "overlap" else (0, 30)
HEAD = {30: "Overlap rule", 0: "All cells"}


def f(x, d=2):
    if x is None or not np.isfinite(x):
        return "--"
    s = f"{abs(x):.{d}f}"
    return f"$-${s}" if x < 0 and float(s) != 0 else s


def ci(lo, hi, d=2):
    return f"[{f(lo, d)}; {f(hi, d)}]"


def fit(tex: str) -> str:
    """set a wide table sideways (package rotating)"""
    return tex.replace(r"\begin{table}[htbp]", r"\begin{sidewaystable}[p]").replace(r"\end{table}", r"\end{sidewaystable}")


def n(x):
    return f"{int(x):,}"


M = pd.read_csv(TAB / "d24_utama_v3.csv")
R = pd.read_csv(TAB / "d31_hasil_v3.csv")
RI = pd.read_csv(TAB / "d32_ri_waktu_v3.csv")
O = pd.read_csv(TAB / "d24_overlap_v3.csv")
B = pd.read_csv(TAB / "d24_keseimbangan_2005_v3.csv")
SB = pd.read_csv(TAB / "d31_sumbar_formulir_v3.csv")


def g(df, **kw):
    m = np.ones(len(df), bool)
    for k, v in kw.items():
        m &= (df[k] == v).to_numpy()
    assert m.sum() == 1, (kw, int(m.sum()))
    return df[m].iloc[0]


# ── T6 main specification ─────────────────────────────────────────────────────────────────────────────────────
A1 = "A1 (spesifikasi utama)"
L = [r"\begin{table}[htbp]", r"\centering", r"\small", r"\begin{threeparttable}",
     r"\caption{Staggered difference-in-differences estimates of the effect of first shaking at MMI $\geq$ VI on "
     r"mass-fight reporting: units in medium and high seismic hazard zones, same-province comparison}",
     r"\label{tab:T6}", r"\begin{tabular}{lcc}", r"\toprule",
     f" & (1) & (2) \\\\", f" & {HEAD[ORDER[0]]} & {HEAD[ORDER[1]]} \\\\", r"\midrule"]
for d, pan in (("fe", r"\textit{Panel A. First exposure (main)}"), ("ab", r"\textit{Panel B. Absorbing exposure}")):
    L.append(rf"\multicolumn{{3}}{{l}}{{{pan}}} \\")
    for h, lab in (("l=0", r"First wave after the earthquake ($\ell = 0$)"),
                   ("l=1", r"Second wave after the earthquake ($\ell = 1$)"),
                   ("k=-2", "One wave pair before the earthquake (placebo)")):
        rr = [g(R, varian=A1, desain=d, aturan_overlap=m, horizon=h) for m in ORDER]
        L.append(f"{lab} & {f(rr[0].b)} & {f(rr[1].b)} \\\\")
        L.append(f" & ({f(rr[0].se)}) & ({f(rr[1].se)}) \\\\")
        L.append(f" & {ci(rr[0].lo, rr[0].hi)} & {ci(rr[1].lo, rr[1].hi)} \\\\")
        if d == "fe" and h != "k=-2":
            ri = [g(RI, horizon=h, aturan_overlap=m).p_dua_sisi for m in ORDER]
            L.append(rf"\quad $p$, jackknife; $p$, randomized timing & {rr[0].p:.2f}; {ri[0]:.2f} & {rr[1].p:.2f}; {ri[1]:.2f} \\")
        else:
            L.append(rf"\quad $p$, jackknife & {rr[0].p:.2f} & {rr[1].p:.2f} \\")
        if h == "l=0":
            n0 = rr
    jp = [g(M, desain="fe", aturan_overlap=m, horizon="gabungan k=-3,-2").p for m in ORDER] if d == "fe" else None
    if d == "fe":
        L.append(rf"Joint test of two placebos, $p$ & {jp[0]:.2f} & {jp[1]:.2f} \\")
        L.append(rf"Switching units, $\ell = 0$ & {n(n0[0].N_berpindah)} & {n(n0[1].N_berpindah)} \\")
        L.append(rf"Pre-wave mean of switching units (percent) & {n0[0].dasar_T:.2f} & {n0[1].dasar_T:.2f} \\")
        L.append(rf"Province $\times$ cohort cells dropped & {int(n0[0].sel_dibuang)} & {int(n0[1].sel_dibuang)} \\")
        L.append(rf"Earthquakes: contributing; with $\geq$ 20 units ($E^*$) & {int(n0[0].E)}; {int(n0[0].E_star)} & "
                 rf"{int(n0[1].E)}; {int(n0[1].E_star)} \\")
        L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Percentage points. Estimator: $\mathrm{DID}_\ell$ of \citet{deChaisemartinDHaultfoeuille2022} "
      r"for units that switch from never shaken at MMI $\geq$ VI to shaken, against units of the same province not yet "
      r"shaken in the same pair of census waves; no covariates. Outcome: share of the unit's villages whose head reports a "
      r"mass fight in the last twelve months. Population: 46,882 village units mostly in hazard classes 3--4 of the national "
      r"seismic hazard map. Panel A censors a unit from the wave that sees its next shaking at MMI $\geq$ VI; Panel B "
      r"does not. The overlap rule drops switcher cells (province $\times$ cohort) with fewer than 30 observed comparison "
      r"units; it drops one cell, West Sumatra in the 2011 wave (599 switching and 11 comparison units). Standard errors "
      r"in parentheses are delete-one-earthquake jackknife (CV3); intervals are 95 percent from $t_{E^*-1}$. Randomized "
      r"timing: share of 2,000 permutations of cohort waves across earthquakes with a statistic at least as large in "
      r"absolute value. The specification was chosen after estimates on these data had been seen "
      r"(Appendix~\ref{app:staggered}).",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_T6_utama_bertahap_v3.tex").write_text("\n".join(L) + "\n")

# ── A12 remedies ─────────────────────────────────────────────────────────────────────────────────────────────
VAR = [(A1, "Same-province comparison (Table~\\ref{tab:T6})", "--"),
       ("D10 luaran 2011 formulir nagari dikosongkan", "2011 outcome of nagari-form units set missing", "Measurement break"),
       ("D11a donat: pembanding pita V (5,0-<6,0) dibuang", "Comparison units shaken at 5.0--5.9 dropped", "Spillovers"),
       ("D11b donat: pembanding < 25 km dibuang", "Comparison units within 25 km dropped", "Spillovers"),
       ("D11c donat: pembanding < 50 km dibuang", "Comparison units within 50 km dropped", "Spillovers"),
       ("D12 donat ambang: >= 6,5 vs < 5,5", r"Shaken $\geq$ 6.5 against $<$ 5.5", "Misclassified intensity"),
       ("D15 pembanding provinsi x status luaran pra", r"Comparison within province $\times$ pre-wave report", "Reversion to the mean"),
       ("D16a tanpa kohort 2021 sebagai satuan berpindah", "Without the 2021 cohort", "COVID-19"),
       ("D16b luaran gelombang 2021 dikosongkan", "Without the 2021 wave", "COVID-19")]
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Remedies for named threats to identification: staggered estimates of the effect of first shaking at "
     r"MMI $\geq$ VI on mass-fight reporting, one change per row}", r"\label{tab:A12}",
     r"\begin{tabular}{llrlrlrrr}", r"\toprule",
     r"Change to the same-province comparison & Threat & $\ell = 0$ & 95\% interval & $\ell = 1$ & 95\% interval & Placebo & "
     r"Switchers & $E^*$ \\", r"\midrule"]
for m in ORDER:
    L.append(rf"\multicolumn{{9}}{{l}}{{\textit{{{HEAD[m]}}}}} \\")
    for v, lab, thr in VAR:
        a, b, c = (g(R, varian=v, desain="fe", aturan_overlap=m, horizon=h) for h in ("l=0", "l=1", "k=-2"))
        L.append(f"{lab} & {thr} & {f(a.b)} & {ci(a.lo, a.hi)} & {f(b.b)} & {ci(b.lo, b.hi)} & {f(c.b)} & "
                 f"{n(a.N_berpindah)} & {int(a.E_star)} \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} Percentage points; first-exposure design, estimator, population and inference as in "
      r"Table~\ref{tab:T6}. Placebo: the contrast one wave pair before the earthquake. Under the overlap rule, cells with "
      r"fewer than 30 comparison units are counted after the row's own exclusions. Every row was fixed before its "
      r"estimate was computed, except that the reporting rates by questionnaire form behind row 2 had been tabulated first "
      r"(Appendix~\ref{app:staggered}). Row 2: PODES 2011 in eleven districts of West Sumatra used a "
      r"nagari form and a sub-village (jorong) form. Rows 3--5: a comparison unit is dropped for a cohort when it was shaken "
      r"at MMI 5.0--5.9 by an earthquake seen by that cohort's wave, or lies within the stated distance of a unit that "
      r"switches in that cohort. Row 6 also drops comparison units shaken at 5.5--5.9. Row 7 compares switching units "
      r"with not-yet-shaken units of the same province that gave the same answer (any fight or none) in the pre-wave. "
      r"Row 8 does not use units first shaken between the 2018 and 2021 waves as switchers; row 9 sets the 2021 outcome "
      r"missing for all units.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_A12_ancaman_v3.tex").write_text(fit("\n".join(L)) + "\n")

# ── A13 placebo threshold and falsification outcomes ──────────────────────────────────────────────────────────
FV = [("D13 plasebo ambang: pita V (5,0-<6,0) vs belum >= V", "Mass fight; pseudo-treatment: first shaking at MMI 5.0--5.9", 0),
      ("D14 falsifikasi: berbatasan laut", "Village borders the sea", 30),
      ("D14 falsifikasi: status kelurahan", "Urban ward status (kelurahan)", 30),
      ("D14 blok keamanan: pencurian", "Theft reported", 30),
      ("D14 blok keamanan: penganiayaan", "Assault reported", 30),
      ("D14 blok keamanan: perampokan", "Robbery reported", 30),
      ("D14 cek manipulasi: desa melaporkan gempa", "Earthquake reported by the head", 30)]
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Placebo threshold, falsification outcomes and manipulation check for the staggered specification}",
     r"\label{tab:A13}", r"\begin{tabular}{lrrlrlrr}", r"\toprule",
     r"Outcome & Pre-wave mean (\%) & $\ell = 0$ & 95\% interval & $\ell = 1$ & 95\% interval & Switchers & $E^*$ \\",
     r"\midrule"]
for v, lab, m in FV:
    for mm in ((m,) if m == 0 else ORDER):
        a, b = (g(R, varian=v, desain="fe", aturan_overlap=mm, horizon=h) for h in ("l=0", "l=1"))
        tag = "" if m == 0 else (", overlap rule" if mm == 30 else ", all cells")
        L.append(f"{lab}{tag} & {a.dasar_T:.2f} & {f(a.b)} & {ci(a.lo, a.hi)} & {f(b.b)} & {ci(b.lo, b.hi)} & "
                 f"{n(a.N_berpindah)} & {int(a.E_star)} \\\\")
    L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} Percentage points; estimator and inference as in Table~\ref{tab:T6}. Row 1: units never "
      r"shaken at MMI $\geq$ VI since 2001; the pseudo-treatment starts at the first wave that sees shaking at MMI "
      r"5.0--5.9 and the comparison units are units of the same province not yet shaken at MMI $\geq$ V; the jackknife "
      r"is over the earthquakes that define the pseudo-treatment. Other rows: the sample and formula of "
      r"Table~\ref{tab:T6}, Panel A, with the outcome replaced. Sea border and ward status cannot respond to an "
      r"earthquake within the outcome window. Theft, assault and robbery come from the same questionnaire block as the "
      r"mass-fight item and may respond to an earthquake; they are shown for the pattern of reporting only. The last row "
      r"uses the disaster item, whose recall period differs across waves.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_A13_falsifikasi_v3.tex").write_text(fit("\n".join(L)) + "\n")

# ── A14 cells ────────────────────────────────────────────────────────────────────────────────────────────────
PROV = {"ID11": "Aceh", "ID12": "North Sumatra", "ID13": "West Sumatra", "ID14": "Riau", "ID18": "Lampung",
        "ID32": "West Java", "ID33": "Central Java", "ID34": "Yogyakarta", "ID52": "West Nusa Tenggara",
        "ID53": "East Nusa Tenggara", "ID65": "North Kalimantan", "ID71": "North Sulawesi", "ID72": "Central Sulawesi",
        "ID74": "Southeast Sulawesi", "ID75": "Gorontalo", "ID76": "West Sulawesi", "ID81": "Maluku",
        "ID82": "North Maluku", "ID91": "West Papua", "ID94": "Papua"}
Of = O[(O.desain == "fe") & (O.n_berpindah >= 20)].sort_values(["kohort", "adm1"])
small = O[(O.desain == "fe") & (O.n_berpindah < 20)]
assert Of.adm1.isin(PROV).all()
L = [r"\begin{table}[htbp]", r"\centering", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
     r"\caption{Province $\times$ cohort cells of the staggered specification: switching and comparison units, "
     r"mass-fight reporting and weights}", r"\label{tab:A14}", r"\begin{tabular}{llrrrrrrr}", r"\toprule",
     r" & & & & \multicolumn{2}{c}{Pre-wave mean (\%)} & Contrast & \multicolumn{2}{c}{Weight} \\",
     r"\cmidrule(lr){5-6}\cmidrule(lr){8-9}",
     r"Province & Cohort & Switchers & Comparison & Switchers & Comparison & (pp) & $\mathrm{DID}_0$ & TWFE \\", r"\midrule"]
for r in Of.itertuples():
    L.append(f"{PROV[r.adm1]} & {r.kohort} & {n(r.n_berpindah)} & {n(r.n_pembanding)} & {r.y_pra_T:.1f} & {r.y_pra_C:.1f} & "
             f"{f(r.kontras_pp, 1)} & {r.pangsa_dcdh:.3f} & {r.bobot_twfe:.3f} \\\\")
L.append(rf"{len(small)} cells with fewer than 20 switchers & & {n(small.n_berpindah.sum())} & & & & & "
         rf"{small.pangsa_dcdh.sum():.3f} & {small.bobot_twfe.sum():.3f} \\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\scriptsize",
      r"\item \textit{Notes:} First-exposure design, $\ell = 0$ sample (outcome observed in the pre-wave and in the first "
      r"wave after the earthquake). Cohort: the first census wave that sees the shaking. Comparison: units of the same "
      r"province not yet shaken at MMI $\geq$ VI with the outcome observed in both waves. Contrast: change among "
      r"switchers minus change among comparison units. Weights: share of switchers (the weight of the cell in "
      r"$\mathrm{DID}_0$) and the implicit weight of the cell's treated observations in a static two-way fixed effects "
      r"regression with unit and province $\times$ wave effects.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_A14_sel_v3.tex").write_text("\n".join(L) + "\n")

# ── A15 West Sumatra by form ─────────────────────────────────────────────────────────────────────────────────
GL = {"berpindah kohort 2011": "First shaken Sept. 2009 (cohort 2011)", "tidak pernah terguncang": "Never shaken at MMI $\\geq$ VI"}
FL = {"formulir nagari": "nagari and jorong forms", "formulir desa": "village form"}
L = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", r"\begin{threeparttable}",
     r"\caption{West Sumatra: mass-fight reporting by the questionnaire form used in 2011}", r"\label{tab:A15}",
     r"\begin{tabular}{llrrrrrr}", r"\toprule",
     r" & & & Sub-villages & \multicolumn{4}{c}{Units reporting a mass fight (\%)} \\", r"\cmidrule(lr){5-8}",
     r"Group & Form in 2011 & Units & per unit & 2005 & 2008 & 2011 & 2014 \\", r"\midrule"]
for r in SB[SB.desain == "fe"].itertuples():
    if r.kelompok not in GL or r.n_sampel_l0 == 0:
        continue
    L.append(f"{GL[r.kelompok]} & {FL[r.formulir_2011]} & {n(r.n_sampel_l0)} & "
             f"{'--' if not np.isfinite(r.jorong_per_satuan) else f'{r.jorong_per_satuan:.1f}'} & {r.y2005:.1f} & "
             f"{r.y2008:.1f} & {r.y2011:.1f} & {r.y2014:.1f} \\\\")
L.append(r"\addlinespace")
for r in SB[SB.kelompok == "semua"].itertuples():
    L.append(f"All units of the province & {FL[r.formulir_2011]} & {n(r.n_satuan)} & -- & {r.y2005:.1f} & {r.y2008:.1f} & "
             f"{r.y2011:.1f} & {r.y2014:.1f} \\\\")
L += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Units in hazard classes 3--4. In eleven districts of West Sumatra the 2011 census used a "
      r"form for the nagari and a form for each sub-village (jorong); the mass-fight item has the same wording on both, "
      r"and the nagari record equals ``at least one of its sub-villages reports a fight'' for all 648 nagari. Rows 1--3: "
      r"units with the outcome observed in 2008 and 2011. Last two rows: all units, raw outcome.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_A15_sumbar_v3.tex").write_text("\n".join(L).replace(r"\footnotesize" + "\n" + r"\begin{threeparttable}", r"\scriptsize" + "\n" + r"\setlength{\tabcolsep}{3pt}" + "\n" + r"\begin{threeparttable}") + "\n")

# ── A16 balance in 2005 ──────────────────────────────────────────────────────────────────────────────────────
EN = {"Perkelahian massal (luaran)": "Mass fight reported (outcome)", "Pencurian": "Theft reported",
      "Penganiayaan": "Assault reported", "Multietnis": "Multi-ethnic", "Pesisir": "Borders the sea",
      "Pertanian sumber utama": "Agriculture main income source", "Kelurahan": "Urban ward (kelurahan)",
      "Perkotaan": "Urban classification", "Ada puskesmas": "Health centre", "Ada pasar": "Market",
      "Jumlah SD": "Primary schools (number)", "Log penduduk": "Log population", "Jumlah desa anggota": "Member villages"}
Bf = B[B.desain == "fe"]
L = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", r"\begin{threeparttable}",
     r"\caption{Balance in 2005: units first shaken at MMI $\geq$ VI after 2005 and units never shaken}",
     r"\label{tab:A16}", r"\begin{tabular}{lrrrrrr}", r"\toprule",
     r" & \multicolumn{2}{c}{Mean} & Normalized & \multicolumn{3}{c}{Within province} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){5-7}",
     r"Variable (2005) & Shaken later & Never & difference & Difference & SE & Normalized \\", r"\midrule"]
for r in Bf.itertuples():
    if r.variabel.startswith("Uji gabungan"):
        joint = r
        continue
    L.append(f"{EN[r.variabel]} & {r.rata_T:.3f} & {r.rata_C:.3f} & {f(r.nd)} & {f(r.selisih_dlm_prov, 3)} & "
             f"({r.se_kab:.3f}) & {f(r.nd_dlm_prov)} \\\\")
L += [r"\midrule", rf"Units & {n(Bf.n_T.max())} & {n(Bf.n_C.max())} & & & & \\",
      rf"\multicolumn{{7}}{{l}}{{Joint test within province: $F$ = {joint.selisih_dlm_prov:.2f}, $p$ = {joint.p_kab:.2f}}} \\",
      r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Units in hazard classes 3--4. Normalized difference: difference in means divided by the "
      r"square root of the average of the two variances. Within province: coefficient from a regression of the variable on "
      r"an indicator for later shaking and province fixed effects, standard error clustered by district. Joint test: "
      r"regression of the indicator on all variables and province fixed effects, on the " + f"{int(joint.n_T):,} shaken and {int(joint.n_C):,}" + r" "
      r"never-shaken units with all thirteen characteristics. Units: largest number of units with a characteristic "
      r"observed. Units first shaken by the 2005 wave have no earlier census wave and are not included. The main "
      r"estimator compares shaken villages with not-yet-shaken villages of the same cell, not with never-shaken "
      r"villages; Table~\ref{tab:A24} reports balance for that comparison and against redrawn earthquake dates.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(TAB / "tab_A16_seimbang_v3.tex").write_text("\n".join(L).replace(r"\footnotesize" + "\n" + r"\begin{threeparttable}", r"\scriptsize" + "\n" + r"\setlength{\tabcolsep}{3pt}" + "\n" + r"\begin{threeparttable}") + "\n")
for t in ("tab_T6_utama_bertahap_v3", "tab_A12_ancaman_v3", "tab_A13_falsifikasi_v3", "tab_A14_sel_v3", "tab_A15_sumbar_v3",
          "tab_A16_seimbang_v3"):
    log.info(f"wrote {t}.tex ({(TAB / (t + '.tex')).stat().st_size} bytes)")
log.info("# done")
