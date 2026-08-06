version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close b62

********************************************************************************
* 00_master_B62_only_20260806.do
* HonestDiD + pre-trend power, run after B2 completed on 2026-08-06.
* Steps and order copied from 00_master_paper1_nb2005.do lines 376-384.
*
* LONG2 CAVEAT -- read before using any output of B6.2b or B6.2c.
* The author-approved csdid `long2` migration (started 2026-07-25) lists B2.1,
* B2.5 and B6.1 as Stage 1, "the three do-files producing the paper's primary
* pre-trend evidence". Stage 1 never landed: 08_analysis_csdid_nb2005.do still
* has zero mentions of long2, and so do the two files below that run their own
* csdid. On 2026-07-26 the same joint Wald test gave p=0.216 (composite) WITH
* long2 versus p=0.007 without; today's non-long2 run gives p=0.000.
*
*   B6.2   08_honestdid_sa_nb2005.do   Sun-Abraham. No csdid anywhere in it, so
*                                      the long2 issue does NOT apply. This is
*                                      also the version the paper uses.
*   B6.2b  34_pretrends_power_nb2005.do   runs `csdid $ctrl_base` itself, no long2
*   B6.2c  35_honestdid_csdid_nb2005.do   runs `csdid $ctrl_base` itself, no long2
*
* Treat B6.2b and B6.2c output as provisional until Stage 1 of the migration is
* applied and they are re-run. B6.2 stands on its own.
*
* 08_honestdid_dcdh_nb2005.do is deliberately not included: the canonical master
* documents at line 391 that it is intentionally not called because it errors.
********************************************************************************

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"
capture mkdir "2. log"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_B62_only_20260806_`ts'.log", replace text name(b62)
di as text _newline(2) _dup(78) "="
di as text "B6.2 block  START  $S_DATE $S_TIME"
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

_step "B6.2"  "1. dofiles/08_honestdid_sa_nb2005.do"      // Sun-Abraham HonestDiD -- long2-independent
_step "B6.2b" "1. dofiles/34_pretrends_power_nb2005.do"   // pre-trend power -- own csdid, NO long2
_step "B6.2c" "1. dofiles/35_honestdid_csdid_nb2005.do"   // HonestDiD on CS -- own csdid, NO long2

di as text _newline(2) _dup(78) "="
di as text "B6.2 block COMPLETE  $S_DATE $S_TIME"
di as text _dup(78) "="
if $N_FAILED == 0  di as result "All steps OK. FAILED = (none)"
else               di as error  "$N_FAILED step(s) FAILED: $FAILED"

capture log close b62
