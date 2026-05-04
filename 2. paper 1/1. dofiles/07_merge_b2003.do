version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/07_merge_b2003.log", replace text

di _dup(70) "="
di "07_merge_b2003.do  START  $S_DATE  $S_TIME"
di "Merge MMI + PGA + PODES panel → podes_mmi_b2003.dta"
di _dup(70) "="

foreach dep in "4. cleandata/podes_panel_harmonized.dta" ///
               "4. cleandata/mmi_annual_raster_only.csv" ///
               "4. cleandata/krb_flag_b2003.csv" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc == 0 {
    di "  podes_mmi_b2003.dta already exists — skipping."
}
else {
    di "  Running 04_mmi_merge.do for b2003..."
    do "1. dofiles/gis/04_mmi_merge.do" "b2003"
    confirm file "4. cleandata/podes_mmi_b2003.dta"
}

di ""
di "07_merge_b2003.do  DONE  $S_TIME"

log close
