version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verify_mmi_panel.log", replace text

use "4. cleandata/podes_mmi_b2003.dta", clear

di "=== podes_mmi_b2003.dta VERIFICATION ==="
di "N total: " _N
count if in_sample == 1
di "N in_sample: " r(N)

di ""
di "--- field_year check ---"
capture confirm variable field_year
if _rc == 0 {
    di "field_year EXISTS"
    tab year_podes field_year if in_sample == 1
    count if field_year == 2002 & year_podes == 2003 & in_sample == 1
    di "field_year==2002 for PODES 2003 (in_sample): " r(N)
}
else {
    di "field_year MISSING from podes_mmi_b2003.dta"
}

di ""
di "--- L_mmi_mean check ---"
capture confirm variable L_mmi_mean
if _rc == 0 {
    sum L_mmi_mean if in_sample == 1
    count if mi(L_mmi_mean) & in_sample == 1
    di "Missing L_mmi_mean (in_sample): " r(N)
}
else {
    di "L_mmi_mean MISSING"
}

di ""
di "--- Key variables ---"
foreach v in village_code year_podes field_year id_parent_2003 in_sample ///
             conflict_intergroup L_mmi_mean L_D_mmi6 L_pop L_mblphn {
    capture confirm variable `v'
    if _rc == 0 di "  OK: `v'"
    else        di "  MISSING: `v'"
}

log close
