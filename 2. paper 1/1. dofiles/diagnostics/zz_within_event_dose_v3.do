********************************************************************************
* zz_within_event_dose_v3.do
* Within-earthquake dose-response: fix the three defects v2 exposed.
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_dose_v3.do"
*
* WHAT v2 LEFT BROKEN (log 2. log/zz_within_event_dose_v2.log, 12 Aug 2026)
*   Primary outcome conflict_gate, 22 stacks, stack-clustered inference:
*     pooled post x dose  -0.00505 (0.00253) p=0.059
*     rel=-2 x dose       +0.00466 (0.00272) p=0.102   <- placebo, WRONG SIGN
*                                                          and larger than every
*                                                          post coefficient
*   Three defects follow, and this file addresses each:
*
*   1. SAME SHOCK COUNTED TWICE. usp000fn2b and official20070912111026830_34 are
*      both dated 2007-09-12 with footprints of 6,419 and 6,397 villages: the
*      Bengkulu M8.4 mainshock and its M7.9 aftershock hours later. Counting them
*      as two independent clusters inflates the degrees of freedom and shrinks
*      the stack-clustered SE. Events within 7 days whose footprints overlap by
*      more than half the smaller footprint are merged into one shock, with dose
*      taken as the max MMI across the constituent events (the project's
*      mean-then-max convention) and onset as the earliest onset wave.
*
*   2. TOO FEW CLUSTERS. The v2 thresholds (footprint>=200, >=20 at MMI>=VI)
*      discarded 41 of 63 candidate events. With 22 clusters every honest
*      p-value landed between 0.06 and 0.14, so power, not sign, was binding.
*      Thresholds drop to footprint>=100 and >=10 at MMI>=VI. This trades some
*      per-stack precision for degrees of freedom, which is the right trade when
*      the stack-clustered SE is the constraint.
*
*   3. THE rel=-2 PLACEBO WAS NEVER ATTACKED. Within a footprint, MMI is set by
*      distance and depth but also by site amplification, and amplification is
*      highest on alluvial lowland, which is also where villages are denser,
*      wetter and better connected. If higher-dose villages differ on baseline
*      characteristics that predict conflict trajectories, the gradient is
*      confounded and the pre-period coefficient is where it shows. Specification
*      (3) therefore interacts every baseline (wave-2) covariate with post, so
*      the dose gradient is identified only off variation orthogonal to
*      differential post-onset movement by baseline type.
*
* WHAT IS NOT FIXED HERE. Village soil class / Vs30 is not in the panel, so
* amplification is proxied by baseline covariates rather than measured. The USGS
* catalog at "0. dataset/gis/gempa bumi/gempa bumi exposure/earthquake
* 2000-2024.csv" carries epicentre lat/lon and depth and matches 88 of 116 event
* ids, so a distance-to-epicentre instrument is feasible in a later round; it is
* deliberately out of scope here.
*
* ESTIMAND. d(conflict) / d(MMI) inside a quake footprint, NOT the effect of
* exposure versus non-exposure.
*
* INFERENCE. Stack-clustered, with the t-distribution on (stacks - 1) df. That
* is the honest row; village-clustered SEs treat correlated shaking inside one
* earthquake as independent draws.
*
* Output: 5. output/tables/tab_within_event_dose_v3.csv
*         5. output/tables/tab_within_event_shockgroups_v3.csv
*         2. log/zz_within_event_dose_v3.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_within_event_dose_v3.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake dose-response v3   $S_DATE $S_TIME"
di as text _dup(78) "="

local FOOT_MIN   100
local STRONG_MIN 10
local MERGE_DAYS 7
local OVERLAP_MIN 0.50

di as text "  thresholds: footprint>=`FOOT_MIN', strong>=`STRONG_MIN'"
di as text "  shock merge: within `MERGE_DAYS' days AND overlap>=`OVERLAP_MIN' of smaller footprint"

