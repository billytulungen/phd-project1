version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close b2

********************************************************************************
* 00_master_B2_only_20260806.do
* Section [B2] alone: staggered DiD + estimator comparison.
*
* Step list and order copied verbatim from 00_master_paper1_nb2005.do lines
* 196-220 (the `if run_stagg' block). The canonical master is not modified.
* Run after B0.0, B0.0b and B1.1, which completed clean on 2026-08-06.
*
* SLOW: csdid dominates. The canonical master's own header calls this section
* slow and puts several steps at 5-20 minutes each; the total is not stated
* anywhere and is therefore left unpredicted here rather than guessed.
*
* B2.4 writes 3. temp/D_interval_nb2005_temp.dta, which B2.6d consumes -- the
* dependency the canonical master documents inline at B2.6d. Keep the order.
********************************************************************************

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"
capture mkdir "2. log"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_B2_only_20260806_`ts'.log", replace text name(b2)
di as text _newline(2) _dup(78) "="
di as text "00_master_B2_only_20260806.do  START  $S_DATE $S_TIME"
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

_step "B2.1"  "1. dofiles/08_analysis_csdid_nb2005.do"                // CS(2021) + event-study fig
_step "B2.2"  "1. dofiles/08_analysis_sunab_nb2005.do"                // Sun-Abraham IW
_step "B2.3"  "1. dofiles/08_dcdh_absorbing_nb2005.do"                // dCdH (absorbing)
_step "B2.4"  "1. dofiles/08_robustness_dcdh_dinterval_nb2005.do"     // dCdH (switching) -> D_interval
_step "B2.4c" "1. dofiles/31_warga_shocklevel_nb2005.do"              // -> warga_event_specific
_step "B2.5"  "1. dofiles/11_export_staggered_windowed_nb2005.do"     // -> tab_staggered_windowed
_step "B2.6"  "1. dofiles/11_export_dcdh_table_nb2005.do"             // -> tab_dcdh
_step "B2.6c" "1. dofiles/08_export_dcdh_for_r_nb2005.do"             // -> dcdh_betahat/sigma for the R HonestDiD figure
_step "B2.6d" "1. dofiles/11_export_estimator_comparison_nb2005.do"   // -> tab_estimator_comparison

di as text _newline(2) _dup(78) "="
di as text "B2 COMPLETE  $S_DATE $S_TIME"
di as text _dup(78) "="
if $N_FAILED == 0 {
    di as result "All steps OK. FAILED = (none)"
}
else {
    di as error "$N_FAILED step(s) FAILED: $FAILED"
}

* Filenames read off the writing code, not guessed. The first version of this
* block looked for tab_estimator_comparison_NB2005.tex and reported it MISSING
* on a run where B2.6d had in fact written it: that step writes
* tab_estimator_comparison.tex with no suffix
* (11_export_estimator_comparison_nb2005.do:420), unlike its siblings. A check
* that invents filenames manufactures failures, which is worse than no check.
foreach f in "5. output/tables/tab_staggered_windowed_nb2005.tex" ///
             "5. output/tables/tab_dcdh_nb2005.tex"               ///
             "5. output/tables/tab_estimator_comparison.tex" {
    capture confirm file "`f'"
    if _rc  di as error  "  MISSING : `f'"
    else    di as text   "  present : `f'"
}

capture log close b2
