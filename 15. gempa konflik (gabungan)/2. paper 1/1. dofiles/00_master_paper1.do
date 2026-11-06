********************************************************************************
* 00_master_paper1.do
* Paper 1 master (chain a3): the single entry point for rerunning the pipeline,
* from raw PODES data to estimation. Do-files run in Stata; Python scripts are
* called through the shell with ~/gis-env.
*
* Usage (from Stata):
*   do "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles/00_master_paper1.do"        // stages 2-5
*   do ".../00_master_paper1.do" 5 5                                                      // estimation only
*   do ".../00_master_paper1.do" 4 5                                                      // panel + estimation
*   The two arguments are the first and last stage to run (defaults 2 and 5).
*
* Stages: 1 PODES cleaning + data shared with Papers 3-5 (~2 hr; the a3 chain does not need it;
*           Kaltara recode bug fixed 2026-10-03; native MMI/KRB joins run the 2005 baseline only)
*         2 crosswalk a3 (~20 min)  3 exposure/KRB on polygons (~30 min)  4 panel + night lights  5 estimation (~1.5 hr)
* Requires: BILLY drive mounted (00. rawdata), ~/gis-env, Stata packages csdid/reghdfe/
*           eventstudyinteract/did_imputation/boottest.
* Folder rule: 3. temp may be deleted at any time; everything later stages need
*           is in 4. cleandata (see 00_BACA_DULU.md).
* Output: 2. log/00_master_paper1.log (step summary); per-script logs in 2. log/
*         (Python stdout goes to 2. log/<script>_stdout.log). The master stops at the first failure.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
set linesize 255                                     // no wrapping when run from a narrow Results window
capture log close master
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/00_master_paper1.log", replace text name(master)

args dari sampai
if "`dari'"   == "" local dari   2
if "`sampai'" == "" local sampai 5
local HOMEDIR : env HOME
local PY "`HOMEDIR'/gis-env/bin/python3"
local ROOT "/Users/billytulungen/PhD Project/2. paper 1"

capture mkdir "3. temp"                          // 3. temp is disposable; rebuild it from scratch if it was deleted
capture mkdir "3. temp/trace2005"
capture confirm file "00. rawdata/PODES/PODES 2005/podes05.dta"
if _rc {
    di as error "BILLY drive not mounted (00. rawdata). Stopping."
    log close master
    exit 601
}

