********************************************************************************
* 30_region_trends_clean_nb2005.do
* Clean region-trends robustness for the MAIN (unconditioned) absorbing effect,
* replacing the hazard-decomposition-based region check. No conditioning on any
* realized outcome: just the full first-exposure absorbing effect with village+wave
* FE, then adding province x wave FE (each province its own conflict trend).
* Output: 2. log/30_region_trends_clean_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/30_region_trends_clean_nb2005.log", replace text

di as text "==== Clean region-trends robustness (unconditioned) — $S_DATE $S_TIME ===="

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
gen str2 provg = substr(id_parent_2003, 1, 2)
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)
egen prov_wave = group(provg wave_num)

di as text ""
di as text "==== (0) full absorbing effect, village + wave FE ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT base: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (1) + province x wave FE (region-specific trends) ===="
reghdfe conflict_any D_treat, absorb(village_code prov_wave) vce(cluster village_code)
di as text "  RESULT provwave: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (2) + province x wave FE, kabupaten-clustered ===="
reghdfe conflict_any D_treat, absorb(village_code prov_wave) vce(cluster kab_id)
di as text "  RESULT provwave_kab: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text ""
di as text "==== (3) definition-stable warga, + province x wave FE ===="
reghdfe conflict_warga D_treat, absorb(village_code prov_wave) vce(cluster village_code)
di as text "  RESULT provwave_warga: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

di as text "30_region_trends_clean_nb2005.do DONE $S_DATE $S_TIME"
log close
