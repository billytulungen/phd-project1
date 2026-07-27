********************************************************************************
* audit_clean2005_F.do
* POST-FIX VERIFICATION of the nagari `year` bug.
* Expected after the fix:
*   - 0 rows with missing year_podes in the pre-aggregate (was 657)
*   - wave 2011 gains ~657 rows (the nagari records now carry their real wave)
*   - the 657 affected 2005 parents now have 7 real waves
*   - the BALANCED panel is UNCHANGED (61,826 x 7 = 432,782), because those
*     villages still fail the quality rule on the missing nagari conflict gate
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_F.log", replace text

di _dup(78) "="
di "AUDIT F: post-fix verification   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* F1. Pre-aggregate: the phantom rows must be gone
********************************************************************************
di _newline as text "=== F1. pre-aggregate year_podes ==="
use "3. temp/podes_full_preaggregate.dta", clear
qui count
di "  rows total: " r(N) "   (before fix: 625,897)"
qui count if mi(year_podes)
di "  rows with MISSING year_podes: " r(N) "   (before fix: 657)"
assert !mi(year_podes)
di "  PASS: no missing year_podes"
di _newline "  rows by wave (2011 should have gained ~657):"
tab year_podes

di _newline "  province-13 rows at wave 2011:"
gen prov = substr(id_raw_str, 1, 2)
qui count if prov == "13" & year_podes == 2011
di "    " r(N)
di _newline "  do those rows still lack the conflict gate? (defect 2, not yet fixed)"
qui count if prov == "13" & year_podes == 2011 & mi(conflict_intergroup)
di "    prov-13 2011 rows with missing conflict_intergroup: " r(N)

********************************************************************************
* F2. The 657 previously-orphaned parents now have their 2011 wave
********************************************************************************
di _newline as text "=== F2. p2005 unbalanced panel after rebuild ==="
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
qui count
di "  obs: " r(N) "   (before fix: 496,622)"
qui count if mi(year_podes)
di "  phantom (year_podes == .) cells: " r(N) "   (before fix: 657)"
assert !mi(year_podes)
egen byte _tagv = tag(id_parent_2005)
qui count if _tagv
di "  distinct id_parent_2005: " r(N) "   (before fix: 80,944)"
di _newline "  n_waves distribution (villages):"
tab n_waves if _tagv
drop _tagv

********************************************************************************
* F3. Balanced panel must be UNCHANGED
********************************************************************************
di _newline as text "=== F3. p2005 balanced panel ==="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
qui count
local N = r(N)
di "  obs: `N'   (expected UNCHANGED: 432,782)"
egen byte _tagv = tag(village_code)
qui count if _tagv
di "  villages: " r(N) "   (expected UNCHANGED: 61,826)"
drop _tagv
tab year_podes, missing

gen prov = substr(id_parent_2005, 1, 2)
preserve
    keep if year_podes == 2005
    qui count if prov == "13"
    di _newline "  province-13 villages: " r(N) "   (before fix: 292)"
restore

di _newline "  conflict_intergroup rate by wave (must match the pre-fix audit):"
table year_podes, stat(mean conflict_intergroup) stat(count conflict_intergroup) nototals

********************************************************************************
* F4. Headline must be bit-for-bit unchanged
********************************************************************************
di _newline as text "=== F4. headline replication after the fix ==="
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
reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di _newline "  expected: d6_w1 = -0.0090 (SE 0.0031), N = 243,440"

di _newline "==== AUDIT F DONE $S_TIME ===="
log close
