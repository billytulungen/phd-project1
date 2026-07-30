********************************************************************************
* 09_mech_displacement_nb2005.do
* Cleaner PODES mechanism: DISPLACEMENT / population. Composite mech_ indices are
* standardized z-scores with extreme outliers (max ~38 SD) -> unstable; use the
* concrete raw variables instead. Test: does the earthquake reduce village
* population / households (out-migration -> fewer people -> less inter-group
* contact -> less conflict)? Built from raw pop, n_hh (all 7 waves).
* Absorbing windowed first exposure, NO controls; reghdfe + csdid + pre-trends.
* (Brace-free.) Output: 2. log/09_mech_displacement_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_mech_displacement_nb2005.log", replace text

di as text "==== Displacement mechanism (population), windowed first exposure ===="
di as text " Date: $S_DATE $S_TIME"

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

* concrete displacement outcomes from raw vars (all waves)
gen double lnpop = ln(pop) if pop > 0
gen double lnhh  = ln(n_hh) if n_hh > 0
gen double hhsize = pop/n_hh if n_hh > 0 & pop > 0
di as text "  N: " _N

di as text " "
di as text "==== First-stage TWFE (expect NEGATIVE if displacement) ===="
reghdfe lnpop D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln(pop):    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe lnhh D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln(n_hh):   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe hhsize D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  hh_size:    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== csdid ln(pop) — staggered + pre-trends ===="
set seed 42
capture noisily csdid lnpop, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid ln(n_hh) — staggered + pre-trends ===="
set seed 42
capture noisily csdid lnhh, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
