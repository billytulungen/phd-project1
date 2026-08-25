********************************************************************************
* zz_within_event_dose_v2.do
* Within-earthquake dose-response, rebuilt on the post-fix event file.
*
* Usage: do "1. dofiles/diagnostics/zz_within_event_dose_v2.do"
*
* WHAT CHANGED FROM v1 (zz_within_event_dose.do, run 6 Aug 2026)
*   1. conflict_gate is added and read as the PRIMARY outcome. v1 ran only
*      conflict_any / conflict_warga / conflict_ws. conflict_any is broad in the
*      2005 anchor wave and narrow afterwards (wedge 0% -> 33.7% by 2024), so a
*      gradient estimated on it confounds dose with definition drift.
*      conflict_gate asks the same yes/no question in every wave 2005-2024.
*   2. The pre-trend test becomes a full event study INSIDE the design. v1 tested
*      one lead (rel = -1) against a pooled post, and returned lead x dose
*      -0.0034 (0.0027) against post x dose -0.0065 (0.0038): a placebo half the
*      size of the effect with the same sign, which cannot be read as clean. Here
*      rel = -1 is the omitted reference and dose is interacted with rel = -2, 0,
*      +1, +2, so the pre-period coefficient is identified separately from the
*      post path rather than being netted into it.
*   3. Results are exported, not log-only, so the numbers are traceable.
*
* WHY THIS DESIGN AT ALL. Across-earthquake comparisons need parallel trends
* between villages that got a quake and villages that did not, and that is the
* assumption the project's own diagnostics reject: treated villages sit at 2-3x
* the control conflict level before exposure (tab_pretrend_levels.csv), and the
* pooled staggered ATT collapses to zero once waves 2021 and 2024 are dropped
* (tab_drop_period.csv). Inside a single earthquake footprint, why one village
* got MMI VII and its neighbour MMI V is a question about distance, depth and
* local geology. Stack x wave FE absorb the quake's timing, region, government
* response and media attention; stack x village FE absorb the level differences
* that wreck the across-quake design.
*
* ESTIMAND. d(conflict) / d(MMI) inside a quake footprint. NOT the effect of
* exposure versus non-exposure. A null means intensity does not grade the
* response, which is a different claim from "earthquakes do not matter".
*
* INFERENCE. The stack-clustered row is the honest one: with roughly 20 stacks
* the village-clustered SE treats correlated shocks inside one earthquake as
* independent draws and is far too small.
*
* Output: 5. output/tables/tab_within_event_dose_v2.csv
*         2. log/zz_within_event_dose_v2.log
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
log using "2. log/zz_within_event_dose_v2.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake dose-response v2   $S_DATE $S_TIME"
di as text _dup(78) "="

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
keep id_parent_2003 village_code wave_num conflict_gate conflict_any conflict_warga conflict_ws
tempfile panel
save `panel'

di as text _newline "  outcome base rates in the in-sample panel:"
foreach y in conflict_gate conflict_any conflict_warga conflict_ws {
    quietly summarize `y'
    di as text "    `y' : mean=" %7.5f r(mean) "  N=" r(N)
}

preserve
    bysort id_parent_2003 (wave_num): keep if _n == 1
    keep id_parent_2003 village_code
    tempfile vlist
    save `vlist'
restore

* ---- pick usable events -----------------------------------------------------
use `dose', clear
merge m:1 id_parent_2003 using `vlist', keep(match) nogenerate
bysort ev_id id_parent_2003: keep if _n == 1
gen byte strong = mmi_mean_event >= 6
collapse (count) n_foot = mmi_mean_event (sum) n_strong = strong, by(ev_id)
merge 1:1 ev_id using `onset', keep(match) nogenerate
keep if n_foot >= 200 & n_strong >= 20
gsort -n_foot
di as text _newline "  usable events (footprint>=200 in-sample, >=20 at MMI>=VI):"
list ev_id event_date onset_wave n_foot n_strong max_mmi, noobs sep(0)
tempfile events
save `events'
quietly count
local NE = r(N)
di as text "  -> `NE' events enter the stack"

