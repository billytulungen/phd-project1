********************************************************************************
* 85_stack_v3_robust.do
* PAP v3 section 8: pre-specified robustness of H1 (n-weighted k = 0 of conflict_gate, primary specification of 82_):
* Aceh stack (2008 baseline) alone and pooled (treated-weighted combination of the two aggregates); no post-conflict provinces (72, 81, 82); leave one stack out; drop the two
* largest stacks; never-shaken comparison; no pre_shaken units; no treated units shaken again before k = 0; no
* comparison units within 25 km of the treated footprint; Poisson pseudo-maximum likelihood (log points).
* (Section 8.1, without the 2018-19 stacks, is in 82_ with randomization inference; 8.9 reporting checks are in 86_.)
* Freeze guard: while PAP v3 is NOT frozen the file runs in DRY-RUN mode (real treated and felt units dropped, placebo
* draw 1 as pseudo-treated; Aceh: a random 5% of comparison units as pseudo-treated).
* Output: 5. output/tables/h1_robust_v3.csv (suffix _DRYRUN in dry-run mode)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/85_stack_v3_robust.log", replace text
set varabbrev off
adopath ++ "1. dofiles/ado"

local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
capture confirm file "quality_reports/PAP_v3_FROZEN_stata.txt"
local dry = (_rc != 0)
local sfx = cond(`dry', "_DRYRUN", "")
if `dry' di as error "PAP v3 is not frozen: DRY RUN on placebo units only."
if !`dry' {
    file open fh using "quality_reports/PAP_v3_FROZEN_stata.txt", read text
    file read fh line
    file close fh
    tokenize "`line'"
    checksum "`pap'"
    if "`=r(checksum)'" != "`1'" | "`=r(filelen)'" != "`2'" {
        di as error "PAP v3 changed after freezing (checksum `=r(checksum)' vs frozen `1'): stop."
        exit 9
    }
}

if `dry' {
    import delimited using "4. cleandata/placebo_draw1_v3_a3.csv", clear stringcols(2)
    keep stack unit ptreat
    duplicates drop
    tempfile pd
    save `pd'
}

capture program drop prep
program define prep
    * sidx, FE groups and horizon globals for the data in memory
    capture drop sidx us spw
    egen sidx = group(stack)
    egen us = group(stack unit)
    egen spw = group(stack pool_g year_podes)
    summarize sidx, meanonly
    forvalues j = 1/`r(max)' {
        quietly summarize h_le12 if sidx == `j', meanonly
        global hle12_`j' = r(mean)
    }
end

tempname R
postfile `R' str40 spec double(b se lo hi p) int(nstacks) long(N ntreat) using "`c(tmpdir)'/h1rob.dta", replace

* ── main stack data (real or dry-run) ────────────────────────────────────────
use "4. cleandata/stack_v3_a3.dta", clear
if `dry' {
    drop if cls >= 1
    merge m:1 stack unit using `pd', keep(master match) nogen
    replace ptreat = 0 if missing(ptreat)
    replace cls = 2 if ptreat == 1
    replace treated = cls >= 2
    drop ptreat
}
keep if cls != 1                                   // primary sample: treated and comparison units
tempfile base
save `base'

* reference: primary specification
prep
gen byte s = 1
h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR)
post `R' ("Primary (reference)") (r(b0w_b)) (r(b0w_se)) (r(b0w_lo)) (r(b0w_hi)) (r(b0w_p)) (r(b0w_n)) (r(N)) (r(ntreat))
local main_b = r(b0w_b)
local main_se = r(b0w_se)
local main_n = r(ntreat)
drop qR*_*
levelsof stack, local(allstacks)

