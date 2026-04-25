* verify_panel_output.do
* Quick verification of podes_panel_harmonized.dta BEFORE re-running full pipeline
* Checks: variables present, field_year correctness, N, conflict rates
version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verify_panel_output.log", replace text

use "4. cleandata/podes_panel_harmonized.dta", clear

di "=== PANEL VERIFICATION (pre-rerun) ==="
di "File last modified: 30 Mar 2026 (STALE — fixes not yet applied)"
di ""

* Basic dimensions
di "--- N and panel structure ---"
di "Total obs: " _N
di "Expected:  ~300,000–470,000"
xtset village_code year_podes
xtdescribe

* Check field_year exists and is correct
di ""
di "--- field_year check ---"
capture confirm variable field_year
if _rc == 0 {
    di "field_year EXISTS"
    tab year_podes field_year
    count if field_year == 2002 & year_podes == 2003
    di "field_year==2002 for year_podes==2003: " r(N) " (should be > 0)"
}
else {
    di "field_year MISSING — fix not yet applied to output"
}

* Check L_mblphn exists and has label
di ""
di "--- L_mblphn check ---"
capture confirm variable L_mblphn
if _rc == 0 {
    di "L_mblphn EXISTS"
    desc L_mblphn
    sum L_mblphn
}
else {
    di "L_mblphn MISSING"
}

* Conflict rates
di ""
di "--- Conflict rates by wave ---"
tabstat conflict_intergroup, by(year_podes) stat(mean n)

* Key variables present
di ""
di "--- Key variable check ---"
foreach v in village_code year_podes id_parent_2003 in_sample ///
             conflict_intergroup conflict_any ///
             L_pop L_mmi_mean L_mblphn L_internet {
    capture confirm variable `v'
    if _rc == 0 di "  OK: `v'"
    else        di "  MISSING: `v'"
}

log close
