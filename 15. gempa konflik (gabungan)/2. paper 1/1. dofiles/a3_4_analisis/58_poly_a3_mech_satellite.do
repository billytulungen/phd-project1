********************************************************************************
* 58_poly_a3_mech_satellite.do   (2026-10-04)
* Mechanism tests with annual satellite measures that reach back to 2000, so the earthquakes before the VIIRS era
* (Yogyakarta 2006, Padang 2009, ...) enter as well (08_raster_unit_year_a3.py):
*   lntl     ln(1 + NPP-VIIRS-like night lights), 2000-2024        income / economic activity
*   ndvi_max annual maximum NDVI, 2000-2025 (all units, and agricultural units only: agri05 == 1)
*                                                                    agricultural output
*   lpop     ln(1 + WorldPop population), 2000-2020                  population loss / displacement (modelled)
* Treated: main-panel units whose first MMI >= VI event (since 1990) falls in 2003-2023, so every treated unit has
*   at least three pre-years; units first hit before 2003 are dropped; never-exposed units are controls.
*   Event time = calendar year of the quake (e0 partly pre-quake), leads binned at -6, lags at 8.
* Estimators: TWFE event study with unit FE + province x year FE (preferred, as in 55) and district x year FE;
*   BJS imputation (unit FE + province x year FE). SEs by district. Callaway-Sant'Anna is not run here: on ~1 million
*   unit-years with ~20 cohorts it had not finished the first outcome after two hours (4 Oct); BJS is the
*   heterogeneity-robust estimator for these tests.
* Input : 4. cleandata/raster_unit_year_a3.csv, panel_poly2005_a3.dta, cov2005_poly_a3.dta, mmi_event_native_a3.csv
* Output: 3. temp/es_mech_satellite_a3.dta, 5. output/figures/fig_es_mech_satellite_a3.pdf,
*         2. log/58_poly_a3_mech_satellite.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/58_poly_a3_mech_satellite.log", replace text
set linesize 255

* ── 1. first strong shaking per unit ─────────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
gen int Ey_half = year(first_event) + (month(first_event) >= 7)   // quake year counts as post only if Jan-Jun
keep unit_id2005 Ey Ey_half first_event
tempfile fx
save `fx'

* ── 2. unit list of the main panel, 2005 agricultural status ────────────────
use "4. cleandata/cov2005_poly_a3.dta", clear
keep id_parent_2005 agri05
tempfile cov
save `cov'
use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
merge 1:1 id_parent_2005 using `cov', keep(master match)
count if _merge == 1
di as text "  units without 2005 covariates: " r(N)
drop _merge
rename id_parent_2005 unit_id2005
tempfile units
save `units'

* ── 3. annual satellite panel ────────────────────────────────────────────────
import delimited "4. cleandata/raster_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)                     // never exposed
replace Ey_half = 0 if missing(Ey_half)
egen _u = tag(unit_id2005)
count if _u
di as text "  RESULT panel units with satellite data = " r(N)
count if _u & Ey > 0 & Ey < 2003
di as text "  RESULT units first exposed before 2003 (dropped: fewer than three pre-years) = " r(N)
drop if Ey > 0 & Ey < 2003
count if _u & Ey >= 2003
di as text "  RESULT treated units (first exposed 2003-2023) = " r(N)
count if _u & Ey == 0
di as text "  RESULT never-exposed units = " r(N)
tab Ey if _u
drop _u

