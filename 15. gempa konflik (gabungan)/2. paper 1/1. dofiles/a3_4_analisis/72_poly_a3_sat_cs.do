********************************************************************************
* 72_poly_a3_sat_cs.do   (2026-10-06)
* Callaway-Sant'Anna for the satellite mechanism outcomes, which so far had TWFE and BJS only, and a new outcome
* from GHS-SMOD (settlement class, 1990-2020). Samples and event timing are copied from:
*   (A) 55_poly_a3_viirs.do          VIIRS annual 2013-2025, treated = first MMI >= VI in 2015-2024
*   (B) 57_poly_a3_openbuildings.do  Open Buildings 2016-2023 in the quake boxes, treated = first of 2017-2023
*   (C) 58_poly_a3_mech_satellite.do annual night lights, NDVI and WorldPop 2000-2025, timing "full"
*   (D) GHS-SMOD epochs 1990/2000/2010/2020 (21_ghsl_smod_unit_a3.py): cohort = first epoch after the quake
* Annual data: 55/57/58 drop the quake year and set the first treated period to the next year. For csdid that
* removes the long2 base period g-1 of every treated unit, which is why the CS pre-trend statistic of 55 was
* degenerate. Here g = the quake year and no year is dropped: the base g-1 is the last full year before the quake,
* Tp0 is the quake year (partly treated) and Tp1 the first full year after, which corresponds to e0 in 55/57/58.
* csdid: regression adjustment without covariates, not-yet-treated controls, long2, SE clustered by district.
* Two pre-trend tests: (i) csdid_estat pretrend, all pre-period ATT(g,t) cells jointly; (ii) joint Wald test of the
* event-study leads from csdid_estat event (long2: each lead relative to g-1). On the annual VIIRS panel (i) was
* numerically degenerate in 55 (chi2 = 3.4e+06), so (ii) is the readable test there.
* (C) runs on a 20% random sample of never-exposed units (seed 42) with all treated units: csdid on the full
*   ~1 million unit-years had not finished after two hours on 4 Oct. The TWFE/BJS of 58 use all units.
* Status 6 Oct: stopped during (C) after two hours without a result; (A) and (B) are in the log, (D) was run
*   separately as 72b_poly_a3_smod.do. For (C) the heterogeneity-robust checks are BJS (58) and dCdH (73).
* Output: 5. output/tables/sat_cs_a3.csv, 2. log/72_poly_a3_sat_cs.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/72_poly_a3_sat_cs.log", replace text
set linesize 255
set varabbrev off
which csdid

tempname E
postfile `E' str4 part str12 y double(mu e0 se0 e1 se1 att seatt ppre_cells dfcells pleads dfleads N) ///
    using "3. temp/sat_cs_a3.dta", replace

tempname C
postfile `C' str4 part str12 y int e double(b se) using "3. temp/es_sat_cs_a3.dta", replace

