********************************************************************************
* 81_poly_a3_mech_dose_no2021.do   (2026-10-09)
* Two checks after 79 showed that the main estimate leans on the 2021 cohort (2018 quakes observed under COVID-19):
* (A) Mechanism results re-estimated with all cohorts and without the 2021 cohort (unit g = 7 dropped, 2021
*     observations of other units kept): inter-village fights (conflict_desa, waves 2008+, cohorts 2011+);
*     district polarisation (Bazzi 2000, Esteban-Ray P without distance, standardised) x every event dummy, with the
*     lead interactions as placebo; disaster safety equipment (mit_equip, from 2008), evacuation signs/routes
*     (mit_evac, from 2014), all-year road to farming area (rd_agri_allyear, from 2018), each on cohorts first
*     exposed after the item's first wave. TWFE (village FE + island x wave FE) and BJS; SE by district.
* (B) Income-dose test of the opportunity-cost channel, set before estimation: if lost income raises conflict, the
*     post-quake change in conflict_gate should be higher (less negative) where the quake hit income harder.
*     Dose markers for exposed units (0 for never exposed):
*       d_mmi7   : first strong shaking at MMI >= VII (intensity; pre-determined by the quake)
*       d_dead   : the village reports earthquake deaths (dis_quake_deaths > 0) in the first post-quake wave
*                  (realised severity; item from 2008, so cohorts 2008+)
*       d_ndvi   : agricultural unit (agri05) whose peak NDVI in the first full year after the quake fell below its
*                  mean of the two years before by more than the treated-agricultural median fall
*                  (realised farm-income loss; post-treatment, exploratory)
*     Event dummies interacted with the marker; reported: e0 low dose, e0 high dose, difference, joint test of the
*     lead interactions. All cohorts and without the 2021 cohort.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 2. log/81_poly_a3_mech_dose_no2021.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/81_poly_a3_mech_dose_no2021.log", replace text
set linesize 255
set varabbrev off
which did_imputation

* ── 0. inputs: Bazzi polarisation, MMI of the first strong event, NDVI change, mechanism items ──
* Bazzi polarisation lives on the BILLY drive (00. rawdata is a symlink); without it the polarisation tests are skipped
local HAVEB = 1
capture confirm file "00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta"
if _rc {
    local HAVEB = 0
    di as text "  RESULT Bazzi file not found (BILLY drive not mounted): polarisation tests skipped"
}
if `HAVEB' {
use "00. input/district_crosswalk.dta", clear
keep bps_2000 bps_2005
drop if missing(bps_2000) | missing(bps_2005)
bysort bps_2005: keep if _n == 1
rename bps_2000 id_dec00
merge m:1 id_dec00 using "00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta", keep(master match) keepusing(P2000_nodist) nogen
gen str4 kab4 = string(bps_2005, "%04.0f")
keep kab4 P2000_nodist
tempfile b00
save `b00'
}


import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
bysort unit_id2005 (ev): gen double _first = ev[1]
keep if ev == _first                               // events on the date of the first strong shaking
collapse (max) mmi_first = mmi_mean_event (min) ev, by(unit_id2005)
gen int Ey = year(ev)
rename unit_id2005 id_parent_2005
keep id_parent_2005 mmi_first Ey
tempfile mmi1
save `mmi1'

import delimited "4. cleandata/raster_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
rename unit_id2005 id_parent_2005
keep id_parent_2005 year ndvi_max
merge m:1 id_parent_2005 using `mmi1', keep(match) keepusing(Ey) nogen
gen double _pre = ndvi_max if inrange(year - Ey, -2, -1)
gen double _post = ndvi_max if year - Ey == 1
collapse (mean) _pre _post, by(id_parent_2005)
gen double ndvi_chg = _post - _pre
keep id_parent_2005 ndvi_chg
tempfile ndvi
save `ndvi'

use id_parent_2005 wave_num mit_evac rd_agri_allyear dis_quake_deaths using "4. cleandata/mech_extra_poly2005_a3.dta", clear
tempfile mx
save `mx'
use id_parent_2005 wave_num mit_equip using "4. cleandata/mech_poly2005_a3.dta", clear
tempfile mp
save `mp'
use id_parent_2005 agri05 using "4. cleandata/cov2005_poly_a3.dta", clear
tempfile ag
save `ag'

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

