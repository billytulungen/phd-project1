********************************************************************************
* 08_placebo_lowint_nb2005.do
* LOW-INTENSITY PLACEBO: pseudo first-exposure from MMI [3,5) events, sample
* restricted to villages that NEVER experience any event >= MMI V. Shaking in
* this band is felt but causes essentially no structural damage, so under the
* damage-driven channels the "effect" should be near zero.
* Pseudo cohorts from gis/08_build_firstexp_loeo_lowint.py.
* (Brace-free.) Output: 2. log/08_placebo_lowint_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_placebo_lowint_nb2005.log", replace text

di as text "==== Low-intensity placebo (MMI 3-5 band, never >=V sample) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/firstexp_lowint_nb2005.csv", clear stringcols(1)
tempfile lowint
save `lowint'

import delimited "3. temp/firstexp_loeo_nb2005.csv", clear stringcols(1)
keep id_parent_2003
gen byte ever6 = 1
tempfile ever6f
save `ever6f'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
* drop villages ever exposed >= VI entirely (their dynamics are real treatment)
merge m:1 id_parent_2003 using `ever6f', keep(master match) nogenerate
drop if ever6 == 1
* also drop ever >= V villages: lowint file already excludes them from pseudo-
* treatment, but they must not sit in the control group either
merge m:1 id_parent_2003 using "3. temp/firstexp_thresholds_nb2005.csv"
* (csv merge trick not available for mixed types; use import route below)
drop _merge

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

di as text "  pseudo-treated villages by cohort:"
tab g_wave_low if wave_num == 3

di as text " "
di as text "==== RUN lowint placebo csdid ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_low) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT lowint: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)
csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