capture program drop csrep
program define csrep
    * csrep part y mu postname : run after csdid; reports e0, e1, simple ATT and both pre-trend tests
    args part y mu P C
    local N = e(N)
    qui csdid_estat pretrend
    local pc = r(pchi2)
    local dc = r(df)
    qui csdid_estat simple
    matrix S = r(table)
    local att = S[1,1]
    local satt = S[2,1]
    qui csdid_estat event, post
    local cn : colnames e(b)
    foreach c of local cn {
        if regexm("`c'", "^T([mp])([0-9]+)$") {
            local ee = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
            post `C' ("`part'") ("`y'") (`ee') (_b[`c']) (_se[`c'])
        }
    }
    post `C' ("`part'") ("`y'") (-1) (0) (0)
    local leads ""
    foreach c of local cn {
        if regexm("`c'", "^Tm([0-9]+)$") {
            if _se[`c'] > 0 & !missing(_se[`c']) local leads "`leads' `c'"
        }
    }
    local pl = .
    local dl = 0
    if "`leads'" != "" {
        qui test `leads'
        local pl = r(p)
        local dl = r(df)
    }
    local b0 = _b[Tp0]
    local s0 = _se[Tp0]
    capture local b1 = _b[Tp1]
    if _rc local b1 = .
    capture local s1 = _se[Tp1]
    if _rc local s1 = .
    di as text "  RESULT CS `part' `y': e0 = " %8.4f `b0' " (" %7.4f `s0' ") | e1 = " %8.4f `b1' " (" %7.4f `s1' ///
        ") | ATT = " %8.4f `att' " (" %7.4f `satt' ") | pre-trend cells chi2(" `dc' ") p = " %6.4f `pc' ///
        " | leads joint (" `dl' ") p = " %6.4f `pl' " | N = " `N'
    post `P' ("`part'") ("`y'") (`mu') (`b0') (`s0') (`b1') (`s1') (`att') (`satt') (`pc') (`dc') (`pl') (`dl') (`N')
end

* ── first strong shaking per unit (all events since 1990) ────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
preserve
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event) & ev >= date("2013-07-01", "YMD") & ev <= date("2023-12-31", "YMD")
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
keep unit_id2005 Ey
tempfile fx57
save `fx57'
restore
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
keep unit_id2005 Ey
tempfile fx
save `fx'

use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
egen kab_g = group(kab4)
tempfile units
save `units'

* ── (A) VIIRS annual (sample of 55) ──────────────────────────────────────────
import delimited "4. cleandata/viirs_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
drop if Ey > 0 & Ey < 2015                         // no clean pre-period in VIIRS (as in 55)
gen int gvar = cond(Ey > 0, Ey, 0)   // g = quake year, so the long2 base g-1 is the last full pre-year
gen double lrad = ln(1 + rad_masked)
egen long unit = group(unit_id2005)
egen _u = tag(unit)
count if _u & gvar > 0
di as text "  RESULT (A) treated units = " r(N)
count if _u & gvar == 0
di as text "  RESULT (A) never-exposed units = " r(N)
drop _u
foreach y in lrad lit_share {
    qui su `y' if gvar > 0 & year == gvar - 1
    local mu = r(mean)
    qui csdid `y', ivar(unit) time(year) gvar(gvar) method(reg) notyet long2 cluster(kab_g)
    csrep A `y' `mu' `E' `C'
}

* ── (B) Open Buildings (sample of 57) ────────────────────────────────────────
import delimited "4. cleandata/openbuildings_unit_year_a3.csv", clear varnames(1) stringcols(1 2)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx57', keep(master match) nogen
replace Ey = 0 if missing(Ey)
drop if Ey > 0 & Ey < 2017                         // first shaken Jul 2013-2016: no clean pre-year (as in 57)
foreach v in bcount presence height {
    replace `v' = . if nodata_share > 0.10 & !missing(nodata_share)   // as in 57
}
gen double lb = ln(1 + bcount)
gen int gvar = cond(Ey > 0, Ey, 0)   // g = quake year, so the long2 base g-1 is the last full pre-year
egen long unit = group(unit_id2005)
egen _u = tag(unit)
count if _u & gvar > 0
di as text "  RESULT (B) treated units = " r(N)
count if _u & gvar == 0
di as text "  RESULT (B) control units = " r(N)
drop _u
foreach y in lb presence height {
    qui su `y' if gvar > 0 & year == gvar - 1
    local mu = r(mean)
    qui csdid `y', ivar(unit) time(year) gvar(gvar) method(reg) notyet long2 cluster(kab_g)
    csrep B `y' `mu' `E' `C'
}

* (C) only with RUNC=1 in the environment: it did not finish in two hours on 6 Oct
local RUNC : env RUNC
if "`RUNC'" == "1" {
* ── (C) annual night lights, NDVI, WorldPop (sample of 58, timing "full") ────
use "4. cleandata/cov2005_poly_a3.dta", clear
keep id_parent_2005 agri05
rename id_parent_2005 unit_id2005
tempfile cov
save `cov'
import delimited "4. cleandata/raster_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `cov', keep(master match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
drop if Ey > 0 & Ey < 2003                         // fewer than three pre-years (as in 58)
gen int gvar = cond(Ey > 0, Ey, 0)   // g = quake year, so the long2 base g-1 is the last full pre-year
gen double lntl = ln(1 + ntl_long)
gen double lpop = ln(1 + pop_wp)
egen long unit = group(unit_id2005)
* 20% random sample of never-exposed units (runtime); all treated units kept
set seed 42
bysort unit (year): gen double _r = runiform() if _n == 1
bysort unit (year): replace _r = _r[1]
egen _u = tag(unit)
count if _u & gvar == 0
di as text "  RESULT (C) never-exposed units before sampling = " r(N)
drop if gvar == 0 & _r > 0.20                      // keep a 20% sample of never-exposed units
count if _u & gvar == 0
di as text "  RESULT (C) never-exposed units kept = " r(N)
count if _u & gvar > 0
di as text "  RESULT (C) treated units = " r(N)
drop _u _r
tempfile full_c
save `full_c'
foreach spec in lntl ndvi_max ndvi_mean ndvi_agri lpop {
    use `full_c', clear
    local y `spec'
    if "`spec'" == "ndvi_agri" {
        keep if agri05 == 1
        local y ndvi_max
    }
    keep if !missing(`y')
    qui su `y' if gvar > 0 & year == gvar - 1
    local mu = r(mean)
    qui csdid `y', ivar(unit) time(year) gvar(gvar) method(reg) notyet long2 cluster(kab_g)
    csrep C `spec' `mu' `E' `C'
}

}   // end of (C)

* ── (D) GHS-SMOD settlement class, epochs 1990-2020 ──────────────────────────
import delimited "4. cleandata/smod_unit_epoch_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
* cohort = first epoch after the quake year; units first shaken in or before 1990 have no pre-epoch
egen _u = tag(unit_id2005)
count if _u & Ey > 0 & Ey <= 1990
di as text "  RESULT (D) units first shaken by 1990 (dropped) = " r(N)
drop if Ey > 0 & Ey <= 1990
gen int gvar = 0
replace gvar = 2000 if inrange(Ey, 1991, 1999)
replace gvar = 2010 if inrange(Ey, 2000, 2009)
replace gvar = 2020 if inrange(Ey, 2010, 2019)
* first shaken 2020-2024: untreated in every epoch (gvar = 0)
tab gvar if _u
drop _u
egen long unit = group(unit_id2005)
gen byte island = .
replace island = 1 if inrange(real(substr(unit_id2005, 1, 2)), 11, 21)
replace island = 2 if inrange(real(substr(unit_id2005, 1, 2)), 31, 36)
replace island = 3 if inrange(real(substr(unit_id2005, 1, 2)), 51, 53)
replace island = 4 if inrange(real(substr(unit_id2005, 1, 2)), 61, 65)
replace island = 5 if inrange(real(substr(unit_id2005, 1, 2)), 71, 76)
replace island = 6 if inrange(real(substr(unit_id2005, 1, 2)), 81, 82)
replace island = 7 if inrange(real(substr(unit_id2005, 1, 2)), 91, 97)
assert !missing(island)
egen islandep = group(island epoch)
gen int rel = (epoch - gvar) / 10 if gvar > 0
foreach k in 3 2 {
    gen byte ev_m`k' = rel == -`k'
}
foreach k in 0 1 2 {
    gen byte ev_p`k' = rel == `k'
}
foreach y in sh_urban sh_settled smod_mean {
    qui su `y' if gvar > 0 & epoch == gvar - 10
    local mu = r(mean)
    qui reghdfe `y' ev_m3 ev_m2 ev_p0 ev_p1 ev_p2, absorb(unit islandep) vce(cluster kab_g)
    qui test ev_m3 ev_m2
    di as text "  RESULT TWFE D `y': mean " %7.4f `mu' " | e-2 " %8.4f _b[ev_m2] " (" %7.4f _se[ev_m2] ") | e0 " %8.4f _b[ev_p0] ///
        " (" %7.4f _se[ev_p0] ") | e1 " %8.4f _b[ev_p1] " (" %7.4f _se[ev_p1] ") | leads p " %6.4f r(p) " | N " e(N)
    qui csdid `y', ivar(unit) time(epoch) gvar(gvar) method(reg) notyet long2 cluster(kab_g)
    csrep D `y' `mu' `E' `C'
}

postclose `E'
postclose `C'
use "3. temp/sat_cs_a3.dta", clear
export delimited using "5. output/tables/sat_cs_a3.csv", replace
list, noobs abbreviate(10)
di as text "  RESULT done"
log close