* ---- Step list: stage | type | script -----------------------------------------------
local n 0
local ++n
local s`n' "1|do|1. dofiles/auxiliary/build_chain_crosswalk.do"      // -> 3. temp/chain_crosswalk_to_2003.csv, read by clean_podes
local ++n
local s`n' "1|do|1. dofiles/clean_raw/clean_podes_0024.do"
local ++n
local s`n' "1|do|1. dofiles/auxiliary/build_chain_crosswalk_2005.do"
local ++n
local s`n' "1|py|1. dofiles/gis/04a_mmi_spatial_join_native.py|2005"   // 2005 baseline only (read by Paper 4)
local ++n
local s`n' "1|py|1. dofiles/gis/04b_krb_spatial_join_native.py|2005"
* 2. Crosswalk a3 (PODES 2005 survey villages -> all waves)
local ++n
local s`n' "2|do|1. dofiles/a3_1_crosswalk/00_legacy_chain_2000.do"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/10_names_by_wave.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/30_trace2005_assign.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/30b_audit_rantai_a3.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/33_export_a3.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/31_poly2014_match.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/32_unit_polygons.py"
local ++n
local s`n' "2|py|1. dofiles/a3_1_crosswalk/32b_peta_satuan_a3.py"
* 3. Exposure and KRB on unit polygons, polygon panel status, province validation, orphan parents
local ++n
local s`n' "3|py|1. dofiles/a3_2_paparan/04a_mmi_unitpoly_a3.py"
local ++n
local s`n' "3|py|1. dofiles/a3_2_paparan/04b_krb_unitpoly_a3.py"
local ++n
local s`n' "3|py|1. dofiles/a3_2_paparan/05_panel_poligon_status_a3.py"
local ++n
local s`n' "3|py|1. dofiles/a3_2_paparan/06_satuan_salah_prov_a3.py"
local ++n
local s`n' "3|py|1. dofiles/a3_1_crosswalk/34_orphan_parents.py"
* 4. Panel
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/01_raw_outcomes.py"
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/02_build_panel.py"
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/03_raw_mech_cov.py"
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/03b_raw_cov_tv_a3.py"           // covariates per wave for 53b
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/21_ghsl_smod_unit_a3.py"         // GHS-SMOD per unit (BILLY drive)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/22_raw_covid_casualty_a3.py"      // PODES COVID outbreak 2021/24, fight casualties 2014-24
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/23_conflict_validation_a3.py"      // ACLED unit-year, SNPK kecamatan-year
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/24_meta_mobility_unit_a3.py"       // Meta district mobility Jun 2020-May 2021 (BILLY drive)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/24_acled_unit_month_a3.py"         // ACLED x ShakeMap unit-month 2015m1-2025m10 (quake first, then conflict)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/25_episode_window_a3.py"           // DESAIN v2: episodes, MMI classes, recall-window codes, stacked panel
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/04_build_panel_sample_rules.py"
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/05_viirs_unit_year_a3.py"          // annual VIIRS per unit (BILLY drive)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/06_blackmarble_events_a3.py"       // monthly Black Marble, Lombok/Palu/Cianjur
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/07_openbuildings_unit_year_a3.py"  // building stock 2016-2023 (rasters from gis/07a, run outside the master)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/08_raster_unit_year_a3.py"         // long night lights, NDVI, WorldPop 2000-2025
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/09_raw_mech_extra_a3.py"          // all PODES mechanism candidates (00. input/mechspec_extra_a3.csv)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/10_bnpb_kab_year.py"               // BNPB district-year impact (files from gis/07b, run outside the master)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/11_copernicus_damage_unit_a3.py"   // Copernicus EMS grading (files from gis/07c)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/12_bnpb_kab2005.py"                // BNPB mapped to 2005 districts, per-capita rates
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/13_unit_neighbors_a3.py"           // neighbouring units (touching, within 5 km)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/14_blackmarble_unit_month_a3.py"   // Black Marble monthly for every panel unit (BILLY drive)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/15_neighbor_exposure_a3.py"        // first strong shaking among neighbours
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/16_diversity_unit_a3.py"           // PODES 2005 ethnic/religious divisions per unit
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/17_fight_cause_a3.py"              // reported cause of inter-village and resident-group fights
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/18_pilkada_schedule.py"           // district-head election dates 2005-2024
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/19_mech_alt_a3.py"               // election window, shared fate, inter-village cooperation
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/20_district_panel_a3.py"         // district-year panel: INDO-DAPOER, SIKD, DJPK, exposure
* 5. Estimation (district clusters)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/50_poly_a3_estimates.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/51_poly_a3_cs_dropcohort.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/52_poly_a3_proposal_checks.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/53_poly_a3_mech_cov.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/53b_poly_a3_cov_tv.do"           // CS covariates at g-1
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/72_poly_a3_sat_cs.do"            // CS for VIIRS + Open Buildings (+ SMOD)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/72b_poly_a3_smod.do"             // GHS-SMOD TWFE + CS
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/73_poly_a3_ntl_dcdh.do"          // dCdH night lights (~3 h)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/74_poly_a3_es_battery.do"        // event coefs, evacuation + farm road
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/75_mech_eventstudy_figs.do"      // event-study figure per mechanism
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/76_poly_a3_covid_casualty.do"     // COVID threat (2021 wave), fight intensity
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/77_conflict_validation.do"        // ACLED and SNPK validation
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/78_poly_a3_covid_mobility.do"     // COVID threat with district mobility
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/79_poly_a3_no2021cohort.do"       // main estimates without the 2021 cohort
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/81_poly_a3_mech_dose_no2021.do"  // mechanisms without the 2021 cohort; income-dose test
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/78_acled_unit_month_es.do"        // ACLED unit-month DiD/event study after MMI>=VI
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/78b_acled_first_exposure.do"      // ACLED unit-month, first-ever exposure sample (+ yearly check)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/79_stack_per_event.do"            // DESAIN v2: per-episode stacked DiD, forest, IM test, pooled
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/79b_stack_kfix_check.do"          // 79 corrected: straddle k index, desa pre-period, interacted lincom
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/54_poly_a3_sample_rule.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/55_poly_a3_viirs.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/56_poly_a3_blackmarble.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/57_poly_a3_openbuildings.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/58_poly_a3_mech_satellite.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/59_poly_a3_robust_construction.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/60_poly_a3_mech_extra.do"           // TWFE screen of all candidates (single run)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/61_poly_a3_mech_cs.do"              // Callaway-Sant'Anna for the mechanisms that pass
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/62_poly_a3_damage_het.do"           // effect by district damage (BNPB)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/63_poly_a3_contact_het.do"          // effect by pre-quake connectivity
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/64_poly_a3_bm_exposure.do"          // monthly lights on the main MMI exposure
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/65_poly_a3_mechanism_tests.do"      // opponent composition, neighbour spillover, heterogeneity
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/66_poly_a3_division_het.do"         // robustness: effect by ethnic division
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/67_poly_a3_kec_division.do"         // between-village ethnic division within subdistricts
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/68_poly_a3_fight_cause.do"          // which causes of fights fall after shaking
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/69_poly_a3_mech_alt.do"             // electoral cycle, shared fate, cooperation
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/70_district_reconstruction.do"     // reconstruction and aid channels, district-year
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/71_poly_a3_groups_events.do"        // organised groups, intensity, event by event, leave one out
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/72_poly_a3_dcdh.do"                 // dCdH: repeated (non-absorbing) shaking, pre-specified


