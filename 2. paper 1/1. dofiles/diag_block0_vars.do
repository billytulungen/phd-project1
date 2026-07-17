********************************************************************************
* diag_block0_vars.do
* Confirm, from the raw files themselves, that every replacement variable the fix
* will use actually EXISTS and carries plausible values, and locate which split
* file holds it. Guards against writing cleaning code on inferred variable names.
* Read-only, aggregate output only.
* Output: 2. log/diag_block0_vars.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_vars.log", replace text

di as text "==== 2021/2024 replacement-variable existence check — $S_DATE $S_TIME ===="

capture program drop _has
program define _has
    args v
    capture confirm variable `v'
    if _rc {
        di as text "     `v' : ABSENT"
    }
    else {
        capture confirm string variable `v'
        if !_rc quietly destring `v', replace force
        quietly summarize `v'
        di as text "     `v' : present  N=" %9.0f r(N) "  mean=" %8.3f r(mean) ///
                   "  min=" %6.1f r(min) "  max=" %7.1f r(max)
    }
end

********************************************************************************
di as text _newline "==================== PODES 2021 split files ===================="
forvalues i = 1/4 {
    capture use "00. rawdata/PODES/PODES 2021/podes21_desa_`i'.dta", clear
    if _rc {
        di as error "  podes21_desa_`i'.dta NOT FOUND"
        continue
    }
    di as text _newline "  -- podes21_desa_`i'.dta (N=" _N ") --"
    foreach v in r701ck2 r701ck3 r701dk2 r701dk3 r701ek2 r701ek3 r704ck2 r704dk2 r704ek2 {
        _has `v'
    }
}

********************************************************************************
di as text _newline "==================== PODES 2024 split files ===================="
forvalues i = 1/4 {
    local f = string(`i', "%02.0f")
    capture use "00. rawdata/PODES/PODES 2024/podes2024_desa_`f'.dta", clear
    if _rc {
        di as error "  podes2024_desa_`f'.dta NOT FOUND"
        continue
    }
    di as text _newline "  -- podes2024_desa_`f'.dta (N=" _N ") --"
    foreach v in r701dk2 r701dk3 r701ek2 r701ek3 r704ck2 r704dk2 r704ek2 ///
                 r1001b1 r501a1 r501a2 r501b {
        _has `v'
    }
}

********************************************************************************
di as text _newline "============ 2024 rd_asph skip-code check (0 vs missing) ============"
capture use "00. rawdata/PODES/PODES 2024/podes2024_desa_03.dta", clear
if !_rc {
    capture confirm string variable r1001b1
    if !_rc quietly destring r1001b1, replace force
    di as text "  r1001b1 value distribution (2024):"
    tabulate r1001b1, missing
    di as text "  --> expect a 0 category that 2018/2021 code as MISSING instead"
}

di as text _newline "============ 2018/2021 rd_asph for comparison ============"
capture use "00. rawdata/PODES/PODES 2018/podes18.dta", clear
if !_rc {
    capture confirm string variable r1001b1
    if !_rc quietly destring r1001b1, replace force
    di as text "  2018 r1001b1:"
    tabulate r1001b1, missing
}

di as text _newline "==== diag_block0_vars.do DONE $S_DATE $S_TIME ===="
log close
