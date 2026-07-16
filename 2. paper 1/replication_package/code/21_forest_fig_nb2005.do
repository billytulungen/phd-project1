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

* region labels (nearest USGS place + event year), merged on stackid
preserve
    import delimited "3. temp/event_region_labels.csv", clear varnames(1) stringcols(2)
    rename stack_id stackid
    tempfile rl
    save `rl'
restore
merge 1:1 stackid using `rl', keep(master match) nogenerate

* 95% CI per event
gen lo = b_event - 1.96*se_event
gen hi = b_event + 1.96*se_event

* order by treated-cohort size (largest events at top)
gsort -n_treat_event
gen row = _N - _n + 1                      // largest cohort -> highest row
* marker area proportional to cohort (sqrt for visual area)
summ n_treat_event
gen msz = 1.0 + 3.0*sqrt(n_treat_event/r(max))

* y-axis label: region 'YY (cohort size shown by marker area; see caption)
gen yy = string(mod(ev_year, 100), "%02.0f")
gen ylab = region_short + " '" + yy
replace ylab = "Event '" + yy if missing(region_short) | region_short == ""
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
    ytitle("") xtitle("Effect on communal conflict (probability)", size(medium)) ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xline(`pooled', lcolor(navy) lpattern(dash)) ///
    xline(`tvw', lcolor(maroon) lpattern(solid) lwidth(medthick)) ///
    xline(`tvw_lo' `tvw_hi', lcolor(maroon%40) lpattern(shortdash)) ///
    xlabel(-0.20(0.10)0.10, labsize(medsmall) format(%4.2f)) ///
    legend(order(2 "Per-earthquake estimate (marker area {&prop} treated cohort)") ///
        size(small) position(6) rows(1) region(lstyle(none))) ///
    graphregion(color(white) margin(l=20 r=4 t=3 b=3)) plotregion(color(white)) ///
    ysize(8) xsize(8.5)

graph export "5. output/figures/fig_event_forest_nb2005.pdf", replace

di as text "  wrote fig_event_forest_nb2005.pdf (copy to 6. paper/figures/ done in shell)"
di as text "21_forest_fig_nb2005.do DONE $S_DATE $S_TIME"
log close
