version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/inspect_cw2013_2018.log", replace text

import excel "00. rawdata/Crosswalks/village_crosswalk_2013_2018/desa_2013_2018_1.xls", ///
    firstrow clear case(lower)

di "=== STRUCTURE ==="
describe

di ""
di "=== FIRST 5 ROWS ==="
list in 1/5

di ""
di "=== N total ==="
count

di ""
di "=== Variable names ==="
ds

di ""
di "=== String lengths (all vars) ==="
foreach v of varlist _all {
    capture confirm string variable `v'
    if _rc == 0 {
        gen _len_`v' = strlen(`v')
        qui sum _len_`v'
        di "`v': min=" r(min) " max=" r(max)
        drop _len_`v'
    }
    else {
        qui sum `v'
        di "`v' (numeric): min=" r(min) " max=" r(max)
    }
}

di ""
di "=== Sample 10-char IDs ==="
foreach v of varlist _all {
    capture confirm string variable `v'
    if _rc == 0 {
        qui count if strlen(`v') == 10
        if r(N) > 0 {
            di "`v': " r(N) " obs with len=10 (looks like desa ID)"
            list `v' in 1/3
        }
    }
}

log close
