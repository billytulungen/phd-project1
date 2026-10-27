********************************************************************************
* 57_poly_a3_openbuildings.do   (2026-10-04)
* Damage and reconstruction measured from building stock: Google Open Buildings 2.5D Temporal, annual 2016-2023
* (each snapshot is inferred from Sentinel-2 imagery of the whole calendar year), on a3 units inside the boxes
* around the large earthquakes of the window (07_openbuildings_unit_year_a3.py).
*   Treated: units whose first MMI >= VI event of 2017-2023 is their first since mid-2013 (Lombok 2018, Palu 2018,
*     Ambon 2019, Cianjur 2022, ...). Pidie Jaya (Dec 2016) has no clean pre-year and is not used.
*   Controls: units in the same boxes with no MMI >= VI event from July 2013 to the end of 2023.
*   Event time from the quake date: the quake year is dropped; e0 = first full calendar year after the quake.
* Outcomes: lb = ln(1 + building count), presence (mean building presence), height (mean height, m).
* Estimators: TWFE event study, unit FE + box x year FE, SE clustered by district; BJS imputation with the same FE;
*   per-box TWFE for Lombok, Palu and Cianjur.
* Input : 4. cleandata/openbuildings_unit_year_a3.csv, panel_poly2005_a3.dta, mmi_event_native_a3.csv
* Output: 3. temp/es_openbuildings_a3.dta, 5. output/figures/fig_es_openbuildings_a3.pdf,
*         2. log/57_poly_a3_openbuildings.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/57_poly_a3_openbuildings.log", replace text
set linesize 255

* ── 1. strong shaking per unit: first event of 2017-2023, any event since July 2013 ─────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event) & ev >= date("2013-07-01", "YMD") & ev <= date("2023-12-31", "YMD")
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
keep unit_id2005 Ey
tempfile fx
save `fx'

use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
tempfile units
save `units'

