********************************************************************************
* diag_block0_vintage.do
* Settle the "vintage" alarm honestly.
*
* The alarm: `firstexp_windowed_p2005.dta` is dated 12 Jul while the panel was
* rebuilt 17 Jul, so B0 (the headline anchor) supposedly merges two vintages. I
* repeated that alarm to the author. But 12d_build_firstexp_p2005.do reads ONLY
* `3. temp/mmi_event_native_b2005.csv` (also 12 Jul) -- no panel, no PODES controls,
* no village universe from the panel. The cohort is a pure function of MMI events,
* which the data-layer fix never touched.
*
* TEST: re-run 12d and compare the fresh cohort to the 12-Jul one by datasignature.
* If identical, the alarm was FALSE and no rebuild cascade is needed.
* Output: 2. log/diag_block0_vintage.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_vintage.log", replace text

local BK "/private/tmp/claude-501/-Users-billytulungen-PhD-Project/dbba3114-6125-47c2-9a0e-0899c325d594/scratchpad"

di as text "==== vintage test: is the 12-Jul cohort actually stale? — $S_DATE $S_TIME ===="

di as text _newline "-- freshly rebuilt firstexp_windowed_p2005 (12d just re-ran) --"
use "3. temp/firstexp_windowed_p2005.dta", clear
quietly count
di as text "  NEW N = " r(N)
quietly datasignature
local newsig = r(datasignature)
di as text "  NEW datasignature = `newsig'"

di as text _newline "-- the 12-Jul cohort --"
use "`BK'/firstexp_windowed_p2005_JUL12.dta", clear
quietly count
di as text "  OLD N = " r(N)
quietly datasignature
local oldsig = r(datasignature)
di as text "  OLD datasignature = `oldsig'"

di as text ""
if "`newsig'" == "`oldsig'" {
    di as result "  >>> IDENTICAL. The cohort is a pure function of MMI events, which the"
    di as result "  >>> data-layer fix never touched. The vintage alarm was FALSE: no"
    di as result "  >>> firstexp/exposure rebuild cascade is required."
}
else {
    di as error  "  >>> DIFFERS. The cohort DID move; every B0/B2 number is affected and"
    di as error  "  >>> M1 must be re-run to propagate it. Investigate before proceeding."
}

********************************************************************************
* Same question for the panel-vs-cohort key universe: do the 2 dropped villages
* leave orphan cohort rows that could silently enter a merge?
********************************************************************************
di as text _newline "==================== key-universe check ===================="
use "3. temp/firstexp_windowed_p2005.dta", clear
rename id_parent_2005 id_parent_2003
tempfile coh
save `coh'

use id_parent_2003 in_sample using "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
quietly levelsof id_parent_2003, local(dummy)
duplicates drop id_parent_2003, force
merge 1:1 id_parent_2003 using `coh'
di as text "  _merge==1 (panel village, no cohort row  = never-treated): "
quietly count if _merge == 1
di as text "     " r(N)
di as text "  _merge==2 (cohort row, village NOT in panel = orphan):"
quietly count if _merge == 2
di as text "     " r(N)
di as text "  _merge==3 (matched):"
quietly count if _merge == 3
di as text "     " r(N)
di as text "  --> orphans are harmless: analysis merges use keep(master match)."

di as text _newline "==== diag_block0_vintage.do DONE $S_DATE $S_TIME ===="
log close
