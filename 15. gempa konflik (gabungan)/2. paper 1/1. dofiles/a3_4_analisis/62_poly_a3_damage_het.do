********************************************************************************
* 62_poly_a3_damage_het.do   (2026-10-05)
* Does the conflict effect depend on how much damage (and hence relief and reconstruction) the district received?
* In the spirit of De Juan, Pierskalla & Schwarz (2020), who find that aid weakens the pacifying effect of the Nepal
* earthquake. Damage = BNPB heavily damaged houses (and displaced persons) per 1,000 residents of the unit's 2005
* district, summed over the calendar year of the unit's first strong quake and the next year (12_bnpb_kab2005.py).
* BNPB sums all hazards in a district-year, so for quake districts this is mostly earthquake damage.
*   (1) split: exposed units in districts above vs below the median damage rate (among exposed units);
*       separate event-time dummies by group, test e0(high) = e0(low)
*   (2) continuous: e0 x standardized ln(1 + damage rate)
* Outcomes: conflict_gate, conflict_any, crime_robbery; conflict_desa on waves 2008+ (cohorts 2011+).
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 2. log/62_poly_a3_damage_het.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/62_poly_a3_damage_het.log", replace text
set linesize 255

import delimited "4. cleandata/bnpb_kab2005_year.csv", clear varnames(1) stringcols(1)
keep kab2005 year house_heavy displaced pop05
tempfile bn
save `bn'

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

* ── 3. damage in the quake year and the next ─────────────────────────────────
gen int Yq = year(first_event) if g_wave > 0
foreach k in 0 1 {
    gen int _y`k' = Yq + `k'
    gen str4 kab2005 = kab4
    rename _y`k' year
    merge m:1 kab2005 year using `bn', keep(master match) keepusing(house_heavy displaced pop05)
    drop _merge kab2005 year
    rename (house_heavy displaced pop05) (hh`k' dp`k' pop`k')
}
egen double hh = rowtotal(hh0 hh1), missing
egen double dp = rowtotal(dp0 dp1), missing
gen double pop = max(pop0, pop1)
gen double dmg = 1000 * hh / pop if g_wave > 0
gen double dsp = 1000 * dp / pop if g_wave > 0
replace dmg = 0 if g_wave > 0 & missing(dmg) & !missing(pop)     // district with no BNPB record in those years
egen byte _t = tag(village_code)
count if _t & g_wave > 0
local ne = r(N)
count if _t & g_wave > 0 & !missing(dmg)
di as text "  RESULT exposed units with a damage rate: " r(N) " of `ne'"
su dmg dsp if _t & g_wave > 0, detail
qui su dmg if _t & g_wave > 0 & !missing(dmg), detail
local med = r(p50)
gen byte hi = dmg > `med' if g_wave > 0 & !missing(dmg)
tab g_wave hi if _t
drop _t
drop if g_wave > 0 & missing(dmg)                 // exposed units without a district damage rate
gen double zd = ln(1 + dmg)
qui su zd if g_wave > 0
replace zd = (zd - r(mean)) / r(sd) if g_wave > 0
replace zd = 0 if g_wave == 0
foreach v of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
    gen byte `v'_h = `v' * (hi == 1)
    gen byte `v'_l = `v' * (hi == 0)
}
foreach v of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
    gen double `v'_z = `v' * zd
}
gen double p0_z = ev_p0 * zd
tempfile full2
save `full2'

* ── 4. estimation ────────────────────────────────────────────────────────────
foreach y in conflict_gate conflict_any crime_robbery conflict_desa {
    use `full2', clear
    if "`y'" == "conflict_desa" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    qui su `y' if g_wave > 0 & rel == -1 & hi == 1
    local mh = r(mean)
    qui su `y' if g_wave > 0 & rel == -1 & hi == 0
    local ml = r(mean)
    qui reghdfe `y' ev_m6_h-ev_m2_h ev_m6_l-ev_m2_l ev_p0_h-ev_p5_h ev_p0_l-ev_p5_l, absorb(village_code islandwave) vce(cluster kab_g)
    local bh = _b[ev_p0_h]
    local sh = _se[ev_p0_h]
    local bl = _b[ev_p0_l]
    local sl = _se[ev_p0_l]
    qui test ev_p0_h = ev_p0_l
    local pd = r(p)
    capture qui test ev_m5_h ev_m4_h ev_m3_h ev_m2_h ev_m5_l ev_m4_l ev_m3_l ev_m2_l
    local lp = r(p)
    di as text "  RESULT `y' split: e0 high damage " %8.4f `bh' " (" %7.4f `sh' ") [pre mean " %6.4f `mh' "] | e0 low damage " %8.4f `bl' ///
        " (" %7.4f `sl' ") [pre mean " %6.4f `ml' "] | diff p " %6.4f `pd' " | leads p " %6.4f `lp' " | N " e(N)
    qui reghdfe `y' ev_m6-ev_m2 ev_p0-ev_p5 p0_z, absorb(village_code islandwave) vce(cluster kab_g)
    di as text "  RESULT `y' continuous: e0 at mean damage " %8.4f _b[ev_p0] " (" %7.4f _se[ev_p0] ") | e0 x z(ln damage) " %8.4f _b[p0_z] ///
        " (" %7.4f _se[p0_z] ")"
    * full interaction: every event-time dummy x damage; the lead interactions test whether more damaged areas were
    * already on a different conflict path before the quake
    qui reghdfe `y' ev_m6-ev_m2 ev_p0-ev_p5 ev_m6_z-ev_m2_z ev_p0_z-ev_p5_z, absorb(village_code islandwave) vce(cluster kab_g)
    capture qui test ev_m5_z ev_m4_z ev_m3_z ev_m2_z
    local lpz = r(p)
    di as text "  RESULT `y' full interaction: e0 x z " %8.4f _b[ev_p0_z] " (" %7.4f _se[ev_p0_z] ") | e1 x z " %8.4f _b[ev_p1_z] ///
        " (" %7.4f _se[ev_p1_z] ") | e-2 x z " %8.4f _b[ev_m2_z] " (" %7.4f _se[ev_m2_z] ") | e-3 x z " %8.4f _b[ev_m3_z] ///
        " (" %7.4f _se[ev_m3_z] ") | lead-interaction p " %6.4f `lpz'
}
di as text "  RESULT done"
log close
