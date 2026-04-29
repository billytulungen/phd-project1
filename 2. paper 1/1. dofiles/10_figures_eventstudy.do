version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/10_figures_eventstudy.log", replace text

* ==============================================================================
* 10_figures_eventstudy.do
* Purpose : Event-study plots — Spec A (village+wave FE) vs Spec B (village+prov×wave FE)
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta         (8-wave id_parent_2003 comparison)
*
* Event study: km3 km2 [ref=km1] kp0 kp1 kp2 kp3 kp4
* k = -3 … 4; reference = k = -1 (normalised to 0)
*
* Output (per baseline):
*   5. output/figures/fig_eventstudy_{tag}.{pdf,png}   ← individual panel
* Combined output (PRIMARY baseline highlighted):
*   5. output/figures/fig_eventstudy_combined.{pdf,png}
*   2. log/10_figures_eventstudy.log
* ==============================================================================

di as text _dup(60) "="
di as text "10_figures_eventstudy.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* ── Baseline definitions ──────────────────────────────────────────────────────
local b_tags  "nb2005 nb2008 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"   // override from 00_master.do
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003, 8 waves"

capture mkdir "5. output/figures"

* ── Style setup ───────────────────────────────────────────────────────────────
capture grstyle clear
grstyle init
grstyle set plain, grid dotted
grstyle set color navy maroon, opacity(100 100)
grstyle set symbolsize medsmall
grstyle set legend 6, nobox stack

local k_vals "-3 -2 -1 0 1 2 3 4"
local n_k = 8


* ==============================================================================
* STEP 1: Run regressions, extract coefficients into matrices
* ==============================================================================

di as text _newline "--- STEP 1: Regressions ---"

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        matrix A_`tag' = J(8, 2, .)
        matrix B_`tag' = J(8, 2, .)
        continue
    }

    di as text _newline _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    use "`bfile'", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    * Build event-study dummies (k = -1 is reference, omitted)
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    gen _fw = wave_num if W2_D == 1         // FIRST treatment wave ordinal
    bysort id_parent_2003: egen fwn = min(_fw)
    replace fwn = 9999 if missing(fwn)
    drop _fw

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
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)

    if !_rc {
        matrix A_`tag' = ( ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] )
        di as text "  Spec A [`tag'] stored. N=" e(N)
        di as text "  Pre: km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2]
        di as text "  Post: kp0=" %7.4f _b[kp0]
    }
    else {
        di as text "  Spec A [`tag'] FAILED (rc=" _rc ")"
        matrix A_`tag' = J(8, 2, .)
    }

    * ── Spec B: village + province × wave FE ─────────────────────────────────
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl, ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)

    if !_rc {
        matrix B_`tag' = ( ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] )
        di as text "  Spec B [`tag'] stored. N=" e(N)
    }
    else {
        di as text "  Spec B [`tag'] FAILED (rc=" _rc ")"
        matrix B_`tag' = J(8, 2, .)
    }

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}


* ==============================================================================
* STEP 2: Build plot datasets and draw individual panels
* ==============================================================================

di as text _newline "--- STEP 2: Build datasets and draw panels ---"

foreach tag of local b_tags {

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
        qui replace b_A  = A_`tag'[`i', 1] in `i'
        qui replace se_A = A_`tag'[`i', 2] in `i'
    }
    qui replace lb_A = b_A - 1.96 * se_A
    qui replace ub_A = b_A + 1.96 * se_A
    qui replace lb_A = 0 if k == -1
    qui replace ub_A = 0 if k == -1

    * Spec B
    gen b_B  = .
    gen se_B = .
    gen lb_B = .
    gen ub_B = .

    forval i = 1/`n_k' {
        qui replace b_B  = B_`tag'[`i', 1] in `i'
        qui replace se_B = B_`tag'[`i', 2] in `i'
    }
    qui replace lb_B = b_B - 1.96 * se_B
    qui replace ub_B = b_B + 1.96 * se_B
    qui replace lb_B = 0 if k == -1
    qui replace ub_B = 0 if k == -1

    save "3. temp/_evst_`tag'.dta", replace

    * ── Draw individual panel ──────────────────────────────────────────────────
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
        title("`label_`tag''", size(medium) color(black)) ///
        legend(order(2 "Spec A: Village + Wave FE" 4 "Spec B: Village + Prov{&times}Wave FE") ///
               size(small) rows(1) region(lwidth(none))) ///
        note("95% CI. Clustered SE at village. k = -1 is reference (omitted).", size(small)) ///
        scheme(s2color) ///
        name(g_`tag', replace) nodraw

    graph export "5. output/figures/fig_eventstudy_`tag'.pdf", name(g_`tag') replace
    graph export "5. output/figures/fig_eventstudy_`tag'.png", name(g_`tag') replace width(1600)
    di as text "  Exported: fig_eventstudy_`tag'.pdf/png"
}


