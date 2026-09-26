********************************************************************************
* 107c_placebo1000_summary_nb2005.do   (baru, 2026-09-26)
* Menggabungkan 10 blok plasebo dari 107b, menghitung rata-rata, SD, kuantil
* 2,5 dan 97,5, persentil estimasi gempa sungguhan dalam sebaran plasebo, dan
* menggambar sebarannya.
* Output: 3. temp/placebo1000_draws.dta
*         5. output/figures/fig_placebo1000_nb2005.pdf
*         2. log/107c_placebo1000_summary_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/107c_placebo1000_summary_nb2005.log", replace text

use "3. temp/placebo1000_real.dta", clear
local rg = real_gate[1]
local ra = real_any[1]

clear
forvalues k = 1/10 {
    append using "3. temp/placebo1000_chunk_`k'.dta"
}
di as text "  RESULT undian = " _N
save "3. temp/placebo1000_draws.dta", replace

foreach v in b_gate b_any {
    local real = cond("`v'" == "b_gate", `rg', `ra')
    quietly summarize `v'
    local m = r(mean)
    local sd = r(sd)
    _pctile `v', percentiles(2.5 5 95 97.5)
    local q1 = r(r1)
    local q2 = r(r2)
    local q3 = r(r3)
    local q4 = r(r4)
    quietly count if `v' <= `real'
    local pr = r(N) / _N
    quietly count if `v' < 0
    local neg = r(N)
    di as text "  RESULT p1000 `v': mean " %8.4f `m' "  sd " %6.4f `sd' "  q2.5 " %8.4f `q1' "  q5 " %8.4f `q2' "  q95 " %8.4f `q3' "  q97.5 " %8.4f `q4'
    di as text "  RESULT p1000 `v': real " %8.4f `real' "  share of draws <= real " %5.3f `pr' "  negative " `neg' "/" _N
}
quietly summarize n_fake
di as text "  RESULT p1000 n_fake mean = " %8.1f r(mean) "  min " r(min) "  max " r(max)

twoway (histogram b_gate, width(0.0005) color(gs11) lcolor(gs8)), ///
    xline(`rg', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.035 0.005)) xlabel(-0.03(0.01)0) ///
    text(120 `rg' " Actual earthquakes", place(e) size(small)) ///
    title("Mass-brawl gate", size(medium)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g1, replace) legend(off)
twoway (histogram b_any, width(0.0005) color(gs11) lcolor(gs8)), ///
    xline(`ra', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.035 0.005)) xlabel(-0.03(0.01)0) ///
    text(120 `ra' " Actual earthquakes", place(e) size(small)) ///
    title("Subtype composite", size(medium)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g2, replace) legend(off)
graph combine g1 g2, cols(2) graphregion(color(white)) ysize(3) xsize(7) ///
    note("Bars: 1,000 placebo draws assigning fake exposure to never-exposed villages with the same pre-exposure conflict history," "drawn within province, cohort and history. Solid line: estimate for actual earthquakes. Dashed line: zero.", size(vsmall))
graph export "5. output/figures/fig_placebo1000_nb2005.pdf", replace
di as text "  RESULT figure written"
log close
