********************************************************************************
* 72_poly_a3_dcdh.do   (2026-10-06)
* Pre-specified in quality_reports/PRE_SPESIFIKASI_dcdh_2026-10-06.md (written before this run).
* Repeated (non-absorbing) shaking with de Chaisemartin and D'Haultfoeuille's did_multiplegt_dyn.
* D_epi = 1 if the unit had at least one MMI >= VI event between the start of the previous wave's enumeration and
*   the start of this wave's enumeration (2011, 2014: April; 2021: June; otherwise May; before 2005: PODES 2003,
*   August 2002). All 41,485 units are used, including units shaken before 2005.
* D_abs = 1 from the first wave after the first MMI >= VI event since August 2002 (absorbing); units shaken in the
*   2005 interval are dropped from this comparison version only.
* Effects l = 1..3 (l = 1 = first wave after the switch), 2 placebos, clusters = 2005 district, comparisons within
*   island (trends_nonparam). Main: switchers(in); switchers(out) reported separately.
* Placebo sign: placebos are measured backwards from F-1; a positive placebo means the outcome already fell before
*   the switch.
* Output: 2. log/72_poly_a3_dcdh.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/72_poly_a3_dcdh.log", replace text
set linesize 255

* ── 1. exposure per unit and wave ────────────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
keep unit_id2005 ev
gen int wave_num = .
local prev = mdy(8, 1, 2002)
local i = 1
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    local ++i
    local m0 = cond(inlist(`w', 2011, 2014), 4, cond(`w' == 2021, 6, 5))
    local cur = mdy(`m0', 1, `w')
    replace wave_num = `i' if ev >= `prev' & ev < `cur'
    local prev = `cur'
}
gen double ev_pre = ev if ev < mdy(8, 1, 2002)
preserve
collapse (min) first_ev = ev, by(unit_id2005)
rename unit_id2005 id_parent_2005
tempfile first
save `first'
restore
drop if missing(wave_num)
gen byte D_epi = 1
collapse (max) D_epi, by(unit_id2005 wave_num)
rename unit_id2005 id_parent_2005
tempfile epi
save `epi'

* ── 2. panel ─────────────────────────────────────────────────────────────────
use "4. cleandata/panel_poly2005_a3.dta", clear
merge 1:1 id_parent_2005 wave_num using `epi', keep(master match) nogen
replace D_epi = 0 if missing(D_epi)
merge m:1 id_parent_2005 using `first', keep(master match) nogen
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
* absorbing version: first wave whose interval contains the first MMI >= VI event since August 2002
bysort village_code (wave_num): gen byte _c = sum(D_epi)
gen byte D_abs = _c > 0
bysort village_code: egen byte _d05 = max(D_epi * (wave_num == 2))
drop _c
tab wave_num D_epi
egen byte _t = tag(village_code)
count if _t
di as text "  RESULT units " r(N) "; shaken in the 2005 interval: " _N
qui count if _t & _d05
di as text "  RESULT units shaken in the 2005 interval (kept in the episodic version, dropped from the absorbing one): " r(N)
bysort village_code: egen int n_shock = total(D_epi)
qui tab n_shock if _t
tab n_shock if _t
drop _t

* ── 3. estimation ────────────────────────────────────────────────────────────
foreach y in conflict_gate conflict_desa {
    foreach sw in in out {
        preserve
        if "`y'" == "conflict_desa" drop if wave_num == 2
        di as text _n "==== `y' | episodic D | switchers(`sw') ===="
        did_multiplegt_dyn `y' village_code wave_num D_epi, effects(3) placebo(2) switchers(`sw') ///
            cluster(kab_g) trends_nonparam(island) graph_off
        matrix E = e(estimates)
        matrix V = e(variances)
        local r = rowsof(E)
        forvalues k = 1/`r' {
            local nm : rownames E
            local lab : word `k' of `nm'
            di as text "  RESULT `y' epi `sw' `lab': " %8.5f E[`k', 1] " (" %7.5f sqrt(V[`k', 1]) ")"
        }
        capture di as text "  RESULT `y' epi `sw' placebo joint p = " %6.4f e(p_jointplacebo) " | effects joint p = " %6.4f e(p_jointeffects)
        restore
    }
    preserve
    if "`y'" == "conflict_desa" drop if wave_num == 2
    drop if _d05 == 1
    di as text _n "==== `y' | absorbing D (first shaking) ===="
    did_multiplegt_dyn `y' village_code wave_num D_abs, effects(3) placebo(2) cluster(kab_g) trends_nonparam(island) graph_off
    matrix E = e(estimates)
    matrix V = e(variances)
    local r = rowsof(E)
    forvalues k = 1/`r' {
        local nm : rownames E
        local lab : word `k' of `nm'
        di as text "  RESULT `y' abs `lab': " %8.5f E[`k', 1] " (" %7.5f sqrt(V[`k', 1]) ")"
    }
    capture di as text "  RESULT `y' abs placebo joint p = " %6.4f e(p_jointplacebo) " | effects joint p = " %6.4f e(p_jointeffects)
    restore
}
di as text "  RESULT done"
log close
