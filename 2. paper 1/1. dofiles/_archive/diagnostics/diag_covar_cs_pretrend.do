********************************************************************************
* diag_covar_cs_pretrend.do
* Reconcile: main.tex says "schools show none" (no covariate pre-trend), but a
* simple TWFE lead-lag showed n_schl_prm pre-trending. Re-check with the PAPER'S
* method: CS(2021) doubly-robust event-study with the covariate AS the outcome,
* for n_schl_prm and dist_district_cap. Read pre-treatment leads + Pre_avg.
* Output: 2. log/diag_covar_cs_pretrend.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_covar_cs_pretrend.log", replace text

di as text "==== COVARIATE CS PRE-TREND — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

foreach v in n_schl_prm dist_district_cap {
    di as text ""
    di as text "════════════════ COVARIATE-AS-OUTCOME: `v' ════════════════"
    quietly summarize `v'
    di as text "  mean=" r(mean) "  sd=" r(sd)
    capture noisily csdid `v', ///
        ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if _rc {
        di as error "  csdid `v' FAILED rc=" _rc
        continue
    }
    capture noisily csdid_estat pretrend
    capture noisily csdid_estat event
}

di as text ""
di as text "==== DONE $S_DATE $S_TIME ===="
log close
