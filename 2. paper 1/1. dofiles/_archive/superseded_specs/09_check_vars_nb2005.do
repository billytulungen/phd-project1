********************************************************************************
* 09_check_vars_nb2005.do
* Quick check: coordinate variables and main spec variables for Oster/Conley
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_check_vars_nb2005.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

di as text "=== Variable check for Oster/Conley do-file ==="
di as text "N in_sample: " _N

* Check coordinate variables
di as text ""
di as text "--- Coordinate candidates ---"
capture ds *lat* *lon* *coord* *centroid* *x_* *y_* *_x *_y
if _rc == 0 {
    di as text "Found: `r(varlist)'"
}
else {
    di as text "No coordinate variables matching *lat* *lon* *coord* *centroid* *x_* *y_*"
}

* Check treatment variables
di as text ""
di as text "--- Treatment variables ---"
foreach v in L_D_mmi6 L1_D_mmi6 L_mmi_mean L1_mmi_mean {
    capture confirm variable `v'
    if _rc == 0 {
        qui sum `v' if in_sample == 1
        di as text "`v': mean=" %6.4f r(mean) " N=" r(N)
    }
    else {
        di as text "`v': NOT FOUND"
    }
}

* Check outcome variables
di as text ""
di as text "--- Outcome variables ---"
foreach v in conflict_any conflict_intergroup conflict_warga {
    capture confirm variable `v'
    if _rc == 0 {
        qui sum `v' if in_sample == 1
        di as text "`v': mean=" %6.4f r(mean) " N=" r(N)
    }
    else {
        di as text "`v': NOT FOUND"
    }
}

* Check controls
di as text ""
di as text "--- Controls ---"
foreach v in L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap {
    capture confirm variable `v'
    if _rc == 0 {
        qui count if missing(`v') & in_sample == 1
        di as text "`v': OK (missing=" r(N) ")"
    }
    else {
        di as text "`v': NOT FOUND"
    }
}

* Check wave_num
di as text ""
di as text "--- Wave variable ---"
capture confirm variable wave_num
if _rc == 0 {
    tab wave_num
}
else {
    di as text "wave_num: NOT FOUND (needs construction)"
}

* Show list of all variables
di as text ""
di as text "--- All variables (ds) ---"
ds

log close
