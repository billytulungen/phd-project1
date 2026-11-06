********************************************************************************
* 69_poly_a3_mech_alt.do   (2026-10-06)
* Three further channel tests (inputs from 19_mech_alt_a3.py, 18_pilkada_schedule.py).
* (A) Electoral cycle. pilk_w = district-head election in the 12-month recall window of the wave. If strong shaking
*     removes election-time mobilisation, (i) elections raise inter-village fights, more so in polarised districts
*     (Bazzi & Gudgeon 2021), and (ii) the post-quake drop is larger when an election falls in the window.
*     Event dummies interacted with pilk_w (leads too, as a placebo); island x wave FE; SE clustered by district.
* (B) Shared fate. share_same = share of touching units shaken by the same event; the effect is interacted with the
*     standardised share (treated units only; all event dummies interacted).
* (C) Inter-village cooperation (PODES 2018, 2021, 2024): cohorts 2021 and 2024 against never exposed; reference
*     = the last wave before the quake.
* Sections 1-2 are copied from 65_poly_a3_mechanism_tests.do.
* Output: 2. log/69_poly_a3_mech_alt.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/69_poly_a3_mech_alt.log", replace text
set linesize 255

use "00. input/district_crosswalk.dta", clear
keep bps_2000 bps_2005
drop if missing(bps_2000) | missing(bps_2005)
bysort bps_2005: keep if _n == 1
rename bps_2000 id_dec00
merge m:1 id_dec00 using "00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta", keep(master match) keepusing(P2000_nodist) nogen
gen str4 kab4 = string(bps_2005, "%04.0f")
keep kab4 P2000_nodist
tempfile baz
save `baz'
import delimited "4. cleandata/shared_fate_unit_a3.csv", clear varnames(1) stringcols(1)
rename unit_id2005 id_parent_2005
keep id_parent_2005 share_same
tempfile sf
save `sf'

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
merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_alt_poly2005_a3.dta", keep(master match)
count if _merge == 1
di as text "  RESULT unit-waves without a district election schedule (dropped from (A)) = " r(N)
drop _merge
merge m:1 kab4 using `baz', keep(master match) nogen
merge m:1 id_parent_2005 using `sf', keep(master match) nogen
tempfile full2
save `full2'

* ── (A) electoral cycle ──────────────────────────────────────────────────────
foreach y in conflict_desa conflict_warga conflict_gate {
    use `full2', clear
    drop if missing(pilk_w)
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    local L = cond("`y'" == "conflict_gate", "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2", "ev_m5 ev_m4 ev_m3 ev_m2")
    local LP ""
    foreach v of local L {
        gen byte `v'_p = `v' * pilk_w
        local LP "`LP' `v'_p"
    }
    forvalues k = 0/5 {
        gen byte ev_p`k'_p = ev_p`k' * pilk_w
    }
    qui su `y' if pilk_w == 0 & (g_wave == 0 | rel < 0)
    local m0 = r(mean)
    qui reghdfe `y' `L' ev_p0-ev_p5 pilk_w `LP' ev_p0_p-ev_p5_p, absorb(village_code islandwave) vce(cluster kab_g)
    qui test `LP'
    local lp = r(p)
    di as text "  RESULT (A) `y' (mean, no election, not yet treated " %6.4f `m0' "): election in window " %8.5f _b[pilk_w] " (" %7.5f _se[pilk_w] ///
        ") | e0 no election " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 x election " %8.5f _b[ev_p0_p] " (" %7.5f _se[ev_p0_p] ///
        ") | e1 x election " %8.5f _b[ev_p1_p] " (" %7.5f _se[ev_p1_p] ") | lead x election p " %6.4f `lp' " | N " e(N)
    * Bazzi-Gudgeon: elections x district polarisation (all unit-waves, event dummies as controls)
    qui su P2000_nodist if wave_num == 4
    gen double zP = (P2000_nodist - r(mean)) / r(sd)
    gen double pilk_zP = pilk_w * zP
    qui reghdfe `y' `L' ev_p0-ev_p5 pilk_w pilk_zP, absorb(village_code islandwave) vce(cluster kab_g)
    di as text "  RESULT (A2) `y': election " %8.5f _b[pilk_w] " (" %7.5f _se[pilk_w] ") | election x polarisation(z) " %8.5f _b[pilk_zP] " (" %7.5f _se[pilk_zP] ")"
}

* ── (B) shared fate ──────────────────────────────────────────────────────────
foreach y in conflict_desa conflict_gate {
    use `full2', clear
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    drop if g_wave > 0 & missing(share_same)
    bysort village_code: gen byte _f = _n == 1
    qui su share_same if _f & g_wave > 0
    gen double _z = cond(g_wave > 0, (share_same - r(mean)) / r(sd), 0)
    local L = cond("`y'" == "conflict_gate", "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2", "ev_m5 ev_m4 ev_m3 ev_m2")
    local Lz ""
    foreach v of local L {
        gen double `v'_z = `v' * _z
        local Lz "`Lz' `v'_z"
    }
    forvalues k = 0/5 {
        gen double ev_p`k'_z = ev_p`k' * _z
    }
    qui reghdfe `y' `L' ev_p0-ev_p5 `Lz' ev_p0_z-ev_p5_z, absorb(village_code islandwave) vce(cluster kab_g)
    qui test `Lz'
    di as text "  RESULT (B) `y': e0 at mean share " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 x z(share same event) " %8.5f _b[ev_p0_z] ///
        " (" %7.5f _se[ev_p0_z] ") | lead-interaction p " %6.4f r(p)
}

* ── (C) inter-village cooperation ────────────────────────────────────────────
use `full2', clear
keep if inlist(wave_num, 6, 7, 8) & inlist(g_wave, 0, 7, 8)
drop if missing(coop)
gen byte c_m2 = rel == -2
gen byte c_p0 = rel == 0
gen byte c_p1 = rel == 1
qui su coop if g_wave > 0 & rel == -1
local mu = r(mean)
reghdfe coop c_m2 c_p0 c_p1, absorb(village_code islandwave) vce(cluster kab_g)
egen byte _t = tag(village_code)
qui count if _t & g_wave == 7
local n7 = r(N)
qui count if _t & g_wave == 8
local n8 = r(N)
di as text "  RESULT (C) cooperation (pre mean " %5.3f `mu' "): e0 " %7.4f _b[c_p0] " (" %6.4f _se[c_p0] ") | e1 " %7.4f _b[c_p1] " (" %6.4f _se[c_p1] ///
    ") | lead -2 " %7.4f _b[c_m2] " (" %6.4f _se[c_m2] ") | exposed units: cohort 2021 `n7', cohort 2024 `n8' | N " e(N)
di as text "  RESULT done"
log close
