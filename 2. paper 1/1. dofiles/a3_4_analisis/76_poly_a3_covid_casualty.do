********************************************************************************
* 76_poly_a3_covid_casualty.do   (2026-10-07)
* (A) COVID threat to the 2021 wave. PODES 2021 asks whether the village had a COVID-19 outbreak (KLB) in the
*     reference year (R709H, 22_raw_covid_casualty_a3.py). covid21 = 1 if the unit reported an outbreak in 2021
*     (fixed per unit). Specifications, set before estimation, outcome conflict_gate:
*       base   : main specification of 50 (village FE + island x wave FE, SE by district)
*       cwave  : + covid21 x wave FE (units hit by COVID may have their own path in every wave, incl. 2021)
*       nocov  : sample of units with covid21 = 0 only (treated and controls)
*       cov    : sample of units with covid21 = 1 only
*       c2021  : cohort 2021 (g = 7) and never-exposed units, event dummies interacted with covid21, + covid21 x wave FE
*     plus BJS for base, cwave and nocov.
* (B) Fight intensity, 2014-2024: any death or injury in communal mass fights (types 1, 2, 6) and in any mass fight
*     (cas_*, 22_raw_covid_casualty_a3.py). Sample: waves 2014-2024 and cohorts 2018-2024 plus never exposed (earlier
*     cohorts have no pre-wave for these items); conflict_gate on the same sample for comparison.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 2. log/76_poly_a3_covid_casualty.log, 3. temp/es_covid_casualty_a3.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/76_poly_a3_covid_casualty.log", replace text
set linesize 255
set varabbrev off
which reghdfe
which did_imputation

* ── 1. first exposure from unit polygons ──────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
* guard: the 04a run of 30-09 17:25 was cut off (BILLY disk disconnected) and silently stopped at 2018-03-02
qui su ev
di as text "  events: " %td r(min) " to " %td r(max) "; rows " _N
assert r(max) >= mdy(1, 1, 2024)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
gen double ev_hit = ev if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev_hit, by(unit_id2005)
format first_event %td
gen byte g_wave = 0
local i = 1
* cohort = first wave whose enumeration starts after the event. Field months (questionnaires and manuals, checked
* 2026-10-05): 2011 and 2014 April (Pedoman Pencacah 2011; 2014 form dated April 2014), 2021 June (its disaster item
* covers Jan-May 2021), 2018 and 2024 May; 2005 and 2008 undocumented, May assumed. Until 2026-10-05 the cutoff was
* 1 May for every wave, which put 28 units hit on 24 Apr 2011 (during enumeration) into cohort 2011.
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    local ++i
    local m0 = cond(inlist(`w', 2011, 2014), 4, cond(`w' == 2021, 6, 5))
    replace g_wave = `i' if g_wave == 0 & !missing(first_event) & first_event < mdy(`m0', 1, `w')
}
rename unit_id2005 id_parent_2005
tempfile fx
save `fx'

* ── 2. panel ─────────────────────────────────────────────────────────────────
use "4. cleandata/panel_poly2005_a3.dta", clear
isid id_parent_2005 wave_num
merge m:1 id_parent_2005 using `fx'
count if _merge == 1
di as text "  RESULT panel unit-waves without an event-file record = " r(N)
* Units with no ShakeMap footprint in the 1990-2024 catalog are never exposed (g_wave = 0). On 2026-09-30 these were
* 68 Kutai Kartanegara/Kutai Barat units; since the 30 Sep 21:15 exposure rerun every panel unit has a record.
replace g_wave = 0 if _merge == 1
assert inlist(substr(id_parent_2005, 1, 4), "6402", "6403", "6404") if _merge == 1
count if _merge == 2
di as text "  units in the event file outside the panel (dropped) = " r(N)
drop if _merge == 2   // units outside the panel sample
drop _merge
egen long village_code = group(id_parent_2005)
egen kab_g = group(kab4)
gen byte island = .
replace island = 1 if inrange(real(prov2), 11, 21)
replace island = 2 if inrange(real(prov2), 31, 36)
replace island = 3 if inrange(real(prov2), 51, 53)
replace island = 4 if inrange(real(prov2), 61, 65)
replace island = 5 if inrange(real(prov2), 71, 76)
replace island = 6 if inrange(real(prov2), 81, 82)
replace island = 7 if inrange(real(prov2), 91, 94)
assert !missing(island)
egen islandwave = group(island wave_num)
forvalues k = 2/7 {
    gen byte isl`k' = island == `k'
}
preserve
bysort village_code: keep if _n == 1
di as text "  Units per cohort (before dropping the 2005 cohort):"
tab g_wave
tab island g_wave
restore
egen byte _t2 = tag(village_code) if g_wave == 2
count if _t2 == 1
di as text "  RESULT cohort 2005 (exposed <= May 2005) dropped: units = " r(N)
drop _t2
drop if g_wave == 2   // no pre-period
gen byte D_post = g_wave > 0 & wave_num >= g_wave
gen int rel = wave_num - g_wave if g_wave > 0
forvalues k = 6(-1)2 {
    gen byte ev_m`k' = rel == -`k'
}
forvalues k = 0/5 {
    gen byte ev_p`k' = rel == `k'
}
gen int Ei = g_wave if g_wave > 0
egen byte _t = tag(village_code)
count if _t == 1
local nvil = r(N)
qui tab kab_g
di as text "  RESULT sample: rows = " _N "; units = `nvil'; districts = " r(r)
qui tab kab_g if g_wave > 0
di as text "  RESULT districts with exposed units = " r(r)
preserve
keep if _t == 1
tab g_wave
restore
drop _t
tempfile full
save `full'

merge 1:1 id_parent_2005 wave_num using "4. cleandata/covid_casualty_poly2005_a3.dta", keep(master match)
count if _merge == 1 & wave_num >= 5
di as text "  RESULT unit-waves 2014+ without COVID/casualty record = " r(N)
drop _merge
bysort village_code: egen byte covid21 = max(cond(wave_num == 7, covid_klb, .))
count if missing(covid21)
di as text "  RESULT unit-waves without the 2021 COVID item = " r(N)
egen cwave = group(covid21 wave_num)
egen byte _t = tag(village_code)
foreach g in 0 3 4 5 6 7 8 {
    qui su covid21 if _t & g_wave == `g'
    di as text "  RESULT share of units with a 2021 COVID outbreak, cohort g = `g': " %6.3f r(mean) " (units " r(N) ")"
}
drop _t
tempfile full2
save `full2'

tempname E
postfile `E' str14 y str8 spec str5 est int e double(b se) using "3. temp/es_covid_casualty_a3.dta", replace

