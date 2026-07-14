********************************************************************************
* 29_hazard_frozen_nb2005.do
* Referee Priority 4: the Table 8 hazard decomposition conditions on the ONE-PERIOD
* lag of conflict (L.conflict_any) and on cumulative prior conflict, both of which
* are POST-treatment for waves more than one after first exposure -> dynamic
* selection. Here we re-do the onset/recurrence split conditioning ONLY on conflict
* history FROZEN strictly before first exposure (waves < g_wave). Controls enter
* both regressions; only the treated cohort is split by its pre-exposure history.
* If the pattern holds (onset ~ null among never-pre-conflict treated; decline
* concentrated among pre-conflict treated), the recurrence reading survives the
* referee's dynamic-selection concern.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta,
*         3. temp/event_assignment_nb2005.csv
* Output: 2. log/29_hazard_frozen_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/29_hazard_frozen_nb2005.log", replace text

di as text "==== Frozen-pre-exposure hazard decomposition — $S_DATE $S_TIME ===="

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
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)
bysort village_code: egen byte treated_vill = max(D_treat)

* FROZEN pre-exposure conflict history: any conflict in waves strictly BEFORE g_wave
gen _pc = conflict_any if wave_num < g_wave & g_wave >= 2
bysort village_code: egen byte ever_pre_exposure = max(_pc)
replace ever_pre_exposure = 0 if missing(ever_pre_exposure)

* whether the LAST pre-exposure wave had conflict (the cleanest single-wave version)
gen _lastpre = conflict_any if wave_num == g_wave - 1 & g_wave >= 3
bysort village_code: egen byte lastpre_conf = max(_lastpre)
replace lastpre_conf = 0 if missing(lastpre_conf)

di as text ""
di as text "==== treated-cohort composition (frozen pre-exposure history) ===="
count if treated_vill==1
local nt = r(N)
count if treated_vill==1 & ever_pre_exposure==1
di as text "  treated village-waves = `nt';  with pre-exposure conflict = " r(N)

di as text ""
di as text "==== (A) split by FROZEN ever-pre-exposure conflict (controls in both) ===="
foreach g in 0 1 {
    di as text "  -- treated ever_pre_exposure==`g' + all controls --"
    reghdfe conflict_any D_treat if (treated_vill==1 & ever_pre_exposure==`g') | treated_vill==0, ///
        absorb(village_code wave_num) vce(cluster village_code)
    local pv = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    reghdfe conflict_any D_treat if (treated_vill==1 & ever_pre_exposure==`g') | treated_vill==0, ///
        absorb(village_code wave_num) vce(cluster kab_id)
    local pk = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    di as text "    ever_pre_exposure==`g': D=" %8.5f _b[D_treat] " (vil-p=" %6.4f `pv' ", kab-p=" %6.4f `pk' ") N=" e(N)
}

di as text ""
di as text "==== (B) split by LAST pre-exposure wave conflict (single-wave, frozen) ===="
foreach g in 0 1 {
    reghdfe conflict_any D_treat if (treated_vill==1 & lastpre_conf==`g') | treated_vill==0, ///
        absorb(village_code wave_num) vce(cluster village_code)
    local pv = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    di as text "    lastpre_conf==`g': D=" %8.5f _b[D_treat] " (vil-p=" %6.4f `pv' ") N=" e(N)
}

di as text "29_hazard_frozen_nb2005.do DONE $S_DATE $S_TIME"
log close
