********************************************************************************
* diag_f4f6_scope_check_nb2005.do
* Closes the standing open item "clean_podes F4/F6 edits not exercised by a re-run".
*
* Created 2026-07-20. Rather than re-run clean_podes_0024.do (which regenerates the
* foundational panel and would put the whole reconciled numeric layer at risk for a
* change that is argued to be inert), this file tests the SCOPE CLAIM directly on the
* panel the paper actually uses:
*   F6 adds pusk_avail to the _2002 rename lists -> touches ONLY the 2003 wave.
*      If the nb2005 panel holds no 2002/2003 observations, F6 cannot move any paper number.
*   F4 removes `capture` from four 2024 variables -> `capture` only changes behaviour when
*      the wrapped command ERRORS. If those variables are fully populated at wave 2024,
*      the commands plainly succeeded and removing capture cannot change any output.
*
* Output: 2. log/diag_f4f6_scope_check.log
* Not registered in 00_master: this is a one-off invariant check, not a pipeline producer.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_f4f6_scope_check.log", replace text

di as text "==== F4/F6 scope check (no clean_podes re-run) — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text ""
di as text "---- F6 SCOPE: does the nb2005 panel contain the 2002/2003 wave at all? ----"
tab year_podes, missing
count if inlist(year_podes, 2002, 2003)
di as text "  obs in wave 2002/2003 (the ONLY wave F6's pusk_avail rename touches) = " r(N)

di as text ""
di as text "---- F4 SCOPE: are the de-captured 2024 vars fully populated? ----"
di as text "(capture only alters behaviour if the command ERRORS; if these are present"
di as text " and populated at wave 2024, removing capture cannot change any output.)"
foreach v in internet mblphn police dist_district_cap {
    capture confirm variable `v'
    if _rc {
        di as error "  `v': NOT PRESENT in panel"
        continue
    }
    quietly count if year_podes == 2024
    local tot = r(N)
    quietly count if year_podes == 2024 & !missing(`v')
    di as text "  `v': non-missing at 2024 = " r(N) " / " `tot'
}

di as text ""
di as text "---- pusk_avail coverage by wave (F6's target variable) ----"
capture confirm variable pusk_avail
if !_rc {
    tabstat pusk_avail, by(year_podes) stat(n mean) nototal
}
else di as error "  pusk_avail not in this panel"

di as text ""
di as text "diag_f4f6_scope_check DONE $S_DATE $S_TIME"
log close
