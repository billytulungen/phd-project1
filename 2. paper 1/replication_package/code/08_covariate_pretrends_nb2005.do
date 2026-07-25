********************************************************************************
* 08_covariate_pretrends_nb2005.do
* COVARIATE PRE-TRENDS: csdid event-study aggregates with each main covariate
* as the outcome (no controls, notyet). Object of interest = Pre_avg per
* covariate: treated and not-yet-treated villages were not on differential
* observable trajectories before first exposure. Post effects are allowed
* (earthquakes destroy infrastructure) and reported for transparency.
* (Brace-free.) Output: 2. log/08_covariate_pretrends_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "$root"
log using "2. log/08_covariate_pretrends_nb2005.log", replace text

di as text "==== Covariate pre-trends (csdid Pre_avg per covariate) ===="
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

gen double ln_pop  = ln(1 + pop)
gen double ln_hh   = ln(1 + n_hh)

di as text " "
di as text "==== ln_pop ===="
csdid ln_pop, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT ln_pop:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== ln_hh ===="
csdid ln_hh, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT ln_hh:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== any_hh_elec ===="
csdid any_hh_elec, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT any_hh_elec:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== rd_asph ===="
csdid rd_asph, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT rd_asph:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== internet ===="
csdid internet, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT internet:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== police ===="
csdid police, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT police:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== n_puskesmas ===="
csdid n_puskesmas, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT n_puskesmas:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== n_schl_prm ===="
csdid n_schl_prm, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat event
matrix EV = r(table)
di as text "  RESULT n_schl_prm:  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]

di as text " "
di as text "==== DONE ===="
log close
