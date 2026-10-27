********************************************************************************
* 73_poly_a3_ntl_dcdh.do   (2026-10-06)
* de Chaisemartin-D'Haultfoeuille event-study estimators (did_multiplegt_dyn) for night lights, alongside the
* TWFE/BJS of 55/58 and the Callaway-Sant'Anna of 72. Treatment: first MMI >= VI shaking since 1990, absorbing
* (D = 1 from the quake year on; later quakes in the same unit are not new treatments).
*   (A) VIIRS annual 2013-2025, sample of 55/72 (treated = first shaken 2015-2024, never-exposed controls)
*   (C) NPP-VIIRS-like annual 2000-2024, sample of 58/72 (treated = first shaken 2003-2023), 20% random sample of
*       never-exposed units (seed 42, as in 72)
* As in 72 the quake year is kept: Effect_1 = quake year (partly treated), Effect_2 = first full year after.
* Placebos compare F_g-1-l with F_g-1 (measured backwards from the last pre-period): a positive placebo means the
* outcome was already falling before the switch. Joint placebo test = parallel-trend test.
* Specs: default; trends_lin (unit-specific linear trends). SE clustered by district.
* Output: 5. output/tables/ntl_dcdh_a3.csv, 2. log/73_poly_a3_ntl_dcdh.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/73_poly_a3_ntl_dcdh.log", replace text
set linesize 255
set varabbrev off
which did_multiplegt_dyn

tempname E
postfile `E' str4 part str10 spec double(e1 se1 e2 se2 e3 se3 pl1 spl1 pl2 spl2 pl3 spl3 pjp pje nsw) ///
    using "3. temp/ntl_dcdh_a3.dta", replace

tempname C
postfile `C' str4 part str10 spec str3 kind int l double(b se) using "3. temp/es_ntl_dcdh_a3.dta", replace

capture program drop dcrep
program define dcrep
    args part spec P C
    local out ""
    foreach k in 1 2 3 {
        capture local e`k' = e(Effect_`k')
        if _rc local e`k' = .
        capture local s`k' = e(se_effect_`k')
        if _rc local s`k' = .
        capture local p`k' = e(Placebo_`k')
        if _rc local p`k' = .
        capture local q`k' = e(se_placebo_`k')
        if _rc local q`k' = .
    }
    capture local pjp = e(p_jointplacebo)
    if _rc local pjp = .
    capture local pje = e(p_jointeffects)
    if _rc local pje = .
    capture local nsw = e(N_switchers_effect_2)
    if _rc local nsw = .
    di as text "  RESULT dCdH `part' `spec': Effect_1 " %8.4f `e1' " (" %7.4f `s1' ") | Effect_2 " %8.4f `e2' " (" %7.4f `s2' ///
        ") | Effect_3 " %8.4f `e3' " (" %7.4f `s3' ") | Placebo_1 " %8.4f `p1' " (" %7.4f `q1' ") | Placebo_2 " %8.4f `p2' ///
        " (" %7.4f `q2' ") | Placebo_3 " %8.4f `p3' " (" %7.4f `q3' ") | joint placebo p " %6.4f `pjp' " | switchers e2 " `nsw'
    forvalues k = 1/8 {
        capture post `C' ("`part'") ("`spec'") ("eff") (`k') (e(Effect_`k')) (e(se_effect_`k'))
        capture post `C' ("`part'") ("`spec'") ("pla") (`k') (e(Placebo_`k')) (e(se_placebo_`k'))
    }
    post `P' ("`part'") ("`spec'") (`e1') (`s1') (`e2') (`s2') (`e3') (`s3') (`p1') (`q1') (`p2') (`q2') (`p3') (`q3') (`pjp') (`pje') (`nsw')
end

* ── first strong shaking per unit ────────────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
keep unit_id2005 Ey
tempfile fx
save `fx'
use id_parent_2005 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
egen kab_g = group(kab4)
tempfile units
save `units'

* ── (A) VIIRS annual 2013-2025 ───────────────────────────────────────────────
import delimited "4. cleandata/viirs_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
drop if Ey > 0 & Ey < 2015                         // no clean pre-period in VIIRS (as in 55)
gen double lrad = ln(1 + rad_masked)
gen byte D = Ey > 0 & year >= Ey
egen long unit = group(unit_id2005)
egen _u = tag(unit)
count if _u & Ey > 0
di as text "  RESULT (A) treated units = " r(N)
drop _u
foreach spec in default trends_lin {
    local opt = cond("`spec'" == "trends_lin", "trends_lin", "")
    did_multiplegt_dyn lrad unit year D, effects(6) placebo(5) cluster(kab_g) graph_off `opt'
    dcrep A `spec' `E' `C'
}

* ── (C) NPP-VIIRS-like annual 2000-2024 ──────────────────────────────────────
import delimited "4. cleandata/raster_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
drop if Ey > 0 & Ey < 2003                         // fewer than three pre-years (as in 58)
keep if year <= 2024 & !missing(ntl_long)
gen double lntl = ln(1 + ntl_long)
gen byte D = Ey > 0 & year >= Ey
egen long unit = group(unit_id2005)
set seed 42
bysort unit (year): gen double _r = runiform() if _n == 1
bysort unit (year): replace _r = _r[1]
drop if Ey == 0 & _r > 0.20                        // 20% sample of never-exposed units, as in 72
drop _r
egen _u = tag(unit)
count if _u & Ey > 0
di as text "  RESULT (C) treated units = " r(N)
count if _u & Ey == 0
di as text "  RESULT (C) never-exposed units kept = " r(N)
drop _u
foreach spec in default trends_lin {
    local opt = cond("`spec'" == "trends_lin", "trends_lin", "")
    did_multiplegt_dyn lntl unit year D, effects(8) placebo(5) cluster(kab_g) graph_off `opt'
    dcrep C `spec' `E' `C'
}

postclose `E'
postclose `C'
use "3. temp/ntl_dcdh_a3.dta", clear
export delimited using "5. output/tables/ntl_dcdh_a3.csv", replace
list, noobs abbreviate(8)
di as text "  RESULT done"
log close
