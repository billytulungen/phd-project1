********************************************************************************
* 08_altmmi_ctrl_nb2005.do
* ALTERNATIVE MMI EXPOSURE CONSTRUCTIONS — WITH CONTROLS (apples-to-apples
* with the headline csdid spec in 08_analysis_csdid_nb2005.do).
* Identical to 08_altmmi_nb2005.do except every reghdfe and csdid call adds
* $ctrl_base (9 lagged covariates). Constructions:
*   mean  = area-weighted pixel mean (reproduces main construction)
*   max   = pixel max within boundary
*   med   = pixel median within boundary
*   cent  = raster value at village representative point
* Plus: drop the largest 5% of villages by polygon area.
* TWFE + csdid ATT + Pre_avg per construction.
* (Brace-free where possible.) Output: 2. log/08_altmmi_ctrl_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_altmmi_ctrl_nb2005.log", replace text

di as text "==== Alternative MMI constructions — WITH CONTROLS ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

import delimited "3. temp/firstexp_altmmi_nb2005.csv", clear stringcols(1)
tempfile alt
save `alt'
import delimited "3. temp/village_area_2003.csv", clear stringcols(1)
tempfile area
save `area'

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
merge m:1 id_parent_2003 using `alt', keep(master match) nogenerate
merge m:1 id_parent_2003 using `area', keep(master match) nogenerate
replace g_wave_mean = 0 if missing(g_wave_mean)
replace g_wave_max  = 0 if missing(g_wave_max)
replace g_wave_med  = 0 if missing(g_wave_med)
replace g_wave_cent = 0 if missing(g_wave_cent)

* sanity: mean-based rebuild should match production cohorts
count if g_wave != g_wave_mean & g_wave > 2 & g_wave_mean > 2
di as text "  SANITY estimable-cohort mismatch (prod vs rebuilt mean): " r(N)

* ============ (1) mean rebuild ============
di as text " "
di as text "==== construction: MEAN (rebuild) + controls ===="
preserve
drop if g_wave_mean == 2
gen byte D_treat = (wave_num >= g_wave_mean & g_wave_mean > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT mean TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_mean) method(dripw) notyet
csdid_estat simple
di as text "  RESULT mean csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  mean+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (2) max ============
di as text " "
di as text "==== construction: MAX + controls ===="
preserve
drop if g_wave_max == 2
gen byte D_treat = (wave_num >= g_wave_max & g_wave_max > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT max TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_max) method(dripw) notyet
csdid_estat simple
di as text "  RESULT max csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  max+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (3) median ============
di as text " "
di as text "==== construction: MEDIAN + controls ===="
preserve
drop if g_wave_med == 2
gen byte D_treat = (wave_num >= g_wave_med & g_wave_med > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT med TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_med) method(dripw) notyet
csdid_estat simple
di as text "  RESULT med csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  med+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (4) centroid ============
di as text " "
di as text "==== construction: CENTROID + controls ===="
preserve
drop if g_wave_cent == 2
gen byte D_treat = (wave_num >= g_wave_cent & g_wave_cent > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT cent TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_cent) method(dripw) notyet
csdid_estat simple
di as text "  RESULT cent csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  cent+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (5) drop largest 5% villages (main cohorts) ============
di as text " "
di as text "==== drop largest 5% villages by area (main mean construction) + controls ===="
quietly summarize area_km2 if wave_num == 6, detail
local p95 = r(p95)
di as text "  area p95 (km2): " %8.1f `p95'
preserve
drop if g_wave == 2
drop if area_km2 > `p95' & !missing(area_km2)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT droplarge TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
di as text "  RESULT droplarge csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  droplarge+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (6) headline reference: production cohorts + controls ============
* (replicates 08_analysis_csdid_nb2005.do conflict_any run for in-log comparison)
di as text " "
di as text "==== reference: PRODUCTION g_wave + controls (headline benchmark) ===="
preserve
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT prod TWFE+ctrl: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
di as text "  RESULT prod csdid+ctrl ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  prod+ctrl Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

di as text " "
di as text "==== DONE ===="
log close
