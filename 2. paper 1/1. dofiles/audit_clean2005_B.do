********************************************************************************
* audit_clean2005_B.do
* AUDIT (read-only) Part B: what the phantom rows did, attrition measured from
* the 2005 universe, outcome/control integrity, and the aggregation bias probe.
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_B.log", replace text

di _dup(78) "="
di "AUDIT B   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* B1. Fate of the 657 missing-year_podes rows
********************************************************************************
di _newline as text "=== B1. phantom rows (year_podes == .) in the collapse ==="
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
qui count if mi(year_podes)
di "  phantom parent-wave cells in unbalanced panel: " r(N)
preserve
    keep if mi(year_podes)
    keep id_parent_2005
    duplicates drop
    qui count
    di "  distinct 2005 parents holding a phantom cell: " r(N)
    tempfile ph
    save `ph'
restore
merge m:1 id_parent_2005 using `ph', gen(_mp)
gen byte has_phantom = _mp == 3
di _newline "  n_waves of parents holding a phantom cell:"
preserve
    bysort id_parent_2005: keep if _n == 1
    tab n_waves if has_phantom
    di _newline "  province of those parents:"
    gen prov = substr(id_parent_2005, 1, 2)
    tab prov if has_phantom
restore
* would any of them have been balanced WITHOUT the phantom row?
preserve
    bysort id_parent_2005: egen int n_real = total(!mi(year_podes))
    bysort id_parent_2005: keep if _n == 1
    di _newline "  REAL waves (excluding phantom) for phantom-holding parents:"
    tab n_real if has_phantom
    qui count if has_phantom & n_real == 7
    di "  >> parents that WOULD be balanced if the phantom row were fixed: " r(N)
restore

********************************************************************************
* B2. Attrition measured from the 2005 universe (the honest denominator)
********************************************************************************
di _newline as text "=== B2. attrition from the PODES 2005 village universe ==="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
keep if year_podes == 2005
keep id_parent_2005
duplicates drop
gen byte in_balanced = 1
tempfile bal05
save `bal05'

use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes == 2005
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
* at wave 2005 the raw id IS the 2005 parent id by construction
rename id_raw_str id_parent_2005
keep id_parent_2005
duplicates drop
qui count
local N05 = r(N)
di "  PODES 2005 raw villages (the 2005 universe): `N05'"
merge 1:1 id_parent_2005 using `bal05', gen(_m5)
replace in_balanced = 0 if mi(in_balanced)
qui count if _m5 == 2
di "  balanced-panel parents NOT present in PODES 2005 raw: " r(N)
qui count if _m5 != 2
local Ndenom = r(N)
qui count if _m5 == 3
di "  2005 villages retained in balanced panel: " r(N) " / `Ndenom' (" ///
    %5.2f 100*r(N)/`Ndenom' "%)"
di _newline "  retention by province, from the 2005 universe:"
gen prov = substr(id_parent_2005, 1, 2)
table prov if _m5 != 2, stat(mean in_balanced) stat(count in_balanced) nototals

********************************************************************************
* B3. Outcome integrity in the balanced panel
********************************************************************************
di _newline as text "=== B3. conflict outcomes by wave (balanced panel) ==="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku conflict_any {
    di _newline "  --- `v' ---"
    table year_podes, stat(mean `v') stat(sd `v') stat(count `v') nototals
    qui count if mi(`v')
    di "    missing total: " r(N)
}
di _newline "  cross-check: conflict == conflict_any everywhere?"
qui count if conflict != conflict_any & !(mi(conflict) & mi(conflict_any))
di "    violations: " r(N)
di _newline "  values outside {0,1,.}:"
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku conflict_any {
    qui count if !inlist(`v', 0, 1) & !mi(`v')
    di "    `v': " r(N)
}

********************************************************************************
* B4. Control availability by wave (does $ctrl_base survive all 7 waves?)
********************************************************************************
di _newline as text "=== B4. control non-missing counts by wave ==="
foreach v in L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail ///
             L_n_schl_prm L_dist_district_cap L_pop L_n_hh L_mblphn L_n_puskesmas {
    di _newline "  --- `v' ---"
    table year_podes, stat(count `v') stat(mean `v') nototals
}

********************************************************************************
* B5. AGGREGATION BIAS PROBE
*     collapse (max) over pemekaran children mechanically raises the parent's
*     conflict probability. n_raw_villages rises over time. Does that create a
*     spurious trend, and is it correlated with seismic exposure?
********************************************************************************
di _newline as text "=== B5. does (max)-collapse over children inflate conflict? ==="
di _newline "  n_raw_villages by wave (balanced panel):"
table year_podes, stat(mean n_raw_villages) stat(max n_raw_villages) ///
    stat(sum had_pemekaran) nototals
di _newline "  conflict_intergroup rate by n_raw_villages (pooled):"
gen byte nchild_c = min(n_raw_villages, 5)
table nchild_c, stat(mean conflict_intergroup) stat(count conflict_intergroup) nototals
di _newline "  conflict_intergroup rate by wave x ever-pemekaran village:"
bysort village_code: egen byte ever_pem = max(had_pemekaran)
table year_podes ever_pem, stat(mean conflict_intergroup) nototals

di _newline "==== AUDIT B DONE $S_TIME ===="
log close
