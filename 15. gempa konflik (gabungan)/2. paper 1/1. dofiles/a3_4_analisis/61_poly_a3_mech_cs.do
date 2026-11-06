********************************************************************************
* 61_poly_a3_mech_cs.do   (2026-10-04)
* Callaway-Sant'Anna for the mechanisms that pass the screen in 60 (and the core safety-equipment item from 53):
*   mit_equip (safety equipment, 2008+), mit_evac (evacuation signs/routes, 2014+), rd_agri_allyear (farm-centre road
*   passable all year, 2018+), and the damage checks disab_physical_n and dis_quake_rep.
* Same specification as 53: csdid, regression adjustment, not-yet-treated controls, long2 differences, island
* covariates, SE clustered by district. Cohorts first exposed at or before an item's first observed wave are dropped.
* Reported: e0..e2 and the average of post periods; the CS pre-trend test.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 3. temp/mech_cs_a3.dta, 2. log/61_poly_a3_mech_cs.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/61_poly_a3_mech_cs.log", replace text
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

merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_poly2005_a3.dta", keep(master match) keepusing(mit_equip) nogen
merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_extra_poly2005_a3.dta", keep(master match) ///
    keepusing(mit_evac rd_agri_allyear disab_physical_n dis_quake_rep) nogen
tempfile m
save `m'

tempname P
postfile `P' str18 y str8 stat int e double(b se) using "3. temp/mech_cs_a3.dta", replace
foreach y in mit_equip mit_evac rd_agri_allyear disab_physical_n dis_quake_rep {
    use `m', clear
    qui su wave_num if !missing(`y')
    local w0 = r(min)
    drop if g_wave > 0 & g_wave <= `w0'
    keep if !missing(`y')
    egen _t = tag(village_code) if g_wave > 0
    qui count if _t == 1
    local ne = r(N)
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    capture noisily csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
    if _rc {
        di as text "  RESULT `y' CS FAILED rc = " _rc
        continue
    }
    capture noisily csdid_estat event
    if _rc {
        di as text "  RESULT `y' CS event aggregation FAILED rc = " _rc
        continue
    }
    matrix T = r(table)
    local cn : colnames T
    local j = 0
    local s ""
    foreach c of local cn {
        local ++j
        if regexm("`c'", "^T([mp])([0-9]+)$") {
            local e = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
            post `P' ("`y'") ("event") (`e') (T[1,`j']) (T[2,`j'])
            if inrange(`e', -3, 2) local s = "`s' | e`e' " + string(T[1,`j'], "%8.4f") + " (" + string(T[2,`j'], "%6.4f") + ")"
        }
        if "`c'" == "Pre_avg" local pa = string(T[1,`j'], "%8.4f") + " (" + string(T[2,`j'], "%6.4f") + ")"
        if "`c'" == "Post_avg" local po = string(T[1,`j'], "%8.4f") + " (" + string(T[2,`j'], "%6.4f") + ")"
    }
    capture csdid_estat pretrend
    local pp = cond(_rc, ., r(pchi2))
    di as text "  RESULT `y' CS (first wave `w0', exposed units `ne', pre mean " %7.3f `mu' "): post avg `po' | pre avg `pa' `s' | pre-trend p " %6.4f `pp'
}
postclose `P'
di as text "  RESULT done"
log close
