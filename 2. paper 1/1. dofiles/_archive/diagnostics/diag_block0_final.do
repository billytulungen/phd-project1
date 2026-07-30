********************************************************************************
* diag_block0_final.do
* Phase 1-2 closeout verification on the rebuilt panel.
* NOTE on expectations: the plan said the headline must not move because the
* control macro was untouched. That reasoning was WRONG. The macro was unchanged,
* but its CONTENTS changed meaning: L_pop/L_n_hh were fabricated zeros (never
* missing, so never listwise-deleted) and are now honestly missing wherever BPS
* collected no population. L_pop exists only at 2008/2011/2014, so the pre-Phase-3
* control set now drops waves 2018/2021/2024 from every regression that uses it.
* That is expected, and it is exactly what Phase 3 fixes. This file MEASURES the
* gap between the two sets; it does not fix anything.
* Output: 2. log/diag_block0_final.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_final.log", replace text

di as text "==== Block0 Phase 1-2 closeout — $S_DATE $S_TIME ===="

* This file exists to CONTRAST the pre-Phase-3 control set against the Phase-3 one,
* so it must keep a literal copy of the old set. It is named ctrl_OLD, not ctrl_base,
* precisely so the Phase-3 rewrite does not sweep it and silently turn this
* comparison into the same set twice.
global ctrl_old "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"
* Phase-3 set (adopted 2026-07-17): pop/n_hh dropped (absent from raw PODES 2014+),
* puskesmas count -> binary pusk_avail (PODES 2008 has no count).
global ctrl_ph3 "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text _newline "  panel N = " _N
count if in_sample == 1
di as text "  in_sample = " r(N) "   (baseline anchor: 296,093)"

keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

di as text _newline "==================== (A) honest-data checks ===================="
foreach v in pop n_hh n_puskesmas n_schl_prm {
    quietly count if `v' == 0 & !mi(`v')
    di as text "  `v' fabricated zeros in panel (want 0 for pop/n_hh): " r(N)
}
di as text _newline "  pop by wave (want: real 2005-2011, MISSING 2014+):"
tabstat pop, by(year_podes) statistics(n mean) format(%12.2f)
di as text _newline "  n_puskesmas by wave (want: real everywhere except 2008):"
tabstat n_puskesmas, by(year_podes) statistics(n mean) format(%8.3f)
di as text _newline "  n_schl_prm by wave (want ~2.1-2.4 throughout):"
tabstat n_schl_prm, by(year_podes) statistics(n mean) format(%8.3f)
di as text _newline "  pusk_avail by wave (want: non-missing in ALL waves incl 2008):"
tabstat pusk_avail, by(year_podes) statistics(n mean) format(%8.3f)

di as text _newline "==================== (B) listwise damage of $ctrl_old ========"
foreach v of global ctrl_old {
    quietly count if mi(`v') & wave_num >= 3
    di as text "  `v' missing (wave>=3): " %8.0f r(N)
}
quietly count if wave_num >= 3
di as text "  wave>=3 total: " r(N)

di as text _newline "==================== (C) headline: pre-Phase-3 set (ctrl_old) =============="
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

di as text "-- no controls (reference; unaffected by any control set) --"
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)

di as text _newline "-- ctrl_old (expect BIG sample loss: L_pop now honestly missing) --"
reghdfe conflict_any D_treat $ctrl_old, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
di as text "  (pre-fix anchor was -0.0194, N=225,325)"

di as text _newline "==================== (D) headline: Phase-3 set (ctrl_ph3) =========="
di as text "-- ctrl_ph3: pop/n_hh dropped, n_puskesmas -> pusk_avail --"
reghdfe conflict_any D_treat $ctrl_ph3, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
di as text "  --> this is the specification Phase 3 would adopt"

di as text _newline "==== diag_block0_final.do DONE $S_DATE $S_TIME ===="
log close
