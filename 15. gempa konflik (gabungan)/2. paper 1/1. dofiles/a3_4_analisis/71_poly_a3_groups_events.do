********************************************************************************
* 71_poly_a3_groups_events.do   (2026-10-06)
* (1) Organised groups. If strong shaking disrupts the mobilisation of organised group violence, the drop in
*     inter-village fights should be concentrated where organised youth groups existed before the quake:
*     martial-arts (silat, karate) group in 2005 (PODES r: martial_arts_group, all waves; 09_raw_mech_extra_a3.py);
*     karang taruna in 2018 for the 2021 and 2024 cohorts. Split estimation with group-specific leads (hetsplit,
*     as in 66_poly_a3_division_het.do).
* (2) Intensity: first strong shaking with mean MMI >= 7 vs 6-7 on the unit polygon.
* (3) Event by event: each first-shaking event (year-month of the first MMI >= VI event, >= 40 units in the sample)
*     against the never and not-yet exposed units; and leave-one-event-out estimates of the pooled e0.
* Outcomes: conflict_gate (2005+), conflict_desa (2008+, cohorts 2011+), conflict_warga (2008+).
* Sections 1-2 are copied from 65_poly_a3_mechanism_tests.do.
* Output: 3. temp/groups_events_a3.dta, 2. log/71_poly_a3_groups_events.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/71_poly_a3_groups_events.log", replace text
set linesize 255

