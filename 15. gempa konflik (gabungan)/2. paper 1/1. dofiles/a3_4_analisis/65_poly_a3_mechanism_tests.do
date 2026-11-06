********************************************************************************
* 65_poly_a3_mechanism_tests.do   (2026-10-05)
* Three tests that separate channels with the data in hand.
* (A) Composition by opponent (2008+ waves, cohorts 2011+): fights between resident groups, between villages, with
*     security forces, with government officials, among students, ethnic, other.
* (B) Spillover to neighbours: units never shaken at MMI >= VI themselves, "treated" when a unit within 10 km (or a
*     touching unit) is first shaken; controls have no shaken unit within 10 km. A contact/mobilisation channel predicts
*     fewer INTER-village fights in these neighbours and no change in within-village fights.
* (C) Heterogeneity by pre-quake characteristics: any mass fight reported in 2005; agricultural main livelihood (2005);
*     police post in 2005; ethnic polarisation of the 2000 district (Bazzi; Esteban-Ray P, no distance), above vs
*     below the median. Event dummies split by group, group-specific lead tests, e0 difference tested.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 3. temp/mechanism_tests_a3.dta, 2. log/65_poly_a3_mechanism_tests.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/65_poly_a3_mechanism_tests.log", replace text
set linesize 255

* pre-quake characteristics
use "00. input/district_crosswalk.dta", clear
keep bps_2000 bps_2005
drop if missing(bps_2000) | missing(bps_2005)
bysort bps_2005: keep if _n == 1
rename bps_2000 id_dec00
merge m:1 id_dec00 using "00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta", keep(master match) keepusing(F2000 P2000_nodist) nogen
gen str4 kab4 = string(bps_2005, "%04.0f")
keep kab4 F2000 P2000_nodist
tempfile baz
save `baz'
use id_parent_2005 wave_num police using "4. cleandata/mech_poly2005_a3.dta" if wave_num == 2, clear
rename police police05
drop wave_num
merge 1:1 id_parent_2005 using "4. cleandata/cov2005_poly_a3.dta", keepusing(agri05) nogen
tempfile pre
save `pre'
import delimited "4. cleandata/neighbor_exposure_a3.csv", clear varnames(1) stringcols(1 2 3 4)
rename unit_id2005 id_parent_2005
gen nb10 = date(nb10_first, "YMD")
gen nbt = date(nb_touch_first, "YMD")
keep id_parent_2005 nb10 nbt n_10km
tempfile nb
save `nb'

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

* ── 3. pre-quake characteristics ─────────────────────────────────────────────
merge m:1 id_parent_2005 using `pre', keep(master match) nogen
merge m:1 kab4 using `baz', keep(master match) nogen
bysort village_code: egen byte conf05 = max(conflict_gate * (wave_num == 2))
tempfile full2
save `full2'

tempname P
postfile `P' str14 test str22 y str10 grp double(b se lp n) using "3. temp/mechanism_tests_a3.dta", replace

* ── (A) composition by opponent ──────────────────────────────────────────────
foreach y in conflict_warga conflict_desa conflict_suku conflict_vs_security conflict_vs_govt conflict_students conflict_other {
    use `full2', clear
    drop if wave_num == 2
    drop if g_wave == 3
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    qui reghdfe `y' ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    local b = _b[ev_p0]
    local se = _se[ev_p0]
    local b1 = _b[ev_p1]
    local s1 = _se[ev_p1]
    capture qui test ev_m5 ev_m4 ev_m3 ev_m2
    local lp = r(p)
    post `P' ("composition") ("`y'") ("all") (`b') (`se') (`lp') (e(N))
    capture qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) horizons(0/2) pretrends(3) autosample minn(0) cluster(kab_g)
    local bb = cond(_rc, ., _b[tau0])
    local bs = cond(_rc, ., _se[tau0])
    di as text "  RESULT (A) `y' (pre mean " %6.4f `mu' "): TWFE e0 " %8.5f `b' " (" %7.5f `se' ") e1 " %8.5f `b1' " (" %7.5f `s1' ///
        ") leads p " %6.4f `lp' " | BJS e0 " %8.5f `bb' " (" %7.5f `bs' ") | rel. e0 " %6.1f 100*`b'/`mu' "%"
}

