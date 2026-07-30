********************************************************************************
* diag_cleanctrl_impact.do
* Multiple controls (pop, n_hh, n_puskesmas, n_schl_prm) are all-zero in later
* PODES waves. Test whether the CONTROLLED headline estimate is robust to using
* ONLY the clean controls (internet, police, dist_district_cap, any_hh_elec,
* rd_asph) vs the full corrupted set vs no controls. Absorbing windowed spec.
* Output: 2. log/diag_cleanctrl_impact.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_cleanctrl_impact.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

global ctrl_full  "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"
global ctrl_clean "L_any_hh_elec L_rd_asph L_internet L_police L_dist_district_cap"

di as text "==== D_treat under three control sets (windowed absorbing TWFE) ===="

reghdfe conflict_intergroup D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> NO controls:    b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

reghdfe conflict_intergroup D_treat $ctrl_full, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> FULL (corrupt): b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

reghdfe conflict_intergroup D_treat $ctrl_clean, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> CLEAN only:     b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

* also: warga outcome (co-primary)
di as text ""
di as text "==== warga co-primary, same comparison ===="
capture confirm variable conflict_warga
if !_rc {
    reghdfe conflict_warga D_treat, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  >>> warga NO ctrl:  b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat]
    reghdfe conflict_warga D_treat $ctrl_full, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  >>> warga FULL:     b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat]
    reghdfe conflict_warga D_treat $ctrl_clean, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  >>> warga CLEAN:    b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat]
}

di as text ""
di as text "==== DONE ===="
log close
