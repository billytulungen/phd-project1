********************************************************************************
* 02_keluarga_stack_a4.do
* v4 redesign, composition channel: does first VI+ exposure change the number of families in the unit? Same stacked
* design and estimator as PAP v3 H1 (stack_v3_a3.dta, h1est.ado, primary sample s_A, pool x wave x stack FE,
* district clusters), with log families as the outcome. Exploratory (not in PAP v3); no conflict item is used.
* Outcomes: ln_fam (r401c 2005-2011, electricity-based total 2014-2024; the 2014 source change is common to all
*           units of a pool-wave and absorbed by the pool x wave x stack FE) and ln_fam_elec (definition-stable).
* Output: 5. output/v4/keluarga_stack_a4.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/a4_02_keluarga_stack.log", replace text
set varabbrev off
adopath ++ "1. dofiles/ado"
capture mkdir "5. output/v4"

* ── family counts per unit-wave ──────────────────────────────────────────────
import delimited using "4. cleandata/keluarga_unit_a4.csv", clear stringcols(1)
rename unit_id2005 unit
gen double ln_fam = ln(fam) if fam > 0
gen double ln_fam_elec = ln(fam_elec) if fam_elec > 0
keep unit year_podes ln_fam ln_fam_elec fam
tempfile fam
save `fam'

* ── stacks ───────────────────────────────────────────────────────────────────
use "4. cleandata/stack_v3_a3.dta", clear
drop conflict_* crime_*                          // outcome items are not used in this file
capture confirm string variable unit
if _rc tostring unit, replace format(%010.0f)
merge m:1 unit year_podes using `fam', keep(master match)
count if _merge == 1
di "stack rows without family data: " r(N)
count if _merge == 3
drop _merge

egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
summarize sidx, meanonly
local S = r(max)
forvalues j = 1/`S' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
}
gen byte s_A = cls != 1                          // primary: treated vs comparison (felt excluded)

tempname R
postfile `R' str12 outcome str10 stat double(b se lo hi p) int(nstacks) long(N ntreat) ///
    using "`c(tmpdir)'/famres.dta", replace
foreach y in ln_fam ln_fam_elec {
    h1est `y', grp(treated) fe(spw) touse(s_A) pfx(q`y')
    foreach s in b0w b0eq b0le12 b0gt12 b1w bm2w bm3w {
        capture post `R' ("`y'") ("`s'") (r(`s'_b)) (r(`s'_se)) (r(`s'_lo)) (r(`s'_hi)) (r(`s'_p)) ///
            (r(`s'_n)) (r(N)) (r(ntreat))
    }
    di as result "`y': n-weighted k=0 " %8.5f r(b0w_b) " (" %7.5f r(b0w_se) "); k=1 " %8.5f r(b1w_b) ///
        " (" %7.5f r(b1w_se) "); k=-2 " %8.5f r(bm2w_b) " (" %7.5f r(bm2w_se) "); joint pre p " %6.4f r(pre_p)
    drop q`y'*
}
postclose `R'
use "`c(tmpdir)'/famres.dta", clear
list, noobs sep(0)
export delimited using "5. output/v4/keluarga_stack_a4.csv", replace
log close
