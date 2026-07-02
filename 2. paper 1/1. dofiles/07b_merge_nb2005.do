version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/07b_merge_nb2005.log", replace text

di _dup(70) "="
di "07b_merge_nb2005.do  START  $S_DATE  $S_TIME"
di "Merge MMI/KRB into PODES panel — nb2005 native boundaries"
di _dup(70) "="

foreach dep in "3. temp/mmi_annual_raster_native_b2005.csv" ///
               "4. cleandata/krb_flag_native_b2005.csv"      ///
               "4. cleandata/podes_panel_b2005_harmonized.dta" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc == 0 {
    di "  podes_mmi_native_b2005.dta already exists — skipping."
}
else {
    di "  Running 04_mmi_merge_native.do nb2005..."
    do "1. dofiles/auxiliary/04_mmi_merge_native.do" "nb2005"
    confirm file "4. cleandata/podes_mmi_native_b2005.dta"
}

di ""
di "07b_merge_nb2005.do  DONE  $S_TIME"

* capture: nested 04_mmi_merge_native.do manages its own (unnamed) log and
* closes this one, so a plain `log close` here would raise r(606).
capture log close
