********************************************************************************
* 08_spatialclustering_absorbing_nb2005.do
* Spatial-inference robustness for the absorbing window-aligned first-exposure
* LPM (nb2005): re-cluster SEs at higher administrative levels (kabupaten,
* province) to absorb spatial error correlation within those units. Feasible
* substitute for full-panel Conley (acreg spatial is O(N^2), infeasible on 274k
* obs — see 08_conley_absorbing_nb2005.do). Both outcomes. (Brace-free.)
* Output: 2. log/08_spatialclustering_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_spatialclustering_absorbing_nb2005.log", replace text

di as text "==== Spatial-inference robustness: higher-level clustering ===="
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

* administrative spatial units from BPS 10-digit id (PP KK CCC VVV)
gen prov = real(substr(id_parent_2003,1,2))
gen kab  = real(substr(id_parent_2003,1,4))
di as text "N provinces: "
quietly levelsof prov, local(pl)
di as text "  " `: word count `pl''
di as text "N kabupaten: "
quietly levelsof kab, local(kl)
di as text "  " `: word count `kl''

* ---------- conflict_any ----------
di as text " "
di as text "==== conflict_any ===="
quietly reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  cluster(village):   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
quietly reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
di as text "  cluster(kabupaten): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
quietly reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
di as text "  cluster(province):  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

* ---------- conflict_warga ----------
di as text " "
di as text "==== conflict_warga ===="
quietly reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  cluster(village):   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
quietly reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
di as text "  cluster(kabupaten): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
quietly reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
di as text "  cluster(province):  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
