********************************************************************************
* diag_nias_podes2005b.do
* Follow-up: are Nias 2005 rows DATA-complete (outcome + exposure + control),
* or empty placeholders in the balanced panel? Distinguishes PODES-2005-missing
* -Nias (Cassidy) from full coverage.
* Output: 2. log/diag_nias_podes2005b.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_nias_podes2005b.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
gen str4 kab = substr(id_parent_2003,1,4)
gen byte nias = inlist(kab,"1204","1214","1224","1225","1275")

* find MMI / exposure / outcome variable names actually present
di as text "==== candidate MMI / exposure vars present ===="
foreach v in mmi_mean L_mmi_mean L1_mmi_mean D_mmi6 L_D_mmi6 mmi max_mmi {
    capture confirm variable `v'
    if !_rc di as text "   present: `v'"
}
di as text "==== candidate outcome vars present ===="
foreach v in conflict_intergroup conflict_any conflict_warga {
    capture confirm variable `v'
    if !_rc di as text "   present: `v'"
}

* non-missing DATA completeness for Nias, by wave (key = 2005)
di as text ""
di as text "==== Nias: non-missing counts by wave ===="
foreach v in conflict_intergroup conflict_warga mmi_mean L_mmi_mean L_pop {
    capture confirm variable `v'
    if !_rc {
        di as text "  --- `v' (Nias only), N nonmissing by wave ---"
        table year_podes if nias==1, statistic(count `v') nototals
    }
}

* did the March-2005 Nias quake register as strong shaking in 2005 wave?
di as text ""
di as text "==== Nias MMI in the 2005 wave (mean/max/n over whatever MMI var exists) ===="
capture confirm variable mmi_mean
if !_rc  tabstat mmi_mean  if nias==1, by(year_podes) stat(mean max n) columns(stat)
capture confirm variable L_mmi_mean
if !_rc  tabstat L_mmi_mean if nias==1, by(year_podes) stat(mean max n) columns(stat)

di as text ""
di as text "==== DONE ===="
log close
