********************************************************************************
* 55_poly_a3_viirs.do   (2026-10-03)
* Economic channel with annual VIIRS night lights (2013-2025) on the a3 polygon panel.
*   Treated: units of the main panel whose first MMI>=VI event (since 1990) falls in 2015-2024, so every treated
*   unit has at least two pre-years. Units first hit before 2015 are dropped; never-exposed units are controls.
*   Event time from the quake date: the quake year is dropped (mixed months); e0 = first full year after. Before 5 Oct:
*   e0 was the quake year. Income collapse predicts lower lights after the quake; reconstruction predicts higher.
*   Outcomes: ln(1 + masked radiance) and lit share of the unit area.
*   Estimators: TWFE event study (unit FE + island x year FE), BJS imputation, Callaway-Sant'Anna (not-yet + never);
*   SEs clustered by district (2005 code).
* Input : 4. cleandata/viirs_unit_year_a3.csv, panel_poly2005_a3.dta, mmi_event_native_a3.csv
* Output: 3. temp/es_viirs_a3.dta, 5. output/figures/fig_es_viirs_a3_{lrad,lit}.pdf, 2. log/55_poly_a3_viirs.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/55_poly_a3_viirs.log", replace text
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
keep unit_id2005 Ey
tempfile fx
save `fx'

* ── 2. unit list of the main panel (KRB, complete units) ─────────────────────
use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
tempfile units
save `units'

* ── 3. annual VIIRS panel ────────────────────────────────────────────────────
import delimited "4. cleandata/viirs_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match)
count if _merge == 3
assert r(N) > 0
drop _merge
egen _u = tag(unit_id2005)
count if _u
di as text "  RESULT panel units with VIIRS = " r(N)
drop _u
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)                     // never exposed
egen _u = tag(unit_id2005)
count if _u & Ey > 0 & Ey < 2015
di as text "  RESULT units first exposed before 2015 (dropped: no clean pre-period in VIIRS) = " r(N)
drop if Ey > 0 & Ey < 2015
count if _u & Ey >= 2015
di as text "  RESULT treated units (first exposed 2015-2024) = " r(N)
count if _u & Ey == 0
di as text "  RESULT never-exposed units = " r(N)
tab Ey if _u
drop _u