* ---- PAP v3 chain (JDE manuscript, 2026-10-19) -----------------------------------------
* Run outside the master: gis/07g_chirps_monthly_cog.py and gis/07h_pink_sheet_download.py (downloads),
* and a3_4_analisis/82a_freeze_pap_v3.do (writes the PAP v3 freeze file once; never rerun).
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/09b_raw_rainfed_a3.py"                            // PAP v3: rain-fed share of 2005 cropland
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/09c_commodity2005_unit_a3.py"                     // PAP v3: PODES 2005 leading commodity
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/25b_episode_stack_v3_a3.py"                       // PAP v3: stacked design v3 (main stacks)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/25b_episode_stack_v3_a3.py|aceh"                  // PAP v3: Aceh stacks (2008 baseline)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/26_chirps_unit_month_a3.py"                       // CHIRPS unit-month (rasters from gis/07g, run outside the master)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/27_rain_shock_wave_a3.py"                         // wet-season rainfall z in the recall window
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/27b_price_shock_wave_a3.py"                       // export-crop price shock (Pink Sheet from gis/07h, run outside the master)
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/28_placebo_footprints_v3.py"                      // PAP v3: 1,000 placebo footprints
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/29_district_agri_rain_a3.py"                      // district agricultural GDP and rainfall
local ++n
local s`n' "4|py|1. dofiles/a3_3_panel/90_acled_stack_v3_a3.py"                          // EXPLORATORY: ACLED on the v3 stacks + placebo; ACLED in PODES windows
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/82_stack_v3_primary.do"                        // PAP v3 H1 (needs the freeze file from 82a, which is run once outside the master)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/83_stack_v3_placebo_check.do"                  // fast placebo estimator vs reghdfe
local ++n
local s`n' "5|py|1. dofiles/a3_4_analisis/84a_rain_mde_sim.py"                           // pre-freeze rainfall MDE (placebo seasons)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/84b_rain_mde_check.do"
local ++n
local s`n' "5|py|1. dofiles/a3_4_analisis/84c_price_mde_sim.py"                          // pre-freeze price MDE (placebo price paths)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/84d_price_mde_check.do"
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/84_rain_positive_control.do"                   // PAP v3 H2 positive controls, H3/H4 rain
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/85_stack_v3_robust.do"                         // PAP v3 robustness, Aceh
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/86_stack_v3_firststage.do"                     // PAP v3 H3/H4 earthquake
local ++n
local s`n' "5|py|1. dofiles/a3_4_analisis/88_ri_pretrend_exploratory.py"                 // EXPLORATORY: placebo pre-trend tests
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/87_paper_exhibits_v3.do"                       // JDE manuscript tables and figures
local ++n
local s`n' "5|py|1. dofiles/a3_4_analisis/89_map_footprints_v3.py"                       // map of the eleven episodes
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/90b_acled_stack_v3.do"                         // EXPLORATORY: ACLED estimates on the v3 stacks
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/91_honestdid_v3.do"                            // EXPLORATORY: HonestDiD sensitivity (uses mata; stata-mcp blocks it, run in Stata or mcp-stata)
local ++n
local s`n' "5|do|1. dofiles/a3_4_analisis/92_measure_validation.do"                      // EXPLORATORY: PODES brawls vs ACLED and SNPK