* ---- village x event MMI (the dose) ----------------------------------------
import delimited "3. temp/mmi_event_native_b2005.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
drop if missing(mmi_mean_event)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003        // panel key name, same content post-M1
rename event_id ev_id
keep id_parent_2003 ev_id mmi_mean_event
bysort ev_id id_parent_2003 (mmi_mean_event): keep if _n == _N
tempfile dose
save `dose'
di as text "  village-event dose rows: " _N

* ---- event onset waves ------------------------------------------------------
import delimited "3. temp/event_summary_nb2005.csv", clear varnames(1) stringcols(1)
keep event_id event_date onset_wave max_mmi
rename event_id ev_id
destring onset_wave max_mmi, replace force
gen edate = date(event_date, "YMD")
format edate %td
gen int ev_year = year(edate)
keep if inrange(onset_wave, 3, 8)
tempfile onset
save `onset'
di as text "  events with onset inside the panel (waves 3-8): " _N

* ---- outcome panel ----------------------------------------------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
capture confirm variable conflict_suku
if !_rc {
    gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)
}

* baseline (wave 2) covariates for specification (3). The b0_* set is already
* time-invariant by construction; min_no_krb is the hazard-zone level. Baseline
* log population is built here because the b0_* set does not carry it.
gen lpop_b0 = ln(pop + 1) if wave_num == 2
bysort village_code (wave_num): egen bpop = max(lpop_b0)
local BCOV
foreach v of varlist b0_* {
    if strpos("`v'", "contami") == 0  local BCOV `BCOV' `v'
}
local BCOV `BCOV' min_no_krb bpop
di as text _newline "  baseline covariates for spec (3): `BCOV'"

keep id_parent_2003 village_code wave_num conflict_gate conflict_any conflict_warga conflict_ws `BCOV'
tempfile panel
save `panel'

di as text _newline "  outcome base rates in the in-sample panel:"
foreach y in conflict_gate conflict_ws conflict_any conflict_warga {
    quietly summarize `y'
    di as text "    " %-16s "`y'" " mean=" %7.5f r(mean) "  N=" %9.0f r(N)
}

