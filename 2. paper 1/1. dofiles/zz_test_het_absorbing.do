********************************************************************************
* zz_test_het_absorbing.do
* TEST: does an ABSORBING D_treat x moderator spec reproduce the paper's
* tab_mechanism_het (xPolice -0.006*, xRoad +0.007*, xDist -0.005, N~214,965)?
* Diagnostic to determine whether tab_mechanism_het is a stale-do-file issue.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_test_het_absorbing.log", replace text

* full control set (incl L_mblphn, as paper N=214,965 suggests)
global ctrl "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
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

foreach v in L_police L_rd_asph L_dist_district_cap {
    quietly summarize `v'
    gen z_`v' = (`v' - r(mean)) / r(sd)
}

di as text "==== ABSORBING D_treat x z_L_police ===="
reghdfe conflict_any c.D_treat##c.z_L_police $ctrl, absorb(village_code wave_num) vce(cluster village_code)
di as text "  main D_treat=" %8.4f _b[D_treat] "  interact=" %8.4f _b[c.D_treat#c.z_L_police] " SE=" %7.4f _se[c.D_treat#c.z_L_police] " t=" %5.2f _b[c.D_treat#c.z_L_police]/_se[c.D_treat#c.z_L_police] " N=" e(N)

di as text "==== ABSORBING D_treat x z_L_rd_asph ===="
reghdfe conflict_any c.D_treat##c.z_L_rd_asph $ctrl, absorb(village_code wave_num) vce(cluster village_code)
di as text "  main D_treat=" %8.4f _b[D_treat] "  interact=" %8.4f _b[c.D_treat#c.z_L_rd_asph] " SE=" %7.4f _se[c.D_treat#c.z_L_rd_asph] " t=" %5.2f _b[c.D_treat#c.z_L_rd_asph]/_se[c.D_treat#c.z_L_rd_asph] " N=" e(N)

di as text "==== ABSORBING D_treat x z_L_dist_district_cap ===="
reghdfe conflict_any c.D_treat##c.z_L_dist_district_cap $ctrl, absorb(village_code wave_num) vce(cluster village_code)
di as text "  main D_treat=" %8.4f _b[D_treat] "  interact=" %8.4f _b[c.D_treat#c.z_L_dist_district_cap] " SE=" %7.4f _se[c.D_treat#c.z_L_dist_district_cap] " t=" %5.2f _b[c.D_treat#c.z_L_dist_district_cap]/_se[c.D_treat#c.z_L_dist_district_cap] " N=" e(N)

log close