gen double lrad = ln(1 + rad_masked)
egen long unit = group(unit_id2005)
egen kab_g = group(kab4)
gen byte island = .
replace island = 1 if inrange(real(prov2), 11, 21)
replace island = 2 if inrange(real(prov2), 31, 36)
replace island = 3 if inrange(real(prov2), 51, 53)
replace island = 4 if inrange(real(prov2), 61, 65)
replace island = 5 if inrange(real(prov2), 71, 76)
replace island = 6 if inrange(real(prov2), 81, 82)
replace island = 7 if inrange(real(prov2), 91, 97)
assert !missing(island)
egen islandyear = group(island year)
egen provyear = group(prov2 year)
egen kabyear = group(kab4 year)
* VIIRS annual composites cover Jan-Dec, so the quake year mixes pre- and post-quake months. It is dropped for treated
* units: e-1 = last full year before the quake, e0 = first full year after (changed 2026-10-05).
count if Ey > 0 & year == Ey
di as text "  treated unit-years in the quake year (dropped): " r(N)
drop if Ey > 0 & year == Ey
gen int rel = year - Ey if Ey > 0
replace rel = rel - 1 if rel > 0 & !missing(rel)
replace rel = -6 if rel < -6 & !missing(rel)     // bin far leads
replace rel = 7 if rel > 7 & !missing(rel)        // bin far lags
forvalues k = 6(-1)2 {
    gen byte ev_m`k' = rel == -`k'
}
forvalues k = 0/7 {
    gen byte ev_p`k' = rel == `k'
}
gen int Ei = Ey + 1 if Ey > 0                      // first full year after the quake
gen int gvar = cond(Ey > 0, Ey + 1, 0)
tempfile full
save `full'

* ── 4. estimation ────────────────────────────────────────────────────────────
tempname E
postfile `E' str10 y str8 est int e double(b se) using "3. temp/es_viirs_a3.dta", replace
foreach y in lrad lit_share {
    use `full', clear
    qui su `y' if Ey > 0 & rel == -1
    di as text _n "================ outcome = `y' (pre-quake mean, rel = -1: " %6.3f r(mean) ") ================"

    reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p7, absorb(unit islandyear) vce(cluster kab_g)
    forvalues k = 6(-1)2 {
        post `E' ("`y'") ("TWFE") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    post `E' ("`y'") ("TWFE") (-1) (0) (0)
    forvalues k = 0/7 {
        post `E' ("`y'") ("TWFE") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    di as text "  RESULT `y' TWFE e0 = " %8.4f _b[ev_p0] " (" %7.4f _se[ev_p0] ") | e1 = " %8.4f _b[ev_p1] " (" %7.4f _se[ev_p1] ///
        ") | e3 = " %8.4f _b[ev_p3] " (" %7.4f _se[ev_p3] ") | leads F p = " %6.4f r(p) " | N = " e(N)

    * same comparison within province x year and within district x year: treated areas grew faster before the quakes,
    * so the island x year version picks up regional growth trends
    foreach fe in provyear kabyear {
        reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p7, absorb(unit `fe') vce(cluster kab_g)
        local tag = cond("`fe'" == "provyear", "TWFEp", "TWFEk")
        forvalues k = 6(-1)2 {
            post `E' ("`y'") ("`tag'") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
        }
        post `E' ("`y'") ("`tag'") (-1) (0) (0)
        forvalues k = 0/7 {
            post `E' ("`y'") ("`tag'") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
        }
        test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
        di as text "  RESULT `y' TWFE `fe' e0 = " %8.4f _b[ev_p0] " (" %7.4f _se[ev_p0] ") | e1 = " %8.4f _b[ev_p1] " (" %7.4f _se[ev_p1] ///
            ") | e3 = " %8.4f _b[ev_p3] " (" %7.4f _se[ev_p3] ") | e-5 = " %8.4f _b[ev_m5] " | leads F p = " %6.4f r(p)
    }
    * trend break: each unit gets its own linear trend; post-quake coefficients are deviations from that line.
    * TWFE: unit trends estimated on all years. BJS: unit trends estimated on untreated years only (pre-quake for
    * treated units), which is the cleaner test of a break.
    reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p7, absorb(unit##c.year provyear) vce(cluster kab_g)
    forvalues k = 6(-1)2 {
        post `E' ("`y'") ("TWFEtr") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    post `E' ("`y'") ("TWFEtr") (-1) (0) (0)
    forvalues k = 0/7 {
        post `E' ("`y'") ("TWFEtr") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    di as text "  RESULT `y' TREND-BREAK TWFE (unit trends, prov x year) e0 = " %8.4f _b[ev_p0] " (" %7.4f _se[ev_p0] ") | e1 = " %8.4f _b[ev_p1] ///
        " (" %7.4f _se[ev_p1] ") | e3 = " %8.4f _b[ev_p3] " (" %7.4f _se[ev_p3] ") | e5 = " %8.4f _b[ev_p5] " (" %7.4f _se[ev_p5] ") | leads F p = " %6.4f r(p)
    did_imputation `y' unit year Ei, fe(unit provyear) unitcontrols(year) horizons(0/7) pretrends(3) autosample minn(0) cluster(kab_g)
    forvalues h = 0/7 {
        capture post `E' ("`y'") ("BJStr") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    di as text "  RESULT `y' TREND-BREAK BJS (unit trends from untreated years, prov x year) e0 = " %8.4f _b[tau0] " (" %7.4f _se[tau0] ///
        ") | e1 = " %8.4f _b[tau1] " (" %7.4f _se[tau1] ") | e3 = " %8.4f _b[tau3] " (" %7.4f _se[tau3] ") | e5 = " %8.4f _b[tau5] " (" %7.4f _se[tau5] ///
        ") | pre-trend F p = " %6.4f e(pre_p) " | N = " e(N)

    did_imputation `y' unit year Ei, fe(unit kabyear) horizons(0/7) pretrends(5) autosample cluster(kab_g)
    di as text "  RESULT `y' BJS kabyear e0 = " %8.4f _b[tau0] " (" %7.4f _se[tau0] ") | e1 = " %8.4f _b[tau1] " (" %7.4f _se[tau1] ///
        ") | e3 = " %8.4f _b[tau3] " (" %7.4f _se[tau3] ") | pre-trend F p = " %6.4f e(pre_p)

    did_imputation `y' unit year Ei, fe(unit islandyear) horizons(0/7) pretrends(5) autosample cluster(kab_g)
    forvalues h = 0/7 {
        capture post `E' ("`y'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    di as text "  RESULT `y' BJS e0 = " %8.4f _b[tau0] " (" %7.4f _se[tau0] ") | e1 = " %8.4f _b[tau1] " (" %7.4f _se[tau1] ///
        ") | e3 = " %8.4f _b[tau3] " (" %7.4f _se[tau3] ") | pre-trend F p = " %6.4f e(pre_p)

    csdid `y', ivar(unit) time(year) gvar(gvar) method(reg) notyet cluster(kab_g)
    csdid_estat event
    matrix T = r(table)
    local cn : colnames T
    local j = 0
    foreach c of local cn {
        local ++j
        if regexm("`c'", "^T([mp])([0-9]+)$") {
            local e = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
            post `E' ("`y'") ("CS") (`e') (T[1,`j']) (T[2,`j'])
            if inlist(`e', 0, 1, 3) di as text "  RESULT `y' CS e`e' = " %8.4f T[1,`j'] " (" %7.4f T[2,`j'] ")"
        }
    }
    csdid_estat pretrend
    di as text "  RESULT `y' CS pre-trend chi2(" r(df) ") = " %7.2f r(chi2) " p = " %6.4f r(pchi2)
}
postclose `E'

* ── 5. figures ───────────────────────────────────────────────────────────────
use "3. temp/es_viirs_a3.dta", clear
keep if inrange(e, -6, 7)
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
gen double x = e + cond(est == "CS", -0.2, cond(est == "TWFE", 0, 0.2))
foreach y in lrad lit_share {
    local yt = cond("`y'" == "lrad", "ln(1 + masked radiance)", "Lit share of unit area")
    twoway (rcap lo hi x if y == "`y'" & est == "TWFE", lcolor(maroon)) ///
           (scatter b x if y == "`y'" & est == "TWFE", mcolor(maroon) msymbol(D)) ///
           (rcap lo hi x if y == "`y'" & est == "CS", lcolor(navy)) ///
           (scatter b x if y == "`y'" & est == "CS", mcolor(navy) msymbol(O)) ///
           (rcap lo hi x if y == "`y'" & est == "BJS" & e >= 0, lcolor(dkorange)) ///
           (scatter b x if y == "`y'" & est == "BJS" & e >= 0, mcolor(dkorange) msymbol(S)), ///
        yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(gs10)) xlabel(-6(1)7) ///
        xtitle("Years relative to first strong shaking (MMI >= VI)") ytitle("Effect on `yt'") ///
        legend(order(2 "TWFE" 4 "Callaway-Sant'Anna" 6 "BJS imputation") rows(1) position(6)) ///
        graphregion(color(white)) note("VIIRS VNL annual, units first hit 2015-2024 vs never exposed; 95% CI, SE clustered by district.")
    graph export "5. output/figures/fig_es_viirs_a3_`y'.pdf", replace
}
di as text "  RESULT done"
log close
