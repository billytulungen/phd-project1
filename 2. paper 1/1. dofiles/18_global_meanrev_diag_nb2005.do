********************************************************************************
* 18_global_meanrev_diag_nb2005.do
* Proactive mean-reversion diagnostic for the GLOBAL absorbing design (the local
* design shares a pre-period-level imbalance; a referee will ask whether the
* global result does too). Tests whether the absorbing composite effect survives
* (i) controlling for lagged conflict, (ii) letting 2005-baseline-conflict
* villages follow their own wave trends, and (iii) restricting to villages with
* NO pre-treatment conflict (where reversion cannot operate). If D_treat survives
* (i)-(ii) and the not-yet-treated-only estimate stays clean, the global design is
* not a reversion artifact.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, firstexp_windowed_nb2005.dta
* Output: 2. log/18_global_meanrev_diag_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/18_global_meanrev_diag_nb2005.log", replace text

di as text "==== Global mean-reversion diagnostic — $S_DATE $S_TIME ===="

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
xtset village_code wave_num

* baseline (2005 wave) conflict per village
bysort village_code (wave_num): gen base_conf = conflict_any[1]
* ever any pre-treatment conflict (before g_wave)
gen byte preflag = conflict_any if (g_wave==0 | wave_num < g_wave)
bysort village_code: egen ever_pre = max(preflag)
replace ever_pre = 0 if missing(ever_pre)

di as text ""
di as text "==== (0) baseline absorbing (no controls) ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT base: D=" %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))

di as text ""
di as text "==== (1) + lagged conflict control (reversion-robust) ===="
reghdfe conflict_any D_treat L.conflict_any, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT lagY: D=" %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) "  Lcoef=" %6.4f _b[L.conflict_any]

di as text ""
di as text "==== (2) + baseline-conflict x wave (own trends by 2005 conflict) ===="
reghdfe conflict_any D_treat i.base_conf#i.wave_num, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT baseXwave: D=" %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))

di as text ""
di as text "==== (3) villages with NO pre-treatment conflict (reversion cannot operate) ===="
count if ever_pre==0
di as text "  never-pre-conflict village-waves = " r(N)
reghdfe conflict_any D_treat if ever_pre==0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT no_preconflict: D=" %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (4) villages WITH pre-treatment conflict (reversion can operate) ===="
reghdfe conflict_any D_treat if ever_pre==1, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT with_preconflict: D=" %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
di as text "18_global_meanrev_diag_nb2005.do DONE $S_DATE $S_TIME"
log close
