********************************************************************************
* zz_within_event_twopre_v9.do
* A SECOND pre-period for the within-earthquake design, on a balanced composition.
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_twopre_v9.do"
*
* WHY THIS FILE EXISTS. v7 and v8 established the binding constraint on this
* design and it is not the estimate: it is the pre-period. With ONE pre-period
* (rel=-1 reference, rel=-2 the only pre-coefficient) the pre-test cannot see a
* linear trend 2.3 to 5.2 times the effect, and the HonestDiD breakdown Mbar is
* below 0.5 for the one outcome that clears zero at all. Those two facts are the
* same fact: a design cannot be asked to rule out what it has no power to see.
*
* Measuring that constraint again would not move it. Relaxing it means getting a
* second pre-period, which is what this file does.
*
* TWO CHANGES, both structural.
*   (1) The event window widens from [-2,+2] to [-3,+2], so numpre becomes 2.
*       That doubles the pre-test's information and, for the first time, makes
*       the HonestDiD SMOOTHNESS restriction estimable: it bounds the second
*       difference of the trend and therefore needs two pre-periods, which is
*       why v8 could only run relative magnitudes.
*   (2) The estimation sample becomes BALANCED in event time. Under esamp the
*       rel=-2 placebo is identified off 16 of the 22 shocks while the post
*       coefficients use all 22, so a quiet placebo can be composition rather
*       than an absent pre-trend. esamp2 keeps only shocks carrying a rel=-3 cell
*       inside waves 3-8, so every reported coefficient comes from the same
*       shocks.
*
* THE COST IS REAL AND IS REPORTED. Requiring a rel=-3 cell inside waves 3-8
* means onset wave >= 6, which is 14 shocks rather than 22. Standard errors
* widen and the estimand shifts toward later, better-measured earthquakes. Both
* samples are therefore estimated side by side on the same specification, so the
* reader can see what the balance costs rather than being asked to trust it.
*
* WHAT IS REPORTED
*   A. the event study on both samples, side by side
*   B. a joint test of the two placebos on the balanced sample
*   C. Roth (2022) power with numpre=2, against the v7 numbers at numpre=1
*   D. HonestDiD relative magnitudes AND smoothness on the balanced sample
*
* Stack construction is otherwise inherited unchanged from zz_within_event_did_v5.do.
*
* Output: 5. output/tables/tab_within_event_twopre_v9.csv
*         2. log/zz_within_event_twopre_v9.log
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
log using "2. log/zz_within_event_twopre_v9.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake TWO PRE-PERIODS, balanced composition  v9   $S_DATE $S_TIME"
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
    export delimited using "5. output/tables/tab_within_event_shockgroups_v9.csv", replace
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

* ---- balance verification, per window --------------------------------------
capture program drop _balchk
program define _balchk, rclass
    args smp nm
    quietly levelsof stack_id if `smp', local(ss)
    local NS_ : word count `ss'
    quietly count if `smp'
    di as text _newline "  [`nm'] rows=" r(N) "  shocks=`NS_'"
    local ok = 1
    quietly levelsof rel if `smp', local(rr)
    foreach r of local rr {
        quietly levelsof stack_id if `smp' & rel == `r', local(sr)
        local nsr : word count `sr'
        di as text "    rel = " %3.0f `r' " : " %3.0f `nsr' " shocks"
        if `nsr' != `NS_' local ok = 0
    }
    if `ok' di as text "    -> BALANCED: every cell uses all `NS_' shocks"
    else    di as error "    -> NOT balanced"
    return scalar NS = `NS_'
    return scalar ok = `ok'
end

di as text _newline _dup(78) "-"
di as text "BALANCE VERIFICATION"
di as text _dup(78) "-"
_balchk esamp2 "bal14 / cells -3..0"
local NSE2 = r(NS)
_balchk esamp3 "bal11 / cells -3..+1"
local NSE3 = r(NS)

