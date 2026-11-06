********************************************************************************
* 56_poly_a3_blackmarble.do   (2026-10-04)
* Month-by-month night lights around every large earthquake of 2014-2023 (ten events, 06_blackmarble_events_a3.py): treated units
* (MMI >= VI in the event) against nearby units not strongly shaken in the window (06_blackmarble_events_a3.py).
* Outcome ln(1 + radiance). Event study with unit FE and month FE (pooled: event x month FE); reference period is
* the 12 months before the quake (rel -12..-1). SEs clustered by subdistrict (each event covers only a few districts).
* Window averages: months 0-2 (shock), 3-11, 12-23, 24-36 (recovery). Second specification adds unit-specific linear
* trends fitted on the pre-quake months (trend-break test).
* Input : 4. cleandata/blackmarble_event_unit_month_a3.csv
* Output: 3. temp/es_blackmarble_a3.dta, es_blackmarble_trend_a3.dta, 5. output/figures/fig_es_blackmarble_a3.pdf, 2. log/56_poly_a3_blackmarble.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/56_poly_a3_blackmarble.log", replace text
set linesize 255

import delimited "4. cleandata/blackmarble_event_unit_month_a3.csv", clear varnames(1) stringcols(1 2 3)
gen double lrad = ln(1 + rad)
egen long unit = group(event unit_id2005)
egen long evym = group(event ym)
gen str7 kec = substr(unit_id2005, 1, 7)
egen kec_g = group(event kec)
* event-time dummies relative to the 12 pre-quake months (rel -12..-1 omitted)
forvalues k = 24(-1)13 {
    gen byte m`k' = treated & rel == -`k'
}
forvalues k = 0/36 {
    gen byte p`k' = treated & rel == `k'
}
gen byte w0 = treated & inrange(rel, 0, 2)
gen byte w1 = treated & inrange(rel, 3, 11)
gen byte w2 = treated & inrange(rel, 12, 23)
gen byte w3 = treated & inrange(rel, 24, 36)
gen byte wpre = treated & inrange(rel, -24, -13)
levelsof event, local(EVS) clean
tempfile full
save `full'

tempname E
postfile `E' str12 event int e double(b se) using "3. temp/es_blackmarble_a3.dta", replace
tempname T
postfile `T' str12 event int e double(b se) using "3. temp/es_blackmarble_trend_a3.dta", replace
foreach ev in `EVS' pooled pooled_noaceh {
    use `full', clear
    if !inlist("`ev'", "pooled", "pooled_noaceh") keep if event == "`ev'"
    if "`ev'" == "pooled_noaceh" drop if event == "pidiejaya"
    egen _t = tag(unit)
    qui count if _t & treated
    local nt = r(N)
    qui count if _t & !treated
    local nc = r(N)
    drop _t
    qui su lrad if treated & inrange(rel, -12, -1)
    local mu = r(mean)
    di as text _n "================ `ev': treated `nt', controls `nc', pre-quake mean lrad (treated) " %6.3f `mu' " ================"
    reghdfe lrad m24-m13 p0-p36, absorb(unit evym) vce(cluster kec_g)
    forvalues k = 24(-1)13 {
        post `E' ("`ev'") (-`k') (_b[m`k']) (_se[m`k'])
    }
    forvalues k = 12(-1)1 {
        post `E' ("`ev'") (-`k') (0) (0)
    }
    forvalues k = 0/36 {
        post `E' ("`ev'") (`k') (_b[p`k']) (_se[p`k'])
    }
    reghdfe lrad wpre w0 w1 w2 w3, absorb(unit evym) vce(cluster kec_g)
    di as text "  RESULT `ev' (treated `nt', controls `nc', clusters " e(N_clust) "): months -24..-13 " %7.4f _b[wpre] " (" %6.4f _se[wpre] ///
        ") | 0-2 " %7.4f _b[w0] " (" %6.4f _se[w0] ") | 3-11 " %7.4f _b[w1] " (" %6.4f _se[w1] ///
        ") | 12-23 " %7.4f _b[w2] " (" %6.4f _se[w2] ") | 24-36 " %7.4f _b[w3] " (" %6.4f _se[w3] ")"

    * trend break: every unit gets its own linear trend in calendar month. All post months of treated units carry
    * their own dummies, so a treated unit's trend is fitted on its 24 pre-quake months only; the post coefficients
    * are deviations from the line each village was on before the quake.
    reghdfe lrad p0-p36, absorb(unit##c.rel evym) vce(cluster kec_g)
    forvalues k = 0/36 {
        post `T' ("`ev'") (`k') (_b[p`k']) (_se[p`k'])
    }
    reghdfe lrad w0 w1 w2 w3, absorb(unit##c.rel evym) vce(cluster kec_g)
    di as text "  RESULT `ev' TREND-BREAK (unit trends from 24 pre months): 0-2 " %7.4f _b[w0] " (" %6.4f _se[w0] ///
        ") | 3-11 " %7.4f _b[w1] " (" %6.4f _se[w1] ") | 12-23 " %7.4f _b[w2] " (" %6.4f _se[w2] ///
        ") | 24-36 " %7.4f _b[w3] " (" %6.4f _se[w3] ")"
}
postclose `E'
postclose `T'

use "3. temp/es_blackmarble_trend_a3.dta", clear
rename (b se) (bt set)
tempfile tr
save `tr'
use "3. temp/es_blackmarble_a3.dta", clear
merge 1:1 event e using `tr', nogen
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
local g ""
foreach ev in pooled pooled_noaceh `EVS' {
    twoway (rarea lo hi e if event == "`ev'", color(gs13)) (line b e if event == "`ev'", lcolor(navy)) ///
        (line bt e if event == "`ev'", lcolor(maroon) lpattern(shortdash)), ///
        yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(maroon)) xlabel(-24(12)36, labsize(small)) ///
        title("`ev'", size(medsmall)) xtitle("") ytitle("") legend(off) graphregion(color(white)) name(g_`ev', replace)
    local g "`g' g_`ev'"
}
graph combine `g', cols(3) graphregion(color(white)) b1title("Months relative to the quake", size(small)) ///
    l1title("ln(1 + radiance)", size(small)) ///
    note("Black Marble VNP46A2 monthly. Treated: MMI >= VI; controls: nearby units not strongly shaken. Solid: reference = 12 pre-quake months," ///
         "95% CI, SE clustered by subdistrict. Dashed: deviation from each unit's linear pre-quake trend. pooled_noaceh drops Pidie Jaya 2016.", size(vsmall))
graph export "5. output/figures/fig_es_blackmarble_a3.pdf", replace
di as text "  RESULT done"
log close
