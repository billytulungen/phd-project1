********************************************************************************
* audit_clean2005_D.do
* AUDIT (read-only) Part D:
*   D1  pemekaran contamination on the PAPER'S ACTUAL headline (conflict_any d6_w1)
*   D2  which wave the phantom-row villages actually lost
*   D3  West Sumatra (prov 13) in the estimation sample
*   D4  D_exposure_interval: are wave-years excluded from every window?
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_D.log", replace text

di _dup(78) "="
di "AUDIT D   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* D1. Contamination test on the paper's headline specification
********************************************************************************
di _newline as text "=== D1. headline spec: conflict_any ~ d6_w1 ==="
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
qui summ conflict_any
di "  baseline conflict_any (in_sample) = " %6.4f r(mean) "   N = " _N

di _newline "  D1.1 REPLICATE the published headline (must match tab_main_windowed col 2):"
reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
estimates store h_base
local b_base = _b[d6_w1]

di _newline "  D1.2 FIRST STAGE: does windowed exposure predict n_raw_villages?"
reghdfe n_raw_villages d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_fs = _b[d6_w1]

di _newline "  D1.3 headline + n_raw_villages control:"
reghdfe conflict_any d6_w1 $ctrl_base n_raw_villages, absorb(village_code wave_num) vce(cluster village_code)
estimates store h_nrv
local b_nrv = _b[d6_w1]
local b_nrv_coef = _b[n_raw_villages]

di _newline "  D1.4 headline on NEVER-PEMEKARAN villages only:"
bysort village_code: egen byte ever_pem = max(had_pemekaran)
reghdfe conflict_any d6_w1 $ctrl_base if ever_pem == 0, absorb(village_code wave_num) vce(cluster village_code)
estimates store h_nopem

di _newline "  D1.5 headline on the 2005-boundary-invariant core (n_raw_villages==1 always):"
bysort village_code: egen byte maxnrv = max(n_raw_villages)
reghdfe conflict_any d6_w1 $ctrl_base if maxnrv == 1, absorb(village_code wave_num) vce(cluster village_code)
estimates store h_core

di _newline "  D1.6 SUMMARY TABLE:"
estimates table h_base h_nrv h_nopem h_core, keep(d6_w1 n_raw_villages) b se stats(N)
di _newline "  implied OVB from the aggregation artifact = fs x nrv_coef = " ///
    %9.6f `b_fs' * `b_nrv_coef'
di "  actual shift in d6_w1 when controlling            = " %9.6f `b_nrv' - `b_base'
di "  share of the headline that is aggregation artifact = " ///
    %5.1f 100*(`b_nrv' - `b_base')/`b_base' "%"

********************************************************************************
* D2. Which wave did the phantom-row villages lose?
********************************************************************************
di _newline as text "=== D2. phantom villages: which real wave is missing? ==="
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
preserve
    keep if mi(year_podes)
    keep id_parent_2005
    tempfile ph
    save `ph'
restore
merge m:1 id_parent_2005 using `ph', gen(_mp)
keep if _mp == 3
di "  obs belonging to phantom-holding parents: " _N
di _newline "  which waves ARE observed for these parents:"
tab year_podes, missing
di _newline "  per-parent count of real waves x which wave is absent:"
foreach y in 2005 2008 2011 2014 2018 2021 2024 {
    bysort id_parent_2005: egen byte _has`y' = max(year_podes == `y')
}
preserve
    bysort id_parent_2005: keep if _n == 1
    foreach y in 2005 2008 2011 2014 2018 2021 2024 {
        qui count if _has`y' == 0
        di "    parents MISSING wave `y': " r(N)
    }
restore

********************************************************************************
* D3. West Sumatra in the estimation sample
********************************************************************************
di _newline as text "=== D3. province 13 (Sumatera Barat) coverage ==="
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
gen prov = substr(id_parent_2005, 1, 2)
preserve
    keep if year_podes == 2005
    di "  balanced-panel villages, prov 13: "
    qui count if prov == "13"
    di "    " r(N)
    qui count if prov == "13" & in_sample == 1
    di "    of which in_sample==1: " r(N)
    di _newline "  for comparison, all-Indonesia:"
    qui count
    di "    villages: " r(N)
    qui count if in_sample == 1
    di "    in_sample==1: " r(N)
restore
di _newline "  seismic exposure that prov 13 would have contributed (in_sample==1):"
table year_podes if prov == "13" & in_sample == 1, ///
    stat(mean L_D_mmi6) stat(sum L_D_mmi6) stat(count L_D_mmi6) nototals

********************************************************************************
* D4. D_exposure_interval: wave-year gap check
********************************************************************************
di _newline as text "=== D4. windowed interval variable in 12b ==="
di "  window_length by wave (calendar years covered between waves):"
table year_podes, stat(mean window_length) stat(min window_length) ///
    stat(max window_length) nototals
di _newline "  D_exposure_interval mean by wave (in_sample==1):"
table year_podes if in_sample == 1, stat(mean D_exposure_interval) ///
    stat(sum D_exposure_interval) nototals
di _newline "  NOTE: window for wave t = [prev_wave+1, t-1]. Calendar year t itself"
di "  is in NO window, for any t. Wave years excluded: 2005 2008 2011 2014 2018 2021 2024"

di _newline "==== AUDIT D DONE $S_TIME ===="
log close
