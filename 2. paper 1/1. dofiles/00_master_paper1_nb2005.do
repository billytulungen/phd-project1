version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

********************************************************************************
* 00_master_paper1_nb2005.do
* CANONICAL replication master for Paper 1:
*   "Motive Without Mobilization: Earthquakes, Economic Stress, and Communal
*    Conflict in Indonesia"
*
* SCOPE: Tier B — analysis -> robustness -> mechanisms -> tables -> figures,
*        starting from the clean village panel. Every do-file called below is
*        self-contained (sets its own cd, log, and loads its own data), so this
*        master simply runs them in the correct dependency order.
*
* INPUT (must already exist; built by Tier A, see REPLICATION.md):
*   4. cleandata/podes_mmi_native_b2005.dta        <- analysis panel (nb2005)
*   4. cleandata/mmi_event_raw.csv                 <- event-level MMI (for firstexp)
*   3. temp/exposure_windowed_nb2005.csv           <- windowed exposure (gis python)
*   3. temp/firstexp_altmmi_nb2005.csv             <- alt-MMI first exposure
*   3. temp/firstexp_loeo_nb2005.csv               <- leave-one-event-out exposure
*   3. temp/firstexp_lowint_nb2005.csv             <- low-intensity placebo exposure
*   3. temp/firstexp_thresholds_nb2005.csv         <- dose-response thresholds
*
* OUTPUT: 5. output/tables/tab_*.tex, 5. output/figures/fig_*.pdf, and 2. log/*.log
*         The paper's 6. paper/tables/*.tex are HAND-POLISHED copies (labels,
*         notes, math). Re-running reproduces the NUMBERS; it does not overwrite
*         the polished paper tables. Verify numbers, keep polish. See REPLICATION.md.
*
* PRIMARY SPEC: absorbing window-aligned first exposure, LPM (reghdfe),
*   absorb(village_code wave_num) vce(cluster village_code).
*   Headline: D_treat on conflict_any = -0.0266*** (SE 0.0034), N=228,750.
*   CS(2021) overall ATT = -0.0288*** (SE 0.0087), N=223,026 (2.9 pp; ~60% of
*   the 4.8% pre-treatment rate among ever-treated villages).
*
* USAGE:
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master_paper1_nb2005.do"
*   Set the run_* flags below to run only a subset.
*
* NOTE ON RUNTIME: several steps use csdid (Callaway-Sant'Anna) and are slow
*   (5-20 min each). Full run is on the order of a few hours. HonestDiD figures
*   also require the R script (see [F] and REPLICATION.md).
********************************************************************************

* -- Root ---------------------------------------------------------------------
local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

* -- Python interpreter (gis-env) — for scalable Conley + randomization inference
local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"
capture mkdir "2. log"
capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

local ts = subinstr(subinstr("$S_DATE $S_TIME", " ", "_", .), ":", "-", .)
log using "2. log/00_master_paper1_nb2005_`ts'.log", replace text

di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  START  $S_DATE  $S_TIME"
di as text "Root: `root'"
di as text _dup(78) "="

* -- Section run flags (1 = run, 0 = skip) ------------------------------------
local run_prep    = 1   // [0] build windowed first-exposure key
local run_main    = 1   // [1] main TWFE table + descriptive
local run_stagg   = 1   // [2] CS(2021) staggered + Sun-Abraham + dCdH + estimator comparison
local run_robust  = 1   // [3] robustness battery (cluster, MMI, ACLED, LOCO/LOEO, SNPK, ...)
local run_ident   = 1   // [4] identification: Oster, Conley, permutation, SUTVA, not-yet, balance
local run_mech    = 1   // [5] mechanisms: crime split, heterogeneity, mobilization, social capital
local run_fig     = 1   // [6] figures: event study, estimator comparison, Bacon, HonestDiD (Stata part)

* -- Guard: required Tier-A inputs --------------------------------------------
foreach f in "4. cleandata/podes_mmi_native_b2005.dta" ///
             "4. cleandata/mmi_event_raw.csv"           ///
             "3. temp/exposure_windowed_nb2005.csv" {
    capture confirm file "`f'"
    if _rc {
        di as error "MISSING required Tier-A input: `f'"
        di as error "  Build the clean panel / exposure files first (see REPLICATION.md, Tier A)."
        error 601
    }
}

* helper: run a do-file with a banner
capture program drop _step
program define _step
    args tag file
    di as text _newline _dup(78) "-"
    di as text "[`tag'] do `file'"
    di as text _dup(78) "-"
    do "`file'"
end

********************************************************************************
* [0] PREREQUISITE: windowed first-exposure key (g_wave)
********************************************************************************
if `run_prep' {
    _step "0.1" "1. dofiles/08_build_firstexp_windowed_nb2005.do"
}

********************************************************************************
* [1] MAIN RESULTS
*     -> tab_main_windowed_nb2005.tex, tab_descriptive_nb2005.tex
********************************************************************************
if `run_main' {
    _step "1.1" "1. dofiles/06_analysis_main_windowed_nb2005.do"
}

********************************************************************************
* [2] STAGGERED DiD + ESTIMATOR COMPARISON  (SLOW — csdid)
*     -> tab_staggered_windowed_nb2005.tex, tab_dcdh_nb2005.tex,
*        tab_estimator_comparison.tex (hand-assembled from these logs)
********************************************************************************
if `run_stagg' {
    _step "2.1" "1. dofiles/08_analysis_csdid_nb2005.do"          // CS(2021) + event study fig
    _step "2.2" "1. dofiles/08_analysis_sunab_nb2005.do"          // Sun-Abraham IW
    _step "2.3" "1. dofiles/08_dcdh_absorbing_nb2005.do"          // dCdH (absorbing)
    _step "2.4" "1. dofiles/08_robustness_dcdh_dinterval_nb2005.do" // dCdH (switching) + D_interval TWFE
    _step "2.5" "1. dofiles/11_export_staggered_windowed_nb2005.do" // -> tab_staggered_windowed
    _step "2.6" "1. dofiles/11_export_dcdh_table_nb2005.do"       // -> tab_dcdh
}

********************************************************************************
* [3] ROBUSTNESS BATTERY
*     -> tab_robust_cluster, tab_robust_alt_outcome, tab_robust_extra_summary,
*        tab_robust_mmi, tab_robust_acled, tab_loco, tab_snpk (hand-assembled)
********************************************************************************
if `run_robust' {
    _step "3.1" "1. dofiles/08_robust_extra_absorbing_nb2005.do"  // headline + cluster + alt_outcome + extra_summary
    _step "3.2" "1. dofiles/08_doseresponse_nb2005.do"            // MMI thresholds -> tab_robust_mmi (+estimator TWFE)
    _step "3.3" "1. dofiles/08_bacon_absorbing_nb2005.do"         // Goodman-Bacon (TWFE noctrl) + fig_bacon
    _step "3.4" "1. dofiles/08_acled_mobviolence_nb2005.do"       // ACLED alt outcome -> tab_robust_acled
    _step "3.5" "1. dofiles/08_loco_loeo_nb2005.do"               // leave-one-cohort/event-out -> tab_loco (csdid)
    _step "3.6" "1. dofiles/diag_g6_nocontrols_nb2005.do"         // G6 cohort panel for tab_loco Panel B
    _step "3.7" "1. dofiles/08_snpk_analysis.do"                  // SNPK companion -> tab_snpk
}

********************************************************************************
* [4] IDENTIFICATION / FALSIFICATION
*     inline numbers: Oster delta, Conley p, permutation RI, SUTVA, not-yet,
*     balance table + wild-cluster bootstrap p
********************************************************************************
if `run_ident' {
    _step "4.1" "1. dofiles/08_oster_absorbing_nb2005.do"         // Oster (2019) delta
    * Conley spatial-HAC: use the SCALABLE FWL + Python KD-tree path (fast).
    * (Do NOT use 08_conley_absorbing_nb2005.do — acreg is O(n^2), prohibitive.)
    _step "4.2" "1. dofiles/08_conley_fwl_export_nb2005.do"       // FWL residualize -> conley_fwl_nb2005.csv
    shell "`GIS_PYTHON'" "1. dofiles/gis/08_conley_kdtree.py"     // -> Conley SEs 50/100/150km (t=-3.5..-3.0, 1%)
    _step "4.3" "1. dofiles/08_permutation_export_nb2005.do"      // export perm_input_nb2005.csv
    shell "`GIS_PYTHON'" "1. dofiles/gis/08_permutation.py"       // -> randomization inference p<0.0005 (2000 draws)
    _step "4.4" "1. dofiles/08_sutva_estimate_nb2005.do"          // SUTVA / spillover donut
    _step "4.5" "1. dofiles/08_notyet_only_nb2005.do"             // never-/not-yet-treated only
    _step "4.6" "1. dofiles/08_balance_boottest_nb2005.do"        // covariate balance + wild bootstrap -> tab_balance
}

********************************************************************************
* [5] MECHANISMS
*     -> tab_mechanism_crime_nb2005.tex, tab_mechanism_het_nb2005.tex
********************************************************************************
if `run_mech' {
    _step "5.1" "1. dofiles/09_mech_fresh_firststage_nb2005.do"   // theft/assault first stage
    _step "5.2" "1. dofiles/09_mech_crime_split_nb2005.do"        // individual vs collective split
    _step "5.3" "1. dofiles/11_export_mechanism_windowed_nb2005.do" // -> tab_mechanism_crime
    _step "5.4" "1. dofiles/09_mechanism_het_nb2005.do"           // -> tab_mechanism_het
    _step "5.5" "1. dofiles/09_mech_mobilization_nb2005.do"       // mobilization channel
    _step "5.6" "1. dofiles/09_mech_socialcapital_nb2005.do"      // social capital channel
    _step "5.7" "1. dofiles/09_mech_polarization_het_nb2005.do"   // polarization heterogeneity
}

********************************************************************************
* [6] FIGURES (Stata part)
*     fig_eventstudy_csdid, fig_estimator_comparison, fig_bacon (from [3.3]),
*     fig_honestdid_*_dcdh/_cs (Stata scaffolding; R script finalizes — see below)
********************************************************************************
if `run_fig' {
    _step "6.1" "1. dofiles/10_eventstudy_estcomp_figs_nb2005.do" // event study + estimator comparison figs
    _step "6.2" "1. dofiles/08_honestdid_sa_nb2005.do"            // HonestDiD (CS/SA sensitivity)
    _step "6.3" "1. dofiles/08_honestdid_dcdh_nb2005.do"          // HonestDiD (dCdH sensitivity)
    * HonestDiD publication figures are finalized in R:
    *   Rscript "1. dofiles/08_honestdid_r_dcdh_nb2005.R"
    * Maps (fig_map_sample, fig_map_treated) and fig_timeline_cohorts are Tier-A
    * GIS assets (see REPLICATION.md); not regenerated here.
}

di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  DONE  $S_DATE  $S_TIME"
di as text "Tables -> 5. output/tables/   Figures -> 5. output/figures/   Logs -> 2. log/"
di as text "Reconcile numbers into 6. paper/tables/*.tex per REPLICATION.md (hand-polished)."
di as text _dup(78) "="
capture log close
