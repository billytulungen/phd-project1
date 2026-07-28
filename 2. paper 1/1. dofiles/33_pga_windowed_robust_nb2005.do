* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 33_pga_windowed_robust_nb2005.do
* Measurement robustness (referee 11 / CLAUDE.md): re-estimate the main design
* using PGA-derived MMI (Wald 1999) instead of ShakeMap MMI, with the SAME
* window-aligned first-exposure timing as the main treatment (mirrors
* 08_build_firstexp_windowed_nb2005.do exactly, swapping mmi_mean_event ->
* pga_mmi_event). This avoids the calendar-year timing artifact that contaminated
* the earlier annual-binned PGA attempt. PGA raster units fixed 2026-07-14
* (04a_pga_spatial_join.py log-raster ln(g) path).
* Input:  4. cleandata/pga_event_raw.csv, 4. cleandata/podes_mmi_native_b2005.dta
* Output: 2. log/33_pga_windowed_robust_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/33_pga_windowed_robust_nb2005.log", replace text

di as text "==== PGA-derived MMI robustness, window-aligned — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

* ── First PGA-MMI>=VI event date per village-parent (windowed, mirrors MMI) ────
import delimited "4. cleandata/pga_event_raw.csv", clear varnames(1) stringcols(1)
destring pga_mmi_event, replace force
di as text "Event rows loaded: " _N
keep if pga_mmi_event >= 6
di as text "Rows with PGA-MMI>=VI: " _N
gen ev = date(event_date, "YMD")
format ev %td
collapse (min) first_event = ev, by(id_parent_2003)
format first_event %td
di as text "Village-parents with >=1 PGA-MMI>=VI event: " _N

gen coh_year = .
replace coh_year = 2005 if first_event <= mdy(5,1,2005)
replace coh_year = 2008 if missing(coh_year) & first_event <= mdy(5,1,2008)
replace coh_year = 2011 if missing(coh_year) & first_event <= mdy(5,1,2011)
replace coh_year = 2014 if missing(coh_year) & first_event <= mdy(5,1,2014)
replace coh_year = 2018 if missing(coh_year) & first_event <= mdy(5,1,2018)
replace coh_year = 2021 if missing(coh_year) & first_event <= mdy(5,1,2021)
replace coh_year = 2024 if missing(coh_year) & first_event <= mdy(5,1,2024)
gen g_wave = .
replace g_wave = 2 if coh_year == 2005
replace g_wave = 3 if coh_year == 2008
replace g_wave = 4 if coh_year == 2011
replace g_wave = 5 if coh_year == 2014
replace g_wave = 6 if coh_year == 2018
replace g_wave = 7 if coh_year == 2021
replace g_wave = 8 if coh_year == 2024
keep id_parent_2003 g_wave
tempfile pga
save `pga'

* ── Merge to panel, absorbing D_treat ─────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `pga', keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if inlist(g_wave,1)
gen byte D_treat = (wave_num >= g_wave & g_wave >= 2)
count if g_wave >= 3 & wave_num == 2
di as text "  estimable ever-treated (PGA-MMI>=VI, windowed): " r(N)

di as text ""
di as text "==== (A) absorbing TWFE (no controls, matches headline no-controls) ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT any_nc: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (B) absorbing TWFE with controls ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT any_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT warga_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (C) CS(2021) csdid conflict_any ===="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple

* ── ShakeMap-MMI comparison column, COMPUTED on the identical sample ──────────
* Previously this was a hardcoded di string citing pre-data-layer-fix numbers,
* so the left column of tab_pga_robust could not be reproduced from any log.
* Now both columns of the table come from this one run.
di as text ""
di as text "==== (D) ShakeMap-MMI comparison column (same panel, same specs) ===="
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
drop if inlist(g_wave,1)
gen byte D_treat = (wave_num >= g_wave & g_wave >= 2)
count if g_wave >= 3 & wave_num == 2
di as text "  estimable ever-treated (ShakeMap MMI>=VI, windowed): " r(N)

reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT sm_any_nc: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT sm_any_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT sm_warga_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple

di as text "33_pga_windowed_robust_nb2005.do DONE $S_DATE $S_TIME"
log close
