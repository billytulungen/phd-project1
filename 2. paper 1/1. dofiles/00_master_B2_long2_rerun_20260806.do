version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close l2

********************************************************************************
* 00_master_B2_long2_rerun_20260806.do
* Re-run B2.1 and B2.5 after adding `long2` to their csdid calls.
*
* WHAT CHANGED AND WHY
* The csdid `long2` migration was approved 2026-07-25 and its Stage 1 named
* exactly three files as "the three do-files producing the paper's primary
* pre-trend evidence": B2.1 08_analysis_csdid, B2.5 11_export_staggered_windowed,
* B6.1 10_eventstudy_estcomp_figs. Stage 1 never landed. Before 2026-08-06 no live
* do-file in this repo used long2 at all -- the only occurrence was in
* _archive/verification/verif_C_csdid_postfix.do, which documents the reason at
* lines 9-10: without long2, csdid uses short gaps and reports a non-zero t-1, so
* `estat pretrend` tests the wrong quantity.
*
* This matters for the headline claim, not just for tidiness. On the same panel:
*   joint Wald composite, no long2 : chi2(9)=22.9  p=0.007  (rejects)
*   joint Wald composite, long2    : chi2(9)=11.95 p=0.216  (does not reject)
* and today's non-long2 run on the rebuilt panel gave chi2(10)=42.6, p=0.000.
*
* `notyet` was deliberately KEPT in both calls. The task was to add long2, not to
* change the control group; changing two things at once would make the before/after
* uninterpretable.
*
* B6.1 is the third Stage-1 file and is NOT included here -- it was not part of
* the instruction, and it belongs to section B6.
*
* B2.5 additionally needs 3. temp/stacked_event_specific.dta, which B2b.1 writes.
* The canonical master orders B2.5 (line 204) BEFORE B2b.1 (line 222), so on a
* clean slate B2.5 fails r(601). It was run manually at 15:04 today; the file is
* in place, so B2.5 can run here.
********************************************************************************

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_B2_long2_rerun_20260806_`ts'.log", replace text name(l2)
di as text _newline(2) _dup(78) "="
di as text "B2 long2 re-run  START  $S_DATE $S_TIME"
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

* Guard: B2.5's cross-step input, per the ordering note above.
capture confirm file "3. temp/stacked_event_specific.dta"
if _rc {
    di as error "MISSING 3. temp/stacked_event_specific.dta -- run B2b.1"
    di as error "  (1. dofiles/13_stacked_event_nb2005.do) first, then re-run this."
}

_step "B2.1" "1. dofiles/08_analysis_csdid_nb2005.do"
_step "B2.5" "1. dofiles/11_export_staggered_windowed_nb2005.do"

di as text _newline(2) _dup(78) "="
di as text "B2 long2 re-run COMPLETE  $S_DATE $S_TIME"
di as text _dup(78) "="
if $N_FAILED == 0  di as result "All steps OK. FAILED = (none)"
else               di as error  "$N_FAILED step(s) FAILED: $FAILED"

capture log close l2
