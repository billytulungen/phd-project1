version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/10b_figures_eventstudy_year.log", replace text

* ==============================================================================
* 10b_figures_eventstudy_year.do
* Purpose : Event-study plots — Definition 2: calendar-year distance from
*           first treatment (gvar_year = first year with MMI>=6 in annual panel)
*
* Motivation:
*   Standard event study (10_figures_eventstudy.do) uses relative WAVE number k.
*   This file uses calendar year distance: k_year = field_year - gvar_year.
*   This places treatment timing in real-time (years), enabling:
*     (a) Sharper pre-trend test — 3-year inter-wave gaps become individual k values
*     (b) Symmetric comparison with ACLED annual panel (Def 2 shares time scale)
*
* Treatment: gvar_year = first calendar year with D_mmi6==1 in annual USGS ShakeMap
*            (from 3. temp/_mmi_annual_temp.dta; keyed on id_parent_2003)
* Never-treated: gvar_year = 0, all event-study dummies = 0 (clean controls)
* Reference period: k_year = -1 (normalized to 0; omitted from regression)
* Bins: ≤-6, -5, -4, -3, -2, [ref=-1 omitted], 0, 1, 2, 3, 4, ≥5
*
* NOTE on reference: k_year = -1 means field_year = gvar_year - 1, i.e. the
*   PODES wave falls exactly one calendar year before first earthquake. This is
*   sparse (not every wave year is one year before a treatment year), but is the
*   standard pre-treatment reference in calendar-year event studies. reghdfe
*   absorbs missing cells; CIs widen appropriately.
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta
*
* Output:
*   5. output/figures/fig_eventstudy_year_{tag}.{pdf,png}  (per baseline)
*   5. output/figures/fig_eventstudy_year_combined.{pdf,png}
*   2. log/10b_figures_eventstudy_year.log
* ==============================================================================

di as text _dup(60) "="
di as text "10b_figures_eventstudy_year.do  START  $S_DATE  $S_TIME"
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

* k_year bins (rows: k=-6, -5, -4, -3, -2, -1[ref=0,0], 0, 1, 2, 3, 4, 5+)
local k_vals "-6 -5 -4 -3 -2 -1 0 1 2 3 4 5"
local n_k = 12


* ==============================================================================
* SETUP: Compute gvar_year = first calendar year with D_mmi6==1
* ==============================================================================

di as text _newline "--- SETUP: Compute gvar_year from annual MMI panel ---"

capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc != 0 {
    di as error "FATAL: 3. temp/_mmi_annual_temp.dta not found."
    di as error "       Run 1. dofiles/gis/04_mmi_merge.do first."
    exit 601
}

