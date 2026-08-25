version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/06_analysis_main.log", replace text

* ==============================================================================
* 06_analysis_main.do
* Purpose : Main TWFE regressions — Linear Probability Model (LPM) + logit FE
*           Outcome: binary communal conflict (conflict_any — union all types)
*           Treatment: MMI lags L1/L2/L3 (short/medium/long-term)
*
* Design  : Two-Way Fixed Effects, absorb(village_code year_podes)
*           Cluster SEs at village level (Abadie et al. 2023)
*           Sample: KRB Medium/High hazard zones (in_sample==1)
*
* Baselines (loop — PRIMARY first):
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY (max|StdDiff|=0.073)
*   nb2008  podes_mmi_native_b2008.dta  ← robustness
*   nb2011  podes_mmi_native_b2011.dta  ← robustness
*   b2003   podes_mmi_b2003.dta         ← id_parent_2003, 8-wave comparison
*
* Output (per baseline):
*   5. output/tables/tab_main_{tag}.tex       ← main LPM results
*   5. output/tables/tab_main_logit_{tag}.tex ← LPM vs clogit
*   5. output/tables/tab_main_robust_{tag}.tex← alt MMI thresholds
*   5. output/tables/tab_descriptive_nb2005.tex (PRIMARY only)
*   5. output/drafts/draft_main.docx          (PRIMARY only)
*   2. log/06_analysis_main.log
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "06_analysis_main.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output"
capture mkdir "5. output/tables"
capture mkdir "5. output/figures"
capture mkdir "5. output/drafts"


* ==============================================================================
* BASELINE DEFINITIONS
* ==============================================================================

local b_tags  "nb2005 nb2008 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"   // override from 00_master.do
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003 (8 waves)"

* ctrl_candidates set per-baseline inside loop (see Part B below)


