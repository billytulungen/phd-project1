version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/06_analysis_main.log", replace text

* ==============================================================================
* 06_analysis_main.do
* Purpose : Main TWFE regressions — Linear Probability Model (LPM) + logit FE
*           Outcome: binary communal conflict (conflict_any from PODES — union all types)
*           Treatment: MMI lags L1/L2/L3 (short/medium/long-term)
*
* Design  : Two-Way Fixed Effects, absorb(village_code year_podes)
*           Cluster SEs at village level (Abadie et al. 2023)
*           Sample restricted to KRB Medium/High hazard zones (in_sample==1)
*
* Input   : 4. cleandata/podes_mmi_b{year}.dta  (from 04_mmi_merge.do)
*
* Output  : 5. output/tables/tab_main.tex          ← main results table
*           5. output/tables/tab_main_robust.tex    ← alt MMI thresholds
*           5. output/drafts/draft_main.docx        ← Word advisor draft
*           2. log/06_analysis_main.log
*
* CLAUDE.md specification:
*   Main equation: y_vt = β1*L1 + β2*L2 + β3*L3 + γ'X_vt + μ_v + λ_t + ε_vt
*   LPM: reghdfe with absorb(village_code year_podes), cluster(village_code)
*   Complementary: xtlogit/clogit for non-linear robustness
*   Stars: * p<0.1  ** p<0.05  *** p<0.01
*   Always report continuous and dummy specs side by side
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "06_analysis_main.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

* ── Check output directories ──────────────────────────────────────────────────
capture mkdir "5. output"
capture mkdir "5. output/tables"
capture mkdir "5. output/figures"
capture mkdir "5. output/drafts"


* ==============================================================================
* PART A: Load data + set panel
* ==============================================================================

di as text _newline "--- PART A: Load data ---"

* Use baseline 2003 (full 8-wave panel: 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024)
local panel_file "4. cleandata/podes_mmi_b2003.dta"
capture confirm file "`panel_file'"
if _rc != 0 {
    di as error "ERROR: `panel_file' not found."
    di as error "Run 04_mmi_merge.do first."
    exit 1
}

use "`panel_file'", clear

* Verify panel structure
xtset village_code year_podes
di as text "Panel: N=" _N "  villages=" r(imax) "  waves=" r(tmax) - r(tmin) + 1

* Sample check
di as text _newline "in_sample distribution:"
tab in_sample, missing


* ==============================================================================
* PART B: Controls definition
*
* All covariates must be in the PODES panel (clean_podes_0024.do).
* Adjust $controls to match actual variable names in your dataset.
*
* Standard controls per CLAUDE.md:
*   Infrastructure: road access, electricity, water supply
*   Markets: distance to nearest market, district capital
*   State capacity: government presence, local officials
*   Demographics: population (log), population density
*
* NOTE: covariates should be contemporaneous or lagged — adjust as available.
*       Do NOT include any variables measured after the conflict outcome.
* ==============================================================================

di as text _newline "--- PART B: Define controls ---"

* ── Check which control variables exist in the dataset ───────────────────────
* Variable names match podes_mmi_b{year}.dta (from clean_podes_0024.do + 04_mmi_merge.do)
* L_ prefix = lagged one period (same as $ctrl in 07_analysis_staggered.do et al.)

local ctrl_candidates ///
    L_pop               /// log population (lagged)
    L_rd_asph           /// paved road access (lagged)
    L_any_hh_elec       /// household electricity access (lagged)
    L_n_schl_prm        /// number of primary schools (lagged)
    L_dist_district_cap /// distance to district capital (lagged)

local controls_available ""
foreach v of local ctrl_candidates {
    capture confirm variable `v'
    if _rc == 0 {
        local controls_available "`controls_available' `v'"
    }
    else {
        di as text "  NOTE: control `v' not found in dataset — excluded"
    }
}

global controls "`controls_available'"
di as text "  Active controls: $controls"

if "`controls_available'" == "" {
    di as text "  NOTE: No controls found — running specification without covariates."
    di as text "  Check variable names in podes_panel_harmonized.dta."
}


* ==============================================================================
* PART C: Main regressions (LPM — reghdfe)
*
* Spec 1: Continuous treatment (L1/L2/L3 MMI, no controls)
* Spec 2: Continuous treatment + controls
* Spec 3: Dummy treatment (L1/L2/L3 D_mmi6, no controls)
* Spec 4: Dummy treatment + controls
*
* In-sample filter: in_sample == 1 (KRB Medium/High only)
* Absorb: village FE + year/wave FE
* Cluster: village_code
* ==============================================================================

