********************************************************************************
* 08_oster_absorbing_nb2005.do
* Oster (2019) coefficient-stability / selection-on-unobservables test for the
* absorbing window-aligned first-exposure LPM (nb2005). Reports delta = degree of
* selection on unobservables (relative to observables) needed to drive the
* treatment effect to zero. delta > 1 => robust.
* Applied to the TWFE-LPM with absorbing D_treat (village FE absorbed, year FE +
* lagged controls as observables). Both outcomes.
* Output: 2. log/08_oster_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_oster_absorbing_nb2005.log", replace text

di as text "========================================================"
di as text " Oster (2019) delta — absorbing first exposure (windowed)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture which psacalc
if _rc { di as error "psacalc not installed"; exit 111 }
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc { di as error "Run 08_build_firstexp_windowed_nb2005.do first."; exit 601 }

global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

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

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "==== Oster — outcome = `y' ===="

    * Controlled model: village FE absorbed; year FE + lagged controls as observables
    areg `y' D_treat $ctrl_base i.wave_num, absorb(village_code) cluster(village_code)
    local btilde = _b[D_treat]
    local rtilde = e(r2)
    local rmax13 = min(1.3*`rtilde', 1)
    di as text "  beta_tilde = " %8.4f `btilde' "   R2_tilde = " %6.4f `rtilde' "   Rmax(1.3R) = " %6.4f `rmax13'

    psacalc delta D_treat, rmax(`rmax13')
    di as text "  >>> Oster delta (Rmax=1.3R) = " %7.3f r(delta)

    psacalc delta D_treat, rmax(1)
    di as text "  >>> Oster delta (Rmax=1.00) = " %7.3f r(delta)
}

di as text ""
di as text "========================================================"
di as text " INTERPRETATION: delta>1 => selection on unobservables would have to"
di as text "   exceed selection on observables to null the effect (robust)."
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
