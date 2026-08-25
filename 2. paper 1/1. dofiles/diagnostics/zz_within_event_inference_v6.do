********************************************************************************
* zz_within_event_inference_v6.do
* Roth, Sant'Anna, Bilinski & Poe (2023) Table 1, question 3: inference when the
* number of treated clusters is small.
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_inference_v6.do"
*
* THE PROBLEM. The within-earthquake design identifies from 22 shocks. Every
* p-value reported so far uses a cluster-robust SE with the t distribution on 21
* degrees of freedom, and every one of them landed between 0.04 and 0.16. Roth et
* al. (2023, Table 1) ask directly whether there is "a large number of treated and
* untreated clusters sampled from a super-population". Here there is not, and the
* super-population is not even imaginable: these are the 22 earthquakes that
* actually struck Indonesian villages in the panel window, not a sample from a
* population of earthquakes. Their table gives two remedies and this file runs
* both.
*
* (1) WILD CLUSTER BOOTSTRAP. boottest with Webb weights and 9,999 replications,
*     clustered on shock, following the project convention already stated in
*     main.tex. This keeps the super-population framing but fixes the small-G
*     size distortion of the cluster-robust t test.
*
* (2) RANDOMIZATION INFERENCE, which is the design-based answer Roth et al.
*     recommend when the super-population cannot be imagined. The design-based
*     null here is sharp and physically meaningful: WITHIN a given earthquake's
*     footprint, the shaking intensity a village realises is set by distance,
*     depth and local geology. So we hold each shock's footprint and its entire
*     distribution of MMI fixed, and randomly reassign which village received
*     which intensity, B times. That asks exactly the right question: if the same
*     earthquake had distributed the same shaking over the same villages in a
*     different arrangement, how often would we recover an effect this large?
*     Village and stack-wave fixed effects, panel structure, outcome values and
*     the marginal distribution of dose are all preserved by construction.
*
* The permutation is done at the village-shock level, not the row level, so a
* village keeps one intensity across all of its waves exactly as in the real
* data. Both the continuous dose and the binary MMI>=VI treatment are permuted
* from the same draw, so the two specifications face the same null.
*
* FOCAL OUTCOMES. conflict_desa (village-vs-village), which the v4 decomposition
* identified as carrying 68% of the gate movement with the flattest pre-period,
* and conflict_gate as the headline comparison. The bootstrap runs on every
* outcome because it is cheap; randomization inference runs on the two focal ones
* because each replication re-estimates on ~301k rows.
*
* Output: 5. output/tables/tab_within_event_inference_v6.csv
*         2. log/zz_within_event_inference_v6.log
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
log using "2. log/zz_within_event_inference_v6.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake DESIGN-BASED INFERENCE  v6   $S_DATE $S_TIME"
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
    export delimited using "5. output/tables/tab_within_event_shockgroups_v6.csv", replace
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
* PART 1: wild cluster bootstrap (Webb weights, 9,999 reps, cluster = shock)
* ============================================================================
tempname R
postfile `R' str20 outcome str12 spec str14 method double(b se p ci_lo ci_hi) ///
    long n_obs int n_stack using "3. temp/_within_inf_v6.dta", replace

di as text _newline(2) _dup(78) "="
di as text "PART 1: WILD CLUSTER BOOTSTRAP  (webb, 9999 reps, cluster = shock)"
di as text _dup(78) "="

foreach y of local OUTCOMES {
    capture confirm variable `y'
    if _rc continue
    quietly count if esamp & !missing(`y')
    if r(N) == 0 continue

    di as text _newline _dup(78) "-"
    di as text "OUTCOME = `y'"
    di as text _dup(78) "-"

    foreach spec in dose did {
        local tv = cond("`spec'" == "dose", "post_dose", "post_strong")
        quietly reghdfe `y' `tv' if esamp, absorb(sv sw) vce(cluster stack_id)
        local nobs = e(N)
        local b  = _b[`tv']
        local se = _se[`tv']
        local t  = `b'/`se'
        local p_t = 2*ttail(`NSE'-1, abs(`t'))

        capture noisily boottest `tv', weight(webb) reps(9999) cluster(stack_id) ///
            seed(42) nograph level(95)
        if !_rc {
            local p_wcb = r(p)
            matrix CI = r(CI)
            local lo = CI[1,1]
            local hi = CI[1,2]
            di as text "  `spec': b=" %10.7f `b' "  cluster-t p=" %6.4f `p_t' ///
                "   WCB p=" %6.4f `p_wcb' "   WCB 95% CI [" %8.5f `lo' ", " %8.5f `hi' "]"
            post `R' ("`y'") ("`spec'") ("wildboot") (`b') (`se') (`p_wcb') (`lo') (`hi') (`nobs') (`NSE')
        }
        else {
            di as error "  `spec': boottest failed rc=" _rc
            post `R' ("`y'") ("`spec'") ("wildboot") (`b') (`se') (.) (.) (.) (`nobs') (`NSE')
        }
        post `R' ("`y'") ("`spec'") ("cluster_t") (`b') (`se') (`p_t') (.) (.) (`nobs') (`NSE')
    }
}

* ============================================================================
* PART 2: randomization inference, permuting intensity WITHIN each footprint
* ============================================================================
* B = 300 rather than the 500 used by the spatial placebo elsewhere in the
* project: each draw re-estimates four reghdfe models on ~301k rows with two
* high-dimensional fixed effects. 300 draws resolve p to about 0.003, which is
* far finer than needed to separate a p of 0.01 from the 0.13 the cluster-robust
* test reports.
local B 300
di as text _newline(2) _dup(78) "="
di as text "PART 2: RANDOMIZATION INFERENCE  (B = `B', intensity reshuffled within shock)"
di as text _dup(78) "="

* Slim analysis file, built once. Stata permits only one level of preserve, so
* the permutation machinery below works off tempfiles rather than nesting.
preserve
    keep if esamp
    keep conflict_desa conflict_gate stack_id village_code wave_num sv sw post
    tempfile slim
    save `slim'
    quietly count
    di as text "  estimation rows held for RI: " r(N)
restore

* One row per village-shock: this is the unit whose intensity gets reshuffled,
* so a village keeps one intensity across all its waves exactly as in real data.
preserve
    keep if esamp
    bysort stack_id village_code (wave_num): keep if _n == 1
    keep stack_id village_code dose
    sort stack_id village_code
    by stack_id: gen long pos_new = _n
    tempfile vsdose
    save `vsdose'
    quietly count
    di as text "  village-shock units permuted: " r(N)
    keep stack_id pos_new dose
    rename dose dose_at_pos
    tempfile dosepos
    save `dosepos'
restore

* observed statistics
foreach y in conflict_desa conflict_gate {
    quietly reghdfe `y' post_dose if esamp, absorb(sv sw) vce(cluster stack_id)
    local obs_dose_`y' = _b[post_dose]
    quietly reghdfe `y' post_strong if esamp, absorb(sv sw) vce(cluster stack_id)
    local obs_did_`y' = _b[post_strong]
    di as text "  observed `y': dose=" %10.7f `obs_dose_`y'' "   DiD=" %10.7f `obs_did_`y''
    local k_dose_`y' = 0
    local k_did_`y'  = 0
}

