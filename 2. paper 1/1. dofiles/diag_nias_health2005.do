********************************************************************************
* diag_nias_health2005.do
* Confirm: is the contemporaneous health-center count missing for Nias in 2005
* (as Cassidy 2025 reports the special Nias 2005 survey lacks health data),
* while non-Nias 2005 and Nias in other waves have it? This pins down that
* Paper 1's Nias 2005 rows come from the same special survey.
* Output: 2. log/diag_nias_health2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_nias_health2005.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
gen str4 kab = substr(id_parent_2003,1,4)
gen byte nias = inlist(kab,"1204","1214","1224","1225","1275")

* find contemporaneous health / service variable names present
di as text "==== candidate health / service vars present ===="
foreach v in n_puskesmas puskesmas n_health health_centers n_faskes n_pustu ///
             n_schl_prm n_puskesmas_pembantu any_hh_elec rd_asph internet {
    capture confirm variable `v'
    if !_rc di as text "   present: `v'"
}

* completeness by wave: Nias vs non-Nias, for health + a non-health benchmark
foreach v in n_puskesmas n_schl_prm any_hh_elec conflict_intergroup {
    capture confirm variable `v'
    if !_rc {
        di as text ""
        di as text "==== `v': non-missing count by wave x Nias ===="
        table year_podes nias, statistic(count `v') nototals
    }
}

* explicit 2005-only contrast
di as text ""
di as text "==== 2005 wave: non-missing share, Nias vs non-Nias ===="
capture confirm variable n_puskesmas
if !_rc {
    gen byte hashealth = !missing(n_puskesmas)
    di as text "  n_puskesmas non-missing in 2005, by Nias:"
    tab nias hashealth if year_podes==2005, row
}

di as text ""
di as text "==== DONE ===="
log close
