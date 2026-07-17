********************************************************************************
* 08_nonlinear_clogit_nb2005.do
* NONLINEAR ROBUSTNESS for the rare binary outcome (project protocol):
* conditional (fixed-effects) logit on the absorbing windowed first-exposure
* design, both outcomes, with and without baseline controls. Villages with no
* outcome variation drop out (incidental-parameters-free). Odds ratios +
* average marginal-effect benchmark vs the LPM coefficient.
* (Brace-free.) Output: 2. log/08_nonlinear_clogit_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_nonlinear_clogit_nb2005.log", replace text

di as text "==== Conditional logit robustness, windowed absorbing exposure ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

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

* LPM benchmark on identical sample definition
di as text " "
di as text "==== LPM benchmark (reghdfe, no controls) ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT LPM any:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
reghdfe conflict_warga D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT LPM warga: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)

di as text " "
di as text "==== clogit conflict_any (no controls) ===="
clogit conflict_any D_treat i.wave_num, group(village_code) vce(cluster village_code)
di as text "  RESULT clogit any: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  z=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  OR=" %6.3f exp(_b[D_treat])

di as text " "
di as text "==== clogit conflict_any (with baseline controls) ===="
clogit conflict_any D_treat $ctrl_base i.wave_num, group(village_code) vce(cluster village_code)
di as text "  RESULT clogit any ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  z=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  OR=" %6.3f exp(_b[D_treat])

di as text " "
di as text "==== clogit conflict_warga (no controls) ===="
clogit conflict_warga D_treat i.wave_num, group(village_code) vce(cluster village_code)
di as text "  RESULT clogit warga: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  z=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  OR=" %6.3f exp(_b[D_treat])

di as text " "
di as text "==== clogit conflict_warga (with baseline controls) ===="
clogit conflict_warga D_treat $ctrl_base i.wave_num, group(village_code) vce(cluster village_code)
di as text "  RESULT clogit warga ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  z=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  OR=" %6.3f exp(_b[D_treat])

di as text " "
di as text "==== xtpoisson FE (count-model check, conflict_any) ===="
xtset village_code wave_num
xtpoisson conflict_any D_treat i.wave_num, fe vce(robust)
di as text "  RESULT xtpoisson any: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  z=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  IRR=" %6.3f exp(_b[D_treat])

di as text " "
di as text "==== DONE ===="
log close
