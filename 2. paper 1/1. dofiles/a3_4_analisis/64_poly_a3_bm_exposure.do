********************************************************************************
* 64_poly_a3_bm_exposure.do   (2026-10-05)
* Monthly night lights on the SAME exposure as the main design: each main-panel unit's first MMI >= VI event on its
* polygon (mmi_event_native_a3.csv), merged with Black Marble monthly radiance for every unit (14_*.py).
*   Treated: units whose first strong shaking falls in Jan 2014 - Aug 2023 (>= 24 months before and 36 after in the
*   data); controls: units never shaken at MMI >= VI; units first shaken before 2014 are dropped (no clean pre-period).
*   Event time in months from the quake month (month 0 mixes pre- and post-quake days).
*   Outcome ln(1 + radiance). FE: unit + province x month; SE clustered by district (2005).
*   (1) window averages relative to months -12..-1: -24..-13 (pre check), 0-2, 3-11, 12-23, 24-36, >36, and < -24
*   (2) quarterly event study (quarter -1 omitted), quarters -8..12, ends binned
*   (3) trend break: unit-specific linear trends in calendar month, fitted on untreated months (all treated months
*       carry window dummies)
* Output: 3. temp/es_bm_exposure_a3.dta, 5. output/figures/fig_es_bm_exposure_a3.pdf, 2. log/64_poly_a3_bm_exposure.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/64_poly_a3_bm_exposure.log", replace text
set linesize 255

* ── 1. first strong shaking per unit (as in 50) ───────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev, by(unit_id2005)
tempfile fx
save `fx'

use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
merge 1:1 unit_id2005 using `fx', keep(master match) nogen
gen int qm = mofd(first_event)
gen byte group = cond(missing(first_event), 0, cond(first_event >= mdy(1, 1, 2014) & first_event <= mdy(8, 31, 2023), 1, .))
tab group, missing
di as text "  RESULT units: treated (first MMI>=VI Jan 2014-Aug 2023) / never exposed / dropped (other dates)"
drop if missing(group)
keep unit_id2005 prov2 kab4 qm group
tempfile units
save `units'

* ── 2. monthly panel ─────────────────────────────────────────────────────────
use "4. cleandata/blackmarble_unit_month_a3.dta", clear
merge m:1 unit_id2005 using `units', keep(match) nogen
egen _u = tag(unit_id2005)
count if _u & group == 1
di as text "  RESULT treated units = " r(N)
count if _u & group == 0
di as text "  RESULT control units = " r(N)
drop _u
gen double lrad = ln(1 + rad)
egen long unit = group(unit_id2005)
egen kab_g = group(kab4)
egen provmonth = group(prov2 ym)
gen int rel = ym - qm if group == 1
gen byte w_lead = group == 1 & rel < -24
gen byte w_pre2 = group == 1 & inrange(rel, -24, -13)
gen byte w0 = group == 1 & inrange(rel, 0, 2)
gen byte w1 = group == 1 & inrange(rel, 3, 11)
gen byte w2 = group == 1 & inrange(rel, 12, 23)
gen byte w3 = group == 1 & inrange(rel, 24, 36)
gen byte w4 = group == 1 & rel > 36 & !missing(rel)
gen int q = floor(rel / 3) if group == 1
replace q = -8 if q < -8 & !missing(q)
replace q = 12 if q > 12 & !missing(q)
forvalues k = 8(-1)2 {
    gen byte qm`k' = q == -`k'
}
forvalues k = 0/12 {
    gen byte qp`k' = q == `k'
}
qui su lrad if group == 1 & inrange(rel, -12, -1)
di as text "  RESULT pre-quake mean lrad (treated, months -12..-1) = " %6.3f r(mean) " | rows " _N

* ── 3. estimation ────────────────────────────────────────────────────────────
reghdfe lrad w_lead w_pre2 w0 w1 w2 w3 w4, absorb(unit provmonth) vce(cluster kab_g)
di as text "  RESULT windows (ref -12..-1): -24..-13 " %7.4f _b[w_pre2] " (" %6.4f _se[w_pre2] ") | 0-2 " %7.4f _b[w0] " (" %6.4f _se[w0] ///
    ") | 3-11 " %7.4f _b[w1] " (" %6.4f _se[w1] ") | 12-23 " %7.4f _b[w2] " (" %6.4f _se[w2] ") | 24-36 " %7.4f _b[w3] " (" %6.4f _se[w3] ///
    ") | >36 " %7.4f _b[w4] " (" %6.4f _se[w4] ") | N " e(N) " | clusters " e(N_clust)

reghdfe lrad qm8-qm2 qp0-qp12, absorb(unit provmonth) vce(cluster kab_g)
tempname E
postfile `E' str8 spec int q double(b se) using "3. temp/es_bm_exposure_a3.dta", replace
forvalues k = 8(-1)2 {
    post `E' ("event") (-`k') (_b[qm`k']) (_se[qm`k'])
}
post `E' ("event") (-1) (0) (0)
forvalues k = 0/12 {
    post `E' ("event") (`k') (_b[qp`k']) (_se[qp`k'])
}
test qm8 qm7 qm6 qm5 qm4 qm3 qm2
di as text "  RESULT quarterly leads joint p = " %6.4f r(p) " | q0 " %7.4f _b[qp0] " (" %6.4f _se[qp0] ") | q4 " %7.4f _b[qp4] " (" %6.4f _se[qp4] ///
    ") | q8 " %7.4f _b[qp8] " (" %6.4f _se[qp8] ")"

* trend break: unit-specific linear trends; all treated months from -24 on carry dummies, so treated units' trends are
* identified from months before -24 and the never-exposed units
gen byte w_pre1 = group == 1 & inrange(rel, -12, -1)
reghdfe lrad w_pre2 w_pre1 w0 w1 w2 w3 w4, absorb(unit##c.ym provmonth) vce(cluster kab_g)
di as text "  RESULT trend break: -24..-13 " %7.4f _b[w_pre2] " | -12..-1 " %7.4f _b[w_pre1] " | 0-2 " %7.4f _b[w0] " (" %6.4f _se[w0] ") | 3-11 " %7.4f _b[w1] ///
    " (" %6.4f _se[w1] ") | 12-23 " %7.4f _b[w2] " (" %6.4f _se[w2] ") | 24-36 " %7.4f _b[w3] " (" %6.4f _se[w3] ")"
postclose `E'

use "3. temp/es_bm_exposure_a3.dta", clear
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
sort q
twoway (rarea lo hi q, color(gs13)) (connected b q, lcolor(navy) mcolor(navy) msize(small)), ///
    yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(maroon)) xlabel(-8(2)12) ///
    xtitle("Quarters relative to the first MMI >= VI shaking") ytitle("ln(1 + radiance)") legend(off) graphregion(color(white)) ///
    note("Black Marble monthly, all main-panel units. Treated: first MMI >= VI in Jan 2014-Aug 2023; controls: never exposed." ///
         "Unit FE and province x month FE; quarter -1 omitted; ends binned; 95% CI, SE clustered by district.", size(vsmall))
graph export "5. output/figures/fig_es_bm_exposure_a3.pdf", replace
di as text "  RESULT done"
log close
