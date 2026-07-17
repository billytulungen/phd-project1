********************************************************************************
* diag_block0_ladder.do
* The 2021/2024 education block splits levels that 2014/2018 combined, so the
* whole a..l ladder shifted. Print every r701*k2/k3 mean for 2021 and 2024 so the
* letters can be identified from the DATA (magnitudes are unmistakable: SD ~1.5,
* PAUD/TK ~1, MI ~0.02, SMA ~0.1), and cross-check against 2014/2018.
* Read-only, aggregate output only.
* Output: 2. log/diag_block0_ladder.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_ladder.log", replace text

di as text "==== education ladder by wave — $S_DATE $S_TIME ===="

capture program drop _lad
program define _lad
    args stub
    foreach L in a b c d e f g h i j k l {
        foreach k in 2 3 {
            local v = subinstr("`stub'", "@", "`L'", 1) + "k`k'"
            capture confirm variable `v'
            if !_rc {
                capture confirm string variable `v'
                if !_rc quietly destring `v', replace force
                quietly summarize `v'
                di as text "     `v' : mean=" %8.3f r(mean) "  max=" %6.0f r(max)
            }
        }
    }
end

di as text _newline "-- 2021 (podes21_desa_2): expect a=PAUD b=TK c=RA/BA d=SD e=MI f=SMP g=MTs h=SMA --"
use "00. rawdata/PODES/PODES 2021/podes21_desa_2.dta", clear
_lad "r701@"

di as text _newline "-- 2024 (podes2024_desa_02): expect same scheme as 2021 --"
use "00. rawdata/PODES/PODES 2024/podes2024_desa_02.dta", clear
_lad "r701@"

di as text _newline "-- 2018 (podes18): expect a=PAUD b=TK/RA/BA c=SD/MI d=SMP/MTs e=SMU/MA f=SMK --"
use "00. rawdata/PODES/PODES 2018/podes18.dta", clear
_lad "r701@"

di as text _newline "-- 2014 (podes14): expect a=TK/RA/BA b=SD/MI c=SMP/MTs d=SMU/MA e=SMK --"
use "00. rawdata/PODES/PODES 2014/podes14.dta", clear
_lad "r701@_"

di as text _newline "==== diag_block0_ladder.do DONE $S_DATE $S_TIME ===="
log close
