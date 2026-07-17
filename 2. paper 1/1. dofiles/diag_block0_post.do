********************************************************************************
* diag_block0_post.do
* Verify the Step-4 wave-mapping repairs landed, reading the preaggregate that
* Stage 1 wrote. Stage 1 completed successfully; the r(111) failure came later, in
* the legacy b2005 Stage-2 loop, so the preaggregate is valid to inspect.
* Expectations (all from verified sources, see session log):
*   n_puskesmas  2018 ~0.46 (was 0.000 all-missing/zero), 2024 ~0.43 (was absent)
*   n_schl_prm   2021 ~2.12 (was 0.45 = RA/BA),           2024 ~2.10 (was absent)
*   pop / n_hh   MISSING for 2014-2024 (never fabricated as zero)
*   pusk_avail   non-missing in EVERY wave incl. 2008
* Output: 2. log/diag_block0_post.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_post.log", replace text

di as text "==== Block0 post-fix verification (preaggregate) — $S_DATE $S_TIME ===="

use year_podes pop n_hh n_puskesmas pusk_avail n_schl_prm n_schl_sec ///
    any_hh_elec rd_asph using "3. temp/podes_full_preaggregate.dta", clear
di as text "  preaggregate N = " _N

foreach v in pop n_hh n_puskesmas pusk_avail n_schl_prm any_hh_elec rd_asph {
    di as text _newline "-- `v' by wave: N, missing-share, mean --"
    levelsof year_podes, local(yrs)
    foreach y of local yrs {
        quietly count if year_podes == `y'
        local n = r(N)
        quietly count if year_podes == `y' & mi(`v')
        local nm = r(N)
        quietly summarize `v' if year_podes == `y'
        di as text "   `y': N=" %7.0f `n' "  missing=" %5.3f `nm'/`n' "  mean=" %10.3f r(mean)
    }
}

di as text _newline "==================== PASS/FAIL CHECKS ===================="

* 1. pop/n_hh must be MISSING (not zero) for 2014+
foreach v in pop n_hh {
    quietly count if `v' == 0 & !mi(`v') & year_podes >= 2014
    di as text "  `v' fabricated zeros at 2014+ (want 0): " r(N)
    quietly count if !mi(`v') & year_podes >= 2014
    di as text "  `v' non-missing at 2014+ (want 0):      " r(N)
}

* 2. pusk_avail must exist in EVERY wave, including 2008
di as text _newline "  pusk_avail coverage (want: non-missing in all 8 waves):"
levelsof year_podes, local(yrs)
foreach y of local yrs {
    quietly count if year_podes == `y' & !mi(pusk_avail)
    local ok = r(N)
    quietly count if year_podes == `y'
    di as text "   `y': non-missing = " %7.0f `ok' " / " %7.0f r(N)
}

* 3. repaired waves must be in line with their neighbours
di as text _newline "  n_puskesmas 2018 (want ~0.46, was 0.000):"
quietly summarize n_puskesmas if year_podes == 2018
di as text "    mean = " %8.4f r(mean) "   missing-share checked above"
di as text "  n_schl_prm 2021 (want ~2.12, was 0.45):"
quietly summarize n_schl_prm if year_podes == 2021
di as text "    mean = " %8.4f r(mean)
di as text "  n_schl_prm 2024 (want ~2.10, was 0.00):"
quietly summarize n_schl_prm if year_podes == 2024
di as text "    mean = " %8.4f r(mean)
di as text "  n_puskesmas 2024 (want ~0.43, was 0.00):"
quietly summarize n_puskesmas if year_podes == 2024
di as text "    mean = " %8.4f r(mean)

di as text _newline "==== diag_block0_post.do DONE $S_DATE $S_TIME ===="
log close
