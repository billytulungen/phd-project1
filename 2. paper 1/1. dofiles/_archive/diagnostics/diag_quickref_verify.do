version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_quickref_verify.log", replace text

use "4. cleandata/podes_mmi_b2003.dta", clear

di "=== Key identifiers ==="
foreach v in village_code year_podes field_year id_parent_2003 in_sample n_raw_villages had_pemekaran match_method {
    cap confirm variable `v'
    if !_rc di "  `v': EXISTS"
    else    di "  `v': NOT FOUND"
}

di ""
di "=== HonestDiD output check (figures exist?) ==="
di "  (check done via shell, not Stata)"

di ""
di "=== L3 lag: verify which wave has missing ==="
tab year_podes if mi(L3_mmi_mean) & in_sample == 1

di ""
di "=== conflict_warga 2008 check (count vs binary) ==="
use "4. cleandata/podes_panel_harmonized.dta", clear
di "  conflict_warga mean by wave:"
bysort year_podes: sum conflict_warga if !mi(conflict_warga)

log close