* ---- build the stack --------------------------------------------------------
tempfile stackfile
quietly {
    clear
    save `stackfile', emptyok replace
    use `events', clear
    levelsof ev_id, local(evlist)
}
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        local ow = onset_wave[1]
        local eyr = real(substr(event_date[1], 1, 4))

        use `dose', clear
        keep if ev_id == "`e'"
        keep id_parent_2003 mmi_mean_event
        rename mmi_mean_event dose
        merge 1:m id_parent_2003 using `panel', keep(match) nogenerate

        gen rel = wave_num - `ow'
        keep if inrange(rel, -2, 2)
        gen byte post = rel >= 0
        gen stack = "`e'"
        gen int ev_year = `eyr'
        append using `stackfile'
        save `stackfile', replace
    }
}
use `stackfile', clear
egen stack_id = group(stack)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

* centre the dose within stack so the coefficient reads "per MMI point above
* this quake's own footprint mean" and stacks of different average intensity
* are comparable.
bysort stack_id: egen dose_mean = mean(dose)
gen dose_c = dose - dose_mean
gen post_dose = post * dose_c

* event-time interactions, rel = -1 omitted as the reference period
gen d_m2 = (rel == -2) * dose_c
gen d_0  = (rel ==  0) * dose_c
gen d_p1 = (rel ==  1) * dose_c
gen d_p2 = (rel ==  2) * dose_c

* dose-graded linear trend in event time, for the detrended specification
gen dose_rel = dose_c * rel

quietly count
di as text _newline "  stacked rows: " r(N)
quietly levelsof stack_id, local(sids)
local NS : word count `sids'
di as text "  stacks: `NS'"
quietly summarize dose
di as text "  dose (MMI) mean=" %5.2f r(mean) "  sd=" %5.2f r(sd) "  min=" %5.2f r(min) "  max=" %5.2f r(max)
quietly summarize dose_c
di as text "  dose centred within stack: sd=" %5.2f r(sd)
di as text _newline "  rows by event time:"
tabulate rel

* ---- output holder ----------------------------------------------------------
tempname R
postfile `R' str16 outcome str14 spec str10 term double(b se t p) long n_obs int n_stack ///
    using "3. temp/_within_dose_v2.dta", replace

* ---- estimation: pooled post x dose ----------------------------------------
capture program drop _dosepool
program define _dosepool
    args y R NS
    di as text _newline _dup(78) "-"
    di as text "POOLED   outcome = `y'"
    di as text _dup(78) "-"
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster village_code)
    local nobs = e(N)
    di as text "  cluster village : b=" %10.7f _b[post_dose] "  se=" %10.7f _se[post_dose] ///
        "  t=" %6.2f (_b[post_dose]/_se[post_dose]) "  N=" e(N)
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster stack_id)
    local b  = _b[post_dose]
    local se = _se[post_dose]
    local t  = `b'/`se'
    local p  = 2*ttail(`NS'-1, abs(`t'))
    di as text "  cluster stack   : b=" %10.7f `b' "  se=" %10.7f `se' ///
        "  t=" %6.2f `t' "  p=" %6.4f `p'   "   <- honest row"
    post `R' ("`y'") ("pooled") ("post_dose") (`b') (`se') (`t') (`p') (`nobs') (`NS')
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster stack_id village_code)
    di as text "  two-way         : b=" %10.7f _b[post_dose] "  se=" %10.7f _se[post_dose] ///
        "  t=" %6.2f (_b[post_dose]/_se[post_dose])
end