use "3. temp/_mmi_annual_temp.dta", clear
keep if D_mmi6 == 1
bysort id_parent_2003 (year): keep if _n == 1   // first treated year per village
keep id_parent_2003 year
rename year gvar_year
tempfile _gvar_annual
save `_gvar_annual'

qui count
di as text "  Villages ever with MMI>=6 (potential treated): " r(N)


* ==============================================================================
* STEP 1: Regressions — extract coefficients into matrices
* ==============================================================================

di as text _newline "--- STEP 1: Regressions ---"

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        matrix A_`tag' = J(`n_k', 2, .)
        matrix B_`tag' = J(`n_k', 2, .)
        continue
    }

    di as text _newline _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    use "`bfile'", clear
    keep if in_sample == 1

    * Merge gvar_year (first calendar year with MMI>=6 per village)
    merge m:1 id_parent_2003 using `_gvar_annual', keep(1 3) nogen
    replace gvar_year = 0 if missing(gvar_year)   // never-treated

    * field_year = actual enumeration year (year_podes; PODES 2003 BPS label → 2002)
    gen int field_year = year_podes
    gen int k_year = field_year - gvar_year if gvar_year > 0   // . for never-treated

    * Event-study dummies — never-treated villages: all = 0 (pure controls)
    gen byte km6 = 0
    gen byte km5 = 0
    gen byte km4 = 0
    gen byte km3 = 0
    gen byte km2 = 0
    * k_year == -1 is reference; omitted from regression, normalized to 0 in plot
    gen byte kp0 = 0
    gen byte kp1 = 0
    gen byte kp2 = 0
    gen byte kp3 = 0
    gen byte kp4 = 0
    gen byte kp5 = 0

    replace km6 = 1 if !missing(k_year) & k_year <= -6
    replace km5 = 1 if !missing(k_year) & k_year == -5
    replace km4 = 1 if !missing(k_year) & k_year == -4
    replace km3 = 1 if !missing(k_year) & k_year == -3
    replace km2 = 1 if !missing(k_year) & k_year == -2
    replace kp0 = 1 if !missing(k_year) & k_year ==  0
    replace kp1 = 1 if !missing(k_year) & k_year ==  1
    replace kp2 = 1 if !missing(k_year) & k_year ==  2
    replace kp3 = 1 if !missing(k_year) & k_year ==  3
    replace kp4 = 1 if !missing(k_year) & k_year ==  4
    replace kp5 = 1 if !missing(k_year) & k_year >=  5

    * Diagnostics
    qui count if gvar_year > 0 & !missing(gvar_year)
    local n_treated_obs = r(N)
    qui count if gvar_year == 0
    local n_control_obs = r(N)
    qui count if !missing(k_year) & k_year == -1
    local n_ref = r(N)
    di as text "  Obs treated (k_year!=.): `n_treated_obs'"
    di as text "  Obs never-treated:       `n_control_obs'"
    di as text "  Obs in ref period (k=-1): `n_ref'"

    * ── Spec A: village + wave FE ─────────────────────────────────────────────
    capture qui reghdfe conflict_any ///
        km6 km5 km4 km3 km2 kp0 kp1 kp2 kp3 kp4 kp5 $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)

    if !_rc {
        matrix A_`tag' = ( ///
            _b[km6], _se[km6] \ ///
            _b[km5], _se[km5] \ ///
            _b[km4], _se[km4] \ ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] \ ///
            _b[kp5], _se[kp5] )
        di as text "  Spec A [`tag'] stored. N=" e(N)
        di as text "  Pre: km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2]
        di as text "  Post: kp0=" %7.4f _b[kp0] "  kp1=" %7.4f _b[kp1]
    }
    else {
        di as text "  Spec A [`tag'] FAILED (rc=" _rc ")"
        matrix A_`tag' = J(`n_k', 2, .)
    }

    * ── Spec B: village + province × wave FE ─────────────────────────────────
    capture qui reghdfe conflict_any ///
        km6 km5 km4 km3 km2 kp0 kp1 kp2 kp3 kp4 kp5 $ctrl, ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)

    if !_rc {
        matrix B_`tag' = ( ///
            _b[km6], _se[km6] \ ///
            _b[km5], _se[km5] \ ///
            _b[km4], _se[km4] \ ///
            _b[km3], _se[km3] \ ///
            _b[km2], _se[km2] \ ///
            0,       0        \ ///
            _b[kp0], _se[kp0] \ ///
            _b[kp1], _se[kp1] \ ///
            _b[kp2], _se[kp2] \ ///
            _b[kp3], _se[kp3] \ ///
            _b[kp4], _se[kp4] \ ///
            _b[kp5], _se[kp5] )
        di as text "  Spec B [`tag'] stored. N=" e(N)
    }
    else {
        di as text "  Spec B [`tag'] FAILED (rc=" _rc ")"
        matrix B_`tag' = J(`n_k', 2, .)
    }

    drop gvar_year field_year k_year km6 km5 km4 km3 km2 kp0 kp1 kp2 kp3 kp4 kp5
}


* ==============================================================================
* STEP 2: Build plot datasets and draw individual panels
* ==============================================================================

di as text _newline "--- STEP 2: Build datasets and draw panels ---"

