********************************************************************************
* 08_oster_absorbing_nb2005.do
* Oster (2019) coefficient-stability test — absorbing window-aligned first
* exposure LPM (nb2005). delta = selection on unobservables (rel. to observables)
* needed to null the effect; delta>1 => robust. Both outcomes. (Brace-free.)
* Output: 2. log/08_oster_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_oster_absorbing_nb2005.log", replace text

di as text "==== Oster (2019) delta - absorbing first exposure (windowed) ===="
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

* ================= conflict_any =================
di as text " "
di as text "==== conflict_any ===="
areg conflict_any D_treat $ctrl_base i.wave_num, absorb(village_code) cluster(village_code)
local rt_a = e(r2)
local rmax_a = min(1.3*`rt_a', 1)
di as text "  beta_tilde=" %8.4f _b[D_treat] "  R2_tilde=" %6.4f `rt_a' "  Rmax(1.3R)=" %6.4f `rmax_a'
psacalc delta D_treat, rmax(`rmax_a')
di as text "  >>> delta (Rmax=1.3R) = " %7.3f r(delta)
psacalc delta D_treat, rmax(1)
di as text "  >>> delta (Rmax=1.00) = " %7.3f r(delta)

* ================= conflict_warga =================
di as text " "
di as text "==== conflict_warga ===="
areg conflict_warga D_treat $ctrl_base i.wave_num, absorb(village_code) cluster(village_code)
local rt_w = e(r2)
local rmax_w = min(1.3*`rt_w', 1)
di as text "  beta_tilde=" %8.4f _b[D_treat] "  R2_tilde=" %6.4f `rt_w' "  Rmax(1.3R)=" %6.4f `rmax_w'
psacalc delta D_treat, rmax(`rmax_w')
di as text "  >>> delta (Rmax=1.3R) = " %7.3f r(delta)
psacalc delta D_treat, rmax(1)
di as text "  >>> delta (Rmax=1.00) = " %7.3f r(delta)

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
