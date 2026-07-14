********************************************************************************
* 28_timing_clean_nb2005.do
* Referee Priority 1: re-estimate on CLEAN-POST cohorts only. A village first-treated
* by an earthquake that falls INSIDE its onset wave's 12-month outcome window has a
* partial-exposure t=0 (the timing audit, 13d_timing_audit.py, flags these). We drop
* villages first-treated by a partial-exposure event and re-estimate the absorbing
* effect on the clean-post cohorts, and separately drop only the 2005-wave
* Aceh/Nias mega-events. If the effect holds, timing misalignment is not driving it.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta,
*         3. temp/event_assignment_nb2005.csv, 3. temp/partial_events.csv
* Output: 2. log/28_timing_clean_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/28_timing_clean_nb2005.log", replace text

di as text "==== Clean-post timing robustness — $S_DATE $S_TIME ===="

* partial-exposure event ids
import delimited "3. temp/partial_events.csv", varnames(1) stringcols(1) clear
capture confirm variable event_id
if _rc rename v1 event_id
gen byte partial_ev = 1
tempfile partial
save `partial'

* village -> first event
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 first_event_id
rename first_event_id event_id
merge m:1 event_id using `partial', keep(master match) nogenerate
replace partial_ev = 0 if missing(partial_ev)
* Aceh/Nias 2005-wave mega-events (the two biggest partial events)
gen byte aceh_nias = inlist(event_id, "official20050328160936530_34", "official20041226005853450_12", ///
    "official20050328160936830_30", "official20041226005853450_10")
* match by prefix to be safe
gen byte mega2005 = (strpos(event_id, "official200503281609") > 0) | (strpos(event_id, "official200412260058") > 0)
keep id_parent_2003 partial_ev mega2005
tempfile vev
save `vev'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge m:1 id_parent_2003 using `vev', keep(master match) nogenerate
replace partial_ev = 0 if missing(partial_ev)
replace mega2005 = 0 if missing(mega2005)

di as text ""
di as text "==== (0) FULL sample benchmark ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT full: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (1) DROP 2005-wave Aceh/Nias mega-events (the bulk of partial exposure) ===="
count if mega2005==1 & D_treat==1 & wave_num<g_wave+1
reghdfe conflict_any D_treat if mega2005==0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT drop_mega2005: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (2) CLEAN-POST cohorts only (drop ALL partial-exposure first-treated villages) ===="
count if partial_ev==1
di as text "  partial-exposure village-waves dropped = " r(N)
reghdfe conflict_any D_treat if partial_ev==0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT clean_post: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (3) definition-stable warga, clean-post only ===="
reghdfe conflict_warga D_treat if partial_ev==0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT clean_post_warga: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text "28_timing_clean_nb2005.do DONE $S_DATE $S_TIME"
log close