capture program drop esrep
program define esrep
    * after reghdfe with ev_m* ev_p*: report e0, e1 and the joint lead test, post coefficients
    args y spec E leads
    local s ""
    foreach v of local leads {
        local k = real(substr("`v'", 5, .))
        post `E' ("`y'") ("`spec'") ("TWFE") (-`k') (_b[`v']) (_se[`v'])
    }
    post `E' ("`y'") ("`spec'") ("TWFE") (-1) (0) (0)
    forvalues k = 0/5 {
        * a failing post closes the postfile, so check that the coefficient exists first
        capture scalar _bk = _b[ev_p`k']
        if !_rc post `E' ("`y'") ("`spec'") ("TWFE") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    qui test `leads'
    local lp = r(p)
    capture local b1 = _b[ev_p1]
    if _rc local b1 = .
    capture local s1 = _se[ev_p1]
    if _rc local s1 = .
    di as text "  RESULT `y' `spec' TWFE: e0 = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") p = " %6.4f 2*normal(-abs(_b[ev_p0]/_se[ev_p0])) ///
        " | e1 = " %8.5f `b1' " (" %7.5f `s1' ") | leads p = " %6.4f `lp' " | N = " e(N)
end

* ── (A) COVID ────────────────────────────────────────────────────────────────
local L "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2"
foreach spec in base cwave nocov cov {
    use `full2', clear
    if "`spec'" == "nocov" keep if covid21 == 0
    if "`spec'" == "cov" keep if covid21 == 1
    local fe = cond("`spec'" == "cwave", "village_code islandwave cwave", "village_code islandwave")
    qui reghdfe conflict_gate `L' ev_p0-ev_p5, absorb(`fe') vce(cluster kab_g)
    esrep conflict_gate `spec' `E' "`L'"
    if inlist("`spec'", "base", "cwave", "nocov") {
        local bfe = cond("`spec'" == "cwave", "village_code islandwave cwave", "village_code islandwave")
        qui did_imputation conflict_gate village_code wave_num Ei, fe(`bfe') delta(1) horizons(0/2) pretrends(5) autosample cluster(kab_g)
        di as text "  RESULT conflict_gate `spec' BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ///
            ") | pre-trend p = " %6.4f e(pre_p)
        forvalues h = 0/2 {
            post `E' ("conflict_gate") ("`spec'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
        }
    }
}
* cohort 2021 against never exposed, effect by COVID status
use `full2', clear
keep if inlist(g_wave, 0, 7)
foreach v in ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0 ev_p1 {
    capture gen byte `v'_c = `v' * covid21
}
qui reghdfe conflict_gate ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0 ev_p1 ev_m6_c ev_m5_c ev_m4_c ev_m3_c ev_m2_c ev_p0_c ev_p1_c, ///
    absorb(village_code islandwave cwave) vce(cluster kab_g)
qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
local lp0 = r(p)
qui test ev_m6_c ev_m5_c ev_m4_c ev_m3_c ev_m2_c
local lpc = r(p)
qui lincom ev_p0 + ev_p0_c
di as text "  RESULT cohort 2021: e0 no COVID outbreak = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 COVID outbreak = " %8.5f r(estimate) ///
    " (" %7.5f r(se) ") | difference = " %8.5f _b[ev_p0_c] " (" %7.5f _se[ev_p0_c] ") p = " %6.4f 2*normal(-abs(_b[ev_p0_c]/_se[ev_p0_c])) ///
    " | leads p (no COVID) = " %6.4f `lp0' " | lead x COVID p = " %6.4f `lpc' " | N = " e(N)
qui count if g_wave == 7 & ev_p0 == 1 & covid21 == 1
local n1 = r(N)
qui count if g_wave == 7 & ev_p0 == 1 & covid21 == 0
di as text "  RESULT cohort 2021 treated units: COVID outbreak " `n1' ", none " r(N)

* ── (B) fight intensity 2014-2024 ────────────────────────────────────────────
use `full2', clear
keep if wave_num >= 5 & inlist(g_wave, 0, 6, 7, 8)
local YB "conflict_gate cas_any_comm cas_dead_comm cas_inj_comm cas_any_all"
foreach y of local YB {
    qui su `y' if g_wave > 0 & rel == -1
    di as text "  RESULT B `y': pre mean " %7.4f r(mean)
    qui reghdfe `y' ev_m3 ev_m2 ev_p0 ev_p1 ev_p2, absorb(village_code islandwave) vce(cluster kab_g)
    esrep `y' intens `E' "ev_m3 ev_m2"
}
postclose `E'
* BJS results are printed only
foreach y of local YB {
    qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/2) pretrends(2) autosample cluster(kab_g)
    di as text "  RESULT `y' intens BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ///
        ") | pre-trend p = " %6.4f e(pre_p)
}
di as text "  RESULT done"
log close
