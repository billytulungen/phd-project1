********************************************************************************
* zz_within_event_reporting_v10.do
* Is the within-earthquake result a decline in CONFLICT, or a decline in
* REPORTING of conflict?
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_reporting_v10.do"
*
* WHY THIS FILE EXISTS. This is the one threat to the within-earthquake design
* with no answer anywhere in the project. Conflict is reported by the kepala desa
* in a survey enumerated in villages that were physically damaged months earlier,
* and in this design the treatment/control boundary IS the damage boundary. So a
* negative coefficient is exactly what a pure reporting-disruption story predicts:
* displaced administrators, disrupted enumeration, or "mass fighting" losing
* salience next to disaster recovery. The paper's existing reporting-artifact
* placebos were built for the retired absorbing design and do not speak to this.
*
* THE TEST. Take items reported by the SAME respondent, in the SAME instrument,
* in the SAME enumeration visit, and run the identical within-earthquake
* specification on them.
*
*   (1) ENUMERATION QUALITY. miss_share, the share of those items missing for a
*       village-wave. Disruption predicts it RISES above the damage threshold;
*       a genuine conflict decline predicts it is flat. This test assumes nothing
*       about behaviour, which is why it is first.
*
*   (2) COUNTER-DIRECTIONAL ITEMS. crime_theft, crime_robbery, crime_assault.
*       Suppression of reporting pushes EVERYTHING down together. A real decline
*       in collective violence alongside a RISE in individual property crime
*       cannot be produced by a respondent simply reporting less: the same mouth
*       would have to under-report one thing and over-report another in one visit.
*       The project already found theft rising +0.061*** under the retired design;
*       this asks whether that survives inside the footprint contrast, where it
*       becomes a falsification test rather than a mechanism result.
*
*   (3) CIVIC ACTIVITY. gotong_any, gotong_high, siskam_build. Emergency
*       mobilisation should RISE after damage. If these fall with everything else,
*       the instrument is measuring administrative capacity to answer, not village
*       life.
*
* HOW TO CONVICT OR ACQUIT
*   Convict (result is a reporting artifact): miss_share rises at rel=0, and the
*   crime and civic items fall together with conflict.
*   Acquit: miss_share flat, and at least one same-respondent item moves the OTHER
*   WAY while conflict falls.
*   Neither: report it as unresolved. Do not read a null on miss_share alone as
*   acquittal, since a village head can answer every question and still answer
*   differently.
*
* Both samples from v9 are carried: esamp1 (22 shocks, window [-2,+2]) and esamp2
* (14 shocks, balanced [-3,0]), because the reporting threat applies to whichever
* sample the paper ends up leading with.
*
* Stack construction inherited unchanged from zz_within_event_twopre_v9.do.
*
* Output: 5. output/tables/tab_within_event_reporting_v10.csv
*         2. log/zz_within_event_reporting_v10.log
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
log using "2. log/zz_within_event_reporting_v10.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake REPORTING-DISRUPTION BATTERY  v10   $S_DATE $S_TIME"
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
* ---- same-respondent items, for the reporting-disruption battery -------------
* Every variable below is reported by the SAME kepala desa, in the SAME PODES
* instrument, in the SAME enumeration visit as the conflict question. That is the
* whole point: if the treated-control contrast in reported conflict were produced
* by enumeration being disrupted in damaged villages, it would have to show up in
* these items too, and in the same direction.
preserve
    import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
    keep id_parent_2003 year_podes crime_theft crime_robbery crime_assault ///
         gotong_any gotong_high siskam_build n_linmas n_masjid
    destring crime_theft crime_robbery crime_assault gotong_any gotong_high ///
             siskam_build n_linmas n_masjid, replace force
    tempfile mech
    save `mech'
restore
gen int year_podes_m = .
replace year_podes_m = 2005 if wave_num == 2
replace year_podes_m = 2008 if wave_num == 3
replace year_podes_m = 2011 if wave_num == 4
replace year_podes_m = 2014 if wave_num == 5
replace year_podes_m = 2018 if wave_num == 6
replace year_podes_m = 2021 if wave_num == 7
replace year_podes_m = 2024 if wave_num == 8
capture drop year_podes
rename year_podes_m year_podes
merge m:1 id_parent_2003 year_podes using `mech', keep(master match) nogenerate

