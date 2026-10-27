********************************************************************************
* 78_poly_a3_covid_mobility.do   (2026-10-07)
* Second test of the COVID threat to the 2021 wave, with district mobility during the restrictions
* (24_meta_mobility_unit_a3.py: Meta Movement Range, mean change in movement June 2020 - May 2021, the recall year
* of the PODES 2021 conflict item, relative to February 2020). mobdrop = -mob_change (higher = stronger fall in
* movement), standardised over units. COVID outbreak (covid21) as in 76. Specifications, set before estimation,
* outcome conflict_gate, village FE + island x wave FE, SE by district:
*   mobwave : + mobdrop x wave dummies (+ covid21 x wave FE)
*   lowmob / highmob : units in districts with mobdrop below / above the median district (all cohorts)
*   c2021   : cohort 2021 and never exposed; event dummies interacted with mobdrop (continuous), + mobdrop x wave
*   c2021 split : cohort 2021 e0 for low / high mobdrop districts
* If the 2021-cohort decline reflects restrictions rather than the quake, it should be concentrated where movement
* fell most, and mobdrop x wave controls should absorb it.
* Sections 1-3 are copied from 76_poly_a3_covid_casualty.do (sample of 50 + COVID item).
* Output: 2. log/78_poly_a3_covid_mobility.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/78_poly_a3_covid_mobility.log", replace text
set linesize 255
set varabbrev off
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

preserve
import delimited "4. cleandata/mobility_unit_a3.csv", clear varnames(1) stringcols(1 2)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
rename unit_id2005 id_parent_2005
keep id_parent_2005 mob_change stay_put
tempfile mob
save `mob'
restore
merge m:1 id_parent_2005 using `mob', keep(master match)
drop _merge
count if missing(mob_change)
di as text "  RESULT unit-waves without mobility data (dropped) = " r(N)
drop if missing(mob_change)    // units in the Papua highland districts without Meta data
gen double mobdrop = -mob_change
egen byte _t = tag(village_code)
qui su mobdrop if _t, detail
local med = r(p50)
di as text "  RESULT mobility drop (units): mean " %6.3f r(mean) " | median " %6.3f r(p50) " | p10 " %6.3f r(p10) " | p90 " %6.3f r(p90)
qui su mobdrop if _t
replace mobdrop = (mobdrop - r(mean)) / r(sd)
qui su mobdrop if _t, detail
gen byte highmob = mobdrop > r(p50) if !missing(mobdrop)
foreach g in 0 3 4 6 7 8 {
    qui su mobdrop if _t & g_wave == `g'
    di as text "  RESULT mean standardised mobility drop, cohort g = `g': " %6.3f r(mean)
}
qui corr mobdrop covid21 if _t
di as text "  RESULT corr(mobdrop, covid21) across units = " %6.3f r(rho)
drop _t
forvalues w = 3/8 {
    gen double mobw`w' = mobdrop * (wave_num == `w')
}
tempfile full3
save `full3'

local L "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2"
* mobdrop x wave controls
use `full3', clear
qui reghdfe conflict_gate `L' ev_p0-ev_p5 mobw3-mobw8, absorb(village_code islandwave cwave) vce(cluster kab_g)
qui test `L'
di as text "  RESULT mobwave TWFE: e0 = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e1 = " %8.5f _b[ev_p1] " (" %7.5f _se[ev_p1] ") | leads p = " %6.4f r(p) " | N = " e(N)
qui did_imputation conflict_gate village_code wave_num Ei, fe(village_code islandwave cwave) timecontrols(mobw3 mobw4 mobw5 mobw6 mobw7 mobw8) ///
    delta(1) horizons(0/2) pretrends(5) autosample cluster(kab_g)
di as text "  RESULT mobwave BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ") | pre-trend p = " %6.4f e(pre_p)
* split by district mobility drop
foreach h in 0 1 {
    use `full3', clear
    keep if highmob == `h'
    local nm = cond(`h', "highmob", "lowmob")
    qui reghdfe conflict_gate `L' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    qui test `L'
    di as text "  RESULT `nm' TWFE: e0 = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e1 = " %8.5f _b[ev_p1] " (" %7.5f _se[ev_p1] ") | leads p = " %6.4f r(p) " | N = " e(N)
}
* cohort 2021: effect by mobility drop
use `full3', clear
keep if inlist(g_wave, 0, 7)
foreach v in ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0 ev_p1 {
    capture gen double `v'_m = `v' * mobdrop
}
qui reghdfe conflict_gate ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0 ev_p1 ev_m6_m ev_m5_m ev_m4_m ev_m3_m ev_m2_m ev_p0_m ev_p1_m mobw3-mobw8, ///
    absorb(village_code islandwave cwave) vce(cluster kab_g)
qui test ev_m6_m ev_m5_m ev_m4_m ev_m3_m ev_m2_m
di as text "  RESULT c2021: e0 at mean mobility drop = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 x mobdrop (per SD) = " %8.5f _b[ev_p0_m] ///
    " (" %7.5f _se[ev_p0_m] ") p = " %6.4f 2*normal(-abs(_b[ev_p0_m]/_se[ev_p0_m])) " | lead x mobdrop p = " %6.4f r(p) " | N = " e(N)
foreach h in 0 1 {
    use `full3', clear
    keep if inlist(g_wave, 0, 7) & highmob == `h'
    local nm = cond(`h', "high", "low")
    qui reghdfe conflict_gate ev_m5 ev_m4 ev_m3 ev_m2 ev_p0 ev_p1, absorb(village_code islandwave cwave) vce(cluster kab_g)
    qui test ev_m5 ev_m4 ev_m3 ev_m2           // cohort 2021 has leads e-5 to e-2 only
    local lp = r(p)
    qui count if g_wave == 7 & ev_p0 == 1
    di as text "  RESULT c2021 `nm' mobility drop: e0 = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | leads p = " %6.4f `lp' " | treated units " r(N)
}
di as text "  RESULT done"
log close
