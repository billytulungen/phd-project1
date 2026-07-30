********************************************************************************
* audit_clean2005_E.do
* AUDIT (read-only) Part E: how much sample would the two West Sumatra defects
* recover if fixed? Simulates the 12a balance rule with year_podes repaired.
*   defect 1: nagari 2011 `year` renamed to `year_2011` -> year_podes missing
*   defect 2: nagari 2011 conflict_intergroup = . (r1101 layout audit pending)
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_E.log", replace text

di _dup(78) "="
di "AUDIT E: recoverable sample   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* E1. Confirm the nagari rows in the pre-aggregate
********************************************************************************
di _newline as text "=== E1. the 657 rows with missing year_podes ==="
use "3. temp/podes_full_preaggregate.dta", clear
keep if mi(year_podes)
gen prov = substr(id_raw_str, 1, 2)
di "  rows: " _N
tab prov
di _newline "  do they carry the 2011 desa/nagari covariates?"
foreach v in pop n_hh any_hh_elec rd_asph internet police conflict_intergroup conflict_warga {
    qui count if !mi(`v')
    di "    `v' non-missing: " r(N) " / " _N
}

********************************************************************************
* E2. Simulate the 12a build with year_podes repaired
********************************************************************************
di _newline as text "=== E2. rebuild with year_podes := 2011 for the phantom rows ==="
use "3. temp/podes_full_preaggregate.dta", clear
replace year_podes = 2011 if mi(year_podes)          // <-- the repair
keep if year_podes >= 2005
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))

import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1) case(preserve)
keep wave_id id_parent_2005 year_podes
destring year_podes, replace
rename wave_id id_raw_str
tempfile cw
save `cw'

use "3. temp/podes_full_preaggregate.dta", clear
replace year_podes = 2011 if mi(year_podes)
keep if year_podes >= 2005
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
merge m:1 id_raw_str year_podes using `cw', keep(1 3) keepusing(id_parent_2005) gen(_mcw)
replace id_parent_2005 = id_raw_str if _mcw == 1
drop _mcw

gen byte _one = 1
collapse (count) n_raw_villages = _one ///
                 _nn_pop = pop ///
         (sum)   pop ///
         (max)   conflict_intergroup ///
         , by(id_parent_2005 year_podes)
replace pop = . if _nn_pop == 0
drop _nn_pop

bysort id_parent_2005: gen n_waves = _N
di _newline "  n_waves distribution after repair (villages):"
preserve
    bysort id_parent_2005: keep if _n == 1
    tab n_waves
restore

* replicate the 12a quality rule exactly
gen _key_miss = mi(pop) & year_podes <= 2011
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2005: egen _maxmiss = max(_key_miss)
gen byte would_keep = (n_waves == 7 & _maxmiss == 0)

preserve
    bysort id_parent_2005: keep if _n == 1
    qui count if would_keep
    di _newline "  E2a villages balanced WITH year repair only: " r(N)
    di "       (actual current balanced panel: 61,826)"
    gen prov = substr(id_parent_2005, 1, 2)
    qui count if would_keep & prov == "13"
    di "  E2b prov 13 villages balanced with year repair only: " r(N)
    di "       (actual current: 292)"
restore

* now ALSO repair defect 2: pretend nagari 2011 conflict_intergroup were observed
di _newline as text "=== E3. year repair PLUS a non-missing nagari conflict gate ==="
replace conflict_intergroup = 0 if mi(conflict_intergroup) & year_podes == 2011 & ///
    substr(id_parent_2005, 1, 2) == "13"
drop _key_miss _maxmiss would_keep
gen _key_miss = mi(pop) & year_podes <= 2011
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2005: egen _maxmiss = max(_key_miss)
gen byte would_keep = (n_waves == 7 & _maxmiss == 0)
bysort id_parent_2005: keep if _n == 1
qui count if would_keep
di "  E3a villages balanced with BOTH repairs: " r(N)
gen prov = substr(id_parent_2005, 1, 2)
qui count if would_keep & prov == "13"
di "  E3b prov 13 villages balanced with BOTH repairs: " r(N)
di "       (actual current: 292; 2005 universe for prov 13: 893)"

di _newline "==== AUDIT E DONE $S_TIME ===="
log close
