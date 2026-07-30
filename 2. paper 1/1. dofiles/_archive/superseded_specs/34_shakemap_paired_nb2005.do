********************************************************************************
* 34_shakemap_paired_nb2005.do
* Paired ShakeMap-MMI column for the PGA robustness table: the IDENTICAL four
* specifications as 33_pga_windowed_robust_nb2005.do, but using the ShakeMap-MMI
* windowed first-exposure (firstexp_windowed_nb2005.dta), on the same panel, so
* the two columns are exactly comparable.
* Output: 2. log/34_shakemap_paired_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/34_shakemap_paired_nb2005.log", replace text

di as text "==== ShakeMap-MMI paired column — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen byte D_treat = (wave_num >= g_wave & g_wave >= 2)
count if g_wave >= 3 & wave_num == 2
di as text "  estimable ever-treated (ShakeMap MMI>=VI, windowed): " r(N)

reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT any_nc: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT any_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT warga_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple

di as text "34_shakemap_paired_nb2005.do DONE $S_DATE $S_TIME"
log close
