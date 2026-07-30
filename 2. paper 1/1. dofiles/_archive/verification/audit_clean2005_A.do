********************************************************************************
* audit_clean2005_A.do
* AUDIT (read-only): is the raw -> clean pipeline at the 2005 baseline correct?
* Part A: crosswalk quality + panel structure + attrition
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_A.log", replace text

di _dup(78) "="
di "AUDIT A: crosswalk to 2005 + panel structure   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* A0. THE MISSING-YEAR PROBE
*     12a does `keep if year_podes >= 2005`. In Stata, missing (.) satisfies
*     `>= 2005`. If any pre-aggregate row has a missing year_podes it survives
*     that filter and enters the collapse as a phantom wave.
********************************************************************************
di _newline as text "=== A0. missing year_podes in pre-aggregate ==="
use "3. temp/podes_full_preaggregate.dta", clear
qui count
di "  preaggregate rows total: " r(N)
qui count if mi(year_podes)
local nmiss = r(N)
di "  rows with MISSING year_podes: `nmiss'"
if `nmiss' > 0 {
    di "  ^^ these survive `keep if year_podes >= 2005` (missing > any number)"
    di _newline "  what do they look like?"
    preserve
        keep if mi(year_podes)
        qui count if mi(id_raw_str) | id_raw_str == ""
        di "    of which id_raw_str missing/empty: " r(N)
        qui count if !mi(conflict_intergroup)
        di "    of which conflict_intergroup non-missing: " r(N)
        qui count if !mi(pop)
        di "    of which pop non-missing: " r(N)
        list id_raw_str year_podes conflict_intergroup pop in 1/10, clean noobs
    restore
}

********************************************************************************
* A1. Crosswalk file: anchor method, uniqueness, coverage
********************************************************************************
di _newline as text "=== A1. chain_crosswalk_to_2005.csv ==="
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
destring year_podes, replace
qui count
di "  rows: " r(N)
di _newline "  anchor_method x wave:"
tab anchor_method year_podes
duplicates report wave_id year_podes

* Does one 2005 parent ever receive children from DIFFERENT 2005 parents' lineage
* i.e. how much aggregation is the crosswalk doing per wave?
di _newline "  distinct id_parent_2005 per wave (crosswalk side):"
preserve
    egen _t = tag(id_parent_2005 year_podes)
    tab year_podes if _t
restore

********************************************************************************
* A2. Coverage of the pre-aggregate by the crosswalk
********************************************************************************
di _newline as text "=== A2. crosswalk coverage of pre-aggregate rows ==="
keep wave_id id_parent_2005 year_podes anchor_method
rename wave_id id_raw_str
replace id_raw_str     = string(real(id_raw_str),     "%010.0f") if !mi(real(id_raw_str))
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile cw2005
save `cw2005'

use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes >= 2005 & !mi(year_podes)      // exclude the phantom rows here
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
merge m:1 id_raw_str year_podes using `cw2005', keep(1 3) ///
    keepusing(id_parent_2005 anchor_method) gen(_mcw)
di _newline "  match of raw wave-villages to a 2005 parent, by wave:"
gen byte matched = _mcw == 3
table year_podes, stat(sum matched) stat(count matched) stat(mean matched) nototals
di _newline "  anchor_method of matched rows:"
tab anchor_method
di _newline "  UNMATCHED (become their own 2005 parent) by wave:"
tab year_podes if _mcw == 1

********************************************************************************
* A3. Unbalanced p2005 panel
********************************************************************************
di _newline as text "=== A3. p2005 unbalanced panel ==="
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
qui count
di "  obs: " r(N)
egen byte _tagv = tag(id_parent_2005)
qui count if _tagv
di "  distinct id_parent_2005: " r(N)
di _newline "  n_waves distribution (villages):"
tab n_waves if _tagv
drop _tagv
di _newline "  obs per wave (note any year_podes == . cell):"
tab year_podes, missing
di _newline "  pemekaran: raw villages collapsed per 2005 parent-wave"
tabstat n_raw_villages, stat(mean p50 max sum) by(year_podes)

********************************************************************************
* A4. Balanced p2005 panel + who is lost
********************************************************************************
di _newline as text "=== A4. p2005 BALANCED panel ==="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
qui count
local Nbal = r(N)
di "  obs: `Nbal'"
egen byte _tagv = tag(village_code)
qui count if _tagv
local nvill = r(N)
di "  villages: `nvill'   obs/7 = " `Nbal'/7
drop _tagv
tab year_podes, missing
bysort village_code: gen byte _nw = _N
qui count if _nw != 7
di "  obs in villages with n_waves != 7 (must be 0): " r(N)
drop _nw
duplicates report village_code year_podes

di _newline "  ---- WHO IS LOST relative to unbalanced? ----"
preserve
    keep id_parent_2005
    duplicates drop
    tempfile bal
    save `bal'
restore
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
bysort id_parent_2005: keep if _n == 1
merge 1:1 id_parent_2005 using `bal', gen(_mb)
gen byte kept = _mb == 3
qui count
di "  unbalanced villages: " r(N)
qui count if kept
di "  kept in balanced:    " r(N)
qui count if !kept
di "  DROPPED:             " r(N)
di _newline "  n_waves of dropped villages:"
tab n_waves if !kept
di _newline "  retention rate by province:"
gen prov = substr(id_parent_2005, 1, 2)
table prov, stat(mean kept) stat(count kept) nototals

di _newline "==== AUDIT A DONE $S_TIME ===="
log close
