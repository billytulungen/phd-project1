********************************************************************************
* diag_block0_step1_check.do
* Step-1 checkpoint. The balance-filter fix (mi(pop) -> mi(pop) & year<=2011)
* MUST be a no-op right now, because collapse (sum) still fabricates pop=0, so
* mi(pop) is already false everywhere. .dta headers carry a timestamp, so a byte
* hash cannot prove this; compare CONTENT instead.
* Output: 2. log/diag_block0_step1_check.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_step1_check.log", replace text

local BK "/private/tmp/claude-501/-Users-billytulungen-PhD-Project/dbba3114-6125-47c2-9a0e-0899c325d594/scratchpad/block0_baseline"

di as text "==== Step-1 no-op check — $S_DATE $S_TIME ===="

foreach f in podes_panel_p2005_harmonized podes_panel_p2005_unbalanced {
    di as text _newline "-- `f' --"
    use "4. cleandata/`f'.dta", clear
    quietly count
    di as text "  NEW N = " r(N)
    quietly datasignature
    local newsig = r(datasignature)
    di as text "  NEW datasignature = `newsig'"

    use "`BK'/`f'.dta", clear
    quietly count
    di as text "  OLD N = " r(N)
    quietly datasignature
    local oldsig = r(datasignature)
    di as text "  OLD datasignature = `oldsig'"

    if "`newsig'" == "`oldsig'" {
        di as result "  >>> IDENTICAL CONTENT (filter fix confirmed a no-op)"
    }
    else {
        di as error  "  >>> CONTENT DIFFERS — investigate before proceeding"
    }
}

di as text _newline "==== diag_block0_step1_check.do DONE $S_DATE $S_TIME ===="
log close
