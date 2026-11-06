********************************************************************************
* 79_poly_a3_no2021cohort.do   (2026-10-07)
* Main estimates without the 2021 cohort (units first exposed between the 2018 and 2021 enumerations, i.e. Lombok
* and Palu 2018 and others), whose first post-quake wave coincides with the COVID-19 restrictions (76, 78). Unlike
* the "no 2021 wave" check of 59, the 2021 observations of every other unit are kept.
* Decision rule (00_BACA_DULU.md, written before this run): the all-cohort estimate stays the headline; this check
* is reported in the main text whatever it shows.
* Outcomes conflict_gate and conflict_any; same specification as 50: TWFE event study (village FE + island x wave
* FE), BJS imputation, Callaway-Sant'Anna (reg, not-yet-treated, long2, island covariates); SE by district;
* wild-cluster bootstrap for TWFE e0.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 2. log/79_poly_a3_no2021cohort.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/79_poly_a3_no2021cohort.log", replace text
set linesize 255
set varabbrev off
which csdid
which did_imputation
which boottest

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

egen byte _t = tag(village_code) if g_wave == 7
count if _t == 1
di as text "  RESULT 2021-cohort units dropped = " r(N)
drop _t
drop if g_wave == 7    // first post-quake wave = PODES 2021 (COVID restrictions)
egen byte _t = tag(village_code)
count if _t
di as text "  RESULT sample without the 2021 cohort: rows = " _N "; units = " r(N)
drop _t

foreach y in conflict_gate conflict_any {
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    local b0 = _b[ev_p0]
    local s0 = _se[ev_p0]
    local b1 = _b[ev_p1]
    local s1 = _se[ev_p1]
    qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    local lp = r(p)
    * wild-cluster bootstrap as in 50: boottest needs the island x wave FE as dummies
    qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 i.islandwave, absorb(village_code) vce(cluster kab_g)
    qui boottest ev_p0, cluster(kab_g) weight(webb) reps(9999) seed(42) nograph
    di as text "  RESULT `y' no2021 TWFE: pre mean " %6.4f `mu' " | e0 = " %8.5f `b0' " (" %7.5f `s0' ") WCB p = " %6.4f r(p) ///
        " | e1 = " %8.5f `b1' " (" %7.5f `s1' ") | leads p = " %6.4f `lp' " | N = " e(N)
    qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/5) pretrends(5) autosample cluster(kab_g)
    di as text "  RESULT `y' no2021 BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") p = " %6.4f 2*normal(-abs(_b[tau0]/_se[tau0])) ///
        " | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ") | pre-trend p = " %6.4f e(pre_p)
    qui csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
    qui csdid_estat pretrend
    local pc = r(pchi2)
    qui csdid_estat simple
    matrix S = r(table)
    local att = S[1,1]
    local satt = S[2,1]
    local patt = S[4,1]
    qui csdid_estat event
    matrix T = r(table)
    local cn : colnames T
    local j = 0
    foreach c of local cn {
        local ++j
        if "`c'" == "Tp0" {
            local c0 = T[1,`j']
            local cs0 = T[2,`j']
            local cp0 = T[4,`j']
        }
    }
    di as text "  RESULT `y' no2021 CS: e0 = " %8.5f `c0' " (" %7.5f `cs0' ") p = " %6.4f `cp0' " | ATT = " %8.5f `att' " (" %7.5f `satt' ///
        ") p = " %6.4f `patt' " | pre-trend cells p = " %6.4f `pc'
}
di as text "  RESULT done"
log close
