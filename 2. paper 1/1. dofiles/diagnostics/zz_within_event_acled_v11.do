********************************************************************************
* zz_within_event_acled_v11.do
* Does conflict that does NOT pass through the village head fall the same way?
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_acled_v11.do"
*
* WHY THIS FILE EXISTS. zz_within_event_reporting_v10.do ruled out the mechanical
* version of the reporting-artifact story (enumeration quality does not shift at
* the damage threshold) but could not close the behavioural version: the items
* that move against conflict do so without significance. The only test that
* settles it uses an outcome the kepala desa does not report. ACLED records
* events from news sources, so it cannot be suppressed by a disrupted village
* administration.
*
* THE FEASIBILITY CONSTRAINT, AND IT IS SEVERE. ACLED covers Indonesia from 2015,
* which reaches PODES waves 6, 7 and 8 only (2018, 2021, 2024). A within-event
* DiD needs a pre-period inside those waves, so only shocks with onset wave >= 7
* qualify. Worse, the outcome is very rare: acled_event_wave_nb2005.csv holds 537
* positive village-waves in total, a base rate near 0.4 percent against roughly
* 2 percent for the PODES series.
*
* This file therefore reports the MINIMUM DETECTABLE EFFECT alongside every
* estimate. A null here is only informative if the design could have detected an
* effect of the size PODES reports; if it could not, the honest conclusion is
* that the cross-check is unavailable, not that it passed or failed.
*
* LIKE FOR LIKE, OR THE TEST MEANS NOTHING. The PODES outcomes are re-estimated
* on exactly the ACLED-feasible sample. Comparing ACLED on a handful of shocks
* against PODES on fourteen would confound the instrument with the sample, which
* is the very confusion this file exists to resolve.
*
* Stack construction inherited unchanged from zz_within_event_twopre_v9.do.
*
* Output: 5. output/tables/tab_within_event_acled_v11.csv
*         2. log/zz_within_event_acled_v11.log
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
log using "2. log/zz_within_event_acled_v11.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake ACLED CROSS-CHECK  v11   $S_DATE $S_TIME"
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
    export delimited using "5. output/tables/tab_within_event_shockgroups_v11.csv", replace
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
        * v9 widens the window by ONE pre-period. v5-v8 used [-2,2], which left
        * numpre=1 and a pre-test that v7 showed to be near-uninformative.
        keep if inrange(rel, -3, 2)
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
gen dm3_s = (rel == -3) * D_strong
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

* ---- the BALANCED two-pre sample -------------------------------------------
* esamp keeps any shock with SOME pre-period inside waves 3-8, so its rel=-2
* placebo is identified off a subset of shocks while the post coefficients use
* all of them: placebo and post path are not the same composition, and v5 flagged
* this without the headline event study acting on it. esamp2 keeps only shocks
* that carry a rel=-3 cell inside waves 3-8 (onset wave >= 6), so BOTH pre-periods
* and every post period come from exactly the same shocks.
bysort stack_id: egen byte has_m3_w38 = max(w38 == 1 & rel == -3)
gen byte esamp2 = (w38 == 1 & has_m3_w38 == 1)

