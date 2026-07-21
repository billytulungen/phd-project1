********************************************************************************
* diag_lowint_pretrend_nb2005.do
* ITEM #17: low-intensity placebo pre-trend Wald test (csdid estat event).
* (Brace-free.) Output: 2. log/diag_lowint_pretrend_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_lowint_pretrend_nb2005.log", replace text

import delimited "3. temp/firstexp_lowint_nb2005.csv", clear stringcols(1)
tempfile lowint
save `lowint'

import delimited "3. temp/firstexp_thresholds_nb2005.csv", clear stringcols(1)
keep if !missing(g_wave5)
keep id_parent_2003
gen byte ever5 = 1
tempfile ever5f
save `ever5f'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `ever5f', keep(master match) nogenerate
drop if ever5 == 1
merge m:1 id_parent_2003 using `lowint', keep(master match) nogenerate
replace g_wave_low = 0 if missing(g_wave_low)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave_low == 2

di as text "==== low-int csdid event study + Wald pre-trend test ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_low) method(dripw) notyet
csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
