version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close qfix

********************************************************************************
* 00_master_quakefix_chain_20260806.do
* Rebuild everything downstream of the 1990s ShakeMap fix.
*
* WHAT CHANGED UPSTREAM
* 04a_mmi_spatial_join_native.py:find_event_folder computed the on-disk bucket as
* f"{(year//10)*10}an", giving "1990an" for a 1992 event. download_shakemap.py
* files everything before 2010 under "2000an", so the lookup missed and every
* 1990s earthquake was recorded as having no raster. 430 rasters sat unused.
* Fixed 2026-08-06; A.5a re-run took 34.8 min and the event file grew from
* 2,068,048 to 2,485,684 rows. Events reaching MMI>=VI at one or more villages
* went from 168 to 203, of which 35 are from the 1990s -- including Flores 1992
* (M7.8), Biak 1996 (M8.1), Palu 1996 (M7.9), Gorontalo 1990 (M7.8).
*
* WHY THE WHOLE CHAIN HAS TO RE-RUN
* Those 35 events change g_wave, so they change who is treated, when, and who is
* a legitimate not-yet-treated control. Villages struck in the 1990s previously
* sat in the control pool; under the absorbing definition they belong in cohort
* 2005, where they carry no pre-period and drop out of identification. Every
* coefficient produced earlier today is therefore superseded.
*
* PRIOR VINTAGES, both kept:
*   4. cleandata/_baseline_20260806/            pre-rebuild (27 Jul / 4 Aug)
*   4. cleandata/_vintage2_20260806_prequakefix/ post-rebuild, pre-quake-fix
*   manifests: quality_reports/2026-08-06_{baseline,vintage2}_manifest.csv
*
* ORDER. Follows the canonical master's dependency order, with two deviations
* already established today:
*   - B2b.1 (13_stacked_event) runs BEFORE B2.5, because B2.5 reads
*     stacked_event_specific.dta at line 105 while the canonical master orders
*     B2.5 at line 204 and B2b.1 at line 222 -- a forward dependency that only
*     shows up from a clean slate.
*   - csdid calls in B2.1/B2.5 now carry long2 (added today, Stage 1 of the
*     approved migration).
********************************************************************************

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_quakefix_chain_20260806_`ts'.log", replace text name(qfix)
di as text _newline(2) _dup(78) "="
di as text "QUAKE-FIX CHAIN  START  $S_DATE $S_TIME"
di as text _dup(78) "="

global FAILED   ""
global N_FAILED = 0

capture program drop _step
program define _step
    args tag file
    di as text _newline _dup(78) "-"
    di as text "[`tag'] do `file'   ($S_TIME)"
    di as text _dup(78) "-"
    clear
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] FAILED rc=" _rc "  (`file')"
        global FAILED "$FAILED `tag'(rc=`_rc')"
        global N_FAILED = $N_FAILED + 1
    }
    else {
        di as text "[`tag'] OK   ($S_TIME)"
    }
end

* -- A: exposure -> cohort -> canonical panel ---------------------------------
_step "A.5b"  "1. dofiles/05c_mmi_join_nb2005.do"                          // annual village MMI
_step "A.11"  "1. dofiles/12_reanchor2005/12d_build_firstexp_p2005.do"     // g_wave: the 35 new events land here
_step "A.10"  "1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do"          // -> podes_mmi_p2005_b2005.dta

* -- B0: drop-in inputs + analysis panel --------------------------------------
_step "B0.0"  "1. dofiles/12_reanchor2005/M1_dropin_2005_inputs.do"
_step "B0.0b" "1. dofiles/00b_build_analysis_panel_nb2005.do"

* -- B1: main results ---------------------------------------------------------
_step "B1.1"  "1. dofiles/06_analysis_main_windowed_nb2005.do"

* -- B2: staggered. B2b.1 hoisted ahead of B2.5, see header --------------------
_step "B2.1"  "1. dofiles/08_analysis_csdid_nb2005.do"
_step "B2.2"  "1. dofiles/08_analysis_sunab_nb2005.do"
_step "B2.3"  "1. dofiles/08_dcdh_absorbing_nb2005.do"
_step "B2.4"  "1. dofiles/08_robustness_dcdh_dinterval_nb2005.do"
_step "B2.4c" "1. dofiles/31_warga_shocklevel_nb2005.do"
_step "B2b.1" "1. dofiles/13_stacked_event_nb2005.do"                      // writes stacked_event_specific.dta
_step "B2.5"  "1. dofiles/11_export_staggered_windowed_nb2005.do"          // reads it
_step "B2.6"  "1. dofiles/11_export_dcdh_table_nb2005.do"
_step "B2.6c" "1. dofiles/08_export_dcdh_for_r_nb2005.do"
_step "B2.6d" "1. dofiles/11_export_estimator_comparison_nb2005.do"

* -- B6.2: sensitivity to violations of parallel trends -----------------------
_step "B6.2"  "1. dofiles/08_honestdid_sa_nb2005.do"
_step "B6.2b" "1. dofiles/34_pretrends_power_nb2005.do"
_step "B6.2c" "1. dofiles/35_honestdid_csdid_nb2005.do"

di as text _newline(2) _dup(78) "="
di as text "QUAKE-FIX CHAIN COMPLETE  $S_DATE $S_TIME"
di as text _dup(78) "="
if $N_FAILED == 0  di as result "All steps OK. FAILED = (none)"
else               di as error  "$N_FAILED step(s) FAILED: $FAILED"

* Filenames read off the writing code, not guessed (a earlier check invented a
* _nb2005 suffix that 11_export_estimator_comparison does not use and reported a
* table MISSING that had in fact been written).
foreach f in "5. output/tables/tab_main_windowed_nb2005.tex"      ///
             "5. output/tables/tab_staggered_windowed_nb2005.tex" ///
             "5. output/tables/tab_dcdh_nb2005.tex"               ///
             "5. output/tables/tab_estimator_comparison.tex" {
    capture confirm file "`f'"
    if _rc  di as error  "  MISSING : `f'"
    else    di as text   "  present : `f'"
}

capture log close qfix
