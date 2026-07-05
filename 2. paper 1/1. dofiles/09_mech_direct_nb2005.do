********************************************************************************
* 09_mech_direct_nb2005.do
* DIRECT mechanism outcomes for the paper (JDE referee response):
* contact venues (ln_worship), monitoring (ihs_linmas), collective activity
* (gotong_any), plus siskam_build & ihs_tki whose csdid pre-trends failed in
* the audit run (re-verified here with EXPLICIT per-outcome extraction).
* TWFE (village+wave FE, cluster village) + csdid pre-trends per outcome.
* (Brace-free.) Output: 2. log/09_mech_direct_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_mech_direct_nb2005.log", replace text

di as text "==== DIRECT mechanism outcomes, windowed absorbing exposure ===="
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

merge m:1 id_parent_2003 year_podes using `mech', keep(master match) nogenerate
gen double ihs_tki    = asinh(n_tki)
gen double ln_worship = ln(1 + n_worship)
gen double ihs_linmas = asinh(n_linmas)

* baseline means (pre-treatment, ever-treated villages) for magnitude framing
di as text " "
di as text "==== Baseline means (D_treat==0 cells, ever-treated villages) ===="
summarize gotong_any if D_treat == 0 & g_wave > 0
di as text "  base gotong_any:  " %8.4f r(mean) "  Nbase=" r(N)
summarize n_linmas if D_treat == 0 & g_wave > 0
di as text "  base n_linmas:    " %8.2f r(mean) "  Nbase=" r(N)
summarize n_worship if D_treat == 0 & g_wave > 0
di as text "  base n_worship:   " %8.2f r(mean) "  Nbase=" r(N)

* ================= TWFE =================
di as text " "
di as text "==== TWFE (village+wave FE, cluster village) ===="
reghdfe gotong_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT gotong_any:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ihs_linmas D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT ihs_linmas:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ln_worship D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT ln_worship:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe siskam_build D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT siskam_build: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ihs_tki D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT ihs_tki:      b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ================= csdid per outcome, explicit extraction =================
di as text " "
di as text "==== CSDID_OUTCOME: gotong_any ===="
set seed 42
capture noisily csdid gotong_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat event
capture mat _ev = r(table)
capture noisily di as text "  PRETREND gotong_any: Pre_avg=" %8.4f _ev[1,1] " p=" %6.4f _ev[4,1] "   Post_avg=" %8.4f _ev[1,2] " p=" %6.4f _ev[4,2]

di as text " "
di as text "==== CSDID_OUTCOME: ihs_linmas ===="
set seed 42
capture noisily csdid ihs_linmas, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat event
capture mat _ev = r(table)
capture noisily di as text "  PRETREND ihs_linmas: Pre_avg=" %8.4f _ev[1,1] " p=" %6.4f _ev[4,1] "   Post_avg=" %8.4f _ev[1,2] " p=" %6.4f _ev[4,2]

di as text " "
di as text "==== CSDID_OUTCOME: ln_worship ===="
set seed 42
capture noisily csdid ln_worship, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat event
capture mat _ev = r(table)
capture noisily di as text "  PRETREND ln_worship: Pre_avg=" %8.4f _ev[1,1] " p=" %6.4f _ev[4,1] "   Post_avg=" %8.4f _ev[1,2] " p=" %6.4f _ev[4,2]

di as text " "
di as text "==== CSDID_OUTCOME: siskam_build ===="
set seed 42
capture noisily csdid siskam_build, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat event
capture mat _ev = r(table)
capture noisily di as text "  PRETREND siskam_build: Pre_avg=" %8.4f _ev[1,1] " p=" %6.4f _ev[4,1] "   Post_avg=" %8.4f _ev[1,2] " p=" %6.4f _ev[4,2]

di as text " "
di as text "==== CSDID_OUTCOME: ihs_tki ===="
set seed 42
capture noisily csdid ihs_tki, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat event
capture mat _ev = r(table)
capture noisily di as text "  PRETREND ihs_tki: Pre_avg=" %8.4f _ev[1,1] " p=" %6.4f _ev[4,1] "   Post_avg=" %8.4f _ev[1,2] " p=" %6.4f _ev[4,2]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