foreach tag of local b_tags {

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

    save "3. temp/_evst_year_`tag'.dta", replace

    * ── Draw individual panel ──────────────────────────────────────────────────
    twoway ///
        (rcap lb_A ub_A k if k != -1, lcolor(navy%60) lwidth(medthin)) ///
        (connected b_A k, lcolor(navy) lwidth(medthick) ///
            msymbol(O) mcolor(navy) msize(small)) ///
        (rcap lb_B ub_B k if k != -1, lcolor(maroon%60) lwidth(medthin) ///
            lpattern(shortdash)) ///
        (connected b_B k, lcolor(maroon) lwidth(medthick) lpattern(shortdash) ///
            msymbol(S) mcolor(maroon) msize(small)) ///
        (scatter b_A k if k == -1, msymbol(O) mcolor(navy) msize(small)) ///
        (scatter b_B k if k == -1, msymbol(S) mcolor(maroon) msize(small)), ///
        yline(0, lcolor(black) lwidth(thin)) ///
        xline(-0.5, lcolor(gs8) lwidth(thin) lpattern(dash)) ///
        xlab(-6(1)5, labsize(medsmall)) ///
        ylab(, format(%5.3f) labsize(medsmall)) ///
        xtitle("Calendar Years to First Treatment (k)", size(medsmall)) ///
        ytitle("Effect on P(Communal Conflict)", size(medsmall)) ///
        title("`label_`tag''", size(medium) color(black)) ///
        legend(order(2 "Spec A: Village + Wave FE" ///
                     4 "Spec B: Village + Prov{&times}Wave FE") ///
               size(small) rows(1) region(lwidth(none))) ///
        note("95% CI. Clustered SE at village." ///
             "k = field_year {&minus} gvar_year (first year with MMI {&ge} VI)." ///
             "k = {&minus}1 is reference. Endpoints: k {&le} {&minus}6 and k {&ge} 5.", ///
             size(small)) ///
        scheme(s2color) ///
        name(gy_`tag', replace) nodraw

    graph export "5. output/figures/fig_eventstudy_year_`tag'.pdf", name(gy_`tag') replace
    graph export "5. output/figures/fig_eventstudy_year_`tag'.png", name(gy_`tag') replace width(1600)
    di as text "  Exported: fig_eventstudy_year_`tag'.pdf/png"
}


* ==============================================================================
* STEP 3: Combined 2×2 figure
* ==============================================================================

di as text _newline "--- STEP 3: Combined 2x2 figure ---"

capture graph combine gy_nb2005 gy_nb2008 gy_nb2011 gy_b2003, ///
    cols(2) rows(2) ///
    title("Event-Study (Calendar Year Distance): MMI {&geq} VI on Communal Conflict", ///
          size(medsmall) color(black)) ///
    note("TWFE-LPM. Spec A = village + wave FE. Spec B = village + province{&times}wave FE." ///
         "k = field_year {&minus} gvar_year; gvar_year = first year with MMI {&ge} VI." ///
         "Never-treated villages (no MMI {&ge} VI year) serve as controls (all dummies = 0)." ///
         "Sample: KRB Medium/High zones. PRIMARY baseline: Native 2005 boundaries.", ///
         size(vsmall)) ///
    imargin(small) iscale(.85)

if !_rc {
    graph export "5. output/figures/fig_eventstudy_year_combined.pdf", replace
    graph export "5. output/figures/fig_eventstudy_year_combined.png", replace width(2400)
    di as text "  Exported: fig_eventstudy_year_combined.pdf/png"
}
else {
    di as text "  WARNING: graph combine failed — some baseline panels missing"
}


* ==============================================================================
* STEP 4: Coefficient summary for paper text
* ==============================================================================

di as text _newline _dup(60) "="
di as text "COEFFICIENT SUMMARY — Def 2 (calendar-year event study)"
di as text _dup(60) "="
di as text "Matrix rows: k = -6  -5  -4  -3  -2  [-1 ref]  0  1  2  3  4  5+"
di as text ""

foreach tag of local b_tags {
    di as text "Baseline `tag' (`label_`tag''):"
    di as text "  Spec A — Pre (km3=row4): " %7.4f A_`tag'[4,1] ///
               "  (km2=row5): "              %7.4f A_`tag'[5,1]
    di as text "           Post (kp0=row7): " %7.4f A_`tag'[7,1] ///
               " (±" %6.4f 1.96*A_`tag'[7,2] ")" ///
               "  (kp1=row8): " %7.4f A_`tag'[8,1]
    di as text "  Spec B — Pre (km3=row4): " %7.4f B_`tag'[4,1] ///
               "  (km2=row5): "              %7.4f B_`tag'[5,1]
    di as text "           Post (kp0=row7): " %7.4f B_`tag'[7,1] ///
               " (±" %6.4f 1.96*B_`tag'[7,2] ")"
    di as text ""
}

di as text _newline _dup(60) "="
di as text "10b_figures_eventstudy_year.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs:"
di as text "  fig_eventstudy_year_{nb2005,nb2008,nb2011,b2003}.{pdf,png}"
di as text "  fig_eventstudy_year_combined.{pdf,png}"

log close