* ENUMERATION-QUALITY INDEX. The share of these same-respondent items that are
* missing for a village-wave. A pure reporting-disruption story predicts this
* RISES above the damage threshold at rel=0; a genuine conflict decline predicts
* it is flat. This is the most direct test in the battery because it does not
* depend on any behavioural assumption about what the items measure.
egen byte n_miss_items = rowmiss(crime_theft crime_robbery crime_assault ///
    gotong_any siskam_build n_linmas n_masjid)
gen double miss_share = n_miss_items / 7
label var miss_share "Share of same-respondent items missing"

local OUTCOMES conflict_gate conflict_intergroup conflict_desa conflict_ws conflict_warga conflict_noncom conflict_gate_only
local REPORT   miss_share crime_theft crime_robbery crime_assault gotong_any gotong_high siskam_build
keep id_parent_2003 village_code wave_num `OUTCOMES' `REPORT' conflict_any `BCOV'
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
    export delimited using "5. output/tables/tab_within_event_shockgroups_v10.csv", replace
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

* NSE2 is computed here rather than inherited: v9 derives it inside a balance-check
* program that is not carried into this file, and an empty macro would silently
* break the sample loop below (it did, with r(198), on the first v10 run).
quietly levelsof stack_id if esamp2, local(s2)
local NSE2 : word count `s2'
di as text "  samples: esamp1 = `NSE' shocks;  esamp2 (balanced [-3,0]) = `NSE2' shocks"

* ============================================================================
* THE BATTERY
* ============================================================================
di as text _newline(2) _dup(78) "="
di as text "SAME-RESPONDENT ITEMS: availability and base rates on the estimation samples"
di as text _dup(78) "="
local REPORT miss_share crime_theft crime_robbery crime_assault gotong_any gotong_high siskam_build
foreach v of local REPORT {
    capture confirm variable `v'
    if _rc {
        di as error "  `v' NOT MERGED"
        continue
    }
    quietly summarize `v' if esamp1
    di as text "  " %-16s "`v'" " mean=" %8.5f r(mean) "  N=" %9.0f r(N)
}

