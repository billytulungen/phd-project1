********************************************************************************
* diag_csdid_ctrlsets.do
* Verify CS(2021) doubly-robust ATT is invariant to the covariate set.
* Same setup as 08_analysis_csdid_nb2005.do. Three sets x two outcomes:
*   full  = current 7 covariates
*   parsi = drop pre-trending n_schl_prm + dist_district_cap
*   none  = no covariates
* Output: 2. log/diag_csdid_ctrlsets.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_csdid_ctrlsets.log", replace text

di as text "==== CS CTRL-SET INVARIANCE — $S_DATE $S_TIME ===="

global ctrl_full  "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
global ctrl_parsi "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail"
global ctrl_none  ""

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "════════════════ OUTCOME = `y' ════════════════"
    foreach s in full parsi none {
        di as text ""
        di as text "---- covariate set: `s' ----"
        capture noisily csdid `y' ${ctrl_`s'}, ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
        if _rc {
            di as error "  csdid `y' set=`s' FAILED rc=" _rc
            continue
        }
        capture noisily csdid_estat simple
    }
}

di as text ""
di as text "==== DONE $S_DATE $S_TIME ===="
log close