* ── 2. building panel ────────────────────────────────────────────────────────
import delimited "4. cleandata/openbuildings_unit_year_a3.csv", clear varnames(1) stringcols(1 2)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
egen _u = tag(unit_id2005)
count if _u
di as text "  RESULT units in the boxes = " r(N)
count if _u & Ey > 0 & Ey < 2017
di as text "  RESULT units first shaken Jul 2013-2016 (dropped: no clean pre-year) = " r(N)
drop if Ey > 0 & Ey < 2017
count if _u & Ey >= 2017
di as text "  RESULT treated units (first shaken 2017-2023) = " r(N)
count if _u & Ey == 0
di as text "  RESULT control units (no MMI >= VI Jul 2013-2023) = " r(N)
tab box Ey if _u
drop _u
su nodata_share, detail
* unit-years with more than 10% of pixels missing are set to missing rather than read as fewer buildings
count if nodata_share > 0.10 & !missing(nodata_share)
di as text "  unit-years with >10% nodata pixels (set to missing): " r(N)
foreach v in bcount presence height {
    replace `v' = . if nodata_share > 0.10 & !missing(nodata_share)
}

gen double lb = ln(1 + bcount)
egen long unit = group(unit_id2005)
egen kab_g = group(kab4)
egen boxyear = group(box year)
* Each snapshot is inferred from imagery of the whole calendar year, so the quake year mixes pre- and post-quake
* imagery (Cianjur, 21 Nov 2022: 2022 is almost entirely pre-quake). The quake year is dropped for treated units:
* e-1 = last full year before the quake, e0 = first full year after (changed 2026-10-05; before, e0 = quake year).
count if Ey > 0 & year == Ey
di as text "  treated unit-years in the quake year (dropped): " r(N)
drop if Ey > 0 & year == Ey
gen int rel = year - Ey if Ey > 0
replace rel = rel - 1 if rel > 0 & !missing(rel)
forvalues k = 7(-1)2 {
    gen byte ev_m`k' = rel == -`k'
}
forvalues k = 0/6 {
    gen byte ev_p`k' = rel == `k'
}
gen int Ei = Ey + 1 if Ey > 0                      // first full year after the quake
tempfile full
save `full'

* ── 3. estimation ────────────────────────────────────────────────────────────
tempname E
postfile `E' str10 y str10 est int e double(b se) using "3. temp/es_openbuildings_a3.dta", replace
foreach y in lb presence height {
    use `full', clear
    qui su `y' if Ey > 0 & rel == -1
    local mu = r(mean)
    qui su bcount if Ey > 0 & rel == -1
    di as text _n "================ `y' (pre-quake mean at rel = -1: " %8.4f `mu' "; buildings per treated unit: " %7.0f r(mean) ") ================"
    reghdfe `y' ev_m7-ev_m2 ev_p0-ev_p6, absorb(unit boxyear) vce(cluster kab_g)
    forvalues k = 7(-1)2 {
        post `E' ("`y'") ("TWFE") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    post `E' ("`y'") ("TWFE") (-1) (0) (0)
    forvalues k = 0/6 {
        capture post `E' ("`y'") ("TWFE") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    test ev_m7 ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    local pl = r(p)
    di as text "  RESULT `y' TWFE box x year: e0 " %8.4f _b[ev_p0] " (" %7.4f _se[ev_p0] ") | e1 " %8.4f _b[ev_p1] " (" %7.4f _se[ev_p1] ///
        ") | e2 " %8.4f _b[ev_p2] " (" %7.4f _se[ev_p2] ") | e4 " %8.4f _b[ev_p4] " (" %7.4f _se[ev_p4] ") | e-2 " %8.4f _b[ev_m2] ///
        " (" %7.4f _se[ev_m2] ") | leads F p " %6.4f `pl' " | N " e(N) " | clusters " e(N_clust)

    did_imputation `y' unit year Ei, fe(unit boxyear) horizons(0/5) pretrends(4) autosample minn(0) cluster(kab_g)
    forvalues h = 0/5 {
        capture post `E' ("`y'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    di as text "  RESULT `y' BJS box x year: e0 " %8.4f _b[tau0] " (" %7.4f _se[tau0] ") | e1 " %8.4f _b[tau1] " (" %7.4f _se[tau1] ///
        ") | e2 " %8.4f _b[tau2] " (" %7.4f _se[tau2] ") | e4 " %8.4f _b[tau4] " (" %7.4f _se[tau4] ") | pre-trend F p " %6.4f e(pre_p) " | N " e(N)

    * single events: Lombok and Palu (2018: pre-years 2016-17, post 2019-23) and Cianjur (2022: pre 2016-21, post 2023)
    foreach bx in b03 b04 b02 {
        preserve
        keep if box == "`bx'" & (Ey == 0 | Ey == cond("`bx'" == "b02", 2022, 2018))
        local nm = cond("`bx'" == "b03", "Lombok", cond("`bx'" == "b04", "Palu", "Cianjur"))
        egen _t = tag(unit)
        qui count if _t & Ey > 0
        local nt = r(N)
        qui count if _t & Ey == 0
        local nc = r(N)
        local lags = cond("`bx'" == "b02", "ev_p0", "ev_p0-ev_p4")
        local leads = cond("`bx'" == "b02", "ev_m6-ev_m2", "ev_m2")
        reghdfe `y' `leads' `lags', absorb(unit year) vce(cluster kab_g)
        local s1 ""
        if "`bx'" != "b02" {
            local s1 = "| e1 " + string(_b[ev_p1], "%8.4f") + " (" + string(_se[ev_p1], "%7.4f") + ") | e2 " + string(_b[ev_p2], "%8.4f") + ///
                " (" + string(_se[ev_p2], "%7.4f") + ") | e4 " + string(_b[ev_p4], "%8.4f") + " (" + string(_se[ev_p4], "%7.4f") + ")"
        }
        di as text "  RESULT `y' `nm' (treated `nt', controls `nc'): e-2 " %8.4f _b[ev_m2] " (" %7.4f _se[ev_m2] ") | e0 " %8.4f _b[ev_p0] ///
            " (" %7.4f _se[ev_p0] ") `s1'"
        foreach v of varlist `leads' `lags' {
            local k = cond(substr("`v'", 4, 1) == "m", -real(substr("`v'", 5, .)), real(substr("`v'", 5, .)))
            post `E' ("`y'") ("`nm'") (`k') (_b[`v']) (_se[`v'])
        }
        post `E' ("`y'") ("`nm'") (-1) (0) (0)
        restore
    }
}
postclose `E'

* ── 4. figure ────────────────────────────────────────────────────────────────
use "3. temp/es_openbuildings_a3.dta", clear
keep if y == "lb"
sort est e
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
local g ""
foreach s in TWFE Lombok Palu Cianjur {
    local t = cond("`s'" == "TWFE", "All events (TWFE, box x year FE)", "`s'")
    twoway (rarea lo hi e if est == "`s'", color(gs13)) (connected b e if est == "`s'", lcolor(navy) mcolor(navy) msize(small)), ///
        yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(gs8)) title("`t'", size(medsmall)) ///
        xtitle("Years relative to the quake") ytitle("ln(1 + buildings)") legend(off) graphregion(color(white)) name(g_`s', replace)
    local g "`g' g_`s'"
}
graph combine `g', cols(2) graphregion(color(white)) ///
    note("Google Open Buildings 2.5D Temporal, annual 2016-2023. Treated: first MMI >= VI in 2017-2023; controls: same boxes, no MMI >= VI" ///
         "since July 2013. Quake year dropped: e0 = first full calendar year after the quake. 95% CI, SE clustered by district.", size(vsmall))
graph export "5. output/figures/fig_es_openbuildings_a3.pdf", replace
di as text "  RESULT done"
log close
