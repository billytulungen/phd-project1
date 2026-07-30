********************************************************************************
* 08_robustness_oster_nb2005.do
* Oster (2019) coefficient stability (delta) for main MMI>=VI spec
* Output: scalars to log; no separate table (reported in-text)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_oster_nb2005.log", replace text

di _dup(70) "="
di "08_robustness_oster_nb2005.do  START  $S_DATE  $S_TIME"
di "Oster (2019) coefficient stability -- nb2005 baseline"
di _dup(70) "="

* ── Check psacalc ────────────────────────────────────────────────────────────
capture which psacalc
di "psacalc check rc = " _rc  // 0 = installed; 111 = not found

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di "N in_sample: " _N

* ── Controls (matches main Table 3) ──────────────────────────────────────────
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

global ctrl "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

* ── Step 1: Restricted model (treatment + FE, no controls) ───────────────────
di ""
di "--- RESTRICTED: L1_D_mmi6 only, absorb(village_code year_podes) ---"
reghdfe conflict_any L1_D_mmi6, ///
    absorb(village_code year_podes) vce(cluster village_code)

scalar beta_R = _b[L1_D_mmi6]
scalar se_R   = _se[L1_D_mmi6]
scalar r2_R   = e(r2)
scalar N_R    = e(N)

di "beta_R = " beta_R
di "r2_R   = " r2_R
di "N_R    = " N_R

* ── Step 2: Full model (treatment + controls + FE) ───────────────────────────
di ""
di "--- FULL: L1_D_mmi6 + controls, absorb(village_code year_podes) ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)

scalar beta_F = _b[L1_D_mmi6]
scalar se_F   = _se[L1_D_mmi6]
scalar r2_F   = e(r2)
scalar N_F    = e(N)

di "beta_F = " beta_F
di "r2_F   = " r2_F
di "N_F    = " N_F

* ── Step 3: Attempt psacalc ──────────────────────────────────────────────────
di ""
di "--- PSACALC (Oster 2019) ---"
capture noisily psacalc delta L1_D_mmi6, ///
    mcontrol($ctrl) rmax(0.5)
di "psacalc rc = " _rc

* ── Step 4: Manual Oster delta (Oster 2019 eq. 4) ───────────────────────────
* delta = (beta_F - beta_R) * R2max / ((R2_F - R2_R) * beta_F)
* where R2max = 1.3 * R2_F (Oster 2019 default) and R2max_alt = 0.5 (conservative)

di ""
di "--- MANUAL OSTER DELTA COMPUTATION ---"

* R2max = Oster default (1.3 * R2_F)
scalar r2max_oster = 1.3 * r2_F

* Delta with Oster default R2max
if (r2_F - r2_R) * beta_F != 0 {
    scalar delta_oster = (beta_F - beta_R) * r2max_oster / ((r2_F - r2_R) * beta_F)
}
else {
    scalar delta_oster = .
    di "WARNING: denominator zero -- beta_F or (R2_F - R2_R) is zero"
}

* Delta with conservative R2max = 0.5
scalar r2max_cons = 0.5
if (r2_F - r2_R) * beta_F != 0 {
    scalar delta_cons = (beta_F - beta_R) * r2max_cons / ((r2_F - r2_R) * beta_F)
}
else {
    scalar delta_cons = .
}

di ""
di _dup(60) "-"
di "OSTER (2019) RESULTS:"
di "  beta_R (no controls) = " beta_R " (SE=" se_R ")"
di "  beta_F (full spec)   = " beta_F " (SE=" se_F ")"
di "  R2_R                 = " r2_R
di "  R2_F                 = " r2_F
di "  R2max (1.3*R2_F)     = " r2max_oster
di "  R2max (conservative) = " r2max_cons
di "  delta (R2max=1.3*R2_F) = " delta_oster
di "  delta (R2max=0.5)      = " delta_cons
di "  Interpretation: delta > 1 => robust to unobservable selection"
di _dup(60) "-"

di ""
di "08_robustness_oster_nb2005.do  DONE  $S_TIME"
log close
