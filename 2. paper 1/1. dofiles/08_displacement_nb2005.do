********************************************************************************
* 08_displacement_nb2005.do
* Referee concern M4: is the conflict decline just depopulation/out-migration?
* (A) Does absorbing exposure reduce population / households? (first stage)
* (B) Does the headline conflict result survive conditioning on contemporaneous
*     population and households (the mechanical displacement channel)?
* Absorbing windowed first-exposure design, headline controls. Log only.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_displacement_nb2005.log", replace text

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

* population variables
capture confirm variable pop
di as text "pop summary:"
summarize pop n_hh
gen lpop = ln(pop)
gen lnhh = ln(n_hh)

di as text _newline "==== (A) FIRST STAGE: does exposure move population/households? ===="
di as text "-- ln(pop), FE only --"
reghdfe lpop D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln(pop) D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
di as text "-- ln(pop), with controls --"
reghdfe lpop D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln(pop) D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
di as text "-- ln(households), FE only --"
reghdfe lnhh D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln(n_hh) D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text _newline "==== (B) HEADLINE robust to contemporaneous population? ===="
di as text "-- baseline (ref) --"
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
di as text "-- + contemporaneous ln(pop) and ln(hh) --"
reghdfe conflict_any D_treat c.lpop c.lnhh $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
di as text "  ln(pop) coef = " %8.4f _b[lpop] "  ln(hh) coef = " %8.4f _b[lnhh]

di as text _newline "==== (C) warga, same check ===="
reghdfe conflict_warga D_treat c.lpop c.lnhh $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  warga D_treat (+pop/hh) = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