* ── (B) spillover to never-shaken neighbours ────────────────────────────────
foreach nbv in nb10 nbt {
    foreach y in conflict_desa conflict_warga conflict_gate {
        use `full2', clear
        merge m:1 id_parent_2005 using `nb', keep(master match) nogen
        keep if g_wave == 0                                   // never shaken themselves
        gen byte g_nb = 0
        local i = 1
        foreach w in 2005 2008 2011 2014 2018 2021 2024 {
            local ++i
            local m0 = cond(inlist(`w', 2011, 2014), 4, cond(`w' == 2021, 6, 5))
            replace g_nb = `i' if g_nb == 0 & !missing(`nbv') & `nbv' < mdy(`m0', 1, `w')
        }
        drop if g_nb == 2                                     // neighbour shaken before the first wave
        if "`nbv'" == "nbt" drop if g_nb == 0 & !missing(nb10)   // touching version: controls have no shaken unit within 10 km
        if "`y'" != "conflict_gate" {
            drop if wave_num == 2
            drop if g_nb == 3
        }
        drop rel ev_m* ev_p* Ei
        gen int rel = wave_num - g_nb if g_nb > 0
        forvalues k = 6(-1)2 {
            gen byte ev_m`k' = rel == -`k'
        }
        forvalues k = 0/5 {
            gen byte ev_p`k' = rel == `k'
        }
        gen int Ei = g_nb if g_nb > 0
        egen _t = tag(village_code)
        qui count if _t & g_nb > 0
        local nt = r(N)
        drop _t
        qui su `y' if g_nb > 0 & rel == -1
        local mu = r(mean)
        local leads = cond("`y'" == "conflict_gate", "ev_m6 ev_m5 ev_m4 ev_m3 ev_m2", "ev_m5 ev_m4 ev_m3 ev_m2")
        qui reghdfe `y' `leads' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        local b = _b[ev_p0]
        local se = _se[ev_p0]
        capture qui test `leads'
        local lp = r(p)
        post `P' ("spill_`nbv'") ("`y'") ("all") (`b') (`se') (`lp') (e(N))
        capture qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) horizons(0/2) pretrends(3) autosample minn(0) cluster(kab_g)
        local bb = cond(_rc, ., _b[tau0])
        local bs = cond(_rc, ., _se[tau0])
        di as text "  RESULT (B) `nbv' `y' (neighbour-exposed units `nt', pre mean " %6.4f `mu' "): TWFE e0 " %8.5f `b' " (" %7.5f `se' ///
            ") leads p " %6.4f `lp' " | BJS e0 " %8.5f `bb' " (" %7.5f `bs' ")"
    }
}

* ── (C) heterogeneity by pre-quake characteristics ───────────────────────────
use `full2', clear
bysort village_code: gen byte _f = _n == 1
qui su P2000_nodist if _f, detail
gen byte polar_hi = P2000_nodist > r(p50) if !missing(P2000_nodist)
drop _f
gen byte agri_hi = agri05 == 1 if !missing(agri05)
gen byte police_hi = police05 == 1 if !missing(police05)
gen byte conf_hi = conf05 == 1 if !missing(conf05)
save `full2', replace
foreach h in conf_hi agri_hi police_hi polar_hi {
    foreach y in conflict_gate conflict_desa {
        use `full2', clear
        drop if missing(`h')
        if "`y'" == "conflict_desa" {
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
        post `P' ("het_`h'") ("`y'") ("1") (`b1') (`s1') (`l1') (e(N))
        post `P' ("het_`h'") ("`y'") ("0") (`b0') (`s0') (`l0') (e(N))
        egen _t = tag(village_code)
        qui count if _t & g_wave > 0 & `h' == 1
        local n1 = r(N)
        qui count if _t & g_wave > 0 & `h' == 0
        local n0 = r(N)
        di as text "  RESULT (C) `h' `y': e0 if 1 " %8.5f `b1' " (" %7.5f `s1' ") [exposed `n1', leads p " %6.4f `l1' "] | e0 if 0 " %8.5f `b0' ///
            " (" %7.5f `s0' ") [exposed `n0', leads p " %6.4f `l0' "] | diff p " %6.4f `pd'
    }
}
postclose `P'
di as text "  RESULT done"
log close
