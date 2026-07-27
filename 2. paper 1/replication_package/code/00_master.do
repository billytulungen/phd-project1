version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

********************************************************************************
* 00_master_paper1_nb2005.do
* CANONICAL replication master for Paper 1:
*   "Motive Without Mobilization: Earthquakes and Communal Conflict in Indonesia"
*
* FULL FLOW: Tier A (raw BPS/GIS -> clean village panel) + Tier B (analysis ->
*   robustness -> mechanisms -> tables -> figures). Every do-file is self-contained
*   (sets its own cd, log, loads its own data); this master runs them in
*   dependency order.
*
* CANONICAL ANALYSIS PANEL (2005 baseline):
*   4. cleandata/podes_mmi_p2005_b2005.dta   <- constant 2005 parent boundaries
*                                               (id_parent_2005), 12_reanchor2005/
*   Unit-equivalent to 4. cleandata/podes_mmi_native_b2005.dta (identical 61,828
*   villages / village_code universe, in_sample=296,093; verified 2026-07-16). The
*   Tier-B analysis do-files load the native panel and produce numbers IDENTICAL to
*   the id_parent_2005 anchor; section [B0] re-verifies the core directly on
*   id_parent_2005. Estimation uses PODES waves 2005-2024 only (no earlier wave).
*
* PRIMARY SPEC: absorbing window-aligned first exposure, LPM (reghdfe),
*   absorb(village_code wave_num) vce(cluster village_code).
*   Headline: D_treat on conflict_any = -0.0203*** (SE 0.0034), N=222,335.
*   CS(2021) overall ATT = -0.0108 (SE 0.0055), N=217,506 (1.1 pp; ~22% of
*   the 4.8% pre-treatment rate among ever-treated villages).
*   (Header refreshed 2026-07-25 to match the current paper; the prior -0.0194/
*   N=225,325 and -0.0117/N=220,575 were stale, per the Fable audit 2026-07-21.)
*
* PORTABILITY: set $root and $GIS_PYTHON below to local paths before running.
* RUNTIME: several csdid steps are slow (5-20 min); full Tier-B run ~ a few hours.
*   Tier A needs licensed BPS microdata + USGS rasters + Python GIS env
*   (run_tierA default 0; see REPLICATION.md).
*
* OUTPUT: 5. output/tables/tab_*.tex, 5. output/figures/fig_*.pdf, 2. log/*.log.
*   The paper's 6. paper/tables/*.tex are HAND-POLISHED copies (labels/notes/math);
*   re-running reproduces the NUMBERS, not the polish. See REPLICATION.md.
********************************************************************************

* -- Portable paths: edit code/config.do (NOT here). Robust to launch dir: works
*    whether you run from the code/ folder or from the project root. ------------
capture do "config.do"
if _rc capture do "code/config.do"
if "$root" == "" {
    di as error "config.do not found or \$root not set. Edit code/config.do, then"
    di as error "run this from the code/ folder (or the project root)."
    error 601
}
cd "$root"
capture mkdir "2. log"
capture mkdir "3. temp"
capture mkdir "4. cleandata"
capture mkdir "5. output"
capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_paper1_nb2005_`ts'.log", replace text
di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  START  $S_DATE $S_TIME"
di as text "Root: $root"
di as text _dup(78) "="

* -- Section run flags (1 = run, 0 = skip) ------------------------------------
local run_tierA   = 0   // [A]  raw BPS/GIS -> clean panel (needs licensed data)
local run_prep    = 1   // [B0] windowed first-exposure key + id_parent_2005 core check
local run_main    = 1   // [B1] main TWFE + descriptive
local run_stagg   = 1   // [B2] CS(2021) + Sun-Abraham + dCdH + estimator comparison
local run_event   = 1   // [B2b] event-level inference (stacked, bootstrap, matched)
local run_robust  = 1   // [B3] robustness battery
local run_ident   = 1   // [B4] identification / falsification
local run_mech    = 1   // [B5] mechanisms
local run_fig     = 1   // [B6] figures (Stata part)

* -- helpers ------------------------------------------------------------------
capture program drop _step
program define _step
    args tag file
    di as text _newline _dup(78) "-"
    di as text "[`tag'] do `file'"
    di as text _dup(78) "-"
    do "`file'"
end
capture program drop _pystep
program define _pystep
    args tag pyexe file
    di as text _newline "[`tag'] `pyexe' `file'"
    shell "`pyexe'" "`file'"
    // NOTE: Stata `shell' does not propagate the child exit code, so a failed
    // GIS build will not halt the master. After a Tier-A run, confirm the
    // expected 3. temp/ and 4. cleandata/ outputs exist before trusting Tier B.
end

********************************************************************************
* [A] TIER A — raw BPS microdata + GIS  ->  clean analysis panel
*     Needs licensed PODES microdata, USGS ShakeMap rasters, KRB layers, GIS env.
*     Builds podes_mmi_native_b2005.dta AND the id_parent_2005 canonical panel.
********************************************************************************
if `run_tierA' {
    _step   "A.1"  "code/clean_raw/clean_podes_0024.do"                 // raw PODES 2005-2024 -> harmonized panel
    _step   "A.2"  "code/02_build_crosswalk_nb2005.do"                  // chain crosswalk -> chain_crosswalk_to_2005.csv
    _step   "A.3"  "code/03_clean_podes_nb2005.do"                      // clean outcome/covariate panel
    _step   "A.4"  "code/04b_build_peta_nb2005.do"                      // village boundary polygons (baseline map)
    _pystep "A.5a" "$GIS_PYTHON" "code/gis/04a_mmi_spatial_join_native.py"  // ShakeMap MMI raster -> village
    _step   "A.5b" "code/05c_mmi_join_nb2005.do"                        // mean-then-max -> annual village MMI
    _pystep "A.6a" "$GIS_PYTHON" "code/gis/04b_krb_spatial_join_native.py"  // KRB seismic zone -> village
    _step   "A.6b" "code/06c_krb_join_nb2005.do"                        // in_sample (KRB Med/High) flag
    _step   "A.7"  "code/07b_merge_nb2005.do"                           // -> 4. cleandata/podes_mmi_native_b2005.dta
    _pystep "A.8"  "$GIS_PYTHON" "code/gis/10_build_event_assignment.py"    // event-village assignment -> tab_event_audit
    * id_parent_2005 canonical panel (2005 parent boundaries; unit-equivalent):
    _step   "A.9"  "code/12_reanchor2005/12a_collapse_podes_p2005.do"   // collapse to id_parent_2005
    _step   "A.10" "code/12_reanchor2005/12b_merge_mmi_p2005.do"        // merge MMI -> podes_mmi_p2005_b2005.dta
    _step   "A.11" "code/12_reanchor2005/12d_build_firstexp_p2005.do"   // windowed first exposure (p2005)

    * -- A.INT: build Tier-B intermediate inputs (3. temp/*.csv) from the panel +
    *   raw rasters. These feed the robustness/mechanism/event do-files in Tier B.
    *   All read the confidential panel, so they live inside Tier A.
    _pystep "A.11b" "$GIS_PYTHON" "code/gis/07_build_village_centroids.py"         // -> village_centroids_p2005.csv (Conley + spatial placebo)
    _pystep "A.12" "$GIS_PYTHON" "code/gis/06_build_exposure_windowed.py"          // -> exposure_windowed_nb2005.csv (guard input)
    _pystep "A.13" "$GIS_PYTHON" "code/12_reanchor2005/06_build_exposure_windowed_p2005.py" // -> exposure_windowed_p2005.csv
    _pystep "A.14" "$GIS_PYTHON" "code/gis/04a_pga_spatial_join.py"                // PGA raster -> village
    _pystep "A.15" "$GIS_PYTHON" "code/gis/06b_build_pga_windowed.py"              // -> pga_event_raw / pga windowed
    _pystep "A.16" "$GIS_PYTHON" "code/gis/08_acled_event_join.py"                 // -> acled_event_wave_nb2005.csv
    _pystep "A.17" "$GIS_PYTHON" "code/gis/08_snpk_build.py"                       // -> snpk_panel_kab_2005_2014.csv
    _pystep "A.18" "$GIS_PYTHON" "code/gis/08_build_firstexp_loeo_lowint.py"       // -> firstexp_loeo / lowint
    _pystep "A.19" "$GIS_PYTHON" "code/gis/08_build_thresholds.py"                 // -> firstexp_thresholds_nb2005.csv
    _pystep "A.20" "$GIS_PYTHON" "code/gis/08_sutva_spatial.py"                    // -> sutva_spatial_nb2005.csv
    _pystep "A.21" "$GIS_PYTHON" "code/gis/09_build_displacement_rings.py"         // -> displacement_rings_nb2005.csv
    _pystep "A.22" "$GIS_PYTHON" "code/gis/09_build_mech_fresh.py"                 // -> mech_fresh_nb2005.csv
    _pystep "A.23" "$GIS_PYTHON" "code/12_reanchor2005/09_build_mech_fresh_p2005.py" // -> mech_fresh_p2005.csv
    _pystep "A.24" "$GIS_PYTHON" "code/gis/09_build_mech_mobilization.py"          // -> mech_mobilization_nb2005.csv
    _pystep "A.25" "$GIS_PYTHON" "code/gis/09_build_mech_socialcapital.py"         // -> mech_socialcapital_nb2005.csv
    _pystep "A.26" "$GIS_PYTHON" "code/gis/09_build_polarization.py"               // -> polarization_kab.csv
    _pystep "A.27" "$GIS_PYTHON" "code/gis/11_build_spatial_randomization.py"      // -> spatial_placebo_assignments.csv
    _pystep "A.28" "$GIS_PYTHON" "code/gis/12_build_local_control_stacks.py"       // -> local_control_stacks.csv
    _pystep "A.29" "$GIS_PYTHON" "code/gis/13b_event_region_labels.py"             // -> event_region_labels.csv
    _pystep "A.30" "$GIS_PYTHON" "code/gis/13d_timing_audit.py"                    // -> partial_events.csv
    _pystep "A.31" "$GIS_PYTHON" "code/gis/10_maps_timeline_nb2005.py"             // -> maps + cohort timeline figures
}

* -- Guard: required inputs for Tier B ----------------------------------------
foreach f in "4. cleandata/podes_mmi_native_b2005.dta" ///
             "4. cleandata/podes_mmi_p2005_b2005.dta"   ///
             "4. cleandata/mmi_event_raw.csv"           ///
             "3. temp/exposure_windowed_nb2005.csv"     ///
             "3. temp/exposure_windowed_p2005.csv" {
    capture confirm file "`f'"
    if _rc {
        di as error "MISSING Tier-A input: `f'"
        di as error "  Run [A] (set run_tierA=1) or obtain it per README.md / DATA_AVAILABILITY.md."
        error 601
    }
}

********************************************************************************
* [B0] PREREQUISITE + id_parent_2005 core cross-check
********************************************************************************
if `run_prep' {
    _step "B0.1" "code/08_build_firstexp_windowed_nb2005.do"            // g_wave (native)
    * id_parent_2005 canonical core — reproduces the headline to the digit:
    _step "B0.2" "code/12_reanchor2005/12f_csdid_p2005.do"             // CS -0.0117 / drop-G6 -0.0202
    _step "B0.3" "code/12_reanchor2005/12e_battery_p2005.do"           // TWFE -0.0194 / warga -0.0085
}

********************************************************************************
* [B1] MAIN RESULTS  ->  tab_main_windowed, tab_descriptive
********************************************************************************
if `run_main' {
    _step "B1.1" "code/06_analysis_main_windowed_nb2005.do"
    _step "B1.2" "code/11_descriptive_nb2005.do"                       // verified summary stats -> numbers for tab:descriptive (hand-built in paper)
}

********************************************************************************
* [B2] STAGGERED DiD + ESTIMATOR COMPARISON  (SLOW — csdid)
*      -> tab_staggered_windowed, tab_dcdh; tab_estimator_comparison (hand from logs)
********************************************************************************
if `run_stagg' {
    _step "B2.1" "code/08_analysis_csdid_nb2005.do"                     // CS(2021) + event-study fig
    _step "B2.2" "code/08_analysis_sunab_nb2005.do"                     // Sun-Abraham IW
    _step "B2.3" "code/08_dcdh_absorbing_nb2005.do"                     // dCdH (absorbing)
    _step "B2.4" "code/08_robustness_dcdh_dinterval_nb2005.do"          // dCdH (switching) + D_interval
    _step "B2.4b" "code/31_warga_shocklevel_nb2005.do"                  // -> warga_event_specific.dta (Panel C of staggered export)
    _step "B2.5" "code/11_export_staggered_windowed_nb2005.do"          // -> tab_staggered_windowed
    _step "B2.6" "code/11_export_dcdh_table_nb2005.do"                  // -> tab_dcdh
}

********************************************************************************
* [B2b] EVENT-LEVEL INFERENCE  (earthquake as unit of assignment)
*       -> tab_event_inference, tab_local_stacked (hand from logs); fig_event_forest
********************************************************************************
if `run_event' {
    _step "B2b.1" "code/13_stacked_event_nb2005.do"                     // stacked event design
    _step "B2b.2" "code/16_local_stacked_nb2005.do"                     // same-earthquake local -> tab_local_stacked
    _step "B2b.3" "code/22_local_matched_nb2005.do"                     // matched same-quake (never-prior null)
    _step "B2b.4" "code/23_disjoint_controls_nb2005.do"                 // disjoint-control repartition
    _step "B2b.5" "code/20_event_bootstrap_nb2005.do"                   // event-block bootstrap -> tab_event_inference
    _step "B2b.6" "code/21_forest_fig_nb2005.do"                        // -> fig_event_forest
}

********************************************************************************
* [B3] ROBUSTNESS BATTERY
*      -> tab_robust_cluster, tab_robust_alt_outcome, tab_robust_extra_summary,
*         tab_robust_mmi (intensity gradient), tab_robust_acled, tab_loco,
*         tab_pga_robust, tab_snpk  (hand-assembled from logs)
********************************************************************************
if `run_robust' {
    _step "B3.1" "code/08_robust_extra_absorbing_nb2005.do"            // cluster + alt_outcome + extra_summary
    _step "B3.2" "code/12_reanchor2005/M2b_intensity_gradient_p2005.do" // -> tab_robust_mmi (V/VI/VII, id_parent_2005)
    _step "B3.3" "code/08_doseresponse_nb2005.do"                      // alt-threshold TWFE (estimator-comparison dose)
    _step "B3.4" "code/08_bacon_absorbing_nb2005.do"                   // Goodman-Bacon + fig_bacon
    _step "B3.5" "code/08_acled_mobviolence_nb2005.do"                 // ACLED -> tab_robust_acled
    _step "B3.6" "code/08_loco_loeo_nb2005.do"                         // LOCO/LOEO -> tab_loco
    _step "B3.7" "code/diag_g6_nocontrols_nb2005.do"                   // G6 panel for tab_loco Panel B
    _step "B3.8" "code/33_pga_windowed_robust_nb2005.do"              // PGA-derived MMI -> tab_pga_robust
    _step "B3.9" "code/08_snpk_analysis.do"                            // SNPK companion -> tab_snpk
    _step "B3.10" "code/08_dropaceh_g6_nb2005.do"                      // -> tab:dropaceh_g6 (drop-G6/Aceh ATT)
}

********************************************************************************
* [B4] IDENTIFICATION / FALSIFICATION
*      -> tab_balance, tab_region_check, tab_timing_clean, tab_displacement
*         (hand from logs); inline Oster delta, Conley p, RI, SUTVA
********************************************************************************
if `run_ident' {
    _step   "B4.1"  "code/08_oster_absorbing_nb2005.do"                // Oster (2019) delta
    * Conley spatial-HAC via scalable FWL + Python KD-tree (acreg is O(n^2)):
    _step   "B4.2"  "code/08_conley_fwl_export_nb2005.do"              // FWL residualize -> csv
    _pystep "B4.2b" "$GIS_PYTHON" "code/gis/08_conley_kdtree.py"      // Conley SEs 50/100/150km
    _step   "B4.3"  "code/08_permutation_export_nb2005.do"             // export perm input
    _pystep "B4.3b" "$GIS_PYTHON" "code/gis/08_permutation.py"        // randomization inference p<0.0005
    _step   "B4.4"  "code/14_spatial_randomization_nb2005.do"          // spatial placebo (relocations)
    _step   "B4.5"  "code/08_sutva_estimate_nb2005.do"                 // SUTVA / spillover donut
    _step   "B4.6"  "code/09_displacement_rings_nb2005.do"             // -> tab_displacement (spatial rings)
    _step   "B4.7"  "code/08_notyet_only_nb2005.do"                    // never-/not-yet-treated only
    _step   "B4.8"  "code/28_timing_clean_nb2005.do"                   // -> tab_timing_clean
    _step   "B4.9"  "code/30_region_trends_clean_nb2005.do"            // -> tab_region_check
    _step   "B4.10" "code/08_balance_boottest_nb2005.do"              // -> tab_balance + wild bootstrap
    _step   "B4.11" "code/08_covariate_pretrends_nb2005.do"           // -> tab:covtrends (covariate pre-trends)
    _step   "B4.12" "code/08_badcontrol_baseline_nb2005.do"           // -> tab:badcontrol (bad-controls check)
    _step   "B4.13" "code/08_uniform_bands_nb2005.do"                 // -> tab_uniform_bands: sup-t simultaneous CIs on the event study
    _step   "B4.14" "code/34_pretrends_power_nb2005.do"               // -> tab_pretrends_power: Roth (2022) pre-test power, SA and CS
    _step   "B4.15" "code/08_honestdid_cs_nb2005.do"                  // -> tab_honestdid_cs: HonestDiD on the PRIMARY estimator, matched targets
    _step   "B4.16" "code/35_export_cs_eventstudy_for_r_nb2005.do"    // -> cs_es_beta/sigma csv for Roth's R pretrends
    _step   "B4.17" "code/08_slopebalance_nb2005.do"                  // -> tab_slopebalance: growth-slope controls (was an orphan in 1. dofiles/)
    * Roth's reference R implementation (event_plot + event_plot_pretest, df_power):
    *   Rscript "code/35_pretrends_r_cs_nb2005.R"      (run after B4.16)
    * Non-linear hypothesised violations (transitory spike, persistent level, quadratic):
    *   Rscript "code/36_pretrends_nonlinear_r_cs_nb2005.R"   (run after B4.16)
}

********************************************************************************
* [B5] MECHANISMS
*      -> tab_mechanism_crime, tab_mechanism_het, tab_composition_common,
*         tab_composition_shocklevel  (hand from logs)
********************************************************************************
if `run_mech' {
    _step "B5.1" "code/09_mech_fresh_firststage_nb2005.do"             // theft/assault first stage
    _step "B5.2" "code/09_mech_crime_split_nb2005.do"                  // individual vs collective split
    _step "B5.3" "code/11_export_mechanism_windowed_nb2005.do"         // -> tab_mechanism_crime
    _step "B5.4" "code/09_mechanism_het_nb2005.do"                     // -> tab_mechanism_het
    _step "B5.5" "code/15_common_sample_mechanism_nb2005.do"           // -> tab_composition_common
    _step "B5.6" "code/25_composition_shocklevel_nb2005.do"            // -> tab_composition_shocklevel
    _step "B5.7" "code/09_mech_mobilization_nb2005.do"                 // mobilization channel
    _step "B5.8" "code/09_mech_socialcapital_nb2005.do"               // social capital channel
    _step "B5.9" "code/09_mech_polarization_het_nb2005.do"             // polarization heterogeneity
    _step "B5.10" "code/09_het_warga_and_pvsf_nb2005.do"               // -> tab_het_warga, tab_het_pvsf (warga salvage + polarization vs fractionalization)
}

********************************************************************************
* [B6] FIGURES (Stata part)
*      fig_eventstudy_csdid, fig_estimator_comparison, fig_bacon (from B3.4),
*      HonestDiD (Sun-Abraham). HonestDiD publication figs finalized in R.
********************************************************************************
if `run_fig' {
    _step "B6.1" "code/10_eventstudy_estcomp_figs_nb2005.do"           // event study + estimator comparison figs
    _step "B6.2" "code/08_honestdid_sa_nb2005.do"                      // HonestDiD (Sun-Abraham; the version in the paper)
    _step "B6.3" "code/08_export_dcdh_for_r_nb2005.do"                 // -> dcdh_betahat/sigma csv for the HonestDiD R figures
    * NOTE: 08_honestdid_dcdh_nb2005.do is intentionally NOT called — it errors
    *   (r199, malformed /// continuation) and feeds no displayed exhibit; the
    *   paper's HonestDiD table uses the Sun-Abraham run above.
    * HonestDiD publication figures: Rscript "code/08_honestdid_r_dcdh_nb2005.R"
    * Maps (fig_map_sample, fig_map_treated) and fig_timeline_cohorts are Tier-A
    *   GIS assets (see REPLICATION.md); not regenerated here.
}

di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  DONE  $S_DATE $S_TIME"
di as text "Tables -> 5. output/tables/   Figures -> 5. output/figures/   Logs -> 2. log/"
di as text "Reconcile numbers into 6. paper/tables/*.tex per REPLICATION.md (hand-polished)."
di as text _dup(78) "="
capture log close