* A fully balanced [-3,+2] window is INFEASIBLE on a 7-wave panel, and the first
* v9 run proved it rather than assuming it: rel=-3 needs onset>=6 while rel=+2
* needs onset<=6, so only onset==6 qualifies and that is 5 shocks. The observed
* cell counts were -3:14, -2:14, -1:14, 0:14, +1:11, +2:5. The PRE side is
* therefore perfectly balanced at 14 shocks and the imbalance is entirely on the
* post side, which is the opposite of the original defect and far less damaging,
* since the placebo comparison is now like-for-like.
* Two balanced windows are carried instead of one, and the trade-off is reported
* rather than resolved by fiat:
*   esamp2 = 14 shocks, cells -3..0  (two pre-periods, immediate effect only)
*   esamp3 = 11 shocks, cells -3..+1 (two pre-periods, and rel=+1, which is where
*            conflict_desa's effect was strongest in v5: -0.0123, p=0.040)
bysort stack_id: egen byte has_p1_w38 = max(w38 == 1 & rel == 1)
replace esamp2 = (w38 == 1 & has_m3_w38 == 1 & inrange(rel, -3, 0))
gen byte esamp3 = (w38 == 1 & has_m3_w38 == 1 & has_p1_w38 == 1 & inrange(rel, -3, 1))

* The v5-v8 benchmark, reproduced EXACTLY. Widening the window to [-3,+2] also
* widened `esamp', which would silently add rel=-3 rows to the benchmark and make
* it a different number from the one v5 reported (N went 301,354 -> 342,966 on the
* first v9 run, which is how this was caught). esamp1 pins the benchmark back to
* the [-2,+2] window so the three samples differ in composition, not in window.
gen byte esamp1 = (w38 == 1 & has_pre_w38 == 1 & inrange(rel, -2, 2))
quietly levelsof stack_id if esamp1, local(s1)
local NSE : word count `s1'

* ============================================================================
* ACLED, merged and zero-filled
* ============================================================================
* The ACLED file lists only village-waves WITH at least one recorded event, so a
* non-match is a true zero, not missing data. It is zero-filled only inside the
* waves ACLED actually covers; outside them the outcome stays missing, because a
* zero there would mean "no newspaper coverage existed", not "no event occurred".
preserve
    import delimited "3. temp/acled_event_wave_nb2005.csv", clear stringcols(1)
    replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
    keep id_parent_2003 year_podes d_any d_riots d_mobviol
    destring year_podes d_any d_riots d_mobviol, replace force
    gen int wave_num = .
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024
    drop year_podes
    bysort id_parent_2003 wave_num: keep if _n == 1
    tempfile acled
    save `acled'
restore
merge m:1 id_parent_2003 wave_num using `acled', keep(master match) nogenerate
foreach v in d_any d_riots d_mobviol {
    replace `v' = 0 if missing(`v') & inrange(wave_num, 6, 8)
}

* ---- the ACLED-feasible sample ---------------------------------------------
gen byte w68 = inrange(wave_num, 6, 8)
bysort stack_id: egen byte has_pre_acled = max(w68 == 1 & rel < 0)
gen byte esampA = (w68 == 1 & has_pre_acled == 1)

quietly levelsof stack_id if esampA, local(sa)
local NSA : word count `sa'
quietly count if esampA
di as text _newline _dup(78) "-"
di as text "ACLED-FEASIBLE SAMPLE (waves 6-8, shocks with a pre-period inside them)"
di as text _dup(78) "-"
di as text "  rows: " r(N) "   shocks: `NSA'"
tabulate rel if esampA

if `NSA' < 3 {
    di as error "  fewer than 3 shocks: the cross-check is not estimable. Stopping."
    log close
    exit 0
}

di as text _newline "  base rates on this sample:"
foreach v in d_any d_riots d_mobviol conflict_desa conflict_gate {
    quietly summarize `v' if esampA
    di as text "    " %-16s "`v'" " mean=" %8.5f r(mean) "  N=" %9.0f r(N)
}