if `HAVEB' merge m:1 kab4 using `b00', keep(master match) nogen
if !`HAVEB' gen double P2000_nodist = .
merge 1:1 id_parent_2005 wave_num using `mx', keep(master match) nogen
merge 1:1 id_parent_2005 wave_num using `mp', keep(master match) nogen
merge m:1 id_parent_2005 using `mmi1', keep(master match) keepusing(mmi_first) nogen
merge m:1 id_parent_2005 using `ndvi', keep(master match) nogen
merge m:1 id_parent_2005 using `ag', keep(master match) nogen
bysort village_code: gen byte _f = _n == 1
qui su P2000_nodist if _f
gen double zP = (P2000_nodist - r(mean)) / r(sd)
* dose markers (exposed units; never exposed = 0)
gen byte d_mmi7 = g_wave > 0 & mmi_first >= 7 & !missing(mmi_first)
bysort village_code: egen byte d_dead = max(cond(rel == 0, dis_quake_deaths > 0 & !missing(dis_quake_deaths), .))
replace d_dead = 0 if g_wave == 0
qui su ndvi_chg if _f & g_wave > 0 & agri05 == 1, detail
local mfall = r(p50)
gen byte d_ndvi = g_wave > 0 & agri05 == 1 & ndvi_chg < `mfall' & !missing(ndvi_chg)
foreach d in d_mmi7 d_dead d_ndvi {
    qui count if _f & g_wave > 0 & `d' == 1
    local n1 = r(N)
    qui count if _f & g_wave > 0
    di as text "  RESULT dose `d': exposed units with high dose " `n1' " of " r(N)
}
di as text "  RESULT NDVI: treated agricultural median change (first full year vs two years before) = " %7.4f `mfall'
drop _f
tempfile full2
save `full2'

capture program drop es2
program define es2
    * es2 y label sample-condition : TWFE event study + BJS; leads are the ev_m* that vary in the sample
    args y lab cond
    preserve
    keep if `cond'
    local L ""
    foreach k in 6 5 4 3 2 {
        qui count if ev_m`k' == 1
        if r(N) > 0 local L "`L' ev_m`k'"
    }
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    qui reghdfe `y' `L' ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    local b0 = _b[ev_p0]
    local s0 = _se[ev_p0]
    local lp = .
    if "`L'" != "" {
        qui test `L'
        local lp = r(p)
    }
    qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/2) autosample cluster(kab_g) ///
        pretrends(`=max(1, wordcount("`L'"))')
    di as text "  RESULT `lab': mean " %6.4f `mu' " | TWFE e0 = " %8.5f `b0' " (" %7.5f `s0' ") | leads p = " %6.4f `lp' ///
        " | BJS e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") | BJS pre p = " %6.4f e(pre_p) " | N = " e(N)
    restore
end

capture program drop hetx
program define hetx
    * hetx y m lab cond : every event dummy x m (m continuous or 0/1); e0 at m = 0, e0 at m = 1, interaction, lead x m test
    args y m lab cond
    preserve
    keep if `cond'
    local L ""
    local LM ""
    foreach k in 6 5 4 3 2 {
        qui count if ev_m`k' == 1
        if r(N) > 0 {
            gen double _m`k' = ev_m`k' * `m'
            local L "`L' ev_m`k'"
            local LM "`LM' _m`k'"
        }
    }
    forvalues k = 0/5 {
        gen double _p`k' = ev_p`k' * `m'
    }
    qui reghdfe `y' `L' ev_p0-ev_p5 `LM' _p0-_p5, absorb(village_code islandwave) vce(cluster kab_g)
    qui test `LM'
    local lpm = r(p)
    qui lincom ev_p0 + _p0
    di as text "  RESULT `lab': e0 (m = 0) = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e0 (m = 1) = " %8.5f r(estimate) " (" %7.5f r(se) ///
        ") | interaction = " %8.5f _b[_p0] " (" %7.5f _se[_p0] ") p = " %6.4f 2*normal(-abs(_b[_p0]/_se[_p0])) " | lead x m p = " %6.4f `lpm' " | N = " e(N)
    restore
end

* ── (A) mechanisms, all cohorts vs without the 2021 cohort ───────────────────
foreach s in all no2021 {
    local c = cond("`s'" == "all", "1", "g_wave != 7")
    es2 conflict_desa "A conflict_desa `s'" "`c' & wave_num >= 3 & g_wave != 3"
    if `HAVEB' {
        hetx conflict_desa zP "A conflict_desa x polarisation(z) `s'" "`c' & wave_num >= 3 & g_wave != 3 & !missing(zP)"
        hetx conflict_gate zP "A conflict_gate x polarisation(z) `s'" "`c' & !missing(zP)"
    }
    es2 mit_equip "A mit_equip `s'" "`c' & wave_num >= 3 & !inlist(g_wave, 3)"
    es2 mit_evac "A mit_evac `s'" "`c' & wave_num >= 5 & !inlist(g_wave, 3, 4, 5)"
    es2 rd_agri_allyear "A rd_agri_allyear `s'" "`c' & wave_num >= 6 & !inlist(g_wave, 3, 4, 5, 6)"
}

* ── (B) income dose ──────────────────────────────────────────────────────────
foreach s in all no2021 {
    local c = cond("`s'" == "all", "1", "g_wave != 7")
    hetx conflict_gate d_mmi7 "B dose MMI>=VII `s'" "`c'"
    hetx conflict_gate d_dead "B dose quake deaths `s'" "`c'"
    hetx conflict_gate d_ndvi "B dose NDVI fall (agri) `s'" "`c' & (agri05 == 1 | g_wave == 0)"
}
di as text "  RESULT done"
log close
