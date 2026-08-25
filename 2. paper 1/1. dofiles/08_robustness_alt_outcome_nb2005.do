* [2026-07-28] ctrl_base -> kontrol BASELINE; data -> analysis_panel_nb2005.
* Lihat quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_robustness_alt_outcome_nb2005.do
* Outcome variable comparability robustness checks
*
* Three columns:
*   (1) conflict_any  — baseline reference (same as main spec)
*   (2) conflict_warga — consistent single-type measure (available all waves)
*   (3) conflict_any  — 2005–2024 sample, drop L_mblphn so 2005 wave retained
*
* Purpose: address concern that 2003 wave uses "konflik" (broader term) while
*          2005+ uses "perkelahian massal". Show result not driven by 2003 wave.
*
* Output: 5. output/tables/tab_robust_alt_outcome_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_robustness_alt_outcome_nb2005.log", replace text

di _dup(70) "="
di "08_robustness_alt_outcome_nb2005.do  START  $S_DATE  $S_TIME"
di "Outcome comparability robustness -- nb2005 baseline"
di _dup(70) "="

* Full control set (includes L_mblphn — drops waves 2002 and 2005)
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN — CORRECTED 2026-07-28 ═════════════
* This file's Col.(1)-(2) control set ($ctrl) still contains L_pop / L_n_hh /
* L_n_puskesmas. After the data-layer fix those are honestly MISSING for the
* waves BPS never collected them (they were fabricated zeros before, and a zero
* never listwise-deletes). Running this file would silently estimate on
* roughly a third of the intended sample and still write a clean log. That
* part of the 2026-07-17 diagnosis stands.
*
* CORRECTION (2026-07-28): the sentence "feeds no paper table" below was FALSE
* -- main.tex L2503 does \input{tables/tab_robust_alt_outcome_nb2005.tex}, and
* this file's declared Output (line ~15) is exactly that path. But porting the
* control set to the Phase-3 baseline-x-wave definition would NOT make this
* file reproduce the paper's table, because the table's STRUCTURE changed
* independently of the control-set bug: 6. paper/tables/tab_robust_alt_outcome_nb2005.tex
* is now a 2-column Composite/Warga comparison on the absorbing D_treat spec
* (matching Table tab:robust_cluster_nb2005's village-cluster column), not this
* file's 3-column MMI(lag1) design (Baseline / Warga-only / 2005-2024). The
* correct producer is 08_robust_extra_absorbing_nb2005.do (section A), which
* now exports that table directly (fixed 2026-07-28). Porting the control set
* here and removing the guard would produce a table with the RIGHT sample but
* the WRONG columns, and -- because 00_master_paper1_nb2005.do previously ran
* this step (B5.0c) after 08_robust_extra_absorbing_nb2005.do (B3.1) -- it
* would silently overwrite the correct table with it. B5.0c has been removed
* from the master (2026-07-28) rather than fixed, and this file stays disabled.
*   Old ctrl_base (still used in Col.1-2 below, uncorrected): L_pop L_n_hh
*   L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm
*   L_mblphn L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md and
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md.
error 601
* ══════════════════════════════════════════════════════════════════════════

global ctrl    "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

* Reduced control set without L_mblphn (allows 2005 wave to be retained)
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di "N in_sample: " _N

* ── Baseline means ────────────────────────────────────────────────────────────
summarize conflict_any    if in_sample == 1
local mean_any   = r(mean)
summarize conflict_warga  if in_sample == 1
local mean_warga = r(mean)
di "Baseline conflict_any mean:   " `mean_any'
di "Baseline conflict_warga mean: " `mean_warga'

* ── Column 1: conflict_any baseline (reference) ───────────────────────────────
di ""
di "--- COL 1: conflict_any baseline ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo col1
di "N col1:  " e(N)
di "β(MMI6): " _b[L1_D_mmi6] "  SE=" _se[L1_D_mmi6]

* ── Column 2: conflict_warga (consistent single-type, all waves) ──────────────
di ""
di "--- COL 2: conflict_warga (consistent measure) ---"
reghdfe conflict_warga L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo col2
di "N col2:  " e(N)
di "β(MMI6): " _b[L1_D_mmi6] "  SE=" _se[L1_D_mmi6]

* ── Column 3: conflict_any, 2005–2024, no L_mblphn ──────────────────────────
di ""
di "--- COL 3: conflict_any, year_podes>=2005, ctrl_base (no L_mblphn) ---"
preserve
keep if year_podes >= 2005
di "N after 2005+ restriction: " _N
reghdfe conflict_any L1_D_mmi6 $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo col3
di "N col3:  " e(N)
di "β(MMI6): " _b[L1_D_mmi6] "  SE=" _se[L1_D_mmi6]
restore

* ── esttab to LaTeX ───────────────────────────────────────────────────────────
di ""
di "--- EXPORTING TABLE ---"

esttab col1 col2 col3 ///
    using "5. output/tables/tab_robust_alt_outcome_nb2005.tex", ///
    replace booktabs ///
    keep(L1_D_mmi6) ///
    coeflabels(L1_D_mmi6 "MMI \$\geq\$ VI (lag 1)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
    mtitles("Baseline" "Warga only" "2005--2024") ///
    nonotes addnotes( ///
        "Notes: Standard errors clustered at village level in parentheses." ///
        "Village and year fixed effects in all specifications." ///
        "The nb2005 baseline dataset excludes field-year 2002 (PODES 2003 wave)." ///
        "Col. (1)--(2): full control set; waves 2002 and 2005 excluded due to" ///
        "  missing lagged controls (mobile coverage and some infrastructure vars)." ///
        "Col. (3): mobile coverage removed from controls; confirms sample composition" ///
        "  unchanged --- the 2005 wave is also excluded due to other missing lags." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

di "Table saved: 5. output/tables/tab_robust_alt_outcome_nb2005.tex"

di ""
di "08_robustness_alt_outcome_nb2005.do  DONE  $S_TIME"
log close
