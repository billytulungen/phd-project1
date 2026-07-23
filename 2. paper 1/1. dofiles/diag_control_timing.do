********************************************************************************
* diag_control_timing.do
* Bad-control THEORY test: a variable that is a descendant of the treatment
* moves AFTER the shock, not before. For each covariate estimate an event-study
* around first exposure: leads (t-2, t-1) test pre-existing selection/anticipation;
* lags (t0, t+) test response to the shock (= bad-control / mediator signature).
* Also: is dist_district_cap really time-invariant geography?
* Output: 2. log/diag_control_timing.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_control_timing.log", replace text

di as text "==== CONTROL TIMING / BAD-CONTROL THEORY TEST — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
local yrs "2005 2008 2011 2014 2018 2021 2024"
forvalues i = 1/7 {
    local y : word `i' of `yrs'
    replace wave_num = `i'+1 if year_podes == `y'
}
drop if g_wave == 2

* relative event time (missing for never-treated -> serve as clean controls)
gen rel = wave_num - g_wave if g_wave > 0
gen byte lead2 = (rel == -2)
gen byte lead1 = (rel == -1)
gen byte post0 = (rel == 0)
gen byte post1 = (rel >= 1 & rel < .)

xtset village_code wave_num

global ctrl_now "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

di as text " "
di as text "════ EVENT-STUDY per covariate: leads (pre) should be ~0; lags (post) = response ════"
di as text "   b [p] for lead2(t-2) lead1(t-1) | post0(t0) post1(t+)"
foreach v in $ctrl_now {
    capture confirm variable `v'
    if _rc {
        di as error "  `v': missing, skipped"
        continue
    }
    quietly reghdfe `v' lead2 lead1 post0 post1, absorb(village_code wave_num) vce(cluster village_code)
    local l2 = _b[lead2]
    local pl2 = 2*ttail(e(df_r), abs(_b[lead2]/_se[lead2]))
    local l1 = _b[lead1]
    local pl1 = 2*ttail(e(df_r), abs(_b[lead1]/_se[lead1]))
    local a0 = _b[post0]
    local pa0 = 2*ttail(e(df_r), abs(_b[post0]/_se[post0]))
    local a1 = _b[post1]
    local pa1 = 2*ttail(e(df_r), abs(_b[post1]/_se[post1]))
    di as result "  " %-18s "`v'"
    di as result "      lead2=" %8.4f `l2' " [" %5.3f `pl2' "]  lead1=" %8.4f `l1' " [" %5.3f `pl1' "]  ||  post0=" %8.4f `a0' " [" %5.3f `pa0' "]  post1=" %8.4f `a1' " [" %5.3f `pa1' "]"
}

di as text " "
di as text "════ Is dist_district_cap really time-invariant geography? ════"
capture confirm variable dist_district_cap
if !_rc {
    bysort village_code (wave_num): egen sd_dist = sd(dist_district_cap)
    gen byte ever_changes = (sd_dist > 0 & sd_dist < .)
    quietly count if !missing(sd_dist)
    local nvil = r(N)
    quietly count if ever_changes==1
    di as result "  village-obs whose within-village dist ever changes: " r(N) " of " `nvil'
    quietly count if had_pemekaran==1 & ever_changes==1
    capture di as result "  of those, overlap with had_pemekaran==1: " r(N)
}

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