* ---- Run -----------------------------------------------------------------------------
di as text _n "==== Paper 1 master: stages `dari'-`sampai'  started $S_DATE $S_TIME ===="
forvalues i = 1/`n' {
    gettoken t     rest : s`i', parse("|")
    gettoken bar   rest : rest, parse("|")
    gettoken kind  rest : rest, parse("|")
    gettoken bar   rest : rest, parse("|")
    gettoken path  rest : rest, parse("|")
    gettoken bar   pyarg : rest, parse("|")          // optional 4th field: arguments for a Python step
    if `t' < `dari' | `t' > `sampai' continue

    di as text _n "---- [stage `t'] `path'  ($S_TIME)"
    if "`kind'" == "do" {
        clear                                        // child do-files call unicode encoding set, which needs empty memory (r(4))
        log off master                               // child output goes to its own log only
        capture noisily do "`path'"
        local rc = _rc
        set linesize 255                             // child do-files may narrow it
        log on master
        quietly cd "`ROOT'"                          // child do-files may change directory
        local dbase = subinstr("`path'", ".do", "", .)
        local dbase = substr("`dbase'", strrpos("`dbase'", "/") + 1, .)
        if `rc' {
            di as error "FAILED: `path' (r(`rc')). Master stopped; see 2. log/`dbase'*.log."
            log close master
            exit `rc'
        }
        di as text "     done; log in 2. log/`dbase'*.log"
    }
    else {
        local base = subinstr("`path'", ".py", "", .)
        local base = substr("`base'", strrpos("`base'", "/") + 1, .)
        local plog "2. log/`base'_stdout.log"
        capture erase "3. temp/_master_py_gagal"
        * PYTHONHASHSEED=0: crosswalk assignment depends on set ordering (the a3 scripts also force it themselves)
        shell cd '`ROOT'' && PYTHONHASHSEED=0 '`PY'' -W ignore '`path'' `pyarg' > '`plog'' 2>&1 || touch '3. temp/_master_py_gagal'
        capture confirm file "3. temp/_master_py_gagal"
        if !_rc {
            erase "3. temp/_master_py_gagal"
            di as error "FAILED: `path'. Master stopped; see `plog'."
            log close master
            exit 498
        }
        di as text "     done; output in `plog'"
    }
}
di as text _n "==== done: stages `dari'-`sampai'  $S_DATE $S_TIME ===="
log close master
