********************************************************************************
* 68_poly_a3_fight_cause.do   (2026-10-05)
* Which kinds of fight disappear after strong shaking? Reported cause of inter-village fights (PODES row b2) and of
* fights between resident groups (row b1), 2008-2024 (17_fight_cause_a3.py): property, power, romance, ideology,
* crowds (sport, entertainment), dissatisfaction with policy or services, other. Each outcome = 1 if the unit reports
* a fight of that row with that cause. Same design as (A) in 65_poly_a3_mechanism_tests.do: 2008+ waves, cohorts
* 2011+, village FE + island x wave FE, SE clustered by district, leads -5..-2, e0 and e1 reported.
* 2008 and 2011 record one main cause, 2014+ several; island x wave FE absorb the format change, and the treated vs
* control contrast within a wave is unaffected by it.
* Also the mediator of the most frequent fight type (R1202b/R1302b): security forces, government officials, community
* or religious leaders, nobody; and whether the fight was resolved.
* Output: 3. temp/fight_cause_a3.dta, 2. log/68_poly_a3_fight_cause.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/68_poly_a3_fight_cause.log", replace text
set linesize 255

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

* ── 3. causes ────────────────────────────────────────────────────────────────
merge 1:1 id_parent_2005 wave_num using "4. cleandata/fight_cause_poly2005_a3.dta"
drop if _merge == 2     // units of the dropped 2005 cohort
count if _merge == 1 & wave_num != 2
assert r(N) == 0   // every 2008+ unit-wave has a cause record; 2005 has none (item not asked)
drop _merge
drop if wave_num == 2   // cause not asked in 2005
drop if g_wave == 3     // cohort 2008 has no pre-period without the 2005 wave
foreach r in desa warga {
    gen byte `r'_crowdsport = `r'_crowd
    egen byte `r'_material = rowmax(`r'_property `r'_power `r'_policy)
    egen byte `r'_personal = rowmax(`r'_romance `r'_other)
}
tempname P
postfile `P' str20 y double(mu b se b1 se1 lp n) using "3. temp/fight_cause_a3.dta", replace
foreach r in desa warga {
    foreach c in crowd property power romance ideology policy other material personal {
        local y `r'_`c'
        qui su `y' if g_wave > 0 & rel == -1
        local mu = r(mean)
        qui reghdfe `y' ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        local b = _b[ev_p0]
        local se = _se[ev_p0]
        local b1 = _b[ev_p1]
        local s1 = _se[ev_p1]
        qui test ev_m5 ev_m4 ev_m3 ev_m2
        local lp = r(p)
        post `P' ("`y'") (`mu') (`b') (`se') (`b1') (`s1') (`lp') (e(N))
        di as text "  RESULT `y' (pre mean " %6.4f `mu' "): e0 " %8.5f `b' " (" %7.5f `se' ") e1 " %8.5f `b1' " (" %7.5f `s1' ///
            ") leads p " %6.4f `lp' " | rel. e0 " %6.1f 100*`b'/`mu' "%"
    }
}
* mediator of the most frequent fight type (any mass fight): unconditional indicators, compared with the gate on the
* same sample; then the mediator shares among unit-waves with a fight (a selected sample, descriptive only)
foreach y in conflict_gate resolved med_security med_govt med_leaders med_none {
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    qui reghdfe `y' ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    local b = _b[ev_p0]
    local se = _se[ev_p0]
    qui test ev_m5 ev_m4 ev_m3 ev_m2
    local lp = r(p)
    post `P' ("`y'") (`mu') (`b') (`se') (_b[ev_p1]) (_se[ev_p1]) (`lp') (e(N))
    di as text "  RESULT `y' (pre mean " %6.4f `mu' "): e0 " %8.5f `b' " (" %7.5f `se' ") leads p " %6.4f `lp' " | rel. e0 " %6.1f 100*`b'/`mu' "%"
}
foreach y in med_security med_govt med_leaders med_none resolved {
    qui su `y' if conflict_gate == 1 & g_wave > 0 & rel == -1
    local mu = r(mean)
    qui reghdfe `y' ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 if conflict_gate == 1, absorb(islandwave) vce(cluster kab_g)
    qui test ev_m5 ev_m4 ev_m3 ev_m2
    di as text "  RESULT share among fights `y' (pre " %5.3f `mu' "): e0 " %7.4f _b[ev_p0] " (" %6.4f _se[ev_p0] ") leads p " %6.4f r(p) " | N " e(N)
}
postclose `P'
di as text "  RESULT done"
log close
