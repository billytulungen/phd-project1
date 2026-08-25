********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/13_stacked_event_nb2005.do
* Generator: 1. dofiles/12_reanchor_native/make_version_dofiles.py
* Version  : baseline anchor 2003 (waves 2003 2005 2008 2011 2014 2018 2021 2024)
*
* wave_num, g_wave and D_treat are NOT rebuilt here: they are carried by
* 4. cleandata/analysis_panel_v2003.dta, which is the only artifact that knows
* this version's anchor year. $ctrl_bxw is read off the panel with `unab`.
*
* The merge key is still named id_parent_2003 for compatibility with the 2005-era
* battery, but it HOLDS 2003 values. Check anchor_year, never the variable name.
*
* OUTCOMES: this version estimates conflict_communal (primary) and conflict_gate,
* replacing the source file's conflict_warga and conflict_any. Some inherited
* prose may still read as if describing the old pair.
********************************************************************************
********************************************************************************
* 13_stacked_event_v2003.do
* STACKED event-by-event DiD (referee #1: few-effective-shocks / pseudo-
* replication). Each usable earthquake (onset wave 3-8, >=20 in-sample
* first-treated villages) defines a "stack": its first-treated villages plus
* CLEAN not-yet-treated / never-treated controls, in event-relative time.
* Estimate a single treatment coefficient with stack#village and stack#wave FE,
* and cluster inference at the EARTHQUAKE-EVENT level (the honest unit, since
* villages in one footprint share a shock). Report pooled + event-specific.
* Input:  4. cleandata/podes_mmi_p2003_b2003.dta, 3. temp/event_assignment_v2003.csv,
*         3. temp/event_summary_v2003.csv
* Output: 2. log/13_stacked_event_v2003.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/13_stacked_event_v2003.log", replace text

di as text "==== Stacked event-by-event DiD — $S_DATE $S_TIME ===="

* ---- village -> first-event assignment (stable key id_parent_2003) ----
import delimited "3. temp/event_assignment_v2003.csv", clear stringcols(1)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
rename id_parent_2003 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

* ---- outcome panel (in-sample, wave-indexed) ----
use "4. cleandata/podes_mmi_p2003_b2003.dta", clear
* [version build] build the baseline-x-wave control list from what this
* version's panel actually carries (7 controls x however many waves).
capture unab _bxw_list : bxw_*
if _rc == 0 {
    if "$ctrl_bxw"  == "" global ctrl_bxw  "`_bxw_list'"
    if "$ctrl_base" == "" global ctrl_base "`_bxw_list'"
}
di as text "[version build] baseline x wave controls: " wordcount("$ctrl_bxw")
keep if in_sample == 1
* [version build] wave_num comes from the version analysis panel when that
* is what was loaded; rebuilt here from this version's wave list otherwise.
capture confirm variable wave_num
if _rc {
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2003
    replace wave_num = 3 if year_podes == 2005
    replace wave_num = 4 if year_podes == 2008
    replace wave_num = 5 if year_podes == 2011
    replace wave_num = 6 if year_podes == 2014
    replace wave_num = 7 if year_podes == 2018
    replace wave_num = 8 if year_podes == 2021
    replace wave_num = 9 if year_podes == 2024
    label var wave_num "PODES wave index (2 = 2003 ... 9 = 2024)"
}
merge m:1 id_parent_2003 using `assign', keep(master match) nogenerate
* never-treated: onset_wave missing -> set high so they are always "not yet treated"
gen own_onset = onset_wave
replace own_onset = 99 if missing(own_onset)
keep id_parent_2003 village_code wave_num conflict_gate own_onset ev_id
tempfile base
save `base'

* ---- usable events: onset 3-8, >=20 in-sample first-treated villages ----
use `base', clear
preserve
    keep if own_onset >= 3 & own_onset <= 9
    bysort ev_id id_parent_2003: keep if _n == 1
    contract ev_id own_onset, freq(n_treat)
    keep if n_treat >= 20
    sort own_onset n_treat
    tempfile events
    save `events'
    di as text "  usable stacked events (>=20 in-sample first-treated):"
    list ev_id own_onset n_treat, noobs
    local NEV = _N
