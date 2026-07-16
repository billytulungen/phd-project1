********************************************************************************
* diag_puskesmas_impact.do
* Quantify whether the corrupted L_n_puskesmas control (zero in 2011 & 2021
* waves, from the all-zero 2008/2018 contemporaneous) moves the headline
* estimate. Compare absorbing TWFE D_treat under: full ctrl_base / ctrl_base
* minus L_n_puskesmas / no controls. Windowed absorbing first exposure.
* Output: 2. log/diag_puskesmas_impact.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_puskesmas_impact.log", replace text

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

global ctrl_full "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"
global ctrl_nopusk "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_schl_prm L_dist_district_cap"

di as text ""
di as text "==== confirm L_n_puskesmas corruption in estimation sample ===="
tab wave_num if !missing(L_n_puskesmas), summarize(L_n_puskesmas) means

di as text ""
di as text "==== (1) NO controls ===="
reghdfe conflict_intergroup D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> D_treat (no ctrl):   b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

di as text ""
di as text "==== (2) FULL ctrl_base (INCLUDES corrupted L_n_puskesmas) ===="
reghdfe conflict_intergroup D_treat $ctrl_full, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> D_treat (full ctrl): b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

di as text ""
di as text "==== (3) ctrl_base MINUS L_n_puskesmas ===="
reghdfe conflict_intergroup D_treat $ctrl_nopusk, absorb(village_code wave_num) vce(cluster village_code)
di as text "  >>> D_treat (no pusk):   b=" %8.5f _b[D_treat] "  SE=" %7.5f _se[D_treat] "  N=" e(N)

di as text ""
di as text "==== DONE ===="
log close
