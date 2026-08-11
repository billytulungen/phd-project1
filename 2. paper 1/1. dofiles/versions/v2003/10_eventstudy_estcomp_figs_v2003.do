********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/10_eventstudy_estcomp_figs_nb2005.do
* Generator: 1. dofiles/12_reanchor_native/make_version_dofiles.py
* Version  : baseline anchor 2003 (waves 2003 2005 2008 2011 2014 2018 2021 2024)
*
* wave_num, g_wave and D_treat are NOT rebuilt here: they are carried by
* 4. cleandata/analysis_panel_v2003.dta, which is the only artifact that knows
* this version's anchor year. $ctrl_bxw is read off the panel with `unab`.
*
* The merge key is still named id_parent_2003 for compatibility with the 2005-era
* battery, but it HOLDS 2003 values. Check anchor_year, never the variable name.
*
* OUTCOMES: this version estimates conflict_communal (primary) and conflict_gate,
* replacing the source file's conflict_warga and conflict_any. Some inherited
* prose may still read as if describing the old pair.
********************************************************************************
* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_v2003.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 10_eventstudy_estcomp_figs_v2003.do
* (1) REGENERATES fig_eventstudy_csdid_v2003.pdf as a TRUE event study
*     (event-time Tm4..Tp4, composite outcome conflict_gate, pre-treatment
*     visible). The previous saved figure was a stale group-ATT plot of the
*     warga outcome that did not match the paper caption.
* (2) fig_estimator_comparison_v2003.pdf: forest plot of the 8 verified
*     estimates in tab_estimator_comparison.tex (7 original + BJS imputation).
* (Brace-free.) Output: 2. log/10_eventstudy_estcomp_figs_v2003.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/10_eventstudy_estcomp_figs_v2003.log", replace text

di as text "==== Event-study + estimator-comparison figures ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

* ================= build absorbing windowed panel =================
use "4. cleandata/analysis_panel_v2003.dta", clear
* [version build] build the baseline-x-wave control list from what this
* version's panel actually carries (7 controls x however many waves).
capture unab _bxw_list : bxw_*
if _rc == 0 {
    if "$ctrl_bxw"  == "" global ctrl_bxw  "`_bxw_list'"
    if "$ctrl_base" == "" global ctrl_base "`_bxw_list'"
}
di as text "[version build] baseline x wave controls: " wordcount("$ctrl_bxw")
keep if in_sample == 1
* [version build] g_wave is already in the version analysis panel; files
* that loaded the raw MMI panel still need the merge, on the anchor key.
capture confirm variable g_wave
if _rc {
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_p2003.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
}
* [version build] wave_num comes from the version analysis panel when that
* is what was loaded; rebuilt here from this version's wave list otherwise.
capture confirm variable wave_num
if _rc {
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2003
    replace wave_num = 3 if year_podes == 2005
    replace wave_num = 4 if year_podes == 2008
    replace wave_num = 5 if year_podes == 2011
    replace wave_num = 6 if year_podes == 2014
    replace wave_num = 7 if year_podes == 2018
    replace wave_num = 8 if year_podes == 2021
    replace wave_num = 9 if year_podes == 2024
    label var wave_num "PODES wave index (2 = 2003 ... 9 = 2024)"
}
drop if g_wave == 2

* ================= (1) CS(2021) event study, composite outcome =================
di as text " "
di as text "==== csdid conflict_gate (with controls) ===="
set seed 42
csdid conflict_gate $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
di as text "  csdid N = " e(N)

di as text "==== estat event (dynamic ATTs, pre + post) ===="
estat event
mat _ev = r(table)
di as text "  Pre_avg  = " %9.6f _ev[1,1] "  SE=" %8.6f _ev[2,1] "  p=" %6.4f _ev[4,1]
di as text "  Post_avg = " %9.6f _ev[1,2] "  SE=" %8.6f _ev[2,2] "  p=" %6.4f _ev[4,2]

* The pre-trend p in the note is COMPUTED (fix 2026-07-20). It was hardcoded as
* "p = 0.71", a pre-data-layer-fix value, so the regenerated figure carried a stale
* number baked into the PDF where no sweep of main.tex could ever catch it.
local pre_p : display %4.2f _ev[4,1]
local pre_p = trim("`pre_p'")

csdid_plot, ///
    xtitle("PODES waves relative to first MMI{&ge}VI exposure") ///
    ytitle("ATT on P(any communal conflict)") ///
    title("CS(2021) Event Study: Composite Communal Conflict") ///
    subtitle("v2003 primary baseline; window-aligned first exposure") ///
    note("csdid dripw, not-yet-treated controls, wave-ordinal time. 95% CI." ///
         "Pre-treatment periods left of dashed line; aggregate pre-trend p = `pre_p'.") ///
    yline(0, lcolor(gs8) lpattern(solid)) ///
    xline(-0.5, lcolor(red) lpattern(dash)) ///
    graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_eventstudy_csdid_v2003.pdf", replace
di as text "  Saved: fig_eventstudy_csdid_v2003.pdf"

* ================= (2) estimator-comparison forest plot =================
* Verified numbers matching tab_estimator_comparison.tex (rows 1-3,5-8) plus the
* BJS imputation estimator (Borusyak-Jaravel-Spiess 2024; Roth et al. 2023 Table 2),
* from diag_roth2023_bjs_v2003.log 2026-07-21 (controls, N=217,777).
* NOTE 2026-07-21: rows updated to current table values; the prior hardcode was a
* stale pre-rebuild set (TWFE -0.0194, CS -0.0117, episodic -0.0178).
clear
input order double b double se str44 lbl
1 -0.0203 0.0034 "TWFE, absorbing (controls)"
2 -0.0112 0.0026 "TWFE, absorbing (balanced, no controls)"
3 -0.0108 0.0055 "CS(2021) overall ATT"
4 -0.0152 0.0042 "BJS imputation (controls)"
5 -0.0174 0.0042 "Sun-Abraham IW, effect at t0"
6 -0.0174 0.0042 "dCdH Effect(1), absorbing"
7 -0.0189 0.0027 "TWFE, episodic D_interval (controls)"
8 -0.0173 0.0041 "dCdH Effect(1), switching (episodic)"
end
gen double lo = b - 1.96*se
gen double hi = b + 1.96*se
gen negorder = -order
label define estlbl -1 "TWFE, absorbing (controls)" ///
    -2 "TWFE, absorbing (balanced, no controls)" ///
    -3 "CS(2021) overall ATT" ///
    -4 "BJS imputation (controls)" ///
    -5 "Sun-Abraham IW, effect at t0" ///
    -6 "dCdH Effect(1), absorbing" ///
    -7 "TWFE, episodic D_interval (controls)" ///
    -8 "dCdH Effect(1), switching (episodic)"
label values negorder estlbl
twoway (rcap lo hi negorder, horizontal lcolor(navy)) ///
       (scatter negorder b, mcolor(navy) msymbol(circle)), ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xlabel(-0.05(0.01)0) ///
    ylabel(-1(-1)-8, valuelabel angle(0) labsize(small)) ///
    ytitle("") xtitle("Estimated effect on P(any communal conflict)") ///
    title("Estimator Comparison: Eight Estimates, One Sign") ///
    subtitle("v2003 baseline; 95% confidence intervals") ///
    legend(off) graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_estimator_comparison_v2003.pdf", replace
di as text "  Saved: fig_estimator_comparison_v2003.pdf"

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
