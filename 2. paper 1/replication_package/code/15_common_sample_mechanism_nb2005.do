********************************************************************************
* 15_common_sample_mechanism_nb2005.do
* COMMON-SAMPLE composition test (referee P3): estimate communal conflict, theft,
* robbery, and assault on the IDENTICAL villages, waves, controls (none), and
* absorbing D_treat, then FORMALLY test whether the treatment effect differs
* across outcomes (H0: beta_theft = beta_communal). Crime outcomes exist in
* waves 2005, 2008, 2018, 2021, 2024, so all four outcomes are restricted to
* those five waves and the same villages.
* Method: stack the four outcomes long; a single reghdfe with outcome-interacted
* village and wave fixed effects reproduces four separate no-controls absorbing
* regressions but permits cross-outcome tests with SEs clustered at the village
* (accounting for the correlation of a village's four outcomes).
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/firstexp_windowed_p2005.dta
* Output: 2. log/15_common_sample_mechanism_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/15_common_sample_mechanism_nb2005.log", replace text

di as text "==== Common-sample composition test — $S_DATE $S_TIME ===="

* crime outcomes (id_parent_2005 x year_podes)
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

* common sample: waves where crime is observed AND all four outcomes present
gen byte crimewave = inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
keep if crimewave == 1
rename conflict_any   y1        // communal composite (collective, violent)
rename crime_theft    y2        // theft (individual, economic)
rename crime_robbery  y3        // robbery (property, violent)
rename crime_assault  y4        // assault (individual, violent)
rename conflict_warga y5        // warga: definition-stable communal subtype
keep id_parent_2005 village_code wave_num D_treat y1 y2 y3 y4 y5
* keep only rows with all five outcomes non-missing (a truly common sample)
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
di as text "  common-sample village-waves (all 5 outcomes present): N=" _N
qui levelsof village_code
di as text "  villages = " r(r)

di as text ""
di as text "==== baseline means (common sample) ===="
summ y1 y2 y3 y4 y5

* stack outcomes long
gen str4 kabu = substr(id_parent_2005, 1, 4)
egen kab_id = group(kabu)
reshape long y, i(village_code wave_num) j(outcome)
label define oc 1 "communal" 2 "theft" 3 "robbery" 4 "assault" 5 "warga"
label values outcome oc

* stacked regression = four separate no-controls absorbing regressions
di as text ""
di as text "==== stacked, outcome-interacted FE (= separate regressions) ===="
reghdfe y ibn.outcome#c.D_treat, absorb(outcome#village_code outcome#wave_num) ///
    noconstant vce(cluster village_code)

di as text ""
di as text "  outcome-specific D_treat effects:"
di as text "   communal = " %8.4f _b[1.outcome#c.D_treat] " (SE " %6.4f _se[1.outcome#c.D_treat] ")"
di as text "   theft    = " %8.4f _b[2.outcome#c.D_treat] " (SE " %6.4f _se[2.outcome#c.D_treat] ")"
di as text "   robbery  = " %8.4f _b[3.outcome#c.D_treat] " (SE " %6.4f _se[3.outcome#c.D_treat] ")"
di as text "   assault  = " %8.4f _b[4.outcome#c.D_treat] " (SE " %6.4f _se[4.outcome#c.D_treat] ")"
di as text "   warga    = " %8.4f _b[5.outcome#c.D_treat] " (SE " %6.4f _se[5.outcome#c.D_treat] ")"

di as text ""
di as text "==== FORMAL composition tests (cross-outcome, village-clustered) ===="
di as text "  H0: theft == communal"
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT theft_vs_communal: F=" %8.3f r(F) "  p=" %6.4f r(p) ///
    "  diff=" %8.4f (_b[2.outcome#c.D_treat]-_b[1.outcome#c.D_treat])

di as text "  H0: theft == warga (definition-stable subtype)"
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  RESULT theft_vs_warga: F=" %8.3f r(F) "  p=" %6.4f r(p) ///
    "  diff=" %8.4f (_b[2.outcome#c.D_treat]-_b[5.outcome#c.D_treat])

di as text "  H0: theft == assault"
test 2.outcome#c.D_treat = 4.outcome#c.D_treat
di as text "  RESULT theft_vs_assault: F=" %8.3f r(F) "  p=" %6.4f r(p)

di as text "  H0: assault == communal"
test 4.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT assault_vs_communal: F=" %8.3f r(F) "  p=" %6.4f r(p)

di as text ""
di as text "==== SPATIAL robustness: KABUPATEN-clustered composition test ===="
reghdfe y ibn.outcome#c.D_treat, absorb(outcome#village_code outcome#wave_num) ///
    noconstant vce(cluster kab_id)
di as text "  kabu-clustered: communal=" %8.4f _b[1.outcome#c.D_treat] " (SE " %6.4f _se[1.outcome#c.D_treat] ")" ///
    "  theft=" %8.4f _b[2.outcome#c.D_treat] " (SE " %6.4f _se[2.outcome#c.D_treat] ")" ///
    "  warga=" %8.4f _b[5.outcome#c.D_treat] " (SE " %6.4f _se[5.outcome#c.D_treat] ")"
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT theft_vs_communal_KABU: F=" %8.3f r(F) "  p=" %6.4f r(p)
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  RESULT theft_vs_warga_KABU: F=" %8.3f r(F) "  p=" %6.4f r(p)

di as text "15_common_sample_mechanism_nb2005.do DONE $S_DATE $S_TIME"
log close
