********************************************************************************
* zz_within_event_ri_diag_v6c.do
* Is the v6 randomization test valid, or is its null distribution too tight?
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_ri_diag_v6c.do"
*
* THE PROBLEM. zz_within_event_inference_v6.do reshuffled MMI across villages
* inside each earthquake footprint and returned 0 of 300 draws at least as
* extreme, for all four statistics tested (conflict_desa and conflict_gate, dose
* and binary). A p-value pinned at the minimum the design can produce, in every
* cell, is a warning rather than a result.
*
* THE SUSPICION. That permutation imposes a null in which intensity lands on
* villages independently, but real shaking is spatially smooth: neighbouring
* villages get similar MMI because they are similar distances from the rupture.
* Village conflict is spatially correlated too. Breaking both correlations at
* once produces permuted estimates with far less spread than the true sampling
* distribution, so the test over-rejects. The project already has evidence that
* spatial structure matters enormously here: its spatially-structured placebo
* (tab_spatial_placebo_nb2005.csv) has a null SD of 0.008475 against a clustered
* SE of 0.003161, i.e. the structure-preserving null is 2.68 TIMES WIDER than
* the clustered SE. A naive reshuffle that instead yields a null much NARROWER
* than the clustered SE is behaving in the opposite direction.
*
* WHAT THIS FILE MEASURES. It repeats the v6 permutation but STORES every
* permuted coefficient instead of only counting exceedances, which v6 failed to
* do and which is why the problem could not be diagnosed from its output. It
* then reports the mean, SD, and range of the permuted distribution next to the
* cluster-robust SE of the real estimate.
*
* HOW TO READ IT. If SD(permuted) is close to or above the clustered SE, the
* permutation is a reasonable null and the v6 p-values stand. If SD(permuted) is
* far below the clustered SE, the null is artificially tight, the v6 p-values
* are invalid, and a design-based test here must preserve spatial structure
* (rotating or shifting the intensity field rather than shuffling villages).
*
* Output: 5. output/tables/tab_ri_diagnostic_v6c.csv
*         2. log/zz_within_event_ri_diag_v6c.log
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
log using "2. log/zz_within_event_ri_diag_v6c.log", replace text

di as text _dup(78) "="
di as text "RI VALIDITY DIAGNOSTIC  v6c   $S_DATE $S_TIME"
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
    export delimited using "3. temp/_shockgroups_v6c.csv", replace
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



* ============================================================================
* Permutation diagnostic: keep the draws, do not just count them
* ============================================================================
local B 50

preserve
    keep if esamp
    keep conflict_desa conflict_gate stack_id village_code wave_num sv sw post
    tempfile slim
    save `slim'
restore

preserve
    keep if esamp
    bysort stack_id village_code (wave_num): keep if _n == 1
    keep stack_id village_code dose
    sort stack_id village_code
    by stack_id: gen long pos_new = _n
    tempfile vsdose
    save `vsdose'
    keep stack_id pos_new dose
    rename dose dose_at_pos
    tempfile dosepos
    save `dosepos'
restore

* real estimates and their cluster-robust SEs
foreach y in conflict_desa conflict_gate {
    quietly reghdfe `y' post_dose if esamp, absorb(sv sw) vce(cluster stack_id)
    local ob_dose_`y' = _b[post_dose]
    local se_dose_`y' = _se[post_dose]
    quietly reghdfe `y' post_strong if esamp, absorb(sv sw) vce(cluster stack_id)
    local ob_did_`y'  = _b[post_strong]
    local se_did_`y'  = _se[post_strong]
}

tempname D
postfile `D' int rep double(bd_desa bs_desa bd_gate bs_gate) ///
    using "3. temp/_ri_draws_v6c.dta", replace

set seed 42
forvalues rep = 1/`B' {
    quietly {
        use `vsdose', clear
        gen double u = runiform()
        drop pos_new
        sort stack_id u
        by stack_id: gen long pos_new = _n
        merge 1:1 stack_id pos_new using `dosepos', nogenerate
        keep stack_id village_code dose_at_pos
        tempfile perm
        save `perm'

        use `slim', clear
        merge m:1 stack_id village_code using `perm', keep(match) nogenerate
        rename dose_at_pos dose_p
        bysort stack_id: egen double dpm = mean(dose_p)
        gen double dose_pc     = dose_p - dpm
        gen double post_dose_p = post * dose_pc
        gen byte  strong_p     = dose_p >= 6
        gen byte  post_str_p   = post * strong_p

        reghdfe conflict_desa post_dose_p, absorb(sv sw)
        local a = _b[post_dose_p]
        reghdfe conflict_desa post_str_p,  absorb(sv sw)
        local b = _b[post_str_p]
        reghdfe conflict_gate post_dose_p, absorb(sv sw)
        local c = _b[post_dose_p]
        reghdfe conflict_gate post_str_p,  absorb(sv sw)
        local d = _b[post_str_p]
    }
    post `D' (`rep') (`a') (`b') (`c') (`d')
    if mod(`rep',10)==0 di as text "    ... `rep' / `B'"
}
postclose `D'

use "3. temp/_ri_draws_v6c.dta", clear
di as text _newline(2) _dup(78) "="
di as text "PERMUTED NULL DISTRIBUTION vs CLUSTER-ROBUST SE"
di as text _dup(78) "="

tempname T
postfile `T' str20 outcome str6 spec double(observed se_cluster perm_mean perm_sd ///
    perm_min perm_max sd_ratio) using "3. temp/_ri_diag_v6c.dta", replace

foreach cell in "conflict_desa dose bd_desa" "conflict_desa did bs_desa" ///
                "conflict_gate dose bd_gate" "conflict_gate did bs_gate" {
    local y  : word 1 of `cell'
    local sp : word 2 of `cell'
    local v  : word 3 of `cell'
    local ob = cond("`sp'"=="dose", `ob_dose_`y'', `ob_did_`y'')
    local se = cond("`sp'"=="dose", `se_dose_`y'', `se_did_`y'')
    quietly summarize `v', detail
    local ratio = r(sd)/`se'
    di as text _newline "  `y'  (`sp')"
    di as text "    observed b        = " %10.7f `ob'
    di as text "    cluster-robust SE = " %10.7f `se'
    di as text "    permuted mean     = " %10.7f r(mean)
    di as text "    permuted SD       = " %10.7f r(sd)   "   <- compare with the SE above"
    di as text "    permuted range    = [" %10.7f r(min) ", " %10.7f r(max) "]"
    di as text "    SD(perm)/SE(clust)= " %6.3f `ratio'
    if `ratio' < 0.5 {
        di as error "    -> null far too tight: the v6 p-value for this cell is NOT valid"
    }
    post `T' ("`y'") ("`sp'") (`ob') (`se') (r(mean)) (r(sd)) (r(min)) (r(max)) (`ratio')
}
postclose `T'

use "3. temp/_ri_diag_v6c.dta", clear
export delimited using "5. output/tables/tab_ri_diagnostic_v6c.csv", replace
di as text _newline "Saved: 5. output/tables/tab_ri_diagnostic_v6c.csv"
di as text _newline "Benchmark: the project's spatially-structured placebo has"
di as text "SD(null)/SE(clustered) = 2.68 (tab_spatial_placebo_nb2005.csv)."
di as text "==== zz_within_event_ri_diag_v6c DONE  $S_DATE $S_TIME ===="
log close
