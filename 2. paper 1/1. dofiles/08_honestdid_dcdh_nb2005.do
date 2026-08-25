********************************************************************************
* 08_honestdid_dcdh_nb2005.do
* HonestDiD sensitivity analysis — dCdH estimator, nb2005
*
* Applies Rambachan & Roth (2023) sensitivity analysis to dCdH event study.
* Two restriction types:
*   RM: Relative Magnitudes — M̄ bounds pre-trend slope relative to post effects
*   SD: Smoothness — M̄ bounds second derivative of trend
*
* Input: dCdH run from 08_robustness_dcdh_dinterval_nb2005.do
*   Effect_1=-0.0218, Effect_2=-0.0251, Effect_3=-0.0209
*   Placebo_1=+0.0146, Placebo_2=-0.0057
*   Placebo joint p=0.160
*
* Output: 5. output/figures/fig_honestdid_rm_dcdh_nb2005.pdf
*         5. output/figures/fig_honestdid_sd_dcdh_nb2005.pdf
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_honestdid_dcdh_nb2005.log", replace text

di as text "========================================================"
di as text " HonestDiD — dCdH nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load data and reconstruct D_interval ──────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n

merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)
label var D_interval "=1 if any event MMI>=VI in inter-PODES interval"

* ── Re-run dCdH to get fresh e() ─────────────────────────────────────────────
* Must re-run to populate e(b), e(V) for honestdid
* No controls: see 08_robustness_dcdh_dinterval_nb2005.do for explanation
di as text "Re-running dCdH (no controls, no graph)..."

did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
    effects(3) placebo(2) ///
    cluster(village_code) ///
    graph_off

* Print verified results for log
mat b_dcdh = e(b)
mat V_dcdh = e(V)
di as text ""
di as text "Verified dCdH results (must match 08_robustness_dcdh_dinterval_nb2005.log):"
di as text "  Effect_1  = " %8.4f b_dcdh[1,1] "  SE=" %8.4f sqrt(V_dcdh[1,1])
di as text "  Effect_2  = " %8.4f b_dcdh[1,2] "  SE=" %8.4f sqrt(V_dcdh[2,2])
di as text "  Effect_3  = " %8.4f b_dcdh[1,3] "  SE=" %8.4f sqrt(V_dcdh[3,3])
di as text "  Placebo_1 = " %8.4f b_dcdh[1,4] "  SE=" %8.4f sqrt(V_dcdh[4,4])
di as text "  Placebo_2 = " %8.4f b_dcdh[1,5] "  SE=" %8.4f sqrt(V_dcdh[5,5])
di as text "  (Expected: E1=-0.0218, E2=-0.0251, E3=-0.0209, P1=+0.0146, P2=-0.0057)"

* e(b) column order from did_multiplegt_dyn:
*   1: Effect_1, 2: Effect_2, 3: Effect_3, 4: Placebo_1, 5: Placebo_2
* honestdid: post = effect cols, pre = placebo cols

* ── RM: Relative Magnitudes restriction ──────────────────────────────────────
di as text ""
di as text "── RM restriction (Relative Magnitudes) ────────────────────"
di as text "M̄ = bound on pre-trend slope relative to post-treatment effects"
di as text "Focus: Effect_1 (l_vec = [1 0 0])"
di as text "M̄ range: 0 to 2 (step 0.5) × max|pre-trend|"

capture honestdid,                  ///
    pre(4/5)                        ///    Placebo_1 and Placebo_2
    post(1/3)                       ///    Effect_1, Effect_2, Effect_3
    mvec(0(0.5)2)                   ///
    grid_lb(-0.15) grid_ub(0.05)    ///
    l_vec(1\0\0)                    ///    focus on Effect_1
    omit                               //   RM restriction (default)

if _rc {
    di as error "honestdid RM failed (rc=" _rc ")"
    di as error "Check: honestdid installed? (ssc install honestdid)"
}
else {
    * Plot RM sensitivity
    coefplot e(HonestDiD),                                          ///
        vertical                                                     ///
        yline(0, lcolor(red) lpattern(dash))                        ///
        title("Sensitivity to Parallel Trends Violations (RM)")     ///
        subtitle("dCdH Effect{subscript:1} — nb2005")               ///
        xtitle("M{&macr} (relative magnitude bound)")               ///
        ytitle("Identified set for ATT")                            ///
        note("RM restriction: Rambachan & Roth (2023)")
    graph export "5. output/figures/fig_honestdid_rm_dcdh_nb2005.pdf", replace
    di as text "Saved: fig_honestdid_rm_dcdh_nb2005.pdf"

    * Report identified sets
    mat honset_rm = e(HonestDiD)
    di as text ""
    di as text "RM Identified sets:"
    local ncols_rm = colsof(honset_rm)
    forvalues c = 1/`ncols_rm' {
        local cn : word `c' of `: colnames honset_rm'
        di as text "  [`cn']: [" %7.4f honset_rm[2,`c'] ", " %7.4f honset_rm[3,`c'] "]"
    }
}

* ── SD: Smoothness restriction ────────────────────────────────────────────────
di as text ""
di as text "── SD restriction (Smoothness / Second Derivative) ─────────"
di as text "M̄ = bound on change in pre-trend slope (second difference)"

capture honestdid,              ///
    pre(4/5)                    ///
    post(1/3)                   ///
    mvec(0(0.005)0.03)          ///
    grid_lb(-0.15) grid_ub(0.05)///
    l_vec(1\0\0)                ///
    delta(sd)                      // SD restriction

if _rc {
    di as error "honestdid SD failed (rc=" _rc ")"
}
else {
    coefplot e(HonestDiD),                                          ///
        vertical                                                     ///
        yline(0, lcolor(red) lpattern(dash))                        ///
        title("Sensitivity to Parallel Trends Violations (SD)")     ///
        subtitle("dCdH Effect{subscript:1} — nb2005")               ///
        xtitle("M{&macr} (smoothness bound)")                       ///
        ytitle("Identified set for ATT")                            ///
        note("SD restriction: Rambachan & Roth (2023)")
    graph export "5. output/figures/fig_honestdid_sd_dcdh_nb2005.pdf", replace
    di as text "Saved: fig_honestdid_sd_dcdh_nb2005.pdf"
}

di as text ""
di as text "========================================================"
di as text " INTERPRETATION:"
di as text " If identified set excludes 0 at M̄=0:"
di as text "   → Result holds under exact parallel trends"
di as text " If identified set excludes 0 at M̄=0.5 or M̄=1:"
di as text "   → Result robust to moderate pre-trend violations"
di as text " If identified set includes 0 only at M̄ very large:"
di as text "   → Pre-trend violation would need to be implausibly large"
di as text "   → to overturn ATT = -0.022***"
di as text "========================================================"

log close