di as text _newline "--- PART C: Main regressions (LPM) ---"

* Outcome: conflict_any = union of all communal conflict types (PODES)
* = max(conflict_intergroup, conflict_warga, conflict_desa, conflict_suku)
* Defined in clean_podes_0024.do; this is the "outcome utama" per project convention.
* NOTE: PODES 2003 (field Aug 2002) conflict window = Aug 2001–Aug 2002.
*       L3_D_mmi6 is missing for PODES 2003 wave (lookup 1999 < WINDOW_MIN).
*       Specs using L3 automatically drop the 2003 wave for that baseline.

* Spec 1 — Continuous, no controls
reghdfe conflict_any L1_mmi_mean L2_mmi_mean L3_mmi_mean ///
    if in_sample == 1, ///
    absorb(village_code year_podes) ///
    cluster(village_code)
estimates store m1_cont_raw
di as text "  [m1] Continuous, no controls: N=" e(N)

* Spec 2 — Continuous + controls
if "`controls_available'" != "" {
    reghdfe conflict_any L1_mmi_mean L2_mmi_mean L3_mmi_mean $controls ///
        if in_sample == 1, ///
        absorb(village_code year_podes) ///
        cluster(village_code)
    estimates store m2_cont_ctrl
    di as text "  [m2] Continuous + controls: N=" e(N)
}
else {
    estimates store m2_cont_ctrl
}

* Spec 3 — Dummy, no controls
reghdfe conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
    if in_sample == 1, ///
    absorb(village_code year_podes) ///
    cluster(village_code)
estimates store m3_dum_raw
di as text "  [m3] Dummy, no controls: N=" e(N)

* Spec 4 — Dummy + controls
if "`controls_available'" != "" {
    reghdfe conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
        if in_sample == 1, ///
        absorb(village_code year_podes) ///
        cluster(village_code)
    estimates store m4_dum_ctrl
    di as text "  [m4] Dummy + controls: N=" e(N)
}
else {
    estimates store m4_dum_ctrl
}


* ==============================================================================
* PART D: Complementary non-linear model (logit FE)
*
* clogit (conditional logit) = logit with village FE via conditional likelihood.
* Use instead of xtlogit fe for binary outcomes with short panel.
* Interpreation: marginal effects at means (margins after clogit).
* ==============================================================================

di as text _newline "--- PART D: Logit FE (complementary) ---"

* clogit drops groups with no within-variation (all 0 or all 1) — expected
if "`controls_available'" != "" {
    capture clogit conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
        if in_sample == 1, ///
        group(village_code) vce(cluster village_code)
}
else {
    capture clogit conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
        if in_sample == 1, ///
        group(village_code) vce(cluster village_code)
}

local has_logit = 0
if _rc == 0 {
    estimates store m5_logit
    local has_logit = 1
    di as text "  [m5] clogit (dummy): N=" e(N)
}
else {
    di as text "  [m5] clogit failed (rc=" _rc ") — check data. Skipping."
}


* ==============================================================================
* PART E: Export tables
*
* Table 1 (tab_main.tex): Continuous (m1/m2) and Dummy (m3/m4) side by side
* Follows CLAUDE.md esttab template: booktabs, b(3), se(3), stars, notes
* ==============================================================================

di as text _newline "--- PART E: Export tables ---"

* ── Table 1: Main LPM results ─────────────────────────────────────────────────

local keep_cont "L1_mmi_mean L2_mmi_mean L3_mmi_mean"
local keep_dum  "L1_D_mmi6 L2_D_mmi6 L3_D_mmi6"

