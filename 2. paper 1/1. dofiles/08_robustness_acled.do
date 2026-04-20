version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/08_robustness_acled.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "ACLED ROBUSTNESS CHECK"
di "Outcome: ACLED communal conflict (Riots + Violence + Battles)"
di "Treatment: MMI >= VI (annual, lagged 2-3 years)"
di "Sample: KRB Medium/High seismic hazard zones, 2015-2025"
di "============================================================"

* ============================================================
* STEP 1: Load ACLED village-year panel (from Python spatial join)
* Source: acled_spatjoin.py → 3. temp/acled_village_year.csv
* ============================================================

import delimited "3. temp/acled_village_year.csv", clear stringcols(1) case(lower)
rename id2013 id2014_str
destring year, replace force
keep id2014_str year n_events n_riots n_violence n_battles conflict_acled conflict_riots conflict_violence

gen str10 id_raw_str = id2014_str
save "3. temp/_acled_spatjoined.dta", replace

di "ACLED village-year loaded: " _N " obs"

* ============================================================
* STEP 2: Crosswalk 2014 village codes → id_parent_2003
* ============================================================

use "3. temp/crosswalk_all_waves_to_2003.dta", clear
keep if year_podes == 2014
keep id_raw_str id_parent_2003
duplicates drop id_raw_str, force

merge 1:m id_raw_str using "3. temp/_acled_spatjoined.dta", keep(3) nogen

di "After crosswalk (before aggregation): " _N " obs"

* Aggregate to id_parent_2003 x year (multiple 2014 codes can map to same 2003 parent)
collapse (max) conflict_acled conflict_riots conflict_violence ///
         (sum) n_events n_riots n_violence n_battles, by(id_parent_2003 year)

di "After crosswalk + aggregation: " _N " unique id_parent_2003 x year obs"
save "3. temp/_acled_crosswalked.dta", replace

* ============================================================
* STEP 3: Build full balanced panel (id_parent_2003 x 2015-2025)
* using KRB sample from podes_mmi_b2011
* ============================================================

* Save 2014 wave controls separately
use "4. cleandata/podes_mmi_b2011.dta", clear
keep if year_podes == 2014 & in_sample == 1
keep id_parent_2003 village_code prov_id_2003 region_id_2003 kec_id_2003 ///
     pop L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap
duplicates drop id_parent_2003, force
save "3. temp/_podes_2014_controls.dta", replace

* Get all KRB villages (any wave) and expand to annual
use "4. cleandata/podes_mmi_b2011.dta", clear
keep if in_sample == 1
keep id_parent_2003 village_code prov_id_2003 region_id_2003 kec_id_2003
duplicates drop id_parent_2003, force

* Merge 2014 controls (time-invariant baseline)
merge 1:1 id_parent_2003 using "3. temp/_podes_2014_controls.dta", ///
    keepusing(pop L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap) ///
    keep(1 3) nogen

* Expand to annual panel 2015-2025
gen year_stub = 1
expand 11
bysort id_parent_2003: gen year = 2014 + _n
drop year_stub

di "Base panel: " _N " obs (" _N/11 " villages x 11 years)"

* ============================================================
* STEP 4: Merge ACLED conflict outcome
* ============================================================

merge 1:1 id_parent_2003 year using "3. temp/_acled_crosswalked.dta", ///
    keep(1 3) keepusing(conflict_acled conflict_riots conflict_violence n_events)

* Non-matched = village had no communal ACLED event → conflict_acled = 0
replace conflict_acled    = 0 if _merge == 1
replace conflict_riots    = 0 if _merge == 1
replace conflict_violence = 0 if _merge == 1
replace n_events          = 0 if _merge == 1
drop _merge

di "After ACLED merge: " _N " obs"

* ============================================================
* STEP 5: Merge MMI annual treatment
* ============================================================

merge m:1 id_parent_2003 year using "3. temp/_mmi_annual_temp.dta", ///
    keep(1 3) keepusing(mmi_mean D_mmi6)
drop _merge

* Create lagged treatment (earthquake precedes conflict observation)
xtset village_code year

gen byte W1_D = l1.D_mmi6
gen W1_mmi    = l1.mmi_mean
label var W1_D   "MMI>=VI in year t-1"
label var W1_mmi "Mean MMI in year t-1"

gen byte W2_D = l2.D_mmi6
gen W2_mmi    = l2.mmi_mean
label var W2_D   "MMI>=VI in year t-2 (main treatment)"
label var W2_mmi "Mean MMI in year t-2"

gen byte W3_D = l3.D_mmi6
gen W3_mmi    = l3.mmi_mean
label var W3_D   "MMI>=VI in year t-3"
label var W3_mmi "Mean MMI in year t-3"

di "=== DESCRIPTIVE STATS ==="
sum conflict_acled conflict_riots conflict_violence W1_D W2_D W3_D mmi_mean