* ---- estimation: event study inside the design -----------------------------
capture program drop _doseES
program define _doseES
    args y R NS
    di as text _newline _dup(78) "-"
    di as text "EVENT STUDY   outcome = `y'   (reference rel = -1, cluster stack)"
    di as text _dup(78) "-"
    quietly reghdfe `y' d_m2 d_0 d_p1 d_p2, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in d_m2 d_0 d_p1 d_p2 {
        local b  = _b[`v']
        local se = _se[`v']
        local t  = `b'/`se'
        local p  = 2*ttail(`NS'-1, abs(`t'))
        local lab = cond("`v'"=="d_m2","rel=-2", cond("`v'"=="d_0","rel= 0", ///
                    cond("`v'"=="d_p1","rel=+1","rel=+2")))
        local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
        di as text "  `lab' x dose = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
            "  p=" %6.4f `p' "  `star'"
        post `R' ("`y'") ("eventstudy") ("`lab'") (`b') (`se') (`t') (`p') (`nobs') (`NS')
    }
    di as text "  [rel=-2 is the placebo: it must be flat for the post path to be read causally]"
end

* ---- decisive follow-up: is anything left once a dose-graded trend is allowed?
* The event study returns a POSITIVE rel=-2 coefficient of the same magnitude as
* the negative post coefficients, i.e. a monotone downward drift through the
* omitted reference rather than a level shift at onset. That pattern is what a
* pre-existing dose-graded trend produces. This block lets the data have such a
* trend (dose_c x rel, linear in event time) and asks whether the level shift at
* onset survives on top of it. If post_dose collapses, the gradient IS the trend.
capture program drop _detrend
program define _detrend
    args y R NS
    di as text _newline _dup(78) "-"
    di as text "DETRENDED   outcome = `y'   (post_dose + dose x rel linear trend)"
    di as text _dup(78) "-"
    quietly reghdfe `y' post_dose dose_rel, absorb(sv sw) vce(cluster stack_id)
    local nobs = e(N)
    foreach v in post_dose dose_rel {
        local b  = _b[`v']
        local se = _se[`v']
        local t  = `b'/`se'
        local p  = 2*ttail(`NS'-1, abs(`t'))
        local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
        di as text "  `v' = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' ///
            "  p=" %6.4f `p' "  `star'"
        post `R' ("`y'") ("detrended") ("`v'") (`b') (`se') (`t') (`p') (`nobs') (`NS')
    }
end

* ---- second follow-up: events from 2013 on, where ShakeMap coverage is 100% --
* USGS ShakeMap coverage for M>=5.5 runs 41-68% per year before 2013 and 100%
* from 2013. Pre-2013 stacks therefore carry exposure measured with error that
* is itself time-correlated. This block re-runs the pooled gradient on the
* well-measured stacks only, at the cost of stacks and therefore of power.
capture program drop _post2013
program define _post2013
    args y R
    quietly levelsof stack_id if ev_year >= 2013, local(s13)
    local NS13 : word count `s13'
    di as text _newline _dup(78) "-"
    di as text "POST-2013 STACKS   outcome = `y'   (`NS13' stacks)"
    di as text _dup(78) "-"
    quietly reghdfe `y' post_dose if ev_year >= 2013, absorb(sv sw) vce(cluster stack_id)
    local b  = _b[post_dose]
    local se = _se[post_dose]
    local t  = `b'/`se'
    local p  = 2*ttail(`NS13'-1, abs(`t'))
    di as text "  post_dose = " %10.7f `b' " (" %9.7f `se' ")  t=" %6.2f `t' "  p=" %6.4f `p' ///
        "  N=" e(N)
    post `R' ("`y'") ("post2013") ("post_dose") (`b') (`se') (`t') (`p') (e(N)) (`NS13')
end

foreach y in conflict_gate conflict_ws conflict_any conflict_warga {
    capture confirm variable `y'
    if !_rc {
        _dosepool `y' `R' `NS'
        _doseES   `y' `R' `NS'
        _detrend  `y' `R' `NS'
        _post2013 `y' `R'
    }
}

postclose `R'
use "3. temp/_within_dose_v2.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
order outcome spec term b se t p sig n_obs n_stack
export delimited using "5. output/tables/tab_within_event_dose_v2.csv", replace
di as text _newline "Saved: 5. output/tables/tab_within_event_dose_v2.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  Primary outcome is conflict_gate (same question every wave 2005-2024)."
di as text "  Read the stack-clustered rows. Negative post x dose means that inside the"
di as text "  same earthquake, harder-shaken villages saw conflict fall further."
di as text "  The design is only readable as causal if rel=-2 x dose is flat."
di as text _dup(78) "="
di as text "==== zz_within_event_dose_v2 DONE  $S_DATE $S_TIME ===="
log close
