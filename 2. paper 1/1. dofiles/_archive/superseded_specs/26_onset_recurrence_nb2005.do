********************************************************************************
* 26_onset_recurrence_nb2005.do
* Referee (JDE comparison, #4): formally separate the treatment effect on conflict
*   ONSET       P(Y_t=1 | Y_{t-1}=0)   -- among villages peaceful last wave
*   RECURRENCE  P(Y_t=1 | Y_{t-1}=1)   -- among villages that had conflict last wave
* This operationalizes the recurrence reframe: the shock's communal effect should
* load on recurrence, not onset. We estimate the absorbing first-exposure effect on
* each conditional subsample, with village and wave FE, clustered at the village and
* at the earthquake-episode (first-event) level. The recurrence arm conditions on
* the realized lagged outcome, so it carries a mechanical reversion component we
* flag; the onset arm is the clean policy-relevant number (can a shock create NEW
* conflict where there was none?).
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta,
*         3. temp/event_assignment_nb2005.csv
* Output: 2. log/26_onset_recurrence_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/26_onset_recurrence_nb2005.log", replace text

di as text "==== Onset vs recurrence decomposition — $S_DATE $S_TIME ===="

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

* earthquake-episode id for clustering (first-event; never-treated -> own group)
preserve
    import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    rename id_parent_2005 id_parent_2003
    keep id_parent_2003 first_event_id
    tempfile ev
    save `ev'
restore
merge m:1 id_parent_2003 using `ev', keep(master match) nogenerate
egen evclust = group(first_event_id)
* never-treated (missing event): put each in its own singleton is wrong; pool them
replace evclust = 0 if missing(evclust)
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

* lagged conflict (wave_num is consecutive 2..8, so L. is the previous wave)
xtset village_code wave_num
gen L_conf = L.conflict_any
* ever_prior: any communal conflict in ANY strictly-earlier wave (older history)
by village_code (wave_num): gen _cum = sum(conflict_any)
gen byte ever_prior = (_cum - conflict_any) > 0

di as text ""
di as text "==== transition base rates (control village-waves, D_treat==0) ===="
count if L_conf==0 & D_treat==0 & !missing(conflict_any)
di as text "  peaceful-last-wave control cells = " r(N)
summ conflict_any if L_conf==0 & D_treat==0
di as text "  onset base rate P(Y=1|Y_-1=0, control) = " %6.4f r(mean)
summ conflict_any if L_conf==1 & D_treat==0
di as text "  recurrence base rate P(Y=1|Y_-1=1, control) = " %6.4f r(mean)

di as text ""
di as text "==== (1) ONSET: effect on P(Y_t=1 | Y_t-1=0) ===="
reghdfe conflict_any D_treat if L_conf==0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT onset_vclust: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
reghdfe conflict_any D_treat if L_conf==0, absorb(village_code wave_num) vce(cluster kab_id)
di as text "  RESULT onset_kclust: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))

di as text ""
di as text "==== (1b) ONSET split by OLDER conflict history (SAME design, tests reconciliation) ===="
* among L_conf==0: split by whether the village ever had conflict in an earlier wave
foreach h in 0 1 {
    count if L_conf==0 & ever_prior==`h' & !missing(conflict_any)
    local nh = r(N)
    reghdfe conflict_any D_treat if L_conf==0 & ever_prior==`h', absorb(village_code wave_num) vce(cluster village_code)
    local pv1 = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    reghdfe conflict_any D_treat if L_conf==0 & ever_prior==`h', absorb(village_code wave_num) vce(cluster kab_id)
    local pvk = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    di as text "  RESULT onset_ever_prior`h': D=" %8.5f _b[D_treat] " (vil-p=" %6.4f `pv1' ", kab-p=" %6.4f `pvk' ")  cells=`nh'  N=" e(N)
}

di as text ""
di as text "==== (2) RECURRENCE: effect on P(Y_t=1 | Y_t-1=1) [conditions on lagged outcome] ===="
count if L_conf==1 & !missing(conflict_any)
di as text "  L_conf==1 cells total (pre-singleton-drop) = " r(N)
reghdfe conflict_any D_treat if L_conf==1, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT recur_vclust: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
reghdfe conflict_any D_treat if L_conf==1, absorb(village_code wave_num) vce(cluster kab_id)
di as text "  RESULT recur_kclust: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))

di as text "26_onset_recurrence_nb2005.do DONE $S_DATE $S_TIME"
log close
