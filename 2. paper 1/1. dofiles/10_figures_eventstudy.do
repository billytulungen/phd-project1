version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/10_figures_eventstudy.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "EVENT STUDY PLOTS — Spec A vs Spec B"
di "Outcome: Any Communal Conflict"
di "Baselines: PODES 2003, 2005, 2008, 2011"
di "============================================================"

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"
local baselines "2003 2005 2008 2011"

* k values to estimate: -3,-2 (pre) + 0,1,2,3,4 (post); reference = k=-1
* Dummy variable coding: km3 km2 [ref=km1] kp0 kp1 kp2 kp3 kp4
* k order for plot: -3 -2 -1 0 1 2 3 4  (8 points, -1 inserted as (0,0))

capture mkdir "3. temp"
capture mkdir "5. output/figures"

* ── Style setup ───────────────────────────────────────────────────────────────
capture grstyle clear
grstyle init
grstyle set plain, grid dotted
grstyle set color navy maroon, opacity(100 100)
grstyle set symbolsize medsmall
grstyle set legend 6, nobox stack

* ── Step 1: Run regressions, extract and store coefficients ───────────────────

foreach base of local baselines {

    use "4. cleandata/podes_mmi_b`base'.dta", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    * Build event-study dummies (k=-1 is reference, omitted)
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw = wave_num[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen fwn = min(_fw)
    replace fwn = 9999 if missing(fwn)
    drop _tw _fw

    gen k = wave_num - fwn if fwn != 9999
    replace k = -3 if !missing(k) & k < -3
    replace k =  4 if !missing(k) & k >  4

    gen byte km3 = (k == -3) & !missing(k)
    gen byte km2 = (k == -2) & !missing(k)
    gen byte kp0 = (k ==  0) & !missing(k)
    gen byte kp1 = (k ==  1) & !missing(k)
    gen byte kp2 = (k ==  2) & !missing(k)
    gen byte kp3 = (k ==  3) & !missing(k)
    gen byte kp4 = (k ==  4) & !missing(k)

    * ── Spec A: village + wave FE ─────────────────────────────────────────────
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), absorb(village_code year_podes) vce(cluster village_code)

    if !_rc {
        * Store in matrix: rows = k points (-3,-2,-1,0,1,2,3,4), col1=b col2=se
        matrix A_`base' = ( ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] )
        di "Spec A b`base' stored. N=" e(N)
    }
    else {
        di "Spec A b`base' FAILED (r=" _rc ")"
        matrix A_`base' = J(8, 2, .)
    }

    * ── Spec B: village + province x wave FE ─────────────────────────────────
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)

    if !_rc {
        matrix B_`base' = ( ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] )
        di "Spec B b`base' stored. N=" e(N)
    }
    else {
        di "Spec B b`base' FAILED (r=" _rc ")"
        matrix B_`base' = J(8, 2, .)
    }

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}


* ── Step 2: Build plot datasets and draw figures ──────────────────────────────

local k_vals "-3 -2 -1 0 1 2 3 4"
local n_k = 8

* Panel titles
local title_2003 "Baseline 2003 (n=400,160)"
local title_2005 "Baseline 2005 (n=399,152)"
local title_2008 "Baseline 2008 (n=356,720)"
local title_2011 "Baseline 2011 (n=345,268)"

foreach base of local baselines {

    * Build dataset from stored matrices
    clear
    qui set obs `n_k'

    gen k = .
    local i = 1
    foreach kv of local k_vals {
        qui replace k = `kv' in `i'
        local ++i
    }

    * Spec A
    gen b_A  = .
    gen se_A = .
    gen lb_A = .
    gen ub_A = .

    forval i = 1/`n_k' {
        qui replace b_A  = A_`base'[`i', 1] in `i'
        qui replace se_A = A_`base'[`i', 2] in `i'
    }
    qui replace lb_A = b_A - 1.96 * se_A
    qui replace ub_A = b_A + 1.96 * se_A
    * Reference k=-1: lb=ub=0 (already b=0, se=0)
    qui replace lb_A = 0 if k == -1
    qui replace ub_A = 0 if k == -1

    * Spec B
    gen b_B  = .
    gen se_B = .
    gen lb_B = .
    gen ub_B = .

    forval i = 1/`n_k' {
        qui replace b_B  = B_`base'[`i', 1] in `i'
        qui replace se_B = B_`base'[`i', 2] in `i'
    }
    qui replace lb_B = b_B - 1.96 * se_B
    qui replace ub_B = b_B + 1.96 * se_B
    qui replace lb_B = 0 if k == -1
    qui replace ub_B = 0 if k == -1

    save "3. temp/_evst_b`base'.dta", replace

    * ── Draw panel ─────────────────────────────────────────────────────────────
    twoway ///
        (rcap lb_A ub_A k if k != -1, lcolor(navy%60) lwidth(medthin)) ///
        (connected b_A k, lcolor(navy) lwidth(medthick) msymbol(O) mcolor(navy) msize(small)) ///
        (rcap lb_B ub_B k if k != -1, lcolor(maroon%60) lwidth(medthin) lpattern(shortdash)) ///
        (connected b_B k, lcolor(maroon) lwidth(medthick) lpattern(shortdash) ///
            msymbol(S) mcolor(maroon) msize(small)) ///
        (scatter b_A k if k == -1, msymbol(O) mcolor(navy) msize(small)) ///
        (scatter b_B k if k == -1, msymbol(S) mcolor(maroon) msize(small)), ///
        yline(0, lcolor(black) lwidth(thin)) ///
        xline(-0.5, lcolor(gs8) lwidth(thin) lpattern(dash)) ///
        xlab(-3(1)4, labsize(small)) ///
        ylab(, format(%5.3f) labsize(small)) ///
        xtitle("Relative Wave to Treatment", size(small)) ///
        ytitle("Effect on P(Communal Conflict)", size(small)) ///
        title("`title_`base''", size(medsmall) color(black)) ///
        legend(order(2 "Spec A: Village + Wave FE" 4 "Spec B: Village + Prov{&times}Wave FE") ///
               size(vsmall) rows(2) region(lwidth(none))) ///
        note("95% CI. Clustered SE at village. k = -1 is reference (omitted).", size(vsmall)) ///
        scheme(s2color) plotregion(margin(small)) ///
        name(g`base', replace) nodraw

    di "Panel b`base' drawn."
}