tempname B
postfile `B' str16 outcome str8 sample double(b se t p base pct) long n_obs int n_stack ///
    using "3. temp/_within_report_v10.dta", replace

* conflict_desa and conflict_gate are carried as the REFERENCE rows: the battery is
* only interpretable next to the coefficients it is meant to explain or exonerate.
local ALL conflict_desa conflict_gate miss_share crime_theft crime_robbery crime_assault gotong_any gotong_high siskam_build

foreach y of local ALL {
    capture confirm variable `y'
    if _rc continue
    di as text _newline _dup(78) "-"
    di as text "OUTCOME = `y'"
    di as text _dup(78) "-"

    forvalues k = 1/2 {
        local smp = cond(`k'==1, "esamp1", "esamp2")
        local lab = cond(`k'==1, "unbal22", "bal14")
        local NS_ = cond(`k'==1, `NSE', `NSE2')

        quietly count if `smp' & !missing(`y')
        if r(N) == 0 {
            di as text "  [`lab'] no non-missing observations"
            continue
        }
        quietly summarize `y' if `smp'
        local base = r(mean)

        quietly reghdfe `y' post_strong if `smp', absorb(sv sw) vce(cluster stack_id)
        local nobs = e(N)
        local b  = _b[post_strong]
        local se = _se[post_strong]
        local t  = `b'/`se'
        local p  = 2*ttail(`NS_'-1, abs(`t'))
        local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
        local pct = cond(`base'!=0, 100*`b'/`base', .)
        di as text "  [" %-7s "`lab'" "] post x strong = " %10.7f `b' " (" %9.7f `se' ")" ///
            "  p=" %6.4f `p' "  `star'   base=" %8.5f `base' "  = " %7.1f `pct' "% of base   N=" `nobs'
        post `B' ("`y'") ("`lab'") (`b') (`se') (`t') (`p') (`base') (`pct') (`nobs') (`NS_')
    }
}

postclose `B'
use "3. temp/_within_report_v10.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
export delimited using "5. output/tables/tab_within_event_reporting_v10.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_reporting_v10.csv"

* ---- the verdict, computed rather than asserted -----------------------------
di as text _newline(2) _dup(78) "="
di as text "VERDICT"
di as text _dup(78) "="
foreach s in unbal22 bal14 {
    di as text _newline "  [`s']"
    quietly summarize b if outcome=="conflict_desa" & sample=="`s'", meanonly
    local cd = r(mean)
    quietly summarize p if outcome=="miss_share" & sample=="`s'", meanonly
    local mp = r(mean)
    quietly summarize b if outcome=="miss_share" & sample=="`s'", meanonly
    local mb = r(mean)
    di as text "    conflict_desa   = " %10.7f `cd'
    di as text "    miss_share      = " %10.7f `mb' "  p=" %6.4f `mp'
    * A SIGN-ONLY rule would call this an acquittal on the strength of imprecise
    * estimates, which is exactly the inference this battery exists to prevent
    * being made about conflict itself. Counter-directional movement only counts
    * if it is at least marginally significant; sign agreement without precision
    * is reported as suggestive, not as exoneration. Items pointing the SAME way
    * as conflict are counted too, since a reporting story predicts them.
    local nopp = 0
    local nopp_sig = 0
    local nsame = 0
    foreach v in crime_theft crime_robbery crime_assault gotong_any gotong_high siskam_build {
        quietly count if outcome=="`v'" & sample=="`s'"
        if r(N) == 0 continue
        quietly summarize b if outcome=="`v'" & sample=="`s'", meanonly
        local bv = r(mean)
        quietly summarize p if outcome=="`v'" & sample=="`s'", meanonly
        local pv = r(mean)
        if (`bv' > 0 & `cd' < 0) | (`bv' < 0 & `cd' > 0) {
            local ++nopp
            if `pv' < 0.10  local ++nopp_sig
        }
        else local ++nsame
    }
    di as text "    items moving OPPOSITE to conflict: `nopp'  (of which p<0.10: `nopp_sig')"
    di as text "    items moving the SAME way as conflict: `nsame'"
    if `mp' <= 0.10 {
        di as text "    -> CONVICT-LEANING: enumeration quality itself shifts at the threshold"
    }
    else if `nopp_sig' > 0 {
        di as text "    -> ACQUIT: enumeration quality flat and `nopp_sig' item(s) move"
        di as text "       against conflict at conventional significance"
    }
    else if `nopp' > 0 {
        di as text "    -> SUGGESTIVE, NOT DECISIVE: enumeration quality is flat, which"
        di as text "       rules out the mechanical version of the artifact story, and"
        di as text "       `nopp' item(s) point against conflict, but none significantly."
        di as text "       `nsame' item(s) point the same way, which a reporting story also"
        di as text "       predicts. The threat is reduced, not closed."
    }
    else {
        di as text "    -> UNRESOLVED: quality flat but every item moves with conflict"
    }
}

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  Every row is the SAME within-earthquake specification, on items from"
di as text "  the same respondent and the same visit. The conflict rows are there"
di as text "  as the reference, not as a result."
di as text "  A reporting-disruption story pushes every row the same way. It cannot"
di as text "  produce conflict falling while an item from the same questionnaire"
di as text "  rises. That, not the p-value on miss_share alone, is the test."
di as text _dup(78) "="
di as text "==== zz_within_event_reporting_v10 DONE  $S_DATE $S_TIME ===="
log close
