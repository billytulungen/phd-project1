* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_sutva_estimate_nb2005.do
* SUTVA / spatial-spillover test for absorbing windowed first exposure (nb2005).
* Part 1: spatial-lag of treatment (neighbours' treated share) — is the DIRECT
*         effect (D_treat) stable, and is the spillover (sl) non-trivial?
* Part 2: DONUT — drop never-treated controls with a treated neighbour (contaminated)
*         and re-estimate. If the effect holds, SUTVA violation is not driving it.
* Both outcomes; radii 10/25/50 km. (Brace-free.)
* Output: 2. log/08_sutva_estimate_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_sutva_estimate_nb2005.log", replace text

di as text "==== SUTVA spillover test (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
* [2026-07-28 fix] $ctrl_base holds LEVEL baseline covariates for csdid.
* Those are time-invariant, so inside reghdfe with absorb(village_code ...)
* they are collinear with the village FE and are SILENTLY DROPPED -- a
* "Controls: Yes" table row would then be false. reghdfe must use the
* baseline x wave interactions instead.
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"


* spatial objects
import delimited "3. temp/sutva_spatial_nb2005.csv", clear
tempfile sp
save `sp'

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
merge m:1 village_code wave_num using `sp', keep(master match) nogenerate

* ================= Part 1: spatial-lag of treatment =================
di as text " "
di as text "==== Part 1: spillover (spatial lag), conflict_any ===="
di as text "  baseline (no spillover):"
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
di as text "  + spillover 25km:"
reghdfe conflict_any D_treat sl_r25 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  | sl_r25 b=" %8.4f _b[sl_r25] "  SE=" %7.4f _se[sl_r25]
di as text "  + spillover 50km:"
reghdfe conflict_any D_treat sl_r50 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  | sl_r50 b=" %8.4f _b[sl_r50] "  SE=" %7.4f _se[sl_r50]
di as text "  + spillover 10km:"
reghdfe conflict_any D_treat sl_r10 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  | sl_r10 b=" %8.4f _b[sl_r10] "  SE=" %7.4f _se[sl_r10]

di as text " "
di as text "==== Part 1: spillover (spatial lag), conflict_warga ===="
di as text "  baseline:"
reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
di as text "  + spillover 25km:"
reghdfe conflict_warga D_treat sl_r25 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  | sl_r25 b=" %8.4f _b[sl_r25] "  SE=" %7.4f _se[sl_r25]
di as text "  + spillover 50km:"
reghdfe conflict_warga D_treat sl_r50 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  | sl_r50 b=" %8.4f _b[sl_r50] "  SE=" %7.4f _se[sl_r50]

* ================= Part 2: DONUT (drop contaminated never-treated) =================
di as text " "
di as text "==== Part 2: DONUT — reghdfe D_treat after dropping contaminated never-treated ===="
di as text "  [conflict_any] full sample D_treat (ref) = -0.0266"

preserve
drop if donut_r25 == 1
di as text "  donut 25km: N=" _N
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    [any]   D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    [warga] D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
restore

preserve
drop if donut_r50 == 1
di as text "  donut 50km: N=" _N
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    [any]   D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di as text "    [warga] D_treat b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
restore

* ---- DONUT csdid (primary estimator) for conflict_any at 25km ----
di as text " "
di as text "==== Part 2b: DONUT csdid conflict_any (25km) ===="
drop if donut_r25 == 1
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
