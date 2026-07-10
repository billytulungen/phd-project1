********************************************************************************
* 08_monitoring_check_nb2005.do
* Referee (round 4, F3): the paper invokes a post-disaster surge in monitoring /
* state presence (S rises), but measures only C/M (signal falls). Do the PODES
* state-presence / public-service proxies actually RISE after absorbing exposure?
* If yes -> direct S evidence to add. If no -> downgrade the monitoring claim.
* Absorbing TWFE. Log only.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_monitoring_check_nb2005.log", replace text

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

di as text "=== State-presence / public-service proxies as OUTCOME of D_treat (absorbing) ==="
foreach y in police n_puskesmas n_schl_prm any_hh_elec {
    capture confirm variable `y'
    if _rc==0 {
        quietly summarize `y'
        local bm = r(mean)
        quietly reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        di as text "  `y': b=" %9.5f _b[D_treat] "  SE=" %8.5f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  base=" %8.4f `bm' "  N=" %9.0fc e(N)
    }
    else di as text "  `y' NOT PRESENT"
}

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