restore
di as text "  number of usable events = `NEV'"

* ---- build stacks ----
tempfile stackacc
local first = 1
levelsof ev_id if own_onset >= 3 & own_onset <= 9, local(evlist)
foreach e of local evlist {
    * onset wave of this event
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        if _N == 0 continue
        local oe = own_onset[1]
    }
    use `base', clear
    * treated in this stack: villages whose FIRST event is e
    gen byte treated = (ev_id == "`e'") & !missing(ev_id)
    * clean controls: never-treated (own_onset==99) or not-yet-treated (own_onset > oe)
    keep if treated == 1 | own_onset == 99 | own_onset > `oe'
    * controls stay only while still untreated (wave < own onset); treated keep window
    drop if treated == 0 & wave_num >= own_onset
    * event-relative window [-2,+2]
    gen rel = wave_num - `oe'
    keep if inrange(rel, -2, 2)
    gen byte post = (wave_num >= `oe')
    gen byte D = treated * post
    gen stack = "`e'"
    keep id_parent_2003 village_code wave_num conflict_gate treated post D rel stack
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
* export stackid -> ev_id crosswalk (for figure region labels)
preserve
    keep stack stack_id
    bysort stack_id: keep if _n == 1
    rename stack ev_id
    export delimited "3. temp/stacked_event_xwalk_v2003.csv", replace
restore
di as text ""
di as text "==== stacked dataset: obs=" _N ", stacks="
quietly levelsof stack_id, local(sids)
di as text "  distinct stacks = " `: word count `sids''
count if treated == 1
di as text "  treated stack-obs = " r(N)

di as text ""
di as text "==== (1) stacked DiD, cluster at village ===="
reghdfe conflict_gate D, absorb(sv sw) vce(cluster village_code)
local b_pooled_v  = _b[D]
local se_pooled_v = _se[D]
local p_pooled_v  = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
di as text "  RESULT stacked_vclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)

di as text ""
di as text "==== (2) stacked DiD, cluster at EARTHQUAKE EVENT (honest unit) ===="
reghdfe conflict_gate D, absorb(sv sw) vce(cluster stack_id)
local b_pooled_e  = _b[D]
local se_pooled_e = _se[D]
local p_pooled_e  = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
di as text "  RESULT stacked_eclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `p_pooled_e' " N=" e(N) " nclust=" e(N_clust)

di as text ""
di as text "==== (2c) TWO-WAY cluster: event AND original village (reused controls) ===="
reghdfe conflict_gate D, absorb(sv sw) vce(cluster stack_id village_code)
di as text "  RESULT stacked_2way: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D]))

di as text ""
di as text "==== (3) EVENT-SPECIFIC DiDs + t-test on the 26 coefficients ===="
* Plain CRVE at 26 unbalanced event clusters, with controls duplicated across
* stacks, is not guaranteed conservative. The clean event-level inference is to
* estimate one DiD per stack (each on its OWN controls) and t-test the mean of
* the 26 event-specific effects (25 df); this is immune to control duplication.
tempname EB
postfile `EB' double b_event double se_event double n_treat_event double onset_wave double stackid using "3. temp/stacked_event_specific_v2003.dta", replace
levelsof stack_id, local(slist)
foreach s of local slist {
    * n_treat_event = UNIQUE first-treated villages (NOT treated village-wave cells):
    * tag one row per village_code among the treated set of this stack.
    capture drop _tv
    quietly egen _tv = tag(village_code) if stack_id == `s' & treated == 1
    quietly count if _tv == 1
    local nt = r(N)
    capture drop _tv
    quietly summ wave_num if stack_id == `s' & rel == 0, meanonly
    local ow = r(mean)
    capture reghdfe conflict_gate D if stack_id == `s', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc post `EB' (_b[D]) (_se[D]) (`nt') (`ow') (`s')
}
postclose `EB'
preserve
    use "3. temp/stacked_event_specific_v2003.dta", clear
    qui summ b_event
    local m = r(mean)
    local sd = r(sd)
    local nn = r(N)
    local se = `sd'/sqrt(`nn')
    local t = `m'/`se'
    count if b_event < 0
    local neg = r(N)
    qui summ b_event, detail
    local p_es = 2*ttail(`nn'-1, abs(`t'))
    di as text "  RESULT event_specific: n=" `nn' "  mean=" %8.4f `m' "  median=" %8.4f r(p50) ///
        "  SE(mean)=" %7.4f `se' "  t=" %6.2f `t' "  p=" %6.4f `p_es' ///
        "  negative=" `neg' "/" `nn'
    * MAJOR events (>=150 pre-treated stack cells ~ the large earthquakes)
    gen byte major = n_treat_event >= 150
    gen tstat = b_event/se_event
    di as text "  --- MAJOR events (n_treat>=150) ---"
    qui summ b_event if major
    di as text "  RESULT major_events: n=" r(N) "  mean b=" %8.4f r(mean)
    count if major & b_event < 0
    di as text "    negative: " r(N) "  ; sig-negative(t<-1.64): "
    count if major & tstat < -1.64
    di as text "    " r(N)
    list b_event se_event n_treat_event tstat if major, noobs
    count if major & b_event > 0
    di as text "    positive: " r(N)
    count if major & b_event > 0 & tstat > 1.64
    di as text "    sig-positive(t>1.64): " r(N)
    * MINOR events (added 2026-07-20). The paper contrasts the large-footprint
    * events with "the smaller-footprint events ... a precise zero", but only the
    * MAJOR side was ever computed, so that contrast had no source.
    di as text "  --- MINOR events (n_treat<150) ---"
    qui summ b_event if !major
    di as text "  RESULT minor_events: n=" r(N) "  mean b=" %8.4f r(mean) "  SD=" %8.4f r(sd)
    local mn_n = r(N)
    local mn_m = r(mean)
    local mn_se = r(sd)/sqrt(r(N))
    di as text "    SE(mean)=" %7.4f `mn_se' "  t=" %6.2f `mn_m'/`mn_se'
    count if !major & b_event < 0
    di as text "    negative: " r(N) "/" `mn_n'
restore

di as text ""
di as text "==== baseline conflict (stacked pre-treatment, treated) ===="
summ conflict_gate if treated == 1 & post == 0

* ================================================================
* Contribution to tab_event_inference_v2003.tex, Panel A rows 1-2 and 4
* (added 2026-07-28). This do-file's own pooled + event-specific results are
* saved to a small results file; a single assembler (20_event_bootstrap_v2003.do,
* the last do-file in this block per the master, step B2b.5) collects this
* together with the matching files from 20/16/22/23 and does the final
* esttab matrix() export. See that file's tail for the assembly + export code.
* ================================================================
preserve
    clear
    set obs 3
    gen byte roworder = .
    gen str48 rowlabel = ""
    gen double estimate = .
    gen double se = .
    gen double cilo = .
    gen double cihi = .
    gen double p = .
    gen double events = .

    replace roworder = 1 in 1
    replace rowlabel  = "Pooled, variance-weighted (village clustered)" in 1
    replace estimate  = `b_pooled_v' in 1
    replace se        = `se_pooled_v' in 1
    replace p         = `p_pooled_v' in 1
    replace events    = `NEV' in 1

    replace roworder = 2 in 2
    replace rowlabel  = "same, earthquake clustered" in 2
    replace estimate  = `b_pooled_e' in 2
    replace se        = `se_pooled_e' in 2
    replace p         = `p_pooled_e' in 2
    replace events    = `NEV' in 2

    replace roworder = 4 in 3
    replace rowlabel  = "Equal-event mean" in 3
    replace estimate  = `m' in 3
    replace se        = `se' in 3
    replace p         = `p_es' in 3
    replace events    = `nn' in 3

    save "3. temp/tab_evinf_panelA_stacked_v2003.dta", replace
    di as text "  Saved: 3. temp/tab_evinf_panelA_stacked_v2003.dta (3 rows)"
restore

di as text "13_stacked_event_v2003.do DONE $S_DATE $S_TIME"
log close
