********************************************************************************
* 90b_acled_stack_v3.do
* EXPLORATORY (not in PAP v3; see quality_reports/PAP_v3_deviations.md): ACLED events in the 12-month bins around
* the five post-2015 v3 episodes (90_acled_stack_v3_a3.py), estimated with the PAP v3 estimator h1est (unit x stack
* FE, pool x bin x stack FE, district clusters) and judged against 1,000 placebo footprints. Primary outcome
* any_riot (fixed before estimation, session log 2026-10-19 round 4); any_viol and any_protest secondary; felt
* villages in a separate regression. Also checks the fast placebo estimator against reghdfe on draw 1 and on the
* real stacks.
* Output: 5. output/tables/acled_stack_v3.csv, tab_acled_stack_v3.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/90b_acled_stack_v3.log", replace text
set varabbrev off

* ── PAP v3 freeze guard ─────────────────────────────────────────────────────
local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
file open fh using "quality_reports/PAP_v3_FROZEN_stata.txt", read text
file read fh line
file close fh
tokenize "`line'"
checksum "`pap'"
if "`=r(checksum)'" != "`1'" | "`=r(filelen)'" != "`2'" {
    di as error "PAP v3 changed after freezing: stop."
    exit 9
}
di as result "PAP v3 freeze verified: checksum `1', length `2'"
adopath ++ "1. dofiles/ado"

* ── check 1: fast estimator vs reghdfe on placebo draw 1 (any_riot) ─────────
import delimited using "4. cleandata/acled_placebo_null_v3_a3.csv", clear stringcols(_all)
keep if draw == "1" & outcome == "any_riot"
destring stack b_k*, replace force
keep stack b_k*
tempfile fast
save `fast'
import delimited using "4. cleandata/acled_placebo_draw1_v3_a3.csv", clear stringcols(2)
egen u = group(unit)
egen pw = group(pool_g k)
levelsof stack, local(stacks)
local maxdiff = 0
foreach s of local stacks {
    preserve
    keep if stack == `s'
    local regs ""
    foreach kk in -3 -2 0 1 {
        local nm = cond(`kk' < 0, "m" + string(abs(`kk')), string(`kk'))
        gen byte t_k`nm' = ptreat == 1 & k == `kk'
        local regs "`regs' t_k`nm'"
    }
    quietly reghdfe any_riot `regs', absorb(u pw) vce(cluster u)
    tempname B
    matrix `B' = e(b)
    use `fast', clear
    keep if stack == `s'
    foreach kk in -3 -2 0 1 {
        local nm = cond(`kk' < 0, "m" + string(abs(`kk')), string(`kk'))
        local d = abs(b_k`nm'[1] - `B'[1, colnumb(`B', "t_k`nm'")])
        if `d' > `maxdiff' local maxdiff = `d'
    }
    restore
}
di as result "  RESULT check 1 (placebo draw 1): max |fast - reghdfe| = " %9.2e `maxdiff'
assert `maxdiff' < 1e-10

* ── real stacks ─────────────────────────────────────────────────────────────
use "4. cleandata/acled_stack_v3_a3.dta", clear
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g k)
summarize sidx, meanonly
local S = r(max)
forvalues j = 1/`S' {
    quietly summarize months_to_post if sidx == `j', meanonly
    global hle12_`j' = (r(mean) <= 12)
    quietly summarize stack if sidx == `j', meanonly
    local st_`j' = r(mean)
}
gen byte s_A = cls != 1
gen byte s_B = cls <= 1
preserve
keep if treated == 1 & k == 0
collapse (count) n = treated, by(stack)
tempfile wts
save `wts'
restore
count
di as result "  RESULT rows = " r(N)
tab cls k if k == -1

tempname R
postfile `R' str8 grp str12 outcome str6 stat double(b se p_cl mean_pre) int(nstacks) long(N) ///
    using "`c(tmpdir)'/acledres.dta", replace