* ==============================================================================
* MAIN LOOP — one iteration per baseline
* ==============================================================================

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline(2) _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    * ── Part A: Load data ─────────────────────────────────────────────────────

    use "`bfile'", clear
    xtset village_code year_podes
    local xt_tmin = r(tmin)
    local xt_tmax = r(tmax)
    qui tab year_podes           // safe: few unique years
    local n_waves = r(r)
    qui bysort village_code (year_podes): gen byte _v1 = (_n == 1)
    qui count if _v1
    local n_villages = r(N)
    drop _v1
    di as text "  N=" _N "  villages=" `n_villages' "  waves=" `n_waves'
    quietly count if in_sample == 1
    di as text "  in_sample==1: " r(N) " obs"

    * ── Part B: Controls ──────────────────────────────────────────────────────
    * Per-baseline control sets (verified via 99_ctrl_misscheck.do):
    * L_mblphn excluded from b2003 — PODES 2002 did not track mobile phones,
    * so L_mblphn is structurally missing for the 2005 wave in that baseline.

    if "`tag'" == "b2003" {
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

        global ctrl_candidates "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"
    }
    else {
        global ctrl_candidates "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
    }

    local controls_available ""
    foreach v of global ctrl_candidates {
        capture confirm variable `v'
        if _rc == 0 local controls_available "`controls_available' `v'"
        else di as text "  NOTE: `v' not found — excluded"
    }
    global controls "`controls_available'"
    di as text "  Controls: $controls"

    * ── Part C: Main regressions (LPM) ───────────────────────────────────────

    * Spec 1 — Continuous, no controls
    reghdfe conflict_any L1_mmi_mean L2_mmi_mean L3_mmi_mean ///
        if in_sample == 1, ///
        absorb(village_code year_podes) vce(cluster village_code)
    estimates store m1_`tag'
    di as text "  [m1] Continuous, no ctrl: N=" e(N)

    * Spec 2 — Continuous + controls
    if "`controls_available'" != "" {
        reghdfe conflict_any L1_mmi_mean L2_mmi_mean L3_mmi_mean $controls ///
            if in_sample == 1, ///
            absorb(village_code year_podes) vce(cluster village_code)
        estimates store m2_`tag'
        di as text "  [m2] Continuous + ctrl: N=" e(N)
    }
    else {
        di as text "  WARNING [m2]: no controls available — storing m1 result as m2 placeholder"
        estimates store m2_`tag'
    }

    * Spec 3 — Dummy, no controls
    reghdfe conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
        if in_sample == 1, ///
        absorb(village_code year_podes) vce(cluster village_code)
    estimates store m3_`tag'
    di as text "  [m3] Dummy, no ctrl: N=" e(N)

    * Spec 4 — Dummy + controls
    if "`controls_available'" != "" {
        reghdfe conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
            if in_sample == 1, ///
            absorb(village_code year_podes) vce(cluster village_code)
        estimates store m4_`tag'
        di as text "  [m4] Dummy + ctrl: N=" e(N)
    }
    else {
        di as text "  WARNING [m4]: no controls available — storing m3 result as m4 placeholder"
        estimates store m4_`tag'
    }

    * ── Part D: Non-linear (clogit) ──────────────────────────────────────────

    if "`controls_available'" != "" {
        capture clogit conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
            if in_sample == 1, group(village_code) vce(cluster village_code)
    }
    else {
        capture clogit conflict_any L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
            if in_sample == 1, group(village_code) vce(cluster village_code)
    }
    local has_logit_`tag' = 0
    if _rc == 0 {
        estimates store m5_`tag'
        local has_logit_`tag' = 1
        di as text "  [m5] clogit: N=" e(N)
    }
    else di as text "  [m5] clogit failed (rc=" _rc ") — skipping"

    * ── Part C2: Secondary outcome — conflict_intergroup ─────────────────────
    *  Mirrors Part C exactly; estimates stored with ci_ prefix.
    *  Skipped silently if conflict_intergroup absent (older waves may differ).

    capture confirm variable conflict_intergroup
    local has_cig = (_rc == 0)

    if `has_cig' {

        reghdfe conflict_intergroup L1_mmi_mean L2_mmi_mean L3_mmi_mean ///
            if in_sample == 1, ///
            absorb(village_code year_podes) vce(cluster village_code)
        estimates store ci_m1_`tag'
        di as text "  [ci_m1] Intergroup, cont, no ctrl: N=" e(N)

        if "`controls_available'" != "" {
            reghdfe conflict_intergroup L1_mmi_mean L2_mmi_mean L3_mmi_mean $controls ///
                if in_sample == 1, ///
                absorb(village_code year_podes) vce(cluster village_code)
            estimates store ci_m2_`tag'
            di as text "  [ci_m2] Intergroup, cont + ctrl: N=" e(N)
        }
        else {
            estimates store ci_m2_`tag'
        }

        reghdfe conflict_intergroup L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
            if in_sample == 1, ///
            absorb(village_code year_podes) vce(cluster village_code)
        estimates store ci_m3_`tag'
        di as text "  [ci_m3] Intergroup, dummy, no ctrl: N=" e(N)

        if "`controls_available'" != "" {
            reghdfe conflict_intergroup L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
                if in_sample == 1, ///
                absorb(village_code year_podes) vce(cluster village_code)
            estimates store ci_m4_`tag'
            di as text "  [ci_m4] Intergroup, dummy + ctrl: N=" e(N)
        }
        else {
            estimates store ci_m4_`tag'
        }

    }
    else {
        di as text "  NOTE [C2]: conflict_intergroup not found — skipping secondary outcome"
    }

    * ── Part E2: Export conflict_intergroup table ─────────────────────────────

    local keep_cont "L1_mmi_mean L2_mmi_mean L3_mmi_mean"
    local keep_dum  "L1_D_mmi6 L2_D_mmi6 L3_D_mmi6"

    if `has_cig' {
        #delimit ;
        esttab ci_m1_`tag' ci_m2_`tag' ci_m3_`tag' ci_m4_`tag'
            using "5. output/tables/tab_main_cig_`tag'.tex", replace
            booktabs label
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
            keep(`keep_cont' `keep_dum')
            order(`keep_cont' `keep_dum')
            varlabels(
                L1_mmi_mean "MMI$_{t-1}$ (short-term)"
                L2_mmi_mean "MMI$_{t-2}$ (medium-term)"
                L3_mmi_mean "MMI$_{t-3}$ (long-term)"
                L1_D_mmi6   "D(MMI$\geq$VI)$_{t-1}$"
                L2_D_mmi6   "D(MMI$\geq$VI)$_{t-2}$"
                L3_D_mmi6   "D(MMI$\geq$VI)$_{t-3}$"
            )
            stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$"))
            mtitles("Cont. (1)" "Cont. (2)" "Dummy (3)" "Dummy (4)")
            mgroups("Continuous MMI" "Dummy MMI $\geq$ VI",
                pattern(1 0 1 0) span
                prefix(\multicolumn{@span}{c}{) suffix(}))
            nonotes
            addnotes(
                "Outcome: intergroup conflict / mass brawl (conflict\_intergroup)."
                "Baseline: `label_`tag''. SE clustered at village (Abadie et al. 2023)."
                "Village FE + wave FE (reghdfe). Sample: KRB Medium/High (in\_sample=1)."
                "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
            ;
        #delimit cr
        di as text "  Exported: tab_main_cig_`tag'.tex"
    }

    * ── Part E: Export main table (conflict_any — PRIMARY outcome) ────────────

    local keep_cont "L1_mmi_mean L2_mmi_mean L3_mmi_mean"
    local keep_dum  "L1_D_mmi6 L2_D_mmi6 L3_D_mmi6"

    #delimit ;
    esttab m1_`tag' m2_`tag' m3_`tag' m4_`tag'
        using "5. output/tables/tab_main_`tag'.tex", replace
        booktabs label
        b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
        keep(`keep_cont' `keep_dum')
        order(`keep_cont' `keep_dum')
        varlabels(
            L1_mmi_mean "MMI$_{t-1}$ (short-term)"
            L2_mmi_mean "MMI$_{t-2}$ (medium-term)"
            L3_mmi_mean "MMI$_{t-3}$ (long-term)"
            L1_D_mmi6   "D(MMI$\geq$VI)$_{t-1}$"
            L2_D_mmi6   "D(MMI$\geq$VI)$_{t-2}$"
            L3_D_mmi6   "D(MMI$\geq$VI)$_{t-3}$"
        )
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$"))
        mtitles("Cont. (1)" "Cont. (2)" "Dummy (3)" "Dummy (4)")
        mgroups("Continuous MMI" "Dummy MMI $\geq$ VI",
            pattern(1 0 1 0) span
            prefix(\multicolumn{@span}{c}{) suffix(}))
        nonotes
        addnotes(
            "Baseline: `label_`tag''. SE clustered at village (Abadie et al. 2023)."
            "Village FE + wave FE (reghdfe). Sample: KRB Medium/High (in\_sample=1)."
            "L3 missing for PODES 2003 wave (field 2002; lookup 1999 outside coverage)."
            "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
        ;
    #delimit cr
    di as text "  Exported: tab_main_`tag'.tex"

    * Logit table (if available)
    if `has_logit_`tag'' {
        #delimit ;
        esttab m3_`tag' m4_`tag' m5_`tag'
            using "5. output/tables/tab_main_logit_`tag'.tex", replace
            booktabs label
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
            keep(`keep_dum')
            order(`keep_dum')
            varlabels(
                L1_D_mmi6 "D(MMI$\geq$VI)$_{t-1}$"
                L2_D_mmi6 "D(MMI$\geq$VI)$_{t-2}$"
                L3_D_mmi6 "D(MMI$\geq$VI)$_{t-3}$"
            )
            stats(N, fmt(%9.0fc) labels("Observations"))
            mtitles("LPM (1)" "LPM (2)" "Clogit (3)")
            nonotes
            addnotes(
                "Cols (1)-(2): LPM. Col (3): clogit, village FE via conditional likelihood."
                "Baseline: `label_`tag''. Sample: KRB Medium/High."
                "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
            ;
        #delimit cr
        di as text "  Exported: tab_main_logit_`tag'.tex"
    }

    * ── Part F: Alternative MMI thresholds ───────────────────────────────────

    foreach thresh in 5 7 {
        local has_thresh = 1
        foreach lag in 1 2 3 {
            capture confirm variable L`lag'_D_mmi`thresh'
            if _rc != 0 local has_thresh = 0
        }
        if `has_thresh' {
            reghdfe conflict_any L1_D_mmi`thresh' L2_D_mmi`thresh' L3_D_mmi`thresh' ///
                if in_sample == 1, absorb(village_code year_podes) vce(cluster village_code)
            estimates store m_thresh`thresh'_`tag'
            di as text "  MMI>= `thresh': N=" e(N)
        }
        else di as text "  NOTE: L#_D_mmi`thresh' absent — add in 04a_mmi_spatial_join.py"
    }

    capture estimates dir m_thresh5_`tag'
    if _rc == 0 {
        capture estimates dir m_thresh7_`tag'
        if _rc == 0 {
            #delimit ;
            esttab m3_`tag' m_thresh5_`tag' m_thresh7_`tag'
                using "5. output/tables/tab_main_robust_`tag'.tex", replace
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
                stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$"))
                mtitles("MMI $\geq$ VI" "MMI $\geq$ V" "MMI $\geq$ VII")
                nonotes
                addnotes(
                    "LPM, village FE + wave FE. SE clustered at village."
                    "Baseline: `label_`tag''. * p$<$0.1, ** p$<$0.05, *** p$<$0.01")
                ;
            #delimit cr
            di as text "  Exported: tab_main_robust_`tag'.tex"
        }
    }

    * ── Part F2: Exposure definition robustness table (Def 0 / Def 1 / Def 3) ──
    *
    * Def 0 (main): L1_D_mmi6  — MMI>=VI, lagged 1 PODES wave (calendar-year)
    * Def 1 (interval): D_exposure_interval — =1 if any year in (prev_wave, field_year-1]
    *           had MMI>=VI. Earthquake window EXCLUDES the 12-month conflict recall window.
    * Def 3 (strict): L1_D_mmi7 — MMI>=VII, lagged 1 PODES wave (Wald et al. 1999: structural
    *           damage widespread only above MMI VII)
    *
    * All three use a single treatment variable + controls for fair comparison.

    local has_def1 = 0
    capture confirm variable D_exposure_interval
    if _rc == 0 local has_def1 = 1

    local has_def3 = 0
    capture confirm variable L1_D_mmi7
    if _rc == 0 local has_def3 = 1

    if `has_def1' | `has_def3' {

        * Def 0: single 1-year lag (for symmetric comparison with Def 1 and Def 3)
        if "`controls_available'" != "" {
            reghdfe conflict_any L1_D_mmi6 $controls ///
                if in_sample == 1, ///
                absorb(village_code year_podes) vce(cluster village_code)
        }
        else {
            reghdfe conflict_any L1_D_mmi6 ///
                if in_sample == 1, ///
                absorb(village_code year_podes) vce(cluster village_code)
        }
        estimates store m_def0_`tag'
        di as text "  [Def0] L1_D_mmi6 (single lag): N=" e(N) ///
                   "  b=" %7.4f _b[L1_D_mmi6]

        if `has_def1' {
            if "`controls_available'" != "" {
                reghdfe conflict_any D_exposure_interval $controls ///
                    if in_sample == 1, ///
                    absorb(village_code year_podes) vce(cluster village_code)
            }
            else {
                reghdfe conflict_any D_exposure_interval ///
                    if in_sample == 1, ///
                    absorb(village_code year_podes) vce(cluster village_code)
            }
            estimates store m_def1_`tag'
            di as text "  [Def1] D_exposure_interval: N=" e(N) ///
                       "  b=" %7.4f _b[D_exposure_interval]
        }

        if `has_def3' {
            if "`controls_available'" != "" {
                reghdfe conflict_any L1_D_mmi7 $controls ///
                    if in_sample == 1, ///
                    absorb(village_code year_podes) vce(cluster village_code)
            }
            else {
                reghdfe conflict_any L1_D_mmi7 ///
                    if in_sample == 1, ///
                    absorb(village_code year_podes) vce(cluster village_code)
            }
            estimates store m_def3_`tag'
            di as text "  [Def3] L1_D_mmi7: N=" e(N) ///
                       "  b=" %7.4f _b[L1_D_mmi7]
        }

        * Export definition comparison table
        if `has_def1' & `has_def3' {
            local models_expdef "m_def0_`tag' m_def1_`tag' m_def3_`tag'"
            local mtitles_expdef `""Def 0: Lag-1" "Def 1: Interval" "Def 3: MMI$\geq$VII""'
        }
        else if `has_def1' {
            local models_expdef "m_def0_`tag' m_def1_`tag'"
            local mtitles_expdef `""Def 0: Lag-1" "Def 1: Interval""'
        }
        else {
            local models_expdef "m_def0_`tag' m_def3_`tag'"
            local mtitles_expdef `""Def 0: Lag-1" "Def 3: MMI$\geq$VII""'
        }

        #delimit ;
        esttab `models_expdef'
            using "5. output/tables/tab_main_expdef_`tag'.tex", replace
            booktabs label
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
            varlabels(
                L1_D_mmi6           "D(MMI$\geq$VI)$_{t-1}$ [Def 0]"
                D_exposure_interval "D(Interval, MMI$\geq$VI) [Def 1]"
                L1_D_mmi7           "D(MMI$\geq$VII)$_{t-1}$ [Def 3]"
            )
            stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$"))
            mtitles(`mtitles_expdef')
            nonotes
            addnotes(
                "LPM, village FE + wave FE. SE clustered at village."
                "Def 0: D(MMI$\geq$VI) lagged 1 PODES wave (calendar year)."
                "Def 1: =1 if any year in (prev\_wave, field\_year$-$1] had MMI$\geq$VI."
                "Def 3: D(MMI$\geq$VII) lagged 1 wave; structural damage threshold (Wald 1999)."
                "Sample: KRB Medium/High. Baseline: `label_`tag''."
                "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
            ;
        #delimit cr
        di as text "  Exported: tab_main_expdef_`tag'.tex"
    }
    else {
        di as text "  NOTE [Part F2]: D_exposure_interval and L1_D_mmi7 both absent — skipping"
    }

    * ── Part G: Descriptive stats + Word draft (PRIMARY only) ────────────────

    if "`tag'" == "nb2005" {

        * Summary statistics
        #delimit ;
        estpost summarize
            conflict_any
            L1_mmi_mean L2_mmi_mean L3_mmi_mean
            L1_D_mmi6   L2_D_mmi6   L3_D_mmi6
            $controls
            if in_sample == 1 ;
        #delimit cr

        esttab using "5. output/tables/tab_descriptive_nb2005.tex", replace ///
            booktabs cells("mean(fmt(3)) sd(fmt(3)) min(fmt(1)) max(fmt(1)) count(fmt(0))") ///
            noobs nonotes label ///
            title("Summary Statistics — KRB Medium/High, Native 2005 Boundaries") ///
            addnotes("Sample: KRB Medium/High zones, PODES 2005–2024. Native 2005 boundaries (PRIMARY).")
        di as text "  Exported: tab_descriptive_nb2005.tex"

        * Word draft
        putdocx begin, font("Times New Roman", 12)
        putdocx paragraph, style(Heading1)
        putdocx text ("Table 1: Effect of Earthquake Intensity on Communal Conflict")
        putdocx paragraph
        putdocx text ("Main TWFE (LPM). Outcome: conflict_any. ")
        putdocx text ("L1=short-term, L2=medium-term, L3=long-term. ")
        putdocx text ("Baseline: Native 2005 (PRIMARY). KRB Medium/High. SE clustered at village.")

        putdocx paragraph, style(Heading2)
        putdocx text ("Panel A: Continuous MMI Treatment")
        etable, estimates(m1_`tag' m2_`tag') column(estimates) ///
            keep(L1_mmi_mean L2_mmi_mean L3_mmi_mean) ///
            cstat(_r_b, nformat(%9.3f)) cstat(_r_se, nformat(%9.3f)) ///
            stars(.1 "*" .05 "**" .01 "***") showstars showstarsnote ///
            title("Panel A — Continuous MMI")
        putdocx collect

        putdocx paragraph, style(Heading2)
        putdocx text ("Panel B: Dummy Treatment (MMI ≥ VI)")
        etable, estimates(m3_`tag' m4_`tag') column(estimates) ///
            keep(L1_D_mmi6 L2_D_mmi6 L3_D_mmi6) ///
            cstat(_r_b, nformat(%9.3f)) cstat(_r_se, nformat(%9.3f)) ///
            stars(.1 "*" .05 "**" .01 "***") showstars showstarsnote ///
            title("Panel B — Dummy MMI ≥ VI")
        putdocx collect

        putdocx save "5. output/drafts/draft_main.docx", replace
        di as text "  Exported: draft_main.docx"
    }

} // end baseline loop


* ==============================================================================
* FINAL LOG
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "06_analysis_main.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs (per baseline tag in {nb2005, nb2008, nb2011, b2003}):"
di as text "  5. output/tables/tab_main_{tag}.tex           (main: Cont+Dummy, 3 lags)"
di as text "  5. output/tables/tab_main_logit_{tag}.tex     (LPM vs clogit; if converged)"
di as text "  5. output/tables/tab_main_robust_{tag}.tex    (MMI>=V vs >=VI vs >=VII)"
di as text "  5. output/tables/tab_main_expdef_{tag}.tex    (Def0 vs Def1-interval vs Def3)"
di as text "  5. output/tables/tab_descriptive_nb2005.tex   (PRIMARY only)"
di as text "  5. output/drafts/draft_main.docx              (PRIMARY nb2005 only)"
di as text ""
di as text "NEXT: 07_analysis_staggered.do — dCdH + CS2021 + TWFE comparison"

log close
