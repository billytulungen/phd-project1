********************************************************************************
* 21_forest_fig_nb2005.do
* Referee (main51): Figure 6 must show the treated-village-weighted estimate
* (-0.0192) and make the 26 earthquakes legible (onset year, treated-cohort size).
* Rebuilds fig_event_forest_nb2005.pdf from the saved per-event estimates: one row
* per earthquake, ordered by treated-cohort size, marker area proportional to
* cohort, 95% CI whiskers, a dashed line at the pooled (variance-weighted) -0.0172,
* and a solid line with a shaded band at the treated-village-weighted -0.0192
* [event-level bootstrap 95% CI -0.039, +0.0004].
* Input:  3. temp/stacked_event_specific.dta
* Output: 5. output/figures/fig_event_forest_nb2005.pdf (+ copy to 6. paper/figures/)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/21_forest_fig_nb2005.log", replace text

di as text "==== Forest figure (26 events) — $S_DATE $S_TIME ===="

use "3. temp/stacked_event_specific.dta", clear
count
di as text "  events = " r(N)

* onset wave -> onset year (PODES field years)
gen int onset_year = .
replace onset_year = 2008 if onset_wave == 3
replace onset_year = 2011 if onset_wave == 4
replace onset_year = 2014 if onset_wave == 5
replace onset_year = 2018 if onset_wave == 6
replace onset_year = 2021 if onset_wave == 7
replace onset_year = 2024 if onset_wave == 8

* 95% CI per event
gen lo = b_event - 1.96*se_event
gen hi = b_event + 1.96*se_event

* order by treated-cohort size (largest events at top)
gsort -n_treat_event
gen row = _N - _n + 1                      // largest cohort -> highest row
* marker area proportional to cohort (sqrt for visual area)
summ n_treat_event
gen msz = 1.0 + 3.0*sqrt(n_treat_event/r(max))

* y-axis label: onset year + cohort size
gen ylab = string(onset_year) + " (n=" + string(n_treat_event, "%4.0f") + ")"
capture label drop rowlab
local NN = _N
forvalues i = 1/`NN' {
    local rv = row[`i']
    local lv = ylab[`i']
    label define rowlab `rv' "`lv'", modify
}
label values row rowlab

* summary lines
local pooled  = -0.0172      // variance-weighted pooled stacked
local tvw     = -0.0179      // treated-village-weighted (unique-village weights)
local tvw_lo  = -0.0364      // event-level bootstrap 95% CI (20_event_bootstrap)
local tvw_hi  =  0.0004

twoway ///
    (rspike lo hi row, horizontal lcolor(gs9) lwidth(thin)) ///
    (scatter row b_event [aw=msz], mcolor(navy%70) msymbol(circle)), ///
    yscale(range(0.5 26.5)) ylabel(1(1)26, valuelabel labsize(vsmall) angle(0)) ///
    ytitle("") xtitle("Effect on communal conflict (probability)", size(small)) ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xline(`pooled', lcolor(navy) lpattern(dash)) ///
    xline(`tvw', lcolor(maroon) lpattern(solid) lwidth(medthick)) ///
    xline(`tvw_lo' `tvw_hi', lcolor(maroon%40) lpattern(shortdash)) ///
    xlabel(-0.20(0.05)0.10, labsize(small) format(%4.2f)) ///
    legend(order(2 "Per-earthquake estimate (marker area {&prop} treated cohort)") ///
        size(vsmall) position(6) rows(1) region(lstyle(none))) ///
    note("Dashed navy: pooled variance-weighted (-0.017). Solid maroon: treated-village-weighted (-0.019)," ///
         "with event-level bootstrap 95% CI (dashed maroon). Events ordered by treated-cohort size.", ///
         size(vsmall)) ///
    graphregion(color(white)) plotregion(color(white)) ///
    ysize(7) xsize(6)

graph export "5. output/figures/fig_event_forest_nb2005.pdf", replace

di as text "  wrote fig_event_forest_nb2005.pdf (copy to 6. paper/figures/ done in shell)"
di as text "21_forest_fig_nb2005.do DONE $S_DATE $S_TIME"
log close
