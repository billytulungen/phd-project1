* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_robust_extra_absorbing_nb2005.do
* Regenerates THREE robustness tables that were stuck on a stale single-lag
* spec (N=214,965, beta~-0.005 n.s.) predating the windowed absorbing design.
* All checks below use the SAME absorbing D_treat (windowed first exposure)
* as the paper's headline estimate (conflict_any -0.0266***, N=246,726).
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
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robust_extra_absorbing_nb2005.log", replace text

di as text "==== Extra robustness, ABSORBING D_treat (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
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
