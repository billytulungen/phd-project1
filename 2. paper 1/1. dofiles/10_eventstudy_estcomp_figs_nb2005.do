********************************************************************************
* 10_eventstudy_estcomp_figs_nb2005.do
* (1) REGENERATES fig_eventstudy_csdid_nb2005.pdf as a TRUE event study
*     (event-time Tm4..Tp4, composite outcome conflict_any, pre-treatment
*     visible). The previous saved figure was a stale group-ATT plot of the
*     warga outcome that did not match the paper caption.
* (2) NEW fig_estimator_comparison_nb2005.pdf: forest plot of the 7 verified
*     estimates in tab_estimator_comparison.tex.
* (Brace-free.) Output: 2. log/10_eventstudy_estcomp_figs_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/10_eventstudy_estcomp_figs_nb2005.log", replace text

di as text "==== Event-study + estimator-comparison figures ===="
di as text " Date: $S_DATE $S_TIME"

global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

* ================= build absorbing windowed panel =================
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2

* ================= (1) CS(2021) event study, composite outcome =================
di as text " "
di as text "==== csdid conflict_any (with controls) ===="
set seed 42
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
di as text "  csdid N = " e(N)

di as text "==== estat event (dynamic ATTs, pre + post) ===="
estat event
mat _ev = r(table)
di as text "  Pre_avg  = " %9.6f _ev[1,1] "  SE=" %8.6f _ev[2,1] "  p=" %6.4f _ev[4,1]
di as text "  Post_avg = " %9.6f _ev[1,2] "  SE=" %8.6f _ev[2,2] "  p=" %6.4f _ev[4,2]

csdid_plot, ///
    xtitle("PODES waves relative to first MMI{&ge}VI exposure") ///
    ytitle("ATT on P(any communal conflict)") ///
    title("CS(2021) Event Study: Composite Communal Conflict") ///
    subtitle("nb2005 primary baseline; window-aligned first exposure") ///
    note("csdid dripw, not-yet-treated controls, wave-ordinal time. 95% CI." ///
         "Pre-treatment periods left of dashed line; aggregate pre-trend p = 0.64.") ///
    yline(0, lcolor(gs8) lpattern(solid)) ///
    xline(-0.5, lcolor(red) lpattern(dash)) ///
    graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
di as text "  Saved: fig_eventstudy_csdid_nb2005.pdf"

* ================= (2) estimator-comparison forest plot =================
* Verified numbers from tab_estimator_comparison.tex (all from prior MCP logs)
clear
input order double b double se str44 lbl
1 -0.0266 0.0034 "TWFE, absorbing (controls)"
2 -0.0203 0.0025 "TWFE, absorbing (balanced, no controls)"
3 -0.0288 0.0087 "CS(2021) overall ATT"
4 -0.0242 0.0044 "Sun-Abraham IW, effect at t0"
5 -0.0241 0.0044 "dCdH Effect(1), absorbing"
6 -0.0200 0.0028 "TWFE, episodic D_interval (controls)"
7 -0.0214 0.0042 "dCdH Effect(1), switching (episodic)"
end
gen double lo = b - 1.96*se
gen double hi = b + 1.96*se
gen negorder = -order
label define estlbl -1 "TWFE, absorbing (controls)" ///
    -2 "TWFE, absorbing (balanced, no controls)" ///
    -3 "CS(2021) overall ATT" ///
    -4 "Sun-Abraham IW, effect at t0" ///
    -5 "dCdH Effect(1), absorbing" ///
    -6 "TWFE, episodic D_interval (controls)" ///
    -7 "dCdH Effect(1), switching (episodic)"
label values negorder estlbl
twoway (rcap lo hi negorder, horizontal lcolor(navy)) ///
       (scatter negorder b, mcolor(navy) msymbol(circle)), ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xlabel(-0.05(0.01)0) ///
    ylabel(-1(-1)-7, valuelabel angle(0) labsize(small)) ///
    ytitle("") xtitle("Estimated effect on P(any communal conflict)") ///
    title("Estimator Comparison: Seven Estimates, One Sign") ///
    subtitle("nb2005 baseline; 95% confidence intervals") ///
    legend(off) graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_estimator_comparison_nb2005.pdf", replace
di as text "  Saved: fig_estimator_comparison_nb2005.pdf"

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
