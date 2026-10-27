********************************************************************************
* 67_poly_a3_kec_division.do   (2026-10-05)
* Between-village ethnic division at the SUBDISTRICT level, the scale at which Bazzi, Gaduh, Rothenberg & Wong (2019,
* AER) show Indonesian villages self-segregate along ethnic lines: fractionalisation (F) and polarisation (P) of the
* 2005 villages' majority ethnic groups within the 2005 subdistrict (16_diversity_unit_a3.py), unweighted and
* weighted by village population. 64% of subdistricts have a single majority group, so the split is mixed (F > 0)
* vs uniform subdistricts; the continuous versions interact every event-time dummy with the standardized measure.
* Outcomes: conflict_desa, conflict_warga (waves 2008+, cohorts 2011+), conflict_gate (all waves).
* Programs hetsplit/hetcont and sections 1-2 as in 66.
* Output: 3. temp/kec_division_a3.dta, 2. log/67_poly_a3_kec_division.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/67_poly_a3_kec_division.log", replace text
set linesize 255

use "00. input/district_crosswalk.dta", clear
keep bps_2000 bps_2005
drop if missing(bps_2000) | missing(bps_2005)
bysort bps_2005: keep if _n == 1
rename bps_2000 id_dec00
merge m:1 id_dec00 using "00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta", keep(master match) ///
    keepusing(F2000 P2000_nodist P2000_delta0p1 P2000_delta0p5 P2000_delta1) nogen
gen str4 kab4 = string(bps_2005, "%04.0f")
keep kab4 F2000 P2000_*
tempfile b00
save `b00'
use "00. input/district_crosswalk.dta", clear
keep bps_2010 bps_2005
drop if missing(bps_2010) | missing(bps_2005)
duplicates drop
rename bps_2010 id_dec10
merge m:1 id_dec10 using "00. rawdata/Bazzi/All2010Kab_Polarization_wdistances.dta", keep(match) keepusing(P2010_nodist) nogen
collapse (mean) P2010_nodist, by(bps_2005)
gen str4 kab4 = string(bps_2005, "%04.0f")
keep kab4 P2010_nodist
tempfile b10
save `b10'
import delimited "4. cleandata/diversity2005_unit_a3.csv", clear varnames(1) stringcols(1 4)
rename unit_id2005 id_parent_2005
gen byte rel2 = n_rel05 >= 2 if !missing(n_rel05)
gen byte nb_diff_any = nb_diff_eth > 0 if !missing(nb_diff_eth)
gen byte kec_mixed = kec_f > 0 if !missing(kec_f)
keep id_parent_2005 kec_f kec_p kec_fw kec_pw kec_mixed kec_nvil
tempfile div
save `div'

capture program drop hetsplit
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
    di as text "  RESULT split `lab' `y': divided " %8.5f `b1' " (" %7.5f `s1' ") [exposed `n1', leads p " %6.4f `l1' "] | other " %8.5f `b0' ///
        " (" %7.5f `s0' ") [exposed `n0', leads p " %6.4f `l0' "] | diff p " %6.4f `pd'
    post DIV ("split") ("`lab'") ("`y'") (`b1') (`s1') (`b0') (`s0') (`pd') (`l1') (`l0')
    restore
end

capture program drop hetcont
program define hetcont
    * hetcont outcome measure label : continuous measure (standardized), all event dummies interacted
    args y x lab
    preserve
    drop if missing(`x')
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    bysort village_code: gen byte _f = _n == 1
    qui su `x' if _f
    gen double _z = (`x' - r(mean)) / r(sd)
    foreach v of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
        gen double `v'_z = `v' * _z
    }
    local L = cond("`y'" == "conflict_gate", "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2", "ev_m5 ev_m4 ev_m3 ev_m2")
    local Lz ""
    foreach v of local L {
        local Lz "`Lz' `v'_z"
    }
    qui reghdfe `y' `L' ev_p0-ev_p5 `Lz' ev_p0_z-ev_p5_z, absorb(village_code islandwave) vce(cluster kab_g)
    capture qui test `Lz'
    local lp = r(p)
    di as text "  RESULT cont `lab' `y': e0 at mean " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 x z " %8.5f _b[ev_p0_z] " (" %7.5f _se[ev_p0_z] ///
        ") | e1 x z " %8.5f _b[ev_p1_z] " (" %7.5f _se[ev_p1_z] ") | lead-interaction p " %6.4f `lp'
    post DIV ("cont") ("`lab'") ("`y'") (_b[ev_p0_z]) (_se[ev_p0_z]) (_b[ev_p1_z]) (_se[ev_p1_z]) (.) (`lp') (.)
    restore
end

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

* ── 3. subdistrict division ─────────────────────────────────────────────────
merge m:1 id_parent_2005 using `div', keep(master match) nogen
egen _t = tag(village_code)
tab kec_mixed g_wave if _t, missing
drop _t
postfile DIV str6 kind str16 m str16 y double(b1 s1 b0 s0 pd l1 l0) using "3. temp/kec_division_a3.dta", replace
foreach y in conflict_desa conflict_warga conflict_gate {
    hetsplit `y' kec_mixed kec_mixed
    foreach v in kec_f kec_p kec_fw kec_pw {
        hetcont `y' `v' `v'
    }
}
* subdistricts with at least 5 villages, where a share-based measure is meaningful
keep if kec_nvil >= 5
foreach y in conflict_desa conflict_gate {
    hetsplit `y' kec_mixed kec_mixed_n5
    hetcont `y' kec_f kec_f_n5
}
postclose DIV
di as text "  RESULT done"
log close