tempname E
postfile `E' str12 outcome double stack int n double(b0 se0) using "`c(tmpdir)'/acledep.dta", replace
foreach y in any_riot any_viol any_protest {
    quietly summarize `y' if treated == 1 & k == -1, meanonly
    local mu = r(mean)
    local pf = cond("`y'" == "any_riot", "qr", cond("`y'" == "any_viol", "qv", "qp"))
    h1est `y', grp(treated) fe(spw) touse(s_A) pfx(`pf')
    local N = r(N)
    local pre = r(pre_p)
    local J "`r(J)'"
    local nJ = r(nJ)
    foreach j of local J {
        local n`j' = r(n`j')
    }
    foreach st in b0w b1w bm2w bm3w {
        local bb = r(`st'_b)
        local ss = r(`st'_se)
        local pp = r(`st'_p)
        local nn = r(`st'_n)
        * if the cluster VCV is singular (lincom fails), take the point estimate from e(b); SE left missing
        if missing(`bb') {
            local kn = cond("`st'" == "b0w", "0", cond("`st'" == "b1w", "1", cond("`st'" == "bm2w", "m2", "m3")))
            local num = 0
            local den = 0
            local nn = 0
            foreach j of local J {
                capture local bj = _b[`pf'`j'_`kn']
                if !_rc {
                    local num = `num' + `n`j'' * `bj'
                    local den = `den' + `n`j''
                    local ++nn
                }
            }
            local bb = `num' / `den'
            di as text "  NOTE `y' `st': cluster VCV singular; point estimate from e(b) = " %9.5f `bb'
        }
        post `R' ("shaken") ("`y'") ("`st'") (`bb') (`ss') (`pp') (`mu') (`nn') (`N')
    }
    * per-episode k = 0 coefficients (cluster SE where defined)
    foreach j of local J {
        capture local bj = _b[`pf'`j'_0]
        capture local sj = _se[`pf'`j'_0]
        post `E' ("`y'") (`st_`j'') (`n`j'') (`bj') (`sj')
    }
    post `R' ("shaken") ("`y'") ("pre_p") (`pre') (.) (.) (`mu') (.) (`N')
    di as result "  RESULT `y' shaken: b0w = " %9.5f r(b0w_b) " (" %8.5f r(b0w_se) ") p_cl = " %6.3f r(b0w_p) ///
        " | b1w = " %9.5f r(b1w_b) " (" %8.5f r(b1w_se) ") | bm2w = " %9.5f r(bm2w_b) " | pre p = " %6.3f `pre' ///
        " | k=-1 mean shaken = " %7.4f `mu' " | N = " `N'
    * check 2: per-stack k = 0 bins against the fast estimator on the real stacks
    if "`y'" == "any_riot" {
        tempname BR
        matrix `BR' = e(b)
        local rj "`r(J)'"
    }
}
quietly summarize any_riot if felt == 1 & k == -1, meanonly
local muf = r(mean)
h1est any_riot, grp(felt) fe(spw) touse(s_B) pfx(fri)
post `R' ("felt") ("any_riot") ("b0w") (r(b0w_b)) (r(b0w_se)) (r(b0w_p)) (`muf') (r(b0w_n)) (r(N))
post `R' ("felt") ("any_riot") ("b1w") (r(b1w_b)) (r(b1w_se)) (r(b1w_p)) (`muf') (r(b1w_n)) (r(N))
di as result "  RESULT any_riot felt: b0w = " %9.5f r(b0w_b) " (" %8.5f r(b0w_se) ") p_cl = " %6.3f r(b0w_p)
postclose `R'
postclose `E'

* check 2 (real stacks): reghdfe bins vs fast estimator
preserve
import delimited using "4. cleandata/acled_real_fast_v3_a3.csv", clear stringcols(_all)
keep if outcome == "any_riot"
destring stack b_k0, replace force
local maxd2 = 0
forvalues j = 1/`S' {
    quietly summarize b_k0 if stack == `st_`j'', meanonly
    local bf = r(mean)
    local br = `BR'[1, colnumb(`BR', "qr`j'_0")]
    local d = abs(`bf' - `br')
    if `d' > `maxd2' local maxd2 = `d'
}
restore
di as result "  RESULT check 2 (real stacks, k = 0): max |fast - reghdfe| = " %9.2e `maxd2'
assert `maxd2' < 1e-10

* ── placebo p-values and intervals ──────────────────────────────────────────
import delimited using "4. cleandata/acled_placebo_agg_v3_a3.csv", clear
tempfile pl
save `pl'
use "`c(tmpdir)'/acledres.dta", clear
gen double p_ri = .
gen double ri_lo = .
gen double ri_hi = .
gen double pl_mean = .
gen double pl_sd = .
forvalues i = 1/`=_N' {
    if grp[`i'] == "shaken" & inlist(stat[`i'], "b0w", "b1w") & !missing(b[`i']) {
        local y = outcome[`i']
        local st = stat[`i']
        local col = cond("`st'" == "b0w", "b0_w", "b1_w")
        local b = b[`i']
        preserve
        use `pl', clear
        keep if outcome == "`y'"
        quietly count if `col' <= `b'
        local lo = r(N) / _N
        quietly count if `col' >= `b'
        local hi = r(N) / _N
        _pctile `col', p(2.5 97.5)
        local q025 = r(r1)
        local q975 = r(r2)
        quietly summarize `col'
        local m = r(mean)
        local sd = r(sd)
        restore
        replace p_ri = min(1, 2 * min(`lo', `hi')) in `i'
        replace ri_lo = `b' - `q975' in `i'
        replace ri_hi = `b' - `q025' in `i'
        replace pl_mean = `m' in `i'
        replace pl_sd = `sd' in `i'
    }
}
* placebo p for the n-weighted pre-shock aggregates (bm2w, bm3w), from the stack-level null
preserve
import delimited using "4. cleandata/acled_placebo_null_v3_a3.csv", clear
merge m:1 stack using `wts', nogenerate assert(match)
foreach kk in m2 m3 {
    bys draw outcome: egen double num_`kk' = total(n * b_k`kk')
    bys draw outcome: egen double den_`kk' = total(n * !missing(b_k`kk'))
    gen double agg_`kk' = num_`kk' / den_`kk'
}
bys draw outcome: keep if _n == 1
keep draw outcome agg_m2 agg_m3
tempfile plpre
save `plpre'
restore
forvalues i = 1/`=_N' {
    if grp[`i'] == "shaken" & inlist(stat[`i'], "bm2w", "bm3w") & !missing(b[`i']) {
        local y = outcome[`i']
        local col = cond(stat[`i'] == "bm2w", "agg_m2", "agg_m3")
        local b = b[`i']
        preserve
        use `plpre', clear
        keep if outcome == "`y'"
        quietly count if `col' <= `b'
        local lo = r(N) / _N
        quietly count if `col' >= `b'
        local hi = r(N) / _N
        restore
        replace p_ri = min(1, 2 * min(`lo', `hi')) in `i'
    }
}
list grp outcome stat b se p_cl p_ri ri_lo ri_hi mean_pre nstacks N, noobs abbreviate(10)
export delimited using "5. output/tables/acled_stack_v3.csv", replace

* per-episode k = 0 with placebo p (stack-level null; frames avoid nested preserve)
preserve
capture frame drop nullf
frame create nullf
frame nullf: import delimited using "4. cleandata/acled_placebo_null_v3_a3.csv", clear
use "`c(tmpdir)'/acledep.dta", clear
gen double p_ri = .
forvalues i = 1/`=_N' {
    local y = outcome[`i']
    local s = stack[`i']
    local b = b0[`i']
    frame nullf: quietly count if outcome == "`y'" & stack == `s'
    local nd = r(N)
    frame nullf: quietly count if outcome == "`y'" & stack == `s' & b_k0 <= `b'
    local lo = r(N) / `nd'
    frame nullf: quietly count if outcome == "`y'" & stack == `s' & b_k0 >= `b'
    local hi = r(N) / `nd'
    replace p_ri = min(1, 2 * min(`lo', `hi')) in `i'
}
frame drop nullf
format stack %12.0f
list, noobs
export delimited using "5. output/tables/acled_stack_episode_v3.csv", replace
restore

* ── table ───────────────────────────────────────────────────────────────────
file open tf using "5. output/tables/tab_acled_stack_v3.tex", write replace
file write tf "\begin{tabular}{lcccccc}" _n "\toprule" _n
file write tf " & \(k=0\) & (SE) & \(p\), clusters & \(p\), placebo & Placebo interval & Mean, shaken, \(k=-1\) \\" _n
file write tf "\midrule" _n
local lab_any_riot "Riots (primary)"
local lab_any_viol "Riots, battles or violence against civilians"
local lab_any_protest "Protests"
foreach y in any_riot any_viol any_protest {
    forvalues i = 1/`=_N' {
        if grp[`i'] == "shaken" & outcome[`i'] == "`y'" & stat[`i'] == "b0w" {
            if missing(se[`i']) {
                file write tf "`lab_`y''" " & " %7.4f (b[`i']) " & (n.a.) & n.a. & " ///
                    %5.3f (p_ri[`i']) " & [" %7.4f (ri_lo[`i']) ", " %7.4f (ri_hi[`i']) "] & " %6.4f (mean_pre[`i']) " \\" _n
            }
            else {
                file write tf "`lab_`y''" " & " %7.4f (b[`i']) " & (" %6.4f (se[`i']) ") & " %5.3f (p_cl[`i']) " & " ///
                    %5.3f (p_ri[`i']) " & [" %7.4f (ri_lo[`i']) ", " %7.4f (ri_hi[`i']) "] & " %6.4f (mean_pre[`i']) " \\" _n
            }
        }
    }
}
forvalues i = 1/`=_N' {
    if grp[`i'] == "shaken" & outcome[`i'] == "any_riot" & stat[`i'] == "b1w" {
        file write tf "Riots, \(k=1\)" " & " %7.4f (b[`i']) " & (" %6.4f (se[`i']) ") & " %5.3f (p_cl[`i']) " & " ///
            %5.3f (p_ri[`i']) " & [" %7.4f (ri_lo[`i']) ", " %7.4f (ri_hi[`i']) "] & \\" _n
    }
    if grp[`i'] == "shaken" & outcome[`i'] == "any_riot" & stat[`i'] == "bm2w" {
        file write tf "Riots, \(k=-2\)" " & " %7.4f (b[`i']) " & (" %6.4f (se[`i']) ") & " %5.3f (p_cl[`i']) " & " %5.3f (p_ri[`i']) " &  & \\" _n
    }
    if grp[`i'] == "felt" & outcome[`i'] == "any_riot" & stat[`i'] == "b0w" {
        file write tf "Riots, felt villages" " & " %7.4f (b[`i']) " & (" %6.4f (se[`i']) ") & " %5.3f (p_cl[`i']) ///
            " &  &  & " %6.4f (mean_pre[`i']) " \\" _n
    }
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
di as result "  RESULT done"
log close
