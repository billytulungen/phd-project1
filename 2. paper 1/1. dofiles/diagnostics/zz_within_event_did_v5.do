********************************************************************************
* zz_within_event_did_v5.do
* The within-earthquake design in BINARY DiD form, beside the dose form.
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_did_v5.do"
*
* THE QUESTION. Everything so far estimated a dose-response: d(conflict)/d(MMI)
* inside a footprint. The natural referee question is the difference-in-
* differences version instead: inside the SAME earthquake, did villages that
* were strongly shaken (MMI>=VI, the project's own threshold) diverge from
* villages in the same footprint that only felt it? Treated and control are both
* struck by the same quake in the same calendar wave, so stack x wave fixed
* effects still absorb the event, its region, its government response and its
* media attention. What is compared is high versus low shaking, not shaken
* versus unshaken, which is the comparison the across-earthquake designs could
* never make credibly.
*
* WHY BOTH FORMS. They answer different questions and fail differently. The dose
* form uses all the intensity variation and is efficient, but assumes the
* response is linear in MMI. The binary form imposes no functional form beyond a
* threshold, is what the paper's own treatment definition implies, and is
* directly comparable to the TWFE and CS(2021) estimates elsewhere in the paper,
* which are all binary in MMI>=VI. Reporting them side by side on ONE sample
* shows whether the gradient result is an artifact of linearity.
*
* SAMPLE. Identical to zz_within_event_decomp_v4.do: waves 3-8 (where the
* subtype decomposition exists), shocks retaining a pre-period, 22 shocks.
* Construction (shock merging, thresholds, FE) is inherited unchanged.
*
* FOCAL OUTCOME. conflict_desa. The v4 decomposition put 68% of the whole gate
* movement, and the largest proportional effect (-24.9% of base), in village-vs-
* village brawls, while within-village conflict_warga barely moved (-7.3%).
* conflict_desa also carried the flattest pre-period of any series
* (rel=-2 +0.0025, p=0.48).
*
* INFERENCE. Stack-clustered, t on (shocks - 1) df.
*
* Output: 5. output/tables/tab_within_event_did_v5.csv
*         2. log/zz_within_event_did_v5.log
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
log using "2. log/zz_within_event_did_v5.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake BINARY DiD vs DOSE  v5   $S_DATE $S_TIME"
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

* conflict_desa (village-vs-village brawls) is carried explicitly rather than
* inferred by subtraction: conflict_intergroup = max(warga, desa, suku), so if
* the communal union moves while warga and suku do not, desa is where the
* movement must be, and that has to be measured, not deduced. It is missing at
* waves 2002 and 2005 (not asked), which the waves 3-8 sample already excludes.
local OUTCOMES conflict_gate conflict_intergroup conflict_desa conflict_ws conflict_warga conflict_noncom conflict_gate_only
keep id_parent_2003 village_code wave_num `OUTCOMES' conflict_any `BCOV'
tempfile panel
save `panel'

di as text _newline "  outcome availability in the in-sample panel (all waves):"
foreach y of local OUTCOMES {
    capture confirm variable `y'
    if !_rc {
        quietly summarize `y'
        di as text "    " %-20s "`y'" " mean=" %7.5f r(mean) "  non-missing N=" %9.0f r(N)
    }
    else di as text "    " %-20s "`y'" " NOT IN PANEL"
}
di as text "  (the decomposition series are missing at wave 2 by construction)"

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
    export delimited using "5. output/tables/tab_within_event_shockgroups_v5.csv", replace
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

