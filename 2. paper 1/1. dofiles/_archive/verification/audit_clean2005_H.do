********************************************************************************
* audit_clean2005_H.do
* How can 1.7% of villages move the pooled estimate by 65%? Quantify province
* 13's share of the identifying variation, and check whether its observations
* behave like the rest.
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_H.log", replace text

di _dup(78) "="
di "AUDIT H: province 13's weight in the identification   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    replace `v' = 0 if missing(`v')
}
gen prov = substr(id_parent_2003, 1, 2)
gen byte p13 = prov == "13"

di _newline as text "=== H1. share of TREATMENT held by province 13 ==="
qui count if d6_w1 == 1
local tall = r(N)
qui count if d6_w1 == 1 & p13 == 1
local t13 = r(N)
di "  treated village-waves, all Indonesia : `tall'"
di "  treated village-waves, province 13   : `t13'"
di "  province 13 share of ALL treatment   : " %5.1f 100*`t13'/`tall' "%"
qui count
local nall = r(N)
qui count if p13 == 1
di "  province 13 share of OBSERVATIONS    : " %5.1f 100*r(N)/`nall' "%"
di "  -> treatment is far more concentrated in prov 13 than observations are"

di _newline "  treated village-waves by wave, prov 13 vs rest:"
table wave_num p13, stat(sum d6_w1) nototals

di _newline as text "=== H2. is the prov-13 outcome mechanically inflated? ==="
di "  (nagari = max over ~5.6 jorong; expect a higher level, absorbed by village FE)"
table p13, stat(mean conflict_any) stat(sd conflict_any) stat(count conflict_any) nototals
di _newline "  n_raw_villages (2005-parent collapse) by prov 13:"
table p13, stat(mean n_raw_villages) stat(max n_raw_villages) nototals

di _newline as text "=== H3. does the pooled shift come from prov-13 TREATED cells? ==="
di "  drop only the prov-13 TREATED observations, keep its untreated ones:"
reghdfe conflict_any d6_w1 $ctrl_base if !(p13 == 1 & d6_w1 == 1), ///
    absorb(village_code wave_num) vce(cluster village_code)

di _newline "  full sample, with a prov-13 x treatment interaction:"
gen byte d6_p13 = d6_w1 * p13
reghdfe conflict_any d6_w1 d6_p13 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
di "  ^ d6_w1 = effect outside prov 13; d6_p13 = prov-13 differential"
test d6_p13 == 0

di _newline as text "=== H4. prov-13 villages: old (desa) vs new (nagari) ==="
* nagari-derived villages are those whose 2011 record came from the nagari branch;
* proxy: prov 13 villages absent from the pre-fix panel. Pre-fix prov-13 count was
* 292, post-fix 749. Use n_raw_villages at 2011 as an imperfect marker and simply
* report the split of prov-13 treatment across all its villages.
preserve
    keep if p13 == 1
    qui count if d6_w1 == 1
    di "  prov-13 treated village-waves: " r(N)
    table wave_num, stat(sum d6_w1) stat(mean conflict_any) stat(count conflict_any) nototals
restore

di _newline "==== AUDIT H DONE $S_TIME ===="
log close