set seed 42
local ndraw = 0

forvalues rep = 1/`B' {
    quietly {
        * reshuffle positions inside each stack, then read off the intensity that
        * sits at the new position in the stack's own fixed intensity list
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

        foreach y in conflict_desa conflict_gate {
            reghdfe `y' post_dose_p, absorb(sv sw)
            local bd_`y' = _b[post_dose_p]
            reghdfe `y' post_str_p, absorb(sv sw)
            local bs_`y' = _b[post_str_p]
        }
    }
    local ++ndraw
    foreach y in conflict_desa conflict_gate {
        if abs(`bd_`y'') >= abs(`obs_dose_`y'')  local ++k_dose_`y'
        if abs(`bs_`y'') >= abs(`obs_did_`y'')   local ++k_did_`y'
    }
    if mod(`rep', 50) == 0  di as text "    ... `rep' / `B' draws"
}

foreach y in conflict_desa conflict_gate {
    local ri_p_dose = (`k_dose_`y'' + 1) / (`ndraw' + 1)
    local ri_p_did  = (`k_did_`y''  + 1) / (`ndraw' + 1)
    di as text _newline "  `y':"
    di as text "    RI p, dose spec = " %6.4f `ri_p_dose' ///
        "   (`k_dose_`y'' of `ndraw' draws at least as extreme)"
    di as text "    RI p, DiD  spec = " %6.4f `ri_p_did' ///
        "   (`k_did_`y'' of `ndraw' draws at least as extreme)"
    post `R' ("`y'") ("dose") ("randinf") (`obs_dose_`y'') (.) (`ri_p_dose') (.) (.) (`ndraw') (`NSE')
    post `R' ("`y'") ("did")  ("randinf") (`obs_did_`y'')  (.) (`ri_p_did')  (.) (.) (`ndraw') (`NSE')
}

postclose `R'
use "3. temp/_within_inf_v6.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
order outcome spec method b se p sig ci_lo ci_hi n_obs n_stack
export delimited using "5. output/tables/tab_within_event_inference_v6.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_inference_v6.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  cluster_t = the p-value reported so far, t on (shocks-1) df."
di as text "  wildboot  = wild cluster bootstrap, the small-G correction."
di as text "  randinf   = design-based: the same earthquake, the same shaking,"
di as text "              dealt out over the same villages in a different"
di as text "              arrangement. No super-population is assumed."
di as text "  If randinf is much smaller than cluster_t, the cluster-robust test"
di as text "  was conservative because 22 clusters is too few, not because the"
di as text "  pattern is weak."
di as text _dup(78) "="
di as text "==== zz_within_event_inference_v6 DONE  $S_DATE $S_TIME ===="
log close