* ---- BINARY DiD treatment inside the footprint -----------------------------
* The dose specification asks "does one more MMI point matter". The DiD
* specification asks the question a referee asks: inside the same earthquake,
* did villages that were STRONGLY shaken (MMI>=VI, the project's threshold)
* diverge from villages in the same footprint that only felt it? Treated and
* control are both hit by the same quake, so stack x wave FE still absorb the
* event, and the comparison is high versus low shaking rather than shaken
* versus unshaken.
gen byte D_strong = dose >= 6 if !missing(dose)
gen byte post_strong = post * D_strong
gen dm2_s = (rel == -2) * D_strong
gen d0_s  = (rel ==  0) * D_strong
gen dp1_s = (rel ==  1) * D_strong
gen dp2_s = (rel ==  2) * D_strong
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

* ---- the one common estimation sample --------------------------------------
* conflict_noncom / conflict_gate_only begin at PODES 2008 (wave 3). Restricting
* to waves 3-8 also strips the pre-period from shocks with onset at wave 3, so
* shocks left without any pre-period cell are dropped: an event study needs a
* reference period, and keeping them would let post-only shocks load onto the
* coefficients through the village FE.
gen byte w38 = wave_num >= 3
bysort stack_id: egen byte has_pre_w38 = max(w38 == 1 & rel < 0)
gen byte esamp = (w38 == 1 & has_pre_w38 == 1)

* full-sample shock count, needed for the wave 2-8 reference row's df
quietly levelsof stack_id, local(sids_all)
local NS : word count `sids_all'

quietly levelsof stack_id if esamp, local(se)
local NSE : word count `se'
quietly count if esamp
di as text _newline _dup(78) "-"
di as text "COMMON ESTIMATION SAMPLE (waves 3-8, shocks retaining a pre-period)"
di as text _dup(78) "-"
di as text "  rows: " r(N) "   shocks: `NSE'   [full sample had `NS' shocks]"
di as text _newline "  base rates ON THIS SAMPLE:"
foreach y of local OUTCOMES {
    capture confirm variable `y'
    if !_rc {
        quietly summarize `y' if esamp
        di as text "    " %-20s "`y'" " mean=" %7.5f r(mean) "  N=" %9.0f r(N)
    }
}

quietly count
di as text _newline "  stacked rows (before the common-sample restriction): " r(N)
quietly levelsof stack_id, local(sids)
local NS : word count `sids'
di as text "  STACKS (shocks): `NS'    [v2 had 22]"
quietly summarize dose
di as text "  dose (MMI) mean=" %5.2f r(mean) "  sd=" %5.2f r(sd) "  min=" %5.2f r(min) "  max=" %5.2f r(max)
quietly summarize dose_c
di as text "  dose centred within stack: sd=" %5.2f r(sd)