preserve
    bysort id_parent_2003 (wave_num): keep if _n == 1
    keep id_parent_2003 village_code
    tempfile vlist
    save `vlist'
restore

* ---- footprint sizes, then threshold ----------------------------------------
use `dose', clear
merge m:1 id_parent_2003 using `vlist', keep(match) nogenerate
bysort ev_id id_parent_2003: keep if _n == 1
tempfile dose_ins
save `dose_ins'                              // in-sample village-event dose
gen byte strong = mmi_mean_event >= 6
collapse (count) n_foot = mmi_mean_event (sum) n_strong = strong, by(ev_id)
merge 1:1 ev_id using `onset', keep(match) nogenerate
keep if n_foot >= `FOOT_MIN' & n_strong >= `STRONG_MIN'
sort edate
quietly count
di as text _newline "  events passing thresholds: " r(N)
tempfile cand
save `cand'

* ---- STEP 1: merge same-shock events ---------------------------------------
* tentative grouping on date proximity, then verified by footprint overlap
use `cand', clear
sort edate
gen int grp = 1
quietly replace grp = grp[_n-1] + ((edate - edate[_n-1]) > `MERGE_DAYS') if _n > 1
quietly levelsof grp, local(glist)
di as text _newline "  tentative date-proximity groups: " `: word count `glist''

* verify overlap inside each multi-event group; split when overlap is weak.
* The failed groups are collected in a LOCAL, not an in-memory variable: the
* overlap computation below has to `use' other datasets, which would wipe any
* variable held in memory here.
local BADGRP
foreach g of local glist {
    quietly count if grp == `g'
    local nging = r(N)
    if `nging' > 1 {
        quietly levelsof ev_id if grp == `g', local(evg)
        local nev : word count `evg'
        local minshare = 1
        forvalues i = 1/`=`nev'-1' {
            local j = `i' + 1
            local ei : word `i' of `evg'
            local ej : word `j' of `evg'
            quietly {
                use `dose_ins', clear
                keep if ev_id == "`ei'" | ev_id == "`ej'"
                bysort id_parent_2003: gen byte both = _N == 2
                bysort id_parent_2003: keep if _n == 1
                count if both
                local ninter = r(N)
                count if ev_id == "`ei'" | both
                count
                local nunion = r(N)
                use `dose_ins', clear
                count if ev_id == "`ei'"
                local na = r(N)
                count if ev_id == "`ej'"
                local nb = r(N)
            }
            local nmin = min(`na', `nb')
            local share = `ninter' / `nmin'
            di as text "    overlap `ei' vs `ej': " %5.3f `share' ///
                "  (intersect=`ninter', min footprint=`nmin')"
            if `share' < `minshare'  local minshare = `share'
        }
        if `minshare' < `OVERLAP_MIN' {
            di as text "    -> group `g' NOT merged (min overlap " %5.3f `minshare' " < `OVERLAP_MIN')"
            local BADGRP `BADGRP' `g'
        }
        else {
            di as text "    -> group `g' MERGED (`nging' events, min overlap " %5.3f `minshare' ")"
        }
        * `cand' on disk has no grp variable, so rebuild it rather than replace
        use `cand', clear
        sort edate
        capture drop grp
        gen int grp = 1
        quietly replace grp = grp[_n-1] + ((edate - edate[_n-1]) > `MERGE_DAYS') if _n > 1
    }
}
di as text "  groups rejected by the overlap test: `BADGRP'"
use `cand', clear
sort edate
gen int grp2 = 1
quietly replace grp2 = grp2[_n-1] + ((edate - edate[_n-1]) > `MERGE_DAYS') if _n > 1
* groups that failed the overlap test revert to one shock per event
foreach g of local BADGRP {
    quietly replace grp2 = 1000 + _n if grp2 == `g'
}
egen shock_id = group(grp2)
bysort shock_id: gen int n_ev_in_shock = _N
bysort shock_id (onset_wave): gen int shock_onset = onset_wave[1]
bysort shock_id (edate): gen shock_date = event_date[1]
bysort shock_id: egen int shock_year = min(ev_year)

preserve
    keep ev_id shock_id shock_onset shock_date shock_year n_ev_in_shock n_foot n_strong
    export delimited using "5. output/tables/tab_within_event_shockgroups_v3.csv", replace
restore

quietly levelsof shock_id, local(shocks)
di as text _newline "  -> `: word count `shocks'' SHOCKS enter the stack (from " _N " events)"
tempfile shocks_f
save `shocks_f'

* ---- build the stack, one per shock ----------------------------------------
tempfile stackfile
quietly {
    clear
    save `stackfile', emptyok replace
}
foreach s of local shocks {
    quietly {
        use `shocks_f', clear
        keep if shock_id == `s'
        local ow  = shock_onset[1]
        local syr = shock_year[1]
        levelsof ev_id, local(evs)

        use `dose_ins', clear
        gen byte keepit = 0
        foreach e of local evs {
            replace keepit = 1 if ev_id == "`e'"
        }
        keep if keepit
        * dose = max MMI across the events making up this shock
        collapse (max) dose = mmi_mean_event, by(id_parent_2003)
        merge 1:m id_parent_2003 using `panel', keep(match) nogenerate

        gen rel = wave_num - `ow'
        keep if inrange(rel, -2, 2)
        gen byte post = rel >= 0
        gen int shock = `s'
        gen int ev_year = `syr'
        append using `stackfile'
        save `stackfile', replace
    }
}
use `stackfile', clear
egen stack_id = group(shock)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

bysort stack_id: egen dose_mean = mean(dose)
gen dose_c = dose - dose_mean
gen post_dose = post * dose_c
gen d_m2 = (rel == -2) * dose_c
gen d_0  = (rel ==  0) * dose_c
gen d_p1 = (rel ==  1) * dose_c
gen d_p2 = (rel ==  2) * dose_c
gen dose_rel = dose_c * rel

* baseline covariates x post, for specification (3)
local BXP
foreach v of local BCOV {
    capture confirm variable `v'
    if !_rc {
        quietly gen bxp_`v' = post * `v'
        local BXP `BXP' bxp_`v'
    }
}
di as text _newline "  baseline x post terms: `BXP'"

