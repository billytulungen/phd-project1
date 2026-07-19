********************************************************************************
* 16_local_stacked_nb2005.do
* LOCAL-comparison stacked event design (referee P1/P2). For each earthquake,
* treated villages (MMI>=VI) are compared to villages that felt the SAME shock at
* sub-damaging intensity (MMI in [4,6)), in event-relative time, with event x
* village and event x wave fixed effects. Inference at the earthquake-event level
* (and village). Estimated on BOTH the composite outcome and the
* definition-consistent warga outcome (P2). Event-specific effects reported.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/local_control_stacks.csv
* Output: 2. log/16_local_stacked_nb2005.log, 3. temp/local_event_specific.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/16_local_stacked_nb2005.log", replace text

di as text "==== Local-comparison stacked design — $S_DATE $S_TIME ===="

* stack membership: event x village (treated=MMI>=VI, control=felt MMI[4,6))
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated
tempfile mem
save `mem'

* outcomes panel (in-sample), keyed id_parent_2003 (= id_parent_2005 legacy)
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any conflict_warga
tempfile panel
save `panel'

* join membership to panel waves, keep event-relative window [-2,+2]
use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
* kabupaten cluster
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

di as text ""
di as text "==== stacked local dataset ===="
di as text "  obs=" _N
quietly levelsof stack_id, local(sids)
di as text "  events(stacks) = " `: word count `sids''
count if treated == 1 & post == 0
di as text "  treated pre-cells = " r(N)
count if treated == 0 & post == 0
di as text "  local-control pre-cells = " r(N)
summ conflict_any conflict_warga if treated == 1 & post == 0

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "==== OUTCOME: `y' ===="
    reghdfe `y' D, absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT `y'_vclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
    reghdfe `y' D, absorb(sv sw) vce(cluster stack_id)
    di as text "  RESULT `y'_eclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") nclust=" e(N_clust)
    reghdfe `y' D, absorb(sv sw) vce(cluster kab_id)
    di as text "  RESULT `y'_kclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ")"

    * --- pre-trend diagnostics ---
    * event study: leads/lags relative to rel==-1 (last pre-wave) as base
    capture drop rt_*
    gen rt_m2 = treated*(rel==-2)
    gen rt_p0 = treated*(rel==0)
    gen rt_p1 = treated*(rel==1)
    gen rt_p2 = treated*(rel==2)
    reghdfe `y' rt_m2 rt_p0 rt_p1 rt_p2, absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT `y'_eventstudy (base rel=-1): m2=" %8.4f _b[rt_m2] " (p=" %5.3f 2*ttail(e(df_r),abs(_b[rt_m2]/_se[rt_m2])) ")" ///
        "  p0=" %8.4f _b[rt_p0] "  p1=" %8.4f _b[rt_p1] "  p2=" %8.4f _b[rt_p2]
    * robustness: DiD using ONLY rel-1 as the pre-baseline (drop rel==-2)
    reghdfe `y' D if rel != -2, absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT `y'_lastpre: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    * pre-window placebo: within pre-period, rel==-1 vs rel==-2
    gen byte Dpre = treated*(rel==-1)
    reghdfe `y' Dpre if rel < 0, absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT `y'_placebo (pre rel-1 vs -2): b=" %8.4f _b[Dpre] " p=" %6.4f 2*ttail(e(df_r),abs(_b[Dpre]/_se[Dpre]))
    drop rt_* Dpre
}

* ── Crossover-control exclusion (added 2026-07-19) ────────────────────────────
* The table note for tab_local_stacked claims that excluding felt-controls which
* themselves cross MMI>=VI during the [-2,+2] window moves the estimate only
* immaterially. That number was published without any code producing it. This
* block computes it. A control is a "crossover" if its own window-aligned first
* exposure wave (g_wave, from firstexp_windowed) falls inside this stack's window.
di as text ""
di as text "==== CROSSOVER-CONTROL EXCLUSION ===="
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte crossover = (treated == 0) & g_wave >= 2 & inrange(g_wave - e_onset, -2, 2)
quietly count if crossover == 1 & post == 0
di as text "  crossover control pre-cells = " r(N)
quietly levelsof village_code if crossover == 1, local(xv)
foreach y in conflict_any conflict_warga {
    reghdfe `y' D if crossover == 0, absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT `y'_nocrossover: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
}
drop crossover g_wave

* event-specific (composite): one local DiD per event + t-test on the mean
di as text ""
di as text "==== EVENT-SPECIFIC local DiDs (composite) ===="
tempname EB
postfile `EB' double b_event double se_event double n_treat using "3. temp/local_event_specific.dta", replace
levelsof stack_id, local(slist)
foreach s of local slist {
    quietly count if stack_id == `s' & treated == 1 & post == 0
    local nt = r(N)
    capture reghdfe conflict_any D if stack_id == `s', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc post `EB' (_b[D]) (_se[D]) (`nt')
}
postclose `EB'
preserve
    use "3. temp/local_event_specific.dta", clear
    qui summ b_event
    local nn = r(N)
    local mean = r(mean)
    local se = r(sd)/sqrt(`nn')
    local t = `mean'/`se'
    count if b_event < 0
    local neg = r(N)
    di as text "  RESULT local_event_specific: n=" `nn' "  mean=" %8.4f `mean' ///
        "  SE(mean)=" %7.4f `se' "  t=" %6.2f `t' "  p=" %6.4f 2*ttail(`nn'-1, abs(`t')) ///
        "  negative=" `neg' "/" `nn'
restore
di as text "16_local_stacked_nb2005.do DONE $S_DATE $S_TIME"
log close
