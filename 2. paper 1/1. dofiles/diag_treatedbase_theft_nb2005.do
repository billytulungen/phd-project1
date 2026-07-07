********************************************************************************
* diag_treatedbase_theft_nb2005.do
* (A1) Treated-cohort baseline/counterfactual means for magnitude framing:
*     pre-treatment conflict means among ever-treated villages (pooled, and
*     last pre-treatment wave g-1), observed treated post-period mean, and the
*     implied counterfactual mean (observed post minus ATT).
* (A4) Theft outcome wave coverage + which cohorts identify the short-run
*     (Tp0) theft effect given missing waves 2011/2014.
* (Brace-free.) Output: 2. log/diag_treatedbase_theft_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_treatedbase_theft_nb2005.log", replace text

di as text "==== Treated-cohort baseline means + theft wave coverage ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
tempfile mech
save `mech'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `mech', ///
    keepusing(crime_theft) keep(master match) nogenerate

* ============ A1: baseline means for magnitude framing ============
di as text " "
di as text "==== (1) Pooled sample mean, all cells (current paper benchmark) ===="
summarize conflict_any
di as text "  pooled conflict_any: " %8.4f r(mean) "  N=" r(N)
summarize conflict_warga
di as text "  pooled conflict_warga: " %8.4f r(mean) "  N=" r(N)

di as text " "
di as text "==== (2) Ever-treated villages, ALL pre-treatment cells ===="
summarize conflict_any if g_wave > 0 & wave_num < g_wave
di as text "  pre-treat conflict_any (ever-treated): " %8.4f r(mean) "  N=" r(N)
summarize conflict_warga if g_wave > 0 & wave_num < g_wave
di as text "  pre-treat conflict_warga (ever-treated): " %8.4f r(mean) "  N=" r(N)

di as text " "
di as text "==== (3) Ever-treated villages, LAST pre-treatment wave (g-1) ===="
summarize conflict_any if g_wave > 0 & wave_num == g_wave - 1
di as text "  g-1 conflict_any: " %8.4f r(mean) "  N=" r(N)
summarize conflict_warga if g_wave > 0 & wave_num == g_wave - 1
di as text "  g-1 conflict_warga: " %8.4f r(mean) "  N=" r(N)

di as text " "
di as text "==== (4) Ever-treated villages, observed POST-treatment cells ===="
summarize conflict_any if g_wave > 0 & wave_num >= g_wave
di as text "  post conflict_any (observed): " %8.4f r(mean) "  N=" r(N)
di as text "  -> implied counterfactual mean = observed post - ATT(-0.0288) = " %8.4f r(mean)+0.0288
summarize conflict_warga if g_wave > 0 & wave_num >= g_wave
di as text "  post conflict_warga (observed): " %8.4f r(mean) "  N=" r(N)

di as text " "
di as text "==== (5) Never-treated mean by wave (control path, conflict_any) ===="
tabstat conflict_any if g_wave == 0, by(wave_num) stat(mean n) format(%9.4f)

di as text " "
di as text "==== (6) g-1 mean BY COHORT (conflict_any) ===="
summarize conflict_any if g_wave == 3 & wave_num == 2
di as text "  G3(2008) at 2005: " %8.4f r(mean) "  N=" r(N)
summarize conflict_any if g_wave == 4 & wave_num == 3
di as text "  G4(2011) at 2008: " %8.4f r(mean) "  N=" r(N)
summarize conflict_any if g_wave == 5 & wave_num == 4
di as text "  G5(2014) at 2011: " %8.4f r(mean) "  N=" r(N)
summarize conflict_any if g_wave == 6 & wave_num == 5
di as text "  G6(2018) at 2014: " %8.4f r(mean) "  N=" r(N)
summarize conflict_any if g_wave == 7 & wave_num == 6
di as text "  G7(2021) at 2018: " %8.4f r(mean) "  N=" r(N)
summarize conflict_any if g_wave == 8 & wave_num == 7
di as text "  G8(2024) at 2021: " %8.4f r(mean) "  N=" r(N)

* ============ A4: theft wave coverage + identifying cohorts ============
di as text " "
di as text "==== Theft availability by wave ===="
tabstat crime_theft, by(year_podes) stat(n mean) format(%9.4f)

di as text " "
di as text "==== Theft Tp0 identification: cohort size x theft availability ===="
di as text "  (theft observed 2005,2008,2018,2021,2024 -> Tp0 identified for"
di as text "   G3(2008), G6(2018), G7(2021), G8(2024); NOT for G4(2011), G5(2014))"
tab g_wave if g_wave > 0 & wave_num == g_wave & !missing(crime_theft)
di as text "  cohort counts (villages), all ever-treated:"
tab g_wave if g_wave > 0 & wave_num == g_wave

di as text " "
di as text "==== DONE ===="
log close