* ---- event-time coverage by stack ------------------------------------------
* A shock with onset wave 3 has no rel = -2 cell at all, because the panel
* starts at wave 2. The rel=-2 placebo is therefore identified off a SUBSET of
* shocks while the post coefficients use all of them, so a non-zero placebo can
* be composition rather than a pre-trend. This block measures the gap and
* defines the balanced subsample that makes the comparison like-for-like.
di as text _newline _dup(78) "-"
di as text "EVENT-TIME COVERAGE (why the rel=-2 placebo may not be comparable)"
di as text _dup(78) "-"
tabulate rel
quietly levelsof rel, local(rlist)
foreach r of local rlist {
    quietly levelsof stack_id if rel == `r', local(sr)
    di as text "  rel = " %3.0f `r' " : " %3.0f `: word count `sr'' " shocks contribute"
}
bysort stack_id: egen byte has_m2 = max(rel == -2)
quietly levelsof stack_id if has_m2 == 1, local(sm2)
di as text _newline "  shocks WITH a rel=-2 cell: " `: word count `sm2''
di as text "  -> spec (6) re-runs the event study on these shocks only, so the"
di as text "     placebo and the post path come from the same composition."

quietly count
di as text _newline "  stacked rows: " r(N)
quietly levelsof stack_id, local(sids)
local NS : word count `sids'
di as text "  STACKS (shocks): `NS'    [v2 had 22]"
quietly summarize dose
di as text "  dose (MMI) mean=" %5.2f r(mean) "  sd=" %5.2f r(sd) "  min=" %5.2f r(min) "  max=" %5.2f r(max)
quietly summarize dose_c
di as text "  dose centred within stack: sd=" %5.2f r(sd)