* ── Step 3: Combine into 2×2 figure and export ────────────────────────────────

graph combine g2003 g2005 g2008 g2011, ///
    cols(2) rows(2) ///
    title("Event-Study: Effect of MMI {&geq} VI on Communal Conflict", ///
          size(medsmall) color(black)) ///
    note("TWFE-LPM. Spec A = village + wave FE. Spec B = village + province{&times}wave FE." ///
         "Treatment: MMI {&geq} VI, lagged 3 waves (L3_D_mmi6). Outcome: conflict_any." ///
         "Sample: KRB Medium/High seismic zones. Reference period: k = {&minus}1.", ///
         size(vsmall)) ///
    imargin(small) iscale(.85)

graph export "5. output/figures/fig_eventstudy.pdf", replace
graph export "5. output/figures/fig_eventstudy.png", replace width(2400)

di "Figure exported: 5. output/figures/fig_eventstudy.pdf"
di "Figure exported: 5. output/figures/fig_eventstudy.png"


* ── Step 4: Also produce 4 individual panels (for paper section use) ──────────

foreach base of local baselines {

    use "3. temp/_evst_b`base'.dta", clear

    twoway ///
        (rcap lb_A ub_A k if k != -1, lcolor(navy%60) lwidth(medthin)) ///
        (connected b_A k, lcolor(navy) lwidth(medthick) msymbol(O) mcolor(navy) msize(small)) ///
        (rcap lb_B ub_B k if k != -1, lcolor(maroon%60) lwidth(medthin) lpattern(shortdash)) ///
        (connected b_B k, lcolor(maroon) lwidth(medthick) lpattern(shortdash) ///
            msymbol(S) mcolor(maroon) msize(small)) ///
        (scatter b_A k if k == -1, msymbol(O) mcolor(navy) msize(small)) ///
        (scatter b_B k if k == -1, msymbol(S) mcolor(maroon) msize(small)), ///
        yline(0, lcolor(black) lwidth(thin)) ///
        xline(-0.5, lcolor(gs8) lwidth(thin) lpattern(dash)) ///
        xlab(-3(1)4, labsize(medsmall)) ///
        ylab(, format(%5.3f) labsize(medsmall)) ///
        xtitle("Relative Wave to Treatment (k)", size(medsmall)) ///
        ytitle("Effect on P(Communal Conflict)", size(medsmall)) ///
        title("`title_`base''", size(medium) color(black)) ///
        legend(order(2 "Spec A: Village + Wave FE" 4 "Spec B: Village + Prov{&times}Wave FE") ///
               size(small) rows(1) region(lwidth(none))) ///
        note("95% CI. Clustered SE at village. k = -1 is reference (omitted).", size(small)) ///
        scheme(s2color)

    graph export "5. output/figures/fig_eventstudy_b`base'.pdf", replace
    di "Individual panel b`base' exported."
}


* ── Step 5: Print coefficient summary for paper ───────────────────────────────

di ""
di "========================================================"
di "COEFFICIENT SUMMARY (for paper text)"
di "========================================================"
di ""

foreach base of local baselines {
    di "Baseline `base':"
    di "  Spec A — Pre: km2=" %7.4f A_`base'[2,1] " (±" %6.4f 1.96*A_`base'[2,2] ")" ///
               "  km3=" %7.4f A_`base'[1,1]
    di "           Post: kp0=" %7.4f A_`base'[4,1] " (±" %6.4f 1.96*A_`base'[4,2] ")"
    di "  Spec B — Pre: km2=" %7.4f B_`base'[2,1] " (±" %6.4f 1.96*B_`base'[2,2] ")" ///
               "  km3=" %7.4f B_`base'[1,1]
    di "           Post: kp0=" %7.4f B_`base'[4,1] " (±" %6.4f 1.96*B_`base'[4,2] ")"
    di ""
}

log close
