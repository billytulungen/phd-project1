********************************************************************************
* audit_clean2005_G.do
* Why did the headline move when West Sumatra re-entered the sample?
* Decisive test: restrict the NEW data to the OLD village set. If that reproduces
* -0.0090, nothing existing was corrupted and the shift is entirely the new
* villages. If it does NOT, the rebuild changed data for incumbent villages.
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_G.log", replace text

di _dup(78) "="
di "AUDIT G: decomposing the headline shift   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ---- the OLD village set, taken from the pre-fix backup of the analysis file ----
use "4. cleandata/podes_mmi_native_b2005_B2003BAK.dta", clear
keep id_parent_2003
duplicates drop
gen byte in_old = 1
qui count
di "  villages in the PRE-FIX analysis file: " r(N)
tempfile oldset
save `oldset'

* ---- build the estimation sample exactly as the main do-file does ----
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
merge m:1 id_parent_2003 using `oldset', keep(1 3) nogen
replace in_old = 0 if mi(in_old)
gen prov = substr(id_parent_2003, 1, 2)
gen byte newvill = (in_old == 0)

di _newline as text "=== G1. who is new? ==="
preserve
    bysort id_parent_2003: keep if _n == 1
    qui count
    di "  in_sample villages now: " r(N)
    qui count if newvill
    di "  NEW villages: " r(N)
    di _newline "  new villages by province:"
    tab prov if newvill
restore

di _newline as text "=== G2. how much TREATMENT do the new villages carry? ==="
qui count if d6_w1 == 1
di "  treated village-waves, all: " r(N)
qui count if d6_w1 == 1 & newvill
local tnew = r(N)
di "  treated village-waves, NEW villages: `tnew'"
qui count if d6_w1 == 1
di "  share of ALL treatment held by the new villages: " %5.1f 100*`tnew'/r(N) "%"
di _newline "  treated village-waves by wave x new:"
table wave_num newvill, stat(sum d6_w1) nototals
di _newline "  conflict_any mean by new:"
table newvill, stat(mean conflict_any) stat(count conflict_any) nototals

di _newline as text "=== G3. DECISIVE: new data restricted to the OLD village set ==="
di "  (must reproduce the published -0.0090 / SE 0.0031 if nothing was corrupted)"
reghdfe conflict_any d6_w1 $ctrl_base if in_old == 1, ///
    absorb(village_code wave_num) vce(cluster village_code)
estimates store g_old

di _newline as text "=== G4. full new sample ==="
reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
estimates store g_all

di _newline as text "=== G5. excluding province 13 entirely ==="
reghdfe conflict_any d6_w1 $ctrl_base if prov != "13", ///
    absorb(village_code wave_num) vce(cluster village_code)
estimates store g_no13

di _newline as text "=== G6. province 13 only ==="
reghdfe conflict_any d6_w1 $ctrl_base if prov == "13", ///
    absorb(village_code wave_num) vce(cluster village_code)
estimates store g_13

di _newline as text "=== G7. summary ==="
estimates table g_old g_all g_no13 g_13, keep(d6_w1) b se stats(N)

di _newline "==== AUDIT G DONE $S_TIME ===="
log close