* ---- output holder ----------------------------------------------------------
tempname R
postfile `R' str16 outcome str14 spec str10 term double(b se t p) long n_obs int n_stack ///
    using "3. temp/_within_dose_v3.dta", replace

capture program drop _rep
program define _rep
    args nm b se NS R y spec
    local t = `b'/`se'
    local p = 2*ttail(`NS'-1, abs(`t'))
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "  " %-14s "`nm'" " = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
        "  p=" %6.4f `p' "  `star'"
end

capture program drop _block
program define _block
    args y R NS BXP
    di as text _newline _dup(78) "="
    di as text "OUTCOME = `y'"
    di as text _dup(78) "="

    * (1) pooled
    di as text _newline "(1) POOLED post x dose"
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    _rep "post_dose" (_b[post_dose]) (_se[post_dose]) `NS' `R' "`y'" "pooled"
    local t = _b[post_dose]/_se[post_dose]
    post `R' ("`y'") ("pooled") ("post_dose") (_b[post_dose]) (_se[post_dose]) ///
        (`t') (2*ttail(`NS'-1, abs(`t'))) (`nobs') (`NS')

    * (2) event study, rel=-1 omitted
    di as text _newline "(2) EVENT STUDY (reference rel = -1)"
    quietly reghdfe `y' d_m2 d_0 d_p1 d_p2, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in d_m2 d_0 d_p1 d_p2 {
        local lab = cond("`v'"=="d_m2","rel=-2", cond("`v'"=="d_0","rel= 0", ///
                    cond("`v'"=="d_p1","rel=+1","rel=+2")))
        _rep "`lab' x dose" (_b[`v']) (_se[`v']) `NS' `R' "`y'" "eventstudy"
        local t = _b[`v']/_se[`v']
        post `R' ("`y'") ("eventstudy") ("`lab'") (_b[`v']) (_se[`v']) ///
            (`t') (2*ttail(`NS'-1, abs(`t'))) (`nobs') (`NS')
    }
    di as text "      [rel=-2 is the placebo: must be flat to read the post path causally]"

    * (3) baseline covariates x post
    di as text _newline "(3) EVENT STUDY + baseline covariates x post"
    quietly reghdfe `y' d_m2 d_0 d_p1 d_p2 `BXP', absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in d_m2 d_0 d_p1 d_p2 {
        local lab = cond("`v'"=="d_m2","rel=-2", cond("`v'"=="d_0","rel= 0", ///
                    cond("`v'"=="d_p1","rel=+1","rel=+2")))
        _rep "`lab' x dose" (_b[`v']) (_se[`v']) `NS' `R' "`y'" "es_bcov"
        local t = _b[`v']/_se[`v']
        post `R' ("`y'") ("es_bcov") ("`lab'") (_b[`v']) (_se[`v']) ///
            (`t') (2*ttail(`NS'-1, abs(`t'))) (`nobs') (`NS')
    }

    * (4) detrended
    di as text _newline "(4) DETRENDED (post x dose + dose x rel)"
    quietly reghdfe `y' post_dose dose_rel, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in post_dose dose_rel {
        _rep "`v'" (_b[`v']) (_se[`v']) `NS' `R' "`y'" "detrended"
        local t = _b[`v']/_se[`v']
        post `R' ("`y'") ("detrended") ("`v'") (_b[`v']) (_se[`v']) ///
            (`t') (2*ttail(`NS'-1, abs(`t'))) (`nobs') (`NS')
    }

    * (6) balanced event-time: only shocks that actually have a rel=-2 cell, so
    * the placebo and the post path are estimated on the same set of shocks
    quietly levelsof stack_id if has_m2 == 1, local(sm2)
    local NSM2 : word count `sm2'
    di as text _newline "(6) EVENT STUDY on shocks WITH a rel=-2 cell (`NSM2' shocks)"
    quietly reghdfe `y' d_m2 d_0 d_p1 d_p2 if has_m2 == 1, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in d_m2 d_0 d_p1 d_p2 {
        local lab = cond("`v'"=="d_m2","rel=-2", cond("`v'"=="d_0","rel= 0", ///
                    cond("`v'"=="d_p1","rel=+1","rel=+2")))
        _rep "`lab' x dose" (_b[`v']) (_se[`v']) `NSM2' `R' "`y'" "es_bal"
        local t = _b[`v']/_se[`v']
        post `R' ("`y'") ("es_bal") ("`lab'") (_b[`v']) (_se[`v']) ///
            (`t') (2*ttail(`NSM2'-1, abs(`t'))) (`nobs') (`NSM2')
    }

    * (5) well-measured stacks only (ShakeMap coverage 100% from 2013)
    quietly levelsof stack_id if ev_year >= 2013, local(s13)
    local NS13 : word count `s13'
    di as text _newline "(5) POST-2013 STACKS ONLY (`NS13' shocks)"
    quietly reghdfe `y' post_dose if ev_year >= 2013, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    _rep "post_dose" (_b[post_dose]) (_se[post_dose]) `NS13' `R' "`y'" "post2013"
    local t = _b[post_dose]/_se[post_dose]
    post `R' ("`y'") ("post2013") ("post_dose") (_b[post_dose]) (_se[post_dose]) ///
        (`t') (2*ttail(`NS13'-1, abs(`t'))) (`nobs') (`NS13')
end

foreach y in conflict_gate conflict_ws conflict_any conflict_warga {
    capture confirm variable `y'
    if !_rc  _block `y' `R' `NS' "`BXP'"
}

postclose `R'
use "3. temp/_within_dose_v3.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
order outcome spec term b se t p sig n_obs n_stack
export delimited using "5. output/tables/tab_within_event_dose_v3.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_dose_v3.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  Primary outcome conflict_gate (same question every wave 2005-2024)."
di as text "  All p-values use the t-distribution on (shocks - 1) df."
di as text "  Spec (2) rel=-2 is the placebo. Spec (3) asks whether conditioning on"
di as text "  baseline type removes it. If rel=-2 stays large in (3), the dose"
di as text "  gradient is confounded by something baseline covariates do not capture."
di as text _dup(78) "="
di as text "==== zz_within_event_dose_v3 DONE  $S_DATE $S_TIME ===="
log close
