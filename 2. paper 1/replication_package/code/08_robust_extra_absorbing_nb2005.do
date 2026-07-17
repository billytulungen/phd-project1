********************************************************************************
* 08_robust_extra_absorbing_nb2005.do
* Regenerates THREE robustness tables that were stuck on a stale single-lag
* spec (N=214,965, beta~-0.005 n.s.) predating the windowed absorbing design.
* All checks below use the SAME absorbing D_treat (windowed first exposure)
* on the native panel (a robustness variant; the paper's headline -0.0194 is from the canonical p2005 battery, code/12_reanchor2005/12e_battery_p2005.do)
*   (A) Clustering: village / kabupaten / province, both outcomes
*   (B) Outcome comparability: conflict_any vs conflict_warga, side by side
*   (C) Province x Wave FE
*   (D) Balanced panel (7 waves)
*   (E) Forward-lag placebo (no-anticipation): D_treat led one wave
* (Brace-free.) Output: 2. log/08_robust_extra_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "$root"
log using "2. log/08_robust_extra_absorbing_nb2005.log", replace text

di as text "==== Extra robustness, ABSORBING D_treat (windowed) ===="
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
gen prov = real(substr(id_parent_2003,1,2))
gen kab  = real(substr(id_parent_2003,1,4))

* ================= (A) Clustering =================
di as text " "
di as text "==== (A) Clustering: conflict_any ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  cluster(village):   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
di as text "  cluster(kabupaten): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
di as text "  cluster(province):  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== (A) Clustering: conflict_warga ===="
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  cluster(village):   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
di as text "  cluster(kabupaten): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
di as text "  cluster(province):  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

* ================= (C) Province x Wave FE =================
di as text " "
di as text "==== (C) Province x Wave FE (conflict_any) ===="
egen prov_wave = group(prov wave_num)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code prov_wave) vce(cluster village_code)
di as text "  province x wave FE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ================= (D) Balanced panel (7 waves) =================
di as text " "
di as text "==== (D) Balanced panel (conflict_any) ===="
bysort village_code: gen _nw = _N
quietly count if _nw != 7
di as text "  obs dropped for balance: " r(N)
preserve
drop if _nw != 7
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  balanced (7 waves): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
restore
drop _nw

* ================= (E) Forward-lag placebo (no anticipation) =================
di as text " "
di as text "==== (E) Forward-lag placebo (conflict_any) ===="
* F1_D_treat = 1 if the village will be absorbing-treated NEXT wave (not yet this wave)
gen byte F1_D_treat = (wave_num == g_wave - 1) & g_wave > 0
quietly count if F1_D_treat == 1
di as text "  F1_D_treat==1 obs: " r(N)
reghdfe conflict_any D_treat F1_D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat:    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
di as text "  F1_D_treat: b=" %8.4f _b[F1_D_treat] "  SE=" %7.4f _se[F1_D_treat] "  t=" %6.2f _b[F1_D_treat]/_se[F1_D_treat]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