capture which pretrends
local HAVE_PT = (_rc == 0)
capture which honestdid
local HAVE_HD = (_rc == 0)

tempname R
postfile `R' str20 outcome str10 sample str8 term double(b se t p) ///
    long n_obs int n_stack double base using "3. temp/_within_twopre_v9.dta", replace

local FOCAL conflict_desa conflict_gate conflict_intergroup

foreach y of local FOCAL {
    capture confirm variable `y'
    if _rc continue

    di as text _newline(2) _dup(78) "="
    di as text "OUTCOME = `y'"
    di as text _dup(78) "="

    * ---------- A. the v5-v8 unbalanced benchmark ----------
    quietly summarize `y' if esamp1
    local base = r(mean)
    quietly reghdfe `y' dm2_s d0_s dp1_s dp2_s if esamp1, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    di as text _newline "  [unbal22] shocks=`NSE'  N=`nobs'  base=" %7.5f `base'
    foreach v in dm2_s d0_s dp1_s dp2_s {
        local b = _b[`v']
        local se = _se[`v']
        local p = 2*ttail(`NSE'-1, abs(`b'/`se'))
        di as text "    " %-7s "`v'" " = " %10.7f `b' " (" %9.7f `se' ")  p=" %6.4f `p'
        post `R' ("`y'") ("unbal22") ("`v'") (`b') (`se') (`b'/`se') (`p') (`nobs') (`NSE') (`base')
    }

    * ---------- B. the two balanced windows ----------
    forvalues k = 2/3 {
        local smp  = cond(`k'==2, "esamp2", "esamp3")
        local lab  = cond(`k'==2, "bal14", "bal11")
        local NS_  = cond(`k'==2, `NSE2', `NSE3')
        local TERMS = cond(`k'==2, "dm3_s dm2_s d0_s", "dm3_s dm2_s d0_s dp1_s")
        local npost = cond(`k'==2, 1, 2)

        quietly summarize `y' if `smp'
        local base = r(mean)
        quietly reghdfe `y' `TERMS' if `smp', absorb(sv sw) vce(cluster stack_id)
        local nobs = e(N)
        di as text _newline "  [`lab'] shocks=`NS_'  N=`nobs'  base=" %7.5f `base'
        foreach v of local TERMS {
            local b = _b[`v']
            local se = _se[`v']
            local p = 2*ttail(`NS_'-1, abs(`b'/`se'))
            local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
            di as text "    " %-7s "`v'" " = " %10.7f `b' " (" %9.7f `se' ")  p=" %6.4f `p' "  `star'"
            post `R' ("`y'") ("`lab'") ("`v'") (`b') (`se') (`b'/`se') (`p') (`nobs') (`NS_') (`base')
        }
        quietly test dm3_s dm2_s
        di as text "    joint placebo F(" %2.0f r(df) "," %4.0f r(df_r) ") = " %6.3f r(F) "   p = " %6.4f r(p)
        post `R' ("`y'") ("`lab'") ("jointF") (r(F)) (.) (.) (r(p)) (`nobs') (`NS_') (`base')

        * ---------- C + D. power and sensitivity, numpre = 2 ----------
        local K = `npost' + 2
        matrix bv = J(1, `K', .)
        local i = 0
        foreach v of local TERMS {
            local ++i
            matrix bv[1,`i'] = _b[`v']
        }
        matrix Vfull = e(V)
        matrix Vv = J(`K', `K', .)
        forvalues a = 1/`K' {
            local va : word `a' of `TERMS'
            forvalues bq = 1/`K' {
                local vb : word `bq' of `TERMS'
                matrix Vv[`a',`bq'] = Vfull["`va'","`vb'"]
            }
        }

        if `HAVE_PT' {
            capture noisily pretrends, power(0.50) numpre(2) b(bv) v(Vv)
            if !_rc {
                local sl = r(slope)
                di as text "    Roth(2022) slope at 50% power = " %10.7f `sl'
                post `R' ("`y'") ("`lab'") ("slope50") (`sl') (.) (.) (.) (`nobs') (`NS_') (`base')
            }
            else di as error "    pretrends failed rc=" _rc
        }

        if `HAVE_HD' {
            matrix lvec = J(`npost', 1, 1/`npost')
            * The two restrictions take M on DIFFERENT scales and cannot share an
            * mvec. For delta(rm), M is a multiple of the observed pre-period
            * violation, so 0 to 2 is the natural grid. For delta(sd), M is an
            * ABSOLUTE bound on the second difference of the trend, in outcome
            * units. On a binary outcome with a base rate near 0.02, feeding it
            * 0.5 to 2 asks whether the result survives a curvature of 50 to 200
            * percentage points, which it trivially cannot: the first v9 run
            * returned intervals of +/- 0.5 to +/- 2 and they were meaningless.
            * The sd grid is therefore scaled to the outcome, spanning zero to
            * about half the base rate.
            foreach dl in rm sd {
                local mv = cond("`dl'"=="rm", "0 0.5 1 1.5 2", "0 0.0025 0.005 0.0075 0.01")
                capture noisily honestdid, numpre(2) b(bv) vcov(Vv) l_vec(lvec) ///
                    delta(`dl') mvec(`mv') omit matasave(H9`dl'`k')
                if !_rc {
                    capture mata: st_matrix("hd9", H9`dl'`k'.CI)
                    if !_rc {
                        di as text "    HonestDiD delta(`dl'):"
                        local nr = rowsof(hd9)
                        forvalues r = 1/`nr' {
                            local mb = hd9[`r',1]
                            local lo = hd9[`r',2]
                            local hi = hd9[`r',3]
                            local ex = cond(`lo' > 0 | `hi' < 0, "excludes 0", "")
                            di as text "      Mbar=" %7.4f `mb' "  [" %9.6f `lo' ", " %9.6f `hi' "]  `ex'"
                            post `R' ("`y'") ("`lab'") ("hd_`dl'") (`mb') (`lo') (`hi') (.) (`nobs') (`NS_') (`base')
                        }
                    }
                }
                else di as error "    honestdid delta(`dl') failed rc=" _rc
            }
        }
    }
}

postclose `R'
use "3. temp/_within_twopre_v9.dta", clear
export delimited using "5. output/tables/tab_within_event_twopre_v9.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_twopre_v9.csv"


* ============================================================================
* LaTeX table: the three samples side by side.
* Built here rather than by hand so the table cannot drift from the estimates,
* and built for BOTH focal outcomes because the paper's focal outcome is
* conflict_desa on substantive grounds (the v4 decomposition) while
* conflict_gate is the definition-stable series. Presenting one without the
* other would let a reader think the choice was made on p-values.
* ============================================================================
capture file close ft
file open ft using "5. output/tables/tab_within_event_twopre_nb2005.tex", write text replace
file write ft "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write ft "\begin{tabular}{lccc}" _n
file write ft "\toprule" _n
file write ft " & (1) & (2) & (3) \\" _n
file write ft " & Unbalanced & Balanced & Balanced \\" _n
file write ft " & \([-2,+2]\) & \([-3,0]\) & \([-3,+1]\) \\" _n
file write ft "\midrule" _n

foreach y in conflict_desa conflict_gate {
    local ylab = cond("`y'"=="conflict_desa", "Panel A. Village-vs-village conflict", ///
                                              "Panel B. Definition-stable conflict gate")
    file write ft "\multicolumn{4}{l}{\emph{`ylab'}} \\" _n
    file write ft "\midrule" _n

    foreach tm in dm3_s dm2_s d0_s dp1_s dp2_s {
        local rl = cond("`tm'"=="dm3_s","Event time \(-3\)", ///
                   cond("`tm'"=="dm2_s","Event time \(-2\)", ///
                   cond("`tm'"=="d0_s", "Event time \(0\)",  ///
                   cond("`tm'"=="dp1_s","Event time \(+1\)", "Event time \(+2\)"))))
        local line "`rl'"
        local sline " "
        foreach sm in unbal22 bal14 bal11 {
            quietly count if outcome=="`y'" & sample=="`sm'" & term=="`tm'"
            if r(N) == 0 {
                local line "`line' & ---"
                local sline "`sline' & "
            }
            else {
                quietly summarize b if outcome=="`y'" & sample=="`sm'" & term=="`tm'", meanonly
                local bb = r(mean)
                quietly summarize se if outcome=="`y'" & sample=="`sm'" & term=="`tm'", meanonly
                local ss = r(mean)
                quietly summarize p if outcome=="`y'" & sample=="`sm'" & term=="`tm'", meanonly
                local pp = r(mean)
                local st = cond(`pp'<0.01,"\sym{***}", cond(`pp'<0.05,"\sym{**}", cond(`pp'<0.10,"\sym{*}","")))
                local line = "`line' & \(" + string(`bb',"%6.4f") + "\)`st'"
                local sline = "`sline' & (\(" + string(`ss',"%6.4f") + "\))"
            }
        }
        file write ft "`line' \\" _n
        file write ft "`sline' \\" _n
    }

    file write ft "\midrule" _n
    * diagnostics row block
    foreach dg in shocks nobs base jointF slope50 ratio hdrm {
        local dl = cond("`dg'"=="shocks","Earthquakes (clusters)", ///
                   cond("`dg'"=="nobs",  "Observations",           ///
                   cond("`dg'"=="base",  "Baseline mean",          ///
                   cond("`dg'"=="jointF","Joint placebo \(p\)",    ///
                   cond("`dg'"=="slope50","Detectable slope, 50\% power", ///
                   cond("`dg'"=="ratio", "\quad as share of the \(t=0\) effect", ///
                                         "HonestDiD breakdown \(\bar{M}\)"))))))
        local line "`dl'"
        foreach sm in unbal22 bal14 bal11 {
            quietly count if outcome=="`y'" & sample=="`sm'"
            if r(N) == 0 {
                local line "`line' & ---"
                continue
            }
            if "`dg'" == "shocks" {
                quietly summarize n_stack if outcome=="`y'" & sample=="`sm'", meanonly
                local line = "`line' & " + string(r(mean),"%3.0f")
            }
            else if "`dg'" == "nobs" {
                quietly summarize n_obs if outcome=="`y'" & sample=="`sm'" & term=="d0_s", meanonly
                local line = "`line' & " + string(r(mean),"%9.0fc")
            }
            else if "`dg'" == "base" {
                quietly summarize base if outcome=="`y'" & sample=="`sm'", meanonly
                local line = "`line' & \(" + string(r(mean),"%5.4f") + "\)"
            }
            else if "`dg'" == "jointF" {
                quietly count if outcome=="`y'" & sample=="`sm'" & term=="jointF"
                if r(N) == 0  local line "`line' & ---"
                else {
                    quietly summarize p if outcome=="`y'" & sample=="`sm'" & term=="jointF", meanonly
                    local line = "`line' & \(" + string(r(mean),"%4.2f") + "\)"
                }
            }
            else if "`dg'" == "slope50" {
                quietly count if outcome=="`y'" & sample=="`sm'" & term=="slope50"
                if r(N) == 0  local line "`line' & ---"
                else {
                    quietly summarize b if outcome=="`y'" & sample=="`sm'" & term=="slope50", meanonly
                    local line = "`line' & \(" + string(r(mean),"%6.4f") + "\)"
                }
            }
            else if "`dg'" == "ratio" {
                quietly count if outcome=="`y'" & sample=="`sm'" & term=="slope50"
                if r(N) == 0  local line "`line' & ---"
                else {
                    quietly summarize b if outcome=="`y'" & sample=="`sm'" & term=="slope50", meanonly
                    local sl = r(mean)
                    quietly summarize b if outcome=="`y'" & sample=="`sm'" & term=="d0_s", meanonly
                    local e0 = r(mean)
                    local line = "`line' & \(" + string(abs(`sl'/`e0'),"%4.2f") + "\)"
                }
            }
            else {
                * "---" means HonestDiD was not run on this sample at all (numpre=1
                * there); "none" means it ran and nothing survived. Reporting the
                * first as the second would read as a failed test rather than an
                * absent one. And the breakdown is the LARGEST surviving Mbar, so
                * this takes r(max): an earlier version took r(mean) and printed
                * 0.25 where the true breakdown was 0.50.
                quietly count if outcome=="`y'" & sample=="`sm'" & term=="hd_rm"
                if r(N) == 0  local line "`line' & ---"
                else {
                    quietly count if outcome=="`y'" & sample=="`sm'" & term=="hd_rm" & (se > 0 | t < 0) & !missing(se) & !missing(b)
                    if r(N) == 0  local line "`line' & none"
                    else {
                        quietly summarize b if outcome=="`y'" & sample=="`sm'" & term=="hd_rm" & (se > 0 | t < 0) & !missing(se) & !missing(b)
                        local line = "`line' & \(" + string(r(max),"%4.2f") + "\)"
                    }
                }
            }
        }
        file write ft "`line' \\" _n
    }
    file write ft "\midrule" _n
}

file write ft "\bottomrule" _n
file write ft "\multicolumn{4}{p{0.92\textwidth}}{\footnotesize\textit{Notes:} Each column" _n
file write ft " compares villages shaken at MMI\(\geq\)VI to villages inside the same" _n
file write ft " earthquake footprint shaken less, with earthquake\(\times\)village and" _n
file write ft " earthquake\(\times\)wave fixed effects and standard errors clustered on the" _n
file write ft " earthquake. Event time \(-1\) is the reference period. Column (1) uses every" _n
file write ft " earthquake retaining a pre-period, so the event-time \(-3\) cell is unavailable" _n
file write ft " and the \(-2\) placebo is identified off a subset of the earthquakes that" _n
file write ft " produce the post-treatment path. Columns (2) and (3) require a full pre-period" _n
file write ft " window, so every event-time cell is drawn from the same earthquakes; this" _n
file write ft " restricts the sample to earthquakes first striking in 2015 or later, which are" _n
file write ft " also the earthquakes for which USGS ShakeMap coverage is complete. The" _n
file write ft " detectable slope is the linear pre-trend the placebo test would reject half the" _n
file write ft " time \citep{roth2022}; the row beneath rescales it by the estimated effect, so a" _n
file write ft " value below one means the test can see trends smaller than the effect. The" _n
file write ft " breakdown \(\bar{M}\) is the largest violation, as a multiple of the observed" _n
file write ft " pre-period violation, at which the robust confidence set still excludes zero" _n
file write ft " \citep{rambachan_roth2023}. \sym{*} \(p<0.1\), \sym{**} \(p<0.05\)," _n
file write ft " \sym{***} \(p<0.01\).} \\" _n
file write ft "\end{tabular}" _n
file close ft
di as text _newline "Saved: 5. output/tables/tab_within_event_twopre_nb2005.tex"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  unbal22 is the v5-v8 sample: 22 shocks, ONE pre-period, and a"
di as text "  placebo identified off 16 of the 22 shocks that produce the post"
di as text "  path. bal14 and bal11 have TWO pre-periods and every event-time"
di as text "  cell drawn from the same shocks."
di as text "  For hd_ rows, b holds Mbar and se/t hold the interval bounds."
di as text "  If the post coefficients hold across the three samples, balance"
di as text "  costs precision and nothing else. If they move, the unbalanced"
di as text "  estimate was partly composition."
di as text _dup(78) "="
di as text "==== zz_within_event_twopre_v9 DONE  $S_DATE $S_TIME ===="
log close
