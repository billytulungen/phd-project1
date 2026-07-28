* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_doseresponse_nb2005.do
* MMI dose-response / alternative-threshold robustness (nb2005, windowed first
* exposure). Absorbing D_treat at MMI thresholds V(>=5), VI(>=6, main), VII(>=7).
* Expect monotone gradient |ATT(V)| < |ATT(VI)| < |ATT(VII)| = dose-response,
* strong causal evidence (effect scales with shaking intensity).
* reghdfe (fast) for both outcomes + csdid conflict_any (primary) per threshold.
* (Brace-free; preserve/restore per threshold.)
* Output: 2. log/08_doseresponse_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_doseresponse_nb2005.log", replace text

di as text "==== MMI dose-response (V/VI/VII), windowed first exposure ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

import delimited "3. temp/firstexp_thresholds_nb2005.csv", clear stringcols(1)
tempfile thr
save `thr'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `thr', keep(master match) nogenerate
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
quietly summarize conflict_any
local base_any = r(mean)
quietly summarize conflict_warga
local base_warga = r(mean)
di as text "  baseline means: any=" %6.4f `base_any' "  warga=" %6.4f `base_warga'

* =============== MMI >= V ===============
di as text " "
di as text "==== MMI >= V (weak) ===="
preserve
gen g_wave = g_wave5
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
count if g_wave > 2 & wave_num == 2
di as text "  ever-treated (in-sample): " r(N)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [any]   TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [warga] TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
restore

* =============== MMI >= VI (main) ===============
di as text " "
di as text "==== MMI >= VI (main) ===="
preserve
gen g_wave = g_wave6
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
count if g_wave > 2 & wave_num == 2
di as text "  ever-treated (in-sample): " r(N)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [any]   TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [warga] TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
restore

* =============== MMI >= VII (very strong) ===============
di as text " "
di as text "==== MMI >= VII (very strong) ===="
preserve
gen g_wave = g_wave7
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
count if g_wave > 2 & wave_num == 2
di as text "  ever-treated (in-sample): " r(N)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [any]   TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [warga] TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
restore

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
di as text " Dose-response check: |ATT| should rise V < VI < VII"
log close