* ============================================================
* STEP 6: TWFE Regressions (village + year FE)
* ============================================================

di ""
di "=== TWFE: ACLED Communal Conflict ==="

global ctrl_acled "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* --- Spec 1: W2_D only, no controls ---
reghdfe conflict_acled W2_D, absorb(village_code year) vce(cluster village_code)
est store m_acled_1
di "W2_D coef: " _b[W2_D] " SE: " _se[W2_D] " N: " e(N)

* --- Spec 2: W2_D + controls ---
reghdfe conflict_acled W2_D $ctrl_acled, absorb(village_code year) vce(cluster village_code)
est store m_acled_2
di "W2_D coef: " _b[W2_D] " SE: " _se[W2_D] " N: " e(N)

* --- Spec 3: Distributed lag (W1 + W2 + W3) ---
reghdfe conflict_acled W1_D W2_D W3_D $ctrl_acled, absorb(village_code year) vce(cluster village_code)
est store m_acled_3
di "W1_D: " _b[W1_D] "  W2_D: " _b[W2_D] "  W3_D: " _b[W3_D] "  N: " e(N)

* --- Spec 4: Riots only ---
reghdfe conflict_riots W2_D $ctrl_acled, absorb(village_code year) vce(cluster village_code)
est store m_acled_riots
di "Riots only - W2_D: " _b[W2_D] " SE: " _se[W2_D]

* --- Spec 5: Violence against civilians only ---
reghdfe conflict_violence W2_D $ctrl_acled, absorb(village_code year) vce(cluster village_code)
est store m_acled_viol
di "Violence only - W2_D: " _b[W2_D] " SE: " _se[W2_D]

* --- Spec 6: Continuous MMI ---
reghdfe conflict_acled W2_mmi $ctrl_acled, absorb(village_code year) vce(cluster village_code)
est store m_acled_cont
di "Continuous MMI - W2_mmi: " _b[W2_mmi] " SE: " _se[W2_mmi]

* ============================================================
* STEP 7: Export table
* ============================================================

capture mkdir "5. output/tables"
esttab m_acled_1 m_acled_2 m_acled_3 m_acled_riots m_acled_viol m_acled_cont ///
    using "5. output/tables/tab_acled_robustness.tex", replace ///
    booktabs label ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) ///
    mtitles("Any Communal" "Any Communal" "Distributed Lag" "Riots Only" "Viol. Civilians" "Continuous MMI") ///
    stats(N r2_within, fmt(%9.0fc %9.3f) labels("Observations" "Within R-squared")) ///
    nonotes addnotes("Standard errors clustered at village level." ///
                     "Village and year fixed effects in all specifications." ///
                     "Sample: KRB Medium/High seismic zones, 2015--2025." ///
                     "Treatment: max annual MMI >= VI, lagged 2 years (W2\_D)." ///
                     "Controls: PODES 2014 wave (population, road, electricity, schools, distance)." ///
                     "* p<0.1 ** p<0.05 *** p<0.01")
di "Table saved: 5. output/tables/tab_acled_robustness.tex"

* ============================================================
* STEP 8: Macro dump for report
* ============================================================

di ""
di "=== MACRO DUMP FOR REPORT ==="

est restore m_acled_2
local b_W2    = string(_b[W2_D],  "%6.4f")
local se_W2   = string(_se[W2_D], "%6.4f")
local p_W2    = string(2*(1-normal(abs(_b[W2_D]/_se[W2_D]))), "%6.4f")
local n_acled = string(e(N), "%9.0fc")
local r2_acled = string(e(r2_within), "%6.4f")
di "ACLED_MAIN: b_W2=`b_W2' se_W2=`se_W2' p_W2=`p_W2' N=`n_acled' r2=`r2_acled'"

est restore m_acled_3
di "ACLED_DL: W1=" string(_b[W1_D],"%6.4f") " W2=" string(_b[W2_D],"%6.4f") " W3=" string(_b[W3_D],"%6.4f")

est restore m_acled_riots
di "ACLED_RIOTS: b_W2=" string(_b[W2_D],"%6.4f") " se=" string(_se[W2_D],"%6.4f")

est restore m_acled_viol
di "ACLED_VIOL: b_W2=" string(_b[W2_D],"%6.4f") " se=" string(_se[W2_D],"%6.4f")

sum conflict_acled if year >= 2015
di "ACLED_RATE_OVERALL: mean=" string(r(mean),"%6.4f")

sum conflict_acled if W2_D == 1 & year >= 2015
di "ACLED_RATE_TREATED: mean=" string(r(mean),"%6.4f") " N=" r(N)

sum conflict_acled if W2_D == 0 & year >= 2015
di "ACLED_RATE_CONTROL: mean=" string(r(mean),"%6.4f") " N=" r(N)

log close
