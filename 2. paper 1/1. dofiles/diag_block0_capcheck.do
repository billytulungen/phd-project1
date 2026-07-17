********************************************************************************
* diag_block0_capcheck.do
* I removed `capture` from four 2024 constructions (internet, mblphn, police,
* dist_district_cap) so a future BPS rename fails loudly instead of silently.
* That is only safe if the raw names really exist -- otherwise clean_podes_0024.do,
* which used to skip them quietly, now DIES. The audit says they exist; this checks
* it against the raw files rather than trusting the claim.
* Also verifies the 2003 pusk_avail source exists (F6 fix).
* Read-only. Output: 2. log/diag_block0_capcheck.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_capcheck.log", replace text

di as text "==== de-capture safety check — $S_DATE $S_TIME ===="

capture program drop _need
program define _need
    args v
    capture confirm variable `v'
    if _rc {
        di as error "  *** ABSENT: `v'  -> removing capture WOULD BREAK the build"
    }
    else {
        quietly count if !mi(`v')
        di as text  "  present: `v'   non-missing = " r(N)
    }
end

di as text _newline "-- PODES 2024, merged across the 4 split files (as the wave block does) --"
use "00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta", clear
forvalues i = 2/4 {
    local f = string(`i', "%02.0f")
    capture merge 1:1 r101 r102 r103 r104 using ///
        "00. rawdata/PODES/PODES 2024/podes2024_desa_`f'.dta", nogenerate
    if _rc di as error "  merge of file `f' failed (rc=`_rc')"
}
di as text "  merged N = " _N

di as text _newline "-- the four vars I de-captured --"
_need r1004        // internet
_need r1005c       // mblphn / mblphn_strng
_need r1306a       // police
_need r1002bk5     // dist_district_cap
_need r1002dk5     // dist_nearest_district_cap

di as text _newline "-- F6: does the 2003 wave really have the pusk_avail source? --"
use "00. rawdata/PODES/PODES 2003/podes03.dta", clear
di as text "  podes03 N = " _N
_need v701d2
_need v701e2
di as text "  --> pusk_avail_2002 = (v701d2 + v701e2) > 0; it was built but never"
di as text "      renamed out of the _2002 suffix, hence wave 2003 was all-missing."

di as text _newline "==== diag_block0_capcheck.do DONE $S_DATE $S_TIME ===="
log close