#delimit ;
esttab m1_cont_raw m2_cont_ctrl m3_dum_raw m4_dum_ctrl
    using "5. output/tables/tab_main.tex", replace
    booktabs label
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
    keep(`keep_cont' `keep_dum')
    order(`keep_cont' `keep_dum')
    varlabels(
        L1_mmi_mean "MMI$_{t-1}$ (short-term)"
        L2_mmi_mean "MMI$_{t-2}$ (medium-term)"
        L3_mmi_mean "MMI$_{t-3}$ (long-term)"
        L1_D_mmi6   "D(MMI$\geq$VI)$_{t-1}$ (short-term)"
        L2_D_mmi6   "D(MMI$\geq$VI)$_{t-2}$ (medium-term)"
        L3_D_mmi6   "D(MMI$\geq$VI)$_{t-3}$ (long-term)"
    )
    stats(N r2_a,
        fmt(%9.0fc %9.3f)
        labels("Observations" "Adj. R$^2$"))
    mtitles(
        "Cont. (1)" "Cont. (2)"
        "Dummy (3)" "Dummy (4)")
    mgroups("Continuous MMI" "Dummy MMI $\geq$ VI",
        pattern(1 0 1 0) span
        prefix(\multicolumn{@span}{c}{) suffix(}))
    nonotes
    addnotes(
        "Standard errors clustered at village level (Abadie et al. 2023)."
        "All specifications: village FE + wave FE (reghdfe)."
        "Sample restricted to KRB Medium/High seismic hazard zones (in\_sample=1)."
        "MMI lags: L1 short-term, L2 medium-term, L3 long-term (calendar-year based)."
        "L3 missing for PODES 2003 (field year 2002; lookup 1999 outside USGS coverage)."
        "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
    ;
#delimit cr

di as text "  Exported: 5. output/tables/tab_main.tex"


* ── Table 2: Add logit FE column if available ─────────────────────────────────
if `has_logit' {
    #delimit ;
    esttab m3_dum_raw m4_dum_ctrl m5_logit
        using "5. output/tables/tab_main_logit.tex", replace
        booktabs label
        b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
        keep(`keep_dum')
        order(`keep_dum')
        varlabels(
            L1_D_mmi6 "D(MMI$\geq$VI)$_{t-1}$ (short-term)"
            L2_D_mmi6 "D(MMI$\geq$VI)$_{t-2}$ (medium-term)"
            L3_D_mmi6 "D(MMI$\geq$VI)$_{t-3}$ (long-term)"
        )
        stats(N,
            fmt(%9.0fc)
            labels("Observations"))
        mtitles("LPM (1)" "LPM (2)" "Clogit (3)")
        nonotes
        addnotes(
            "Cols (1)-(2): LPM (reghdfe), clustered SE at village level."
            "Col (3): conditional logit (clogit), village FE via conditional likelihood."
            "Sample: KRB Medium/High hazard zones only."
            "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
        ;
    #delimit cr
    di as text "  Exported: 5. output/tables/tab_main_logit.tex"
}


* ==============================================================================
* PART F: Word export (advisor draft)
*
* Uses collect + etable to build a Word-compatible table from stored estimates.
* Produces one .docx with Panel A (continuous) and Panel B (dummy) side by side.
* ==============================================================================

di as text _newline "--- PART F: Word export (putdocx) ---"

* etable uses stored estimates directly — no need to re-run regressions.
* putdocx collect captures each etable output as a table in the document.

putdocx begin, font("Times New Roman", 12)

putdocx paragraph, style(Heading1)
putdocx text ("Table 1: Effect of Earthquake Intensity on Communal Conflict")

putdocx paragraph
putdocx text ("Main TWFE estimates (LPM). Outcome: conflict_any (PODES, union all conflict types). ")
putdocx text ("L1 = short-term, L2 = medium-term, L3 = long-term (calendar-year lags). ")
putdocx text ("Sample: KRB Medium/High. Village + wave FE. SE clustered at village.")

putdocx paragraph, style(Heading2)
putdocx text ("Panel A: Continuous MMI Treatment")
etable, estimates(m1_cont_raw m2_cont_ctrl) ///
    column(estimates) ///
    keep(L1_mmi_mean L2_mmi_mean L3_mmi_mean) ///
    cstat(_r_b, nformat(%9.3f)) ///
    cstat(_r_se, nformat(%9.3f)) ///
    stars(.1 "*" .05 "**" .01 "***") ///
    showstars showstarsnote ///
    title("Panel A — Continuous MMI")
putdocx collect

* ── Panel B: Dummy MMI ≥ VI ───────────────────────────────────────────────────
putdocx paragraph, style(Heading2)
putdocx text ("Panel B: Dummy Treatment (MMI ≥ VI)")
etable, estimates(m3_dum_raw m4_dum_ctrl) ///
    column(estimates) ///
    keep(L1_D_mmi6 L2_D_mmi6 L3_D_mmi6) ///
    cstat(_r_b, nformat(%9.3f)) ///
    cstat(_r_se, nformat(%9.3f)) ///
    stars(.1 "*" .05 "**" .01 "***") ///
    showstars showstarsnote ///
    title("Panel B — Dummy MMI ≥ VI")
putdocx collect

putdocx save "5. output/drafts/draft_main.docx", replace
di as text "  Exported: 5. output/drafts/draft_main.docx"


* ==============================================================================
* PART G: Robustness — alternative MMI thresholds
*
* Per CLAUDE.md mandatory robustness:
*   Baseline: D_mmi6 (MMI ≥ VI)
*   Alt 1:    D_mmi5 (MMI ≥ V)
*   Alt 2:    D_mmi7 (MMI ≥ VII)
* ==============================================================================

di as text _newline "--- PART G: Alt MMI thresholds ---"

* Construct D_mmi5 and D_mmi7 from annual MMI CSV if not already in panel
* (These should be pre-computed in 04a_mmi_spatial_join.py / 04_mmi_merge.do)
* If present, run alternative threshold specs:

foreach thresh in 5 7 {
    local has_thresh = 1
    foreach lag in 1 2 3 {
        capture confirm variable L`lag'_D_mmi`thresh'
        if _rc != 0 {
            local has_thresh = 0
        }
    }

    if `has_thresh' {
        reghdfe conflict_any L1_D_mmi`thresh' L2_D_mmi`thresh' L3_D_mmi`thresh' ///
            if in_sample == 1, ///
            absorb(village_code year_podes) ///
            cluster(village_code)
        estimates store m_thresh`thresh'
        di as text "  Threshold MMI>= `thresh': N=" e(N)
    }
    else {
        di as text "  NOTE: L#_D_mmi`thresh' not in dataset — add in 04a_mmi_spatial_join.py"
    }
}

* Export robustness table if threshold vars available
capture estimates dir m_thresh5
if _rc == 0 {
    capture estimates dir m_thresh7
    if _rc == 0 {
        #delimit ;
        esttab m3_dum_raw m_thresh5 m_thresh7
            using "5. output/tables/tab_main_robust.tex", replace
            booktabs label
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
            varlabels(
                L1_D_mmi6  "D(MMI$\geq$VI)$_{t-1}$"
                L2_D_mmi6  "D(MMI$\geq$VI)$_{t-2}$"
                L3_D_mmi6  "D(MMI$\geq$VI)$_{t-3}$"
                L1_D_mmi5  "D(MMI$\geq$V)$_{t-1}$"
                L2_D_mmi5  "D(MMI$\geq$V)$_{t-2}$"
                L3_D_mmi5  "D(MMI$\geq$V)$_{t-3}$"
                L1_D_mmi7  "D(MMI$\geq$VII)$_{t-1}$"
                L2_D_mmi7  "D(MMI$\geq$VII)$_{t-2}$"
                L3_D_mmi7  "D(MMI$\geq$VII)$_{t-3}$"
            )
            stats(N r2_a,
                fmt(%9.0fc %9.3f)
                labels("Observations" "Adj. R$^2$"))
            mtitles(
                "MMI $\geq$ VI (baseline)"
                "MMI $\geq$ V"
                "MMI $\geq$ VII")
            nonotes
            addnotes(
                "LPM with village FE + wave FE. SE clustered at village level."
                "Sample: KRB Medium/High. * p$<$0.1, ** p$<$0.05, *** p$<$0.01")
            ;
        #delimit cr
        di as text "  Exported: 5. output/tables/tab_main_robust.tex"
    }
}


* ==============================================================================
* PART H: Summary statistics (for descriptive table)
* ==============================================================================

di as text _newline "--- PART H: Summary statistics ---"

#delimit ;
estpost summarize
    conflict_any
    L1_mmi_mean L2_mmi_mean L3_mmi_mean
    L1_D_mmi6   L2_D_mmi6   L3_D_mmi6
    $controls
    if in_sample == 1
    ;
#delimit cr

esttab using "5. output/tables/tab_descriptive.tex", replace ///
    booktabs cells("mean(fmt(3)) sd(fmt(3)) min(fmt(1)) max(fmt(1)) count(fmt(0))") ///
    noobs nonotes label ///
    title("Summary Statistics — In-Sample Villages (KRB Medium/High)") ///
    addnotes("Sample: KRB Medium/High seismic hazard zones, PODES 2003–2024.")
di as text "  Exported: 5. output/tables/tab_descriptive.tex"


* ==============================================================================
* PART I: Final log
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "06_analysis_main.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "OUTPUTS:"
di as text "  5. output/tables/tab_main.tex          ← main LPM results"
di as text "  5. output/tables/tab_main_logit.tex    ← LPM vs clogit"
di as text "  5. output/tables/tab_main_robust.tex   ← alt MMI thresholds (if vars available)"
di as text "  5. output/tables/tab_descriptive.tex   ← summary statistics"
di as text "  5. output/drafts/draft_main.docx       ← Word advisor draft"
di as text ""
di as text "NEXT STEPS:"
di as text "  07_analysis_staggered.do  ← csdid staggered DiD + event study"
di as text "  08_robustness.do          ← Oster, KLS, ACLED outcome, Conley SEs"
di as text "  09_mechanisms.do          ← employment/income channels (Susenas)"

log close
