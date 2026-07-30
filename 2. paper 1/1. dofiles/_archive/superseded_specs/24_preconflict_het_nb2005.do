********************************************************************************
* 24_preconflict_het_nb2005.do
* Mean-reversion blocker (referee main55 #1). The local matched design showed the
* decline is concentrated in prior-conflict villages. Referee asks: does the
* PRIMARY (global stacked, never/not-yet-treated controls) design show the same,
* with event-level bootstrap? If the effect lives only among previously
* conflict-affected villages, the substantive estimand is suppression of conflict
* RECURRENCE, not general suppression. We split the treated cohort by whether the
* village had any communal conflict in its pre-exposure window and estimate,
* per earthquake, the treated-village-weighted effect for each group, then bootstrap
* at the earthquake level.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/event_assignment_nb2005.csv
* Output: 2. log/24_preconflict_het_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/24_preconflict_het_nb2005.log", replace text

di as text "==== Pre-conflict heterogeneity on primary stacked design — $S_DATE $S_TIME ===="

* assignment + panel prep (mirror 13_stacked)
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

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
merge m:1 id_parent_2003 using `assign', keep(master match) nogenerate
gen own_onset = onset_wave
replace own_onset = 99 if missing(own_onset)
keep id_parent_2003 village_code wave_num conflict_any own_onset ev_id
tempfile base
save `base'

* usable events
use `base', clear
keep if own_onset >= 3 & own_onset <= 8
bysort ev_id id_parent_2003: keep if _n == 1
contract ev_id own_onset, freq(n_treat)
keep if n_treat >= 20
tempfile events
save `events'
levelsof ev_id, local(evlist)

* build stacks with ever_pre flag on treated
tempfile stackacc
local first = 1
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        local oe = own_onset[1]
    }
    use `base', clear
    gen byte treated = (ev_id == "`e'") & !missing(ev_id)
    keep if treated == 1 | own_onset == 99 | own_onset > `oe'
    drop if treated == 0 & wave_num >= own_onset
    gen rel = wave_num - `oe'
    keep if inrange(rel, -2, 2)
    gen byte post = (wave_num >= `oe')
    gen byte D = treated * post
    gen stack = "`e'"
    * ever_pre: any conflict at rel<0 (treated only meaningful)
    gen _pf = conflict_any if rel < 0
    bysort village_code: egen ever_pre = max(_pf)
    replace ever_pre = 0 if missing(ever_pre)
    keep id_parent_2003 village_code wave_num conflict_any treated post D rel stack ever_pre
    if `first' == 1 {
        save `stackacc', replace
        local first = 0
    }
    else {
        append using `stackacc'
        save `stackacc', replace
    }
}

use `stackacc', clear
egen stack_id = group(stack)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

di as text ""
di as text "==== (A) absorbing-in-stack: effect by pre-conflict, event-clustered ===="
* treated x ever_pre interaction; controls (treated==0) are the base
foreach g in 0 1 {
    count if treated==1 & post==0 & ever_pre==`g'
    local ng = r(N)
    * keep treated of group g + all controls
    reghdfe conflict_any D if (treated==1 & ever_pre==`g') | treated==0, absorb(sv sw) vce(cluster stack_id)
    di as text "  ever_pre==`g': D=" %8.4f _b[D] " (event-SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  treated-pre-cells=`ng'  N=" e(N)
}

di as text ""
di as text "==== (A2) FORMAL difference test: D x ever_pre in one regression, event-clustered ===="
* Base group = no-prior treated (ever_pre==0); Dpre = extra effect for prior-conflict
* treated. Coefficient on Dpre and its p-value ARE the formal test of whether the
* treatment effect differs between prior-conflict and never-prior villages.
gen byte Dpre = D * ever_pre
reghdfe conflict_any D Dpre if treated==1 | treated==0, absorb(sv sw) vce(cluster stack_id)
local b_np = _b[D]
local b_diff = _b[Dpre]
local se_diff = _se[Dpre]
local p_diff = 2*ttail(e(df_r), abs(_b[Dpre]/_se[Dpre]))
lincom D + Dpre
local b_pr = r(estimate)
local se_pr = r(se)
local p_pr = 2*ttail(r(df), abs(r(estimate)/r(se)))
di as text "  no-prior D=" %8.4f `b_np' "   prior D=" %8.4f `b_pr' " (SE " %6.4f `se_pr' ", p=" %6.4f `p_pr' ")"
di as text "  DIFFERENCE (Dpre) = " %8.4f `b_diff' " (event-SE " %6.4f `se_diff' ")  FORMAL p=" %6.4f `p_diff' "   N=" e(N)

* =====================================================================
tempfile stackdata
save `stackdata'

di as text ""
di as text "==== (B) per-event effect by pre-conflict + earthquake bootstrap ===="
foreach g in 0 1 {
    use `stackdata', clear
    di as text ""
    di as text "  --- ever_pre==`g' ---"
    tempname EB
    postfile `EB' double b_event double n_treat double stackid using "3. temp/pchet_`g'.dta", replace
    levelsof stack_id, local(slist)
    foreach s of local slist {
        capture drop _tv
        quietly egen _tv = tag(village_code) if stack_id==`s' & treated==1 & ever_pre==`g'
        quietly count if _tv==1
        local nt = r(N)
        capture drop _tv
        if `nt' >= 10 {
            capture reghdfe conflict_any D if stack_id==`s' & ((treated==1 & ever_pre==`g') | treated==0), ///
                absorb(village_code wave_num) vce(cluster village_code)
            if !_rc post `EB' (_b[D]) (`nt') (`s')
        }
    }
    postclose `EB'

    use "3. temp/pchet_`g'.dta", clear
    count
    local nev = r(N)
    quietly summ b_event [aw=n_treat]
    local theta = r(mean)
    tempfile evf
    save `evf'
    set seed 42
    tempfile bd
    postfile bpf double tb using `bd', replace
    forvalues r = 1/1999 {
        use `evf', clear
        bsample
        quietly summ b_event [aw=n_treat]
        post bpf (r(mean))
    }
    postclose bpf
    use `bd', clear
    quietly summ tb
    local seb = r(sd)
    _pctile tb, p(2.5 97.5)
    local lo = r(r1)
    local hi = r(r2)
    quietly count if tb >= 0
    local pg = r(N)/1999
    quietly count if tb <= 0
    local pl = r(N)/1999
    local pv = 2*min(`pg', `pl')
    if `pv' > 1 local pv = 1
    di as text "  RESULT preconf_g`g': events=`nev'  treated-wtd=" %8.4f `theta' ///
        "  boot-SE=" %7.4f `seb' "  95% CI [" %7.4f `lo' ", " %7.4f `hi' "]  p=" %6.4f `pv'
}

di as text "24_preconflict_het_nb2005.do DONE $S_DATE $S_TIME"
log close