program define hetsplit
    * hetsplit outcome indicator label : split estimation, group-specific leads, e0 difference
    args y h lab
    preserve
    drop if missing(`h')
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    foreach v of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
        gen byte `v'_1 = `v' * (`h' == 1)
        gen byte `v'_0 = `v' * (`h' == 0)
    }
    local L1 = cond("`y'" == "conflict_gate", "ev_m6_1 ev_m5_1 ev_m4_1 ev_m3_1 ev_m2_1", "ev_m5_1 ev_m4_1 ev_m3_1 ev_m2_1")
    local L0 = subinstr("`L1'", "_1", "_0", .)
    qui reghdfe `y' `L1' `L0' ev_p0_1-ev_p5_1 ev_p0_0-ev_p5_0, absorb(village_code islandwave) vce(cluster kab_g)
    local b1 = _b[ev_p0_1]
    local s1 = _se[ev_p0_1]
    local b0 = _b[ev_p0_0]
    local s0 = _se[ev_p0_0]
    local c1 = _b[ev_p1_1]
    local c0 = _b[ev_p1_0]
    qui test ev_p0_1 = ev_p0_0
    local pd = r(p)
    capture qui test `L1'
    local l1 = r(p)
    capture qui test `L0'
    local l0 = r(p)
    egen _t = tag(village_code)
    qui count if _t & g_wave > 0 & `h' == 1
    local n1 = r(N)
    qui count if _t & g_wave > 0 & `h' == 0
    local n0 = r(N)
    qui su `y' if g_wave > 0 & rel == -1 & `h' == 1
    local m1 = r(mean)
    qui su `y' if g_wave > 0 & rel == -1 & `h' == 0
    local m0 = r(mean)
    di as text "  RESULT split `lab' `y': with " %8.5f `b1' " (" %7.5f `s1' ") e1 " %8.5f `c1' " [pre mean " %6.4f `m1' ", exposed `n1', leads p " %6.4f `l1' "] | without " %8.5f `b0' ///
        " (" %7.5f `s0' ") e1 " %8.5f `c0' " [pre mean " %6.4f `m0' ", exposed `n0', leads p " %6.4f `l0' "] | diff p " %6.4f `pd'
    post GE ("split") ("`lab'") ("`y'") (`b1') (`s1') (`b0') (`s0') (`pd') (`l1') (`l0') (`n1') (`n0')
    restore
end

* pre-quake groups
use id_parent_2005 wave_num martial_arts_group karang_taruna using "4. cleandata/mech_extra_poly2005_a3.dta", clear
bysort id_parent_2005: egen byte martial05 = max(cond(wave_num == 2, martial_arts_group, .))
bysort id_parent_2005: egen byte karang18 = max(cond(wave_num == 6, karang_taruna, .))
bysort id_parent_2005: keep if _n == 1
keep id_parent_2005 martial05 karang18
tempfile grp
save `grp'
* intensity and identity of the first strong shaking
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
bysort unit_id2005 (ev mmi_mean_event): keep if _n == _N & ev == ev[1] | _n == 1
bysort unit_id2005 (ev): keep if _n == 1
rename unit_id2005 id_parent_2005
gen double mmi_first = mmi_mean_event
gen str7 ev_ym = string(year(ev)) + "-" + string(month(ev), "%02.0f")
keep id_parent_2005 mmi_first ev_ym
tempfile fev
save `fev'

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

* ── 3. merges ────────────────────────────────────────────────────────────────
merge m:1 id_parent_2005 using `grp', keep(master match) nogen
merge m:1 id_parent_2005 using `fev', keep(master match) nogen
gen byte strong7 = mmi_first >= 7 if g_wave > 0
replace strong7 = 0 if g_wave == 0                 // controls: interactions are zero anyway
replace karang18 = . if !inlist(g_wave, 0, 7, 8)   // 2018 is pre-quake only for the 2021 and 2024 cohorts
egen byte _t = tag(village_code)
tab martial05 if _t & g_wave > 0, missing
tab strong7 if _t & g_wave > 0, missing
drop _t
tempfile full2
save `full2'

tempname GE
postfile GE str10 test str24 lab str16 y double(b1 se1 b0 se0 pd l1 l0 n1 n0) using "3. temp/groups_events_a3.dta", replace

* ── (1) organised groups ─────────────────────────────────────────────────────
foreach y in conflict_desa conflict_gate conflict_warga {
    use `full2', clear
    hetsplit `y' martial05 "silat group 2005"
}
use `full2', clear
hetsplit conflict_desa karang18 "karang taruna 2018"
* groups do not disappear after the quake: martial-arts group as outcome
use `full2', clear
merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_extra_poly2005_a3.dta", keepusing(martial_arts_group) keep(master match) nogen
qui reghdfe martial_arts_group ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
di as text "  RESULT martial-arts group exists (outcome): e0 " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") e1 " %8.5f _b[ev_p1] " (" %7.5f _se[ev_p1] ") | leads p " %6.4f r(p)

* ── (2) intensity ────────────────────────────────────────────────────────────
foreach y in conflict_desa conflict_gate {
    use `full2', clear
    hetsplit `y' strong7 "first MMI>=7"
}

* ── (3) event by event, leave one event out ─────────────────────────────────
foreach y in conflict_gate conflict_desa {
    use `full2', clear
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    local L = cond("`y'" == "conflict_gate", "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2", "ev_m5 ev_m4 ev_m3 ev_m2")
    egen byte _t = tag(village_code)
    levelsof ev_ym if _t & g_wave > 0, local(EVS)
    local KEEP ""
    foreach e of local EVS {
        qui count if _t & ev_ym == "`e'" & g_wave > 0
        if r(N) >= 40 local KEEP "`KEEP' `e'"
    }
    drop _t
    tempfile s
    save `s'
    qui reghdfe `y' `L' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    di as text "  RESULT pooled `y': e0 " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | events with >= 40 units:`KEEP'"
    foreach e of local KEEP {
        use `s', clear
        keep if g_wave == 0 | ev_ym == "`e'"
        egen byte _t = tag(village_code)
        qui count if _t & g_wave > 0
        local ne = r(N)
        qui su g_wave if g_wave > 0
        local gw = r(mean)
        capture qui reghdfe `y' `L' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        if !_rc {
            local b = _b[ev_p0]
            local se = _se[ev_p0]
            local lp = .
            capture qui test `L'
            if !_rc local lp = r(p)
            di as text "  RESULT event `e' `y' (cohort wave " %1.0f `gw' ", units `ne'): e0 " %8.5f `b' " (" %7.5f `se' ") | leads p " %6.4f `lp'
            post GE ("event") ("`e'") ("`y'") (`b') (`se') (.) (.) (.) (`lp') (.) (`ne') (.)
        }
        use `s', clear
        drop if ev_ym == "`e'" & g_wave > 0
        qui reghdfe `y' `L' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        di as text "  RESULT leave-out `e' `y': pooled e0 " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ")"
        post GE ("leaveout") ("`e'") ("`y'") (_b[ev_p0]) (_se[ev_p0]) (.) (.) (.) (.) (.) (.) (.)
    }
}
postclose GE
di as text "  RESULT done"
log close
