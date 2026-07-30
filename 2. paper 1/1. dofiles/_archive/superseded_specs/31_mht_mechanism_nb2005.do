********************************************************************************
* 31_mht_mechanism_nb2005.do
* Referee Priority 9: multiple-hypothesis-testing correction on the mechanism
* family. The composition-of-disorder claim rests on estimating five outcomes on a
* common sample (communal, theft, robbery, assault, warga). Testing five outcomes
* inflates the family-wise false-positive risk, so we adjust the per-outcome
* p-values two ways: (1) Romano--Wolf step-down, which controls the family-wise
* error rate and accounts for cross-outcome correlation via a village block
* bootstrap; and (2) Benjamini--Hochberg, which controls the false discovery rate.
* Because rwolf (v3.1) does not pass absorb() to reghdfe, we residualize each
* outcome and the treatment on the two-way (village, wave) fixed effects (FWL) and
* run Romano--Wolf on the residuals; the residualized OLS coefficient reproduces the
* reghdfe estimate exactly on this common (identical-across-outcomes) sample.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/firstexp_windowed_p2005.dta   (identical build to 15_common_sample)
* Output: 2. log/31_mht_mechanism_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/31_mht_mechanism_nb2005.log", replace text

di as text "==== MHT correction on mechanism family — $S_DATE $S_TIME ===="

* ---- build the common sample EXACTLY as 15_common_sample_mechanism_nb2005.do ----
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

* ---- (1) NAIVE per-outcome effects (native reghdfe, exact SE) ----
di as text ""
di as text "==== NAIVE per-outcome absorbing effects (village+wave FE, village-clu) ===="
local names communal theft robbery assault warga
forval j = 1/5 {
    local nm : word `j' of `names'
    reghdfe y`j' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    scalar b`j' = _b[D_treat]
    scalar se`j' = _se[D_treat]
    scalar p`j' = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    di as text "   NAIVE `nm': b=" %8.4f b`j' " se=" %7.4f se`j' " p=" %7.5f p`j'
}

* ---- (2) FWL residualization on the two-way FE ----
reghdfe D_treat, absorb(village_code wave_num) residuals(Dr)
forval j = 1/5 {
    reghdfe y`j', absorb(village_code wave_num) residuals(y`j'r)
}

* ---- (3) ROMANO--WOLF step-down (FWER), village block bootstrap ----
di as text ""
di as text "==== ROMANO--WOLF adjusted p-values (reps 500, seed 42, village bootstrap) ===="
rwolf y1r y2r y3r y4r y5r, indepvar(Dr) cluster(village_code) reps(500) seed(42)

* ---- (4) BENJAMINI--HOCHBERG FDR q-values from the naive p-values ----
di as text ""
di as text "==== BENJAMINI--HOCHBERG FDR q-values ===="
preserve
clear
set obs 5
gen str10 nm = ""
gen double p = .
forval j = 1/5 {
    local nm : word `j' of `names'
    replace nm = "`nm'" in `j'
    replace p = scalar(p`j') in `j'
}
sort p
gen rank = _n
gen double bh = p*5/rank
* enforce monotonicity from the largest p downward, cap at 1
gen double qval = bh
replace qval = 1 if qval > 1
forval i = 4(-1)1 {
    replace qval = qval[`i'+1] if qval[`i'] > qval[`i'+1] in `i'
}
list nm p rank qval, noobs sepby(rank)
restore

di as text "31_mht_mechanism_nb2005.do DONE $S_DATE $S_TIME"
log close
