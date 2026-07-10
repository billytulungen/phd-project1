********************************************************************************
* 08_minctrl_pretrend_nb2005.do
* Referee concern M1: is the null pre-trend an artifact of conditioning on
* time-varying (possibly post-shock) controls? Show the CS(2021) ATT AND the
* pre-trend with NO controls and with BASELINE-2005 levels only.
* Absorbing windowed first-exposure design. Log only.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_minctrl_pretrend_nb2005.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen g_wave_cs = g_wave
replace g_wave_cs = 0 if missing(g_wave_cs)

foreach y in conflict_any conflict_warga {
    di as text _newline "==== `y': CS(2021) NO CONTROLS ===="
    set seed 42
    quietly csdid `y', ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT(simple) = " %8.4f S[1,1] "  SE=" %7.4f S[2,1] "  p=" %6.4f S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    di as text "  Pre_avg     = " %8.4f E[1,1] "  SE=" %7.4f E[2,1] "  p=" %6.4f E[4,1]
}

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
