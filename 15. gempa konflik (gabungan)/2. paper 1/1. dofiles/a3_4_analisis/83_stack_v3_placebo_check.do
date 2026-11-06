********************************************************************************
* 83_stack_v3_placebo_check.do
* Checks the fast placebo estimator of 28_placebo_footprints_v3.py against reghdfe on placebo draw 1 (placebo units
* only; no real treated or felt unit is in the data), stack by stack: unit FE + pool x wave FE + placebo-treated x k.
* Output: none (log only); stops if any coefficient differs by more than 1e-8
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/83_stack_v3_placebo_check.log", replace text

import delimited using "4. cleandata/placebo_null_v3_a3.csv", clear stringcols(_all)
keep if draw == "1"
destring stack b_k*, replace force
keep stack b_k*
tempfile fast
save `fast'

import delimited using "4. cleandata/placebo_draw1_v3_a3.csv", clear stringcols(2)
egen u = group(unit)
egen pw = group(pool_g year_podes)
levelsof stack, local(stacks)
local maxdiff = 0
foreach s of local stacks {
    preserve
    keep if stack == `s'
    levelsof k if k != -1, local(ks)
    local regs ""
    foreach k of local ks {
        local nm = cond(`k' < 0, "m" + string(abs(`k')), string(`k'))
        gen byte t_k`nm' = ptreat == 1 & k == `k'
        local regs "`regs' t_k`nm'"
    }
    quietly reghdfe conflict_gate `regs', absorb(u pw) vce(cluster u)
    tempname B
    matrix `B' = e(b)
    use `fast', clear
    keep if stack == `s'
    foreach k of local ks {
        local nm = cond(`k' < 0, "m" + string(abs(`k')), string(`k'))
        local d = abs(`B'[1, colnumb(`B', "t_k`nm'")] - b_k`nm'[1])
        if `d' > `maxdiff' local maxdiff = `d'
        di as text "stack `s' k=`k': reghdfe " %12.9f `B'[1, colnumb(`B', "t_k`nm'")] "  fast " %12.9f b_k`nm'[1] "  |diff| " %9.2e `d'
    }
    restore
}
di as result "max |reghdfe - fast| = " %9.2e `maxdiff'
assert `maxdiff' < 1e-8
log close