gen double lntl = ln(1 + ntl_long)
gen double lpop = ln(1 + pop_wp)
egen long unit = group(unit_id2005)
egen kab_g = group(kab4)
egen provyear = group(prov2 year)
egen kabyear = group(kab4 year)
tempfile full
save `full'

* ── 4. estimation ────────────────────────────────────────────────────────────
tempname E
postfile `E' str4 tm str12 y str8 est int e double(b se) using "3. temp/es_mech_satellite_a3.dta", replace
* Event timing uses the quake DATE (annual composites cover Jan-Dec):
*   cal  : e0 = calendar year of the quake (mixes pre- and post-quake months; a 26 Dec 2004 quake makes 2004 almost
*          entirely pre-quake)
*   half : e0 = quake year if the quake falls in Jan-Jun, else the next year
*   full : the quake year is dropped for treated units; e-1 = last full year before, e0 = first full year after
foreach tm in full half cal {
foreach spec in lntl ndvi_max ndvi_agri lpop {
    use `full', clear
    if "`tm'" == "half" replace Ey = Ey_half if Ey > 0
    if "`tm'" == "full" drop if Ey > 0 & year == Ey
    gen int rel = year - Ey if Ey > 0
    if "`tm'" == "full" replace rel = rel - 1 if rel > 0 & !missing(rel)
    replace rel = -6 if rel < -6 & !missing(rel)     // bin far leads
    replace rel = 8 if rel > 8 & !missing(rel)        // bin far lags
    forvalues k = 6(-1)2 {
        gen byte ev_m`k' = rel == -`k'
    }
    forvalues k = 0/8 {
        gen byte ev_p`k' = rel == `k'
    }
    gen int Ei = cond("`tm'" == "full", Ey + 1, Ey) if Ey > 0
    local y `spec'
    if "`spec'" == "ndvi_agri" {
        keep if agri05 == 1
        local y ndvi_max
    }
    keep if !missing(`y')
    qui su `y' if Ey > 0 & rel == -1
    local mu = r(mean)
    di as text _n "================ [`tm'] `spec' (outcome `y', pre-quake mean at rel = -1: " %7.3f `mu' ") ================"

    foreach fe in provyear kabyear {
        reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p8, absorb(unit `fe') vce(cluster kab_g)
        local tag = cond("`fe'" == "provyear", "TWFEp", "TWFEk")
        forvalues k = 6(-1)2 {
            post `E' ("`tm'") ("`spec'") ("`tag'") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
        }
        post `E' ("`tm'") ("`spec'") ("`tag'") (-1) (0) (0)
        forvalues k = 0/8 {
            post `E' ("`tm'") ("`spec'") ("`tag'") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
        }
        test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
        local pl = r(p)
        lincom (ev_p0 + ev_p1 + ev_p2) / 3
        local b02 = r(estimate)
        local s02 = r(se)
        lincom (ev_p3 + ev_p4 + ev_p5 + ev_p6 + ev_p7 + ev_p8) / 6
        di as text "  RESULT [`tm'] `spec' TWFE `fe': e0 " %7.4f _b[ev_p0] " (" %6.4f _se[ev_p0] ") | e1 " %7.4f _b[ev_p1] " (" %6.4f _se[ev_p1] ///
            ") | avg e0-2 " %7.4f `b02' " (" %6.4f `s02' ") | avg e3-8 " %7.4f r(estimate) " (" %6.4f r(se) ///
            ") | e-3 " %7.4f _b[ev_m3] " | leads F p " %6.4f `pl' " | N " e(N) " | clusters " e(N_clust)
    }

    did_imputation `y' unit year Ei, fe(unit provyear) horizons(0/8) pretrends(5) autosample minn(0) cluster(kab_g)
    forvalues h = 0/8 {
        capture post `E' ("`tm'") ("`spec'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    forvalues h = 1/5 {
        capture post `E' ("`tm'") ("`spec'") ("BJSpre") (-`h') (_b[pre`h']) (_se[pre`h'])
    }
    di as text "  RESULT [`tm'] `spec' BJS provyear: e0 " %7.4f _b[tau0] " (" %6.4f _se[tau0] ") | e1 " %7.4f _b[tau1] " (" %6.4f _se[tau1] ///
        ") | e3 " %7.4f _b[tau3] " (" %6.4f _se[tau3] ") | e6 " %7.4f _b[tau6] " (" %6.4f _se[tau6] ") | pre-trend F p " %6.4f e(pre_p) " | N " e(N)

}
}    // timing
postclose `E'

* ── 5. figure: TWFE (province x year) and BJS ───────────────────────────────
use "3. temp/es_mech_satellite_a3.dta", clear
keep if inlist(est, "TWFEp", "BJS") & tm == "full"
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
replace e = e + 0.15 if est == "BJS"
local g ""
foreach s in lntl ndvi_max ndvi_agri lpop {
    local t = cond("`s'" == "lntl", "ln(1 + night lights)", cond("`s'" == "ndvi_max", "max NDVI, all units", ///
              cond("`s'" == "ndvi_agri", "max NDVI, agricultural units", "ln(1 + WorldPop population)")))
    twoway (rcap lo hi e if y == "`s'" & est == "TWFEp", lcolor(navy)) (scatter b e if y == "`s'" & est == "TWFEp", mcolor(navy) msize(small)) ///
           (rcap lo hi e if y == "`s'" & est == "BJS", lcolor(maroon)) (scatter b e if y == "`s'" & est == "BJS", mcolor(maroon) msymbol(Dh) msize(small)), ///
        yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(gs8)) xlabel(-6(1)8) title("`t'", size(medsmall)) ///
        xtitle("Years relative to the quake") ytitle("") legend(off) ///
        graphregion(color(white)) name(g_`s', replace)
    local g "`g' g_`s'"
}
graph combine `g', cols(2) graphregion(color(white)) ///
    note("Navy: TWFE with unit and province x year FE; maroon diamonds: BJS imputation. Units first shaken at MMI >= VI in 2003-2023 vs never-exposed units; leads binned at -6, lags at 8; 95% CI, SE clustered by district." ///
         "BJS leads are not plotted (measured against all untreated periods).", size(vsmall))
graph export "5. output/figures/fig_es_mech_satellite_a3.pdf", replace
di as text "  RESULT done"
log close