* variants defined by a sample restriction on the primary data
local v1 "!inlist(prov2, "72", "81", "82")"
local l1 "No post-conflict provinces (72, 81, 82)"
local v2 "!inlist(stack, 200909301, 200709121)"
local l2 "Drop Padang 2009 and Bengkulu 2007"
local v3 "cls >= 2 | never_vi == 1"
local l3 "Comparison never shaken VI+ (1990-2024)"
local v4 "cls >= 2 | pre_shaken == 0"
local l4 "Comparison without units shaken before Apr 2004"
local v5 "reshaken_pre_k0 == 0"
local l5 "No treated units shaken again before k = 0"
local v6 "cls >= 2 | dist_t_km >= 25"
local l6 "No comparison units within 25 km of treated"
* 7: exploratory, not pre-registered (the first run of 85 applied it by mistake in place of variant 4)
local v7 "pre_shaken == 0"
local l7 "EXPLORATORY: no units shaken before Apr 2004"
forvalues i = 1/7 {
    use `base', clear
    keep if `v`i''
    prep
    gen byte s = 1
    capture noisily h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR)
    if !_rc & r(nJ) > 0 post `R' ("`l`i''") (r(b0w_b)) (r(b0w_se)) (r(b0w_lo)) (r(b0w_hi)) (r(b0w_p)) (r(b0w_n)) (r(N)) (r(ntreat))
}
* leave one stack out
foreach st of local allstacks {
    use `base', clear
    drop if stack == `st'
    prep
    gen byte s = 1
    capture noisily h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR)
    if !_rc & r(nJ) > 0 post `R' ("Leave out stack `st'") (r(b0w_b)) (r(b0w_se)) (r(b0w_lo)) (r(b0w_hi)) (r(b0w_p)) (r(b0w_n)) (r(N)) (r(ntreat))
}

* Poisson pseudo-maximum likelihood, same bins and FE (coefficients in log points)
use `base', clear
prep
gen byte s = 1
quietly h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR)
local regs "`r(regs)'"
local J "`r(J)'"
foreach j of local J {
    local n`j' = r(n`j')
}
capture noisily ppmlhdfe conflict_gate `regs', absorb(us spw) vce(cluster kab4)
if !_rc {
    local den = 0
    foreach j of local J {
        capture local sj = _se[qR`j'_0]
        if !_rc & `sj' > 0 local den = `den' + `n`j''
    }
    local expr ""
    foreach j of local J {
        capture local sj = _se[qR`j'_0]
        if !_rc & `sj' > 0 local expr "`expr' + `=`n`j''/`den'' * qR`j'_0"
    }
    lincom `expr'
    post `R' ("Poisson PML, log points") (r(estimate)) (r(se)) (r(lb)) (r(ub)) (r(p)) (.) (e(N)) (.)
}

* ── Aceh stack (2008 baseline), alone and pooled with the main stacks ────────
use "4. cleandata/stack_v3_aceh_a3.dta", clear
if `dry' {
    drop if cls >= 1
    set seed 11
    gen double r_ = runiform()
    bys stack unit (r_): replace r_ = r_[1]
    replace cls = 2 if r_ < 0.05
    replace treated = cls >= 2
    drop r_
}
keep if cls != 1
tempfile aceh
save `aceh'
* Aceh has about 20 districts, fewer than the number of bins, so district-clustered standard errors are not
* defined: the Aceh and pooled versions cluster by subdistrict (first 7 digits of the 2005 unit code; PAP v3 8.2)
prep
gen kec7 = substr(unit, 1, 7)
gen byte s = 1
capture noisily h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR) cl(kec7)
if !_rc & r(nJ) > 0 {
    post `R' ("Aceh stacks alone, subdistrict clusters") (r(b0w_b)) (r(b0w_se)) (r(b0w_lo)) (r(b0w_hi)) (r(b0w_p)) (r(b0w_n)) (r(N)) (r(ntreat))
    * pooled n-weighted k = 0: bins and FE are stack-specific, so the pooled estimate is the treated-count weighted
    * mean of the main and Aceh aggregates; the two sets share no units or districts, so their variances add
    local wa = r(ntreat) / (r(ntreat) + `main_n')
    local bp = (1 - `wa') * `main_b' + `wa' * r(b0w_b)
    local sp = sqrt((1 - `wa')^2 * `main_se'^2 + `wa'^2 * r(b0w_se)^2)
    post `R' ("Main and Aceh pooled (weighted)") (`bp') (`sp') (`bp' - 1.96 * `sp') (`bp' + 1.96 * `sp') ///
        (2 * normal(-abs(`bp' / `sp'))) (.) (.) (r(ntreat) + `main_n')
}
postclose `R'

use "`c(tmpdir)'/h1rob.dta", clear
format b se lo hi p %9.5f
list, noobs sep(0) abbreviate(12)
export delimited using "5. output/tables/h1_robust_v3`sfx'.csv", replace
log close