tempname A
postfile `A' str16 outcome str10 source double(b se t p base mde80) ///
    long n_obs int n_stack using "3. temp/_within_acled_v11.dta", replace

di as text _newline(2) _dup(78) "="
di as text "SAME SPECIFICATION, TWO INSTRUMENTS, ONE SAMPLE"
di as text _dup(78) "="
foreach y in conflict_desa conflict_gate d_any d_riots d_mobviol {
    capture confirm variable `y'
    if _rc continue
    local src = cond(substr("`y'",1,2)=="d_", "ACLED", "PODES")

    quietly summarize `y' if esampA
    local base = r(mean)
    quietly reghdfe `y' post_strong if esampA, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    local b  = _b[post_strong]
    local se = _se[post_strong]
    local t  = `b'/`se'
    local p  = 2*ttail(`NSA'-1, abs(`t'))
    * minimum detectable effect at 80% power, two-sided 5%: (1.96 + 0.84) x SE
    local mde80 = 2.80 * `se'
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "  " %-14s "`y'" " [" %-5s "`src'" "]  b=" %10.7f `b' " (" %9.7f `se' ")" ///
        "  p=" %6.4f `p' " `star'"
    di as text "                   base=" %8.5f `base' "   MDE(80%)=" %9.6f `mde80' ///
        "  = " %7.1f (100*`mde80'/`base') "% of base"
    post `A' ("`y'") ("`src'") (`b') (`se') (`t') (`p') (`base') (`mde80') (`nobs') (`NSA')
}

postclose `A'
use "3. temp/_within_acled_v11.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
export delimited using "5. output/tables/tab_within_event_acled_v11.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_acled_v11.csv"

* ---- is a null here informative? -------------------------------------------
di as text _newline(2) _dup(78) "="
di as text "IS THE CROSS-CHECK INFORMATIVE?"
di as text _dup(78) "="
quietly summarize b if outcome == "conflict_desa", meanonly
local podes_b = abs(r(mean))
quietly summarize base if outcome == "conflict_desa", meanonly
local podes_base = r(mean)
local podes_rel = `podes_b'/`podes_base'
di as text "  PODES conflict_desa on this sample: |b| = " %8.5f `podes_b' ///
    " = " %6.1f (100*`podes_rel') "% of its base"
foreach v in d_any d_riots d_mobviol {
    quietly count if outcome == "`v'"
    if r(N) == 0 continue
    quietly summarize mde80 if outcome == "`v'", meanonly
    local m = r(mean)
    quietly summarize base if outcome == "`v'", meanonly
    local bs = r(mean)
    local mde_rel = `m'/`bs'
    * The MDE alone is not the whole answer, and reading only the MDE loses the
    * finding. Power asks what the design COULD have detected; the realised
    * confidence interval asks what it DID exclude. Because the ACLED point
    * estimates landed positive, their intervals can exclude a proportionally
    * equivalent decline even where power for that effect is below 80 percent.
    * Both are reported, because they answer different questions.
    quietly summarize b if outcome == "`v'", meanonly
    local ab = r(mean)
    quietly summarize se if outcome == "`v'", meanonly
    local ase = r(mean)
    local alo = `ab' - 1.96*`ase'
    local ahi = `ab' + 1.96*`ase'
    local target = -`podes_rel' * `bs'
    di as text "  `v': b=" %9.6f `ab' "  95% CI [" %9.6f `alo' ", " %9.6f `ahi' "]"
    di as text "     MDE(80%) = " %6.1f (100*`mde_rel') "% of its own base" ///
        cond(`mde_rel' <= `podes_rel', "  (adequate)", "  (below 80% power for a PODES-sized effect)")
    di as text "     a proportionally equivalent decline would be " %9.6f `target' ///
        " (" %5.2f abs((`ab'-`target')/`ase') " SE away)"
    if `target' < `alo' | `target' > `ahi' ///
        di as text "     -> the interval EXCLUDES a proportionally equivalent decline"
    else ///
        di as text "     -> the interval CONTAINS a proportionally equivalent decline;" ///
            " this outcome cannot discriminate"
}

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  The PODES rows are re-estimated on the ACLED-feasible sample, so any"
di as text "  difference between instruments is the instrument and not the sample."
di as text "  Read MDE(80%) BEFORE reading any ACLED p-value. A rare outcome on a"
di as text "  handful of shocks can return a confident-looking zero that no design"
di as text "  could have distinguished from the effect PODES reports."
di as text _dup(78) "="
di as text "==== zz_within_event_acled_v11 DONE  $S_DATE $S_TIME ===="
log close