* ==============================================================================
* STEP 3: Combined 2×2 figure — all baselines
* ==============================================================================

di as text _newline "--- STEP 3: Combined 2x2 figure ---"

capture graph combine g_nb2005 g_nb2008 g_nb2011 g_b2003, ///
    cols(2) rows(2) ///
    title("Event-Study: Effect of MMI {&geq} VI on Communal Conflict", ///
          size(medsmall) color(black)) ///
    note("TWFE-LPM. Spec A = village + wave FE. Spec B = village + province{&times}wave FE." ///
         "Treatment: MMI {&geq} VI, lagged 3 waves (L3_D_mmi6). Outcome: conflict_any." ///
         "Sample: KRB Medium/High seismic zones. Reference period: k = {&minus}1." ///
         "PRIMARY baseline: Native 2005. Baselines: nb2005, nb2008, nb2011, b2003.", ///
         size(vsmall)) ///
    imargin(small) iscale(.85)

if !_rc {
    graph export "5. output/figures/fig_eventstudy_combined.pdf", replace
    graph export "5. output/figures/fig_eventstudy_combined.png", replace width(2400)
    di as text "  Exported: fig_eventstudy_combined.pdf/png"
}
else {
    di as text "  WARNING: graph combine failed — some baseline panels missing"
}


* ==============================================================================
* STEP 4: Coefficient summary for paper text
* ==============================================================================

di as text _newline _dup(60) "="
di as text "COEFFICIENT SUMMARY (for paper text)"
di as text _dup(60) "="
di as text ""

foreach tag of local b_tags {
    di as text "Baseline `tag' (`label_`tag''):"
    di as text "  Spec A — Pre: km3=" %7.4f A_`tag'[1,1] ///
               "  km2=" %7.4f A_`tag'[2,1] " (±" %6.4f 1.96*A_`tag'[2,2] ")"
    di as text "           Post: kp0=" %7.4f A_`tag'[4,1] ///
               " (±" %6.4f 1.96*A_`tag'[4,2] ")" ///
               "  kp1=" %7.4f A_`tag'[5,1]
    di as text "  Spec B — Pre: km3=" %7.4f B_`tag'[1,1] ///
               "  km2=" %7.4f B_`tag'[2,1] " (±" %6.4f 1.96*B_`tag'[2,2] ")"
    di as text "           Post: kp0=" %7.4f B_`tag'[4,1] ///
               " (±" %6.4f 1.96*B_`tag'[4,2] ")" ///
               "  kp1=" %7.4f B_`tag'[5,1]
    di as text ""
}

di as text _newline _dup(60) "="
di as text "10_figures_eventstudy.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs:"
di as text "  fig_eventstudy_{nb2005,nb2008,nb2011,b2003}.{pdf,png}  (individual)"
di as text "  fig_eventstudy_combined.{pdf,png}  (2x2 combined)"

log close
