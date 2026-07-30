********************************************************************************
* 31b_wyoung_mechanism_nb2005.do
* Referee Priority 9 (native FWER): Westfall--Young step-down family-wise error-rate
* correction on the five mechanism outcomes, using the NATIVE reghdfe model inside
* the bootstrap so the studentization uses the correct two-way-FE, village-clustered
* standard errors (unlike the residualized Romano--Wolf in 31, which the rwolf v3.1
* clustering warning flagged). Westfall--Young is the bootstrap FWER procedure of
* Jones, Molitor, and Reif (2019), the same family as Romano--Wolf. Village block
* bootstrap, 500 resamples, seed 42.
* Input:  same common-sample build as 15/31.
* Output: 2. log/31b_wyoung_mechanism_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/31b_wyoung_mechanism_nb2005.log", replace text

di as text "==== Westfall--Young native FWER on mechanism family — $S_DATE $S_TIME ===="

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
gen byte crimewave = inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
keep if crimewave == 1
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
keep id_parent_2005 village_code wave_num D_treat y1 y2 y3 y4 y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
di as text "  common-sample village-waves: N=" _N

di as text ""
di as text "==== WESTFALL--YOUNG adjusted p-values (native reghdfe, reps 500) ===="
wyoung y1 y2 y3 y4 y5, ///
    cmd("reghdfe OUTCOMEVAR D_treat, absorb(village_code wave_num) vce(cluster village_code)") ///
    familyp(D_treat) cluster(village_code) reps(500) seed(42)

matrix W = r(table)
matrix list W

di as text "31b_wyoung_mechanism_nb2005.do DONE $S_DATE $S_TIME"
log close