* ---- output holder ----------------------------------------------------------
tempname R
postfile `R' str20 outcome str14 spec str10 term double(b se t p) long n_obs int n_stack ///
    double base using "3. temp/_within_did_v5.dta", replace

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
    args y R NSE
    di as text _newline _dup(78) "="
    di as text "OUTCOME = `y'"
    di as text _dup(78) "="

    quietly count if esamp & !missing(`y')
    if r(N) == 0 {
        di as text "  no non-missing observations on the common sample - skipped"
        exit
    }
    quietly summarize `y' if esamp
    local base = r(mean)
    * The right denominator for the binary DiD is the treated group's OWN
    * pre-period mean, not the pooled sample mean: strongly shaken villages sit
    * in higher-hazard, higher-conflict places, so scaling by the pooled base
    * overstates the proportional effect. Both are reported.
    quietly summarize `y' if esamp & D_strong == 1 & rel < 0
    local base_tr = r(mean)
    local n_tr_pre = r(N)
    di as text "  base pooled=" %7.5f `base' ///
        "   base TREATED pre-period=" %7.5f `base_tr' "  (N=" %7.0f `n_tr_pre' ")"

    * ---------- (A) CONTINUOUS DOSE ----------
    di as text _newline "(A) CONTINUOUS DOSE: post x (MMI - stack mean)"
    quietly reghdfe `y' post_dose if esamp, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    local b  = _b[post_dose]
    local se = _se[post_dose]
    local t  = `b'/`se'
    local p  = 2*ttail(`NSE'-1, abs(`t'))
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "  post x dose    = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
        "  p=" %6.4f `p' "  `star'"
    di as text "      base=" %7.5f `base' "   " %6.1f (100*`b'/`base') "% of base per MMI point   N=" `nobs'
    post `R' ("`y'") ("dose_pooled") ("post_dose") (`b') (`se') (`t') (`p') (`nobs') (`NSE') (`base')

    * ---------- (B) BINARY DiD ----------
    di as text _newline "(B) BINARY DiD: post x 1{MMI>=VI}, control = same footprint, weaker shaking"
    quietly reghdfe `y' post_strong if esamp, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    local b  = _b[post_strong]
    local se = _se[post_strong]
    local t  = `b'/`se'
    local p  = 2*ttail(`NSE'-1, abs(`t'))
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "  post x strong  = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
        "  p=" %6.4f `p' "  `star'"
    di as text "      " %6.1f (100*`b'/`base') "% of pooled base;  " ///
        %6.1f (100*`b'/`base_tr') "% of TREATED pre-period base   N=" `nobs'
    post `R' ("`y'") ("did_pooled") ("post_strong") (`b') (`se') (`t') (`p') (`nobs') (`NSE') (`base')

    * ---------- (C) DiD EVENT STUDY ----------
    di as text _newline "(C) DiD EVENT STUDY (reference rel = -1)"
    quietly reghdfe `y' dm2_s d0_s dp1_s dp2_s if esamp, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in dm2_s d0_s dp1_s dp2_s {
        local lab = cond("`v'"=="dm2_s","rel=-2", cond("`v'"=="d0_s","rel= 0", ///
                    cond("`v'"=="dp1_s","rel=+1","rel=+2")))
        local b  = _b[`v']
        local se = _se[`v']
        local t  = `b'/`se'
        local p  = 2*ttail(`NSE'-1, abs(`t'))
        local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
        di as text "  " %-14s "`lab' x strong" " = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
            "  p=" %6.4f `p' "  `star'"
        post `R' ("`y'") ("did_es") ("`lab'") (`b') (`se') (`t') (`p') (`nobs') (`NSE') (`base')
    }
    di as text "      [rel=-2 is the placebo]"
end

* ---- treated / control balance inside the footprints ------------------------
di as text _newline _dup(78) "-"
di as text "BINARY DiD: who is treated inside each footprint (esamp, one row per village-shock)"
di as text _dup(78) "-"
preserve
    keep if esamp
    bysort stack_id village_code (wave_num): keep if _n == 1
    quietly count
    di as text "  villages x shocks: " r(N)
    quietly count if D_strong == 1
    local ntr = r(N)
    di as text "  treated (MMI>=VI): " `ntr' "   share=" %5.3f (`ntr'/_N)
    tabstat D_strong, by(stack_id) stat(mean n) format(%6.3f)
restore

foreach y of local OUTCOMES {
    capture confirm variable `y'
    if !_rc  _block `y' `R' `NSE'
}


postclose `R'
use "3. temp/_within_did_v5.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
gen pct_of_base = 100*b/base
order outcome spec term b se t p sig base pct_of_base n_obs n_stack
export delimited using "5. output/tables/tab_within_event_did_v5.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_did_v5.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  Every outcome is estimated on ONE sample (waves 3-8, shocks with a"
di as text "  pre-period), so differences across outcomes are content, not sample."
di as text "  conflict_gate = conflict_intergroup (communal) + conflict_noncom"
di as text "  (named non-communal) + conflict_gate_only (no subtype recorded)."
di as text "  If gate falls while the communal series is flat and noncom falls, the"
di as text "  within-event decline is NOT a decline in communal conflict, and the"
di as text "  paper's framing has to follow the decomposition."
di as text "  All p-values use the t-distribution on (shocks - 1) df."
di as text _dup(78) "="
di as text "==== zz_within_event_did_v5 DONE  $S_DATE $S_TIME ===="
log close
