********************************************************************************
* 82_stack_v3_primary.do
* PAP v3, H1: stacked event study v3 of first MMI >= VI exposure on conflict_gate (sections 4.2-4.4), with
* randomization inference from placebo footprints (28_placebo_footprints_v3.py) and the secondary outcomes.
* Freeze guard: while PAP v3 is NOT frozen (quality_reports/PAP_v3_FROZEN_stata.txt absent), the file runs in DRY-RUN
* mode only: real treated and felt units are dropped and placebo draw 1 supplies pseudo-treated units, so the code can
* be tested without computing any real estimate. Once frozen, it checks that the PAP is unchanged and runs for real.
* Output: 5. output/tables/h1_main_v3.csv, tab_h1_main_v3.tex, h1_stack_b0_v3.csv; 5. output/figures/fig_h1_es_v3.pdf
*         (file names get the suffix _DRYRUN in dry-run mode)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/82_stack_v3_primary.log", replace text
set varabbrev off

local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
capture confirm file "quality_reports/PAP_v3_FROZEN_stata.txt"
local dry = (_rc != 0)
local sfx = cond(`dry', "_DRYRUN", "")

* ── PAP v3 freeze guard ─────────────────────────────────────────────────────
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
    di as result "PAP v3 freeze verified: checksum `1', length `2'"
}

* ── estimator: bins x stack, one regression, lincom aggregates ───────────────
adopath ++ "1. dofiles/ado"
capture program drop h1est

* ── data ─────────────────────────────────────────────────────────────────────
use "4. cleandata/stack_v3_a3.dta", clear
if `dry' {
    * real treated and felt units removed; placebo draw 1 marks pseudo-treated; a random 10% of controls pseudo-felt
    drop if cls >= 1
    preserve
    import delimited using "4. cleandata/placebo_draw1_v3_a3.csv", clear stringcols(2)
    keep stack unit ptreat
    duplicates drop
    tempfile pd
    save `pd'
    restore
    merge m:1 stack unit using `pd', keep(master match) nogen
    replace ptreat = 0 if missing(ptreat)
    replace cls = 2 if ptreat == 1
    set seed 1
    gen double r_ = runiform()
    bys stack unit (r_): replace r_ = r_[1]
    replace cls = 3 if cls == 2 & r_ < 0.5
    replace cls = 1 if cls == 0 & r_ < 0.10
    replace treated = cls >= 2
    replace felt = cls == 1
    drop kab_touched
    bys stack kab4: egen byte kab_touched = max(treated)
    drop ptreat r_
    di as error "DRY RUN: every estimate below uses placebo units only"
}
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
egen skw = group(stack kab4 year_podes)
summarize sidx, meanonly
local S = r(max)
forvalues j = 1/`S' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
    quietly levelsof stack if sidx == `j', local(st)
    local stack_`j' `st'
    quietly levelsof im_group if sidx == `j', local(g) clean
    local grp_`j' "`g'"
}
gen byte all1 = 1
gen byte s_A = cls != 1                          // primary: treated vs comparison (felt excluded)
gen byte s_B = cls <= 1                          // felt vs comparison (treated excluded)
gen byte s_C = cls != 1 & kab_touched == 1       // within touched districts
gen byte s_VI = inlist(cls, 0, 2)
gen byte s_VII = inlist(cls, 0, 3)

tempname R
postfile `R' str24 spec str12 outcome str10 stat double(b se lo hi p_cl) int(nstacks) long(N ntreat) ///
    using "`c(tmpdir)'/h1res.dta", replace

* ── (A) primary ──────────────────────────────────────────────────────────────
h1est conflict_gate, grp(treated) fe(spw) touse(s_A) pfx(qA)
local A_regs "`r(regs)'"
local A_J "`r(J)'"
foreach j of local A_J {
    local An`j' = r(n`j')
}
foreach s in b0w b0eq b0le12 b0gt12 b1w bm2w bm3w {
    capture post `R' ("A primary") ("gate") ("`s'") (r(`s'_b)) (r(`s'_se)) (r(`s'_lo)) (r(`s'_hi)) (r(`s'_p)) ///
        (r(`s'_n)) (r(N)) (r(ntreat))
    local A_`s' = r(`s'_b)
    local A_`s'_expr "`r(`s'_expr)'"
}
local A_prep = r(pre_p)
local A_predf = r(pre_df)
di as result "A: joint pre-trend test p = " %6.4f `A_prep' " (df " `A_predf' ")"
* per-stack k = 0 and stack weights
tempname PS
postfile `PS' long stack str12 grp double(b0 se0) long(n) using "`c(tmpdir)'/h1stack.dta", replace
foreach j of local A_J {
    capture local sj = _se[qA`j'_0]
    if !_rc & `sj' > 0 post `PS' (`stack_`j'') ("`grp_`j''") (_b[qA`j'_0]) (_se[qA`j'_0]) (`An`j'')
}
postclose `PS'
* wild cluster bootstrap (district, Webb weights) for the n-weighted k = 0
* boottest does not run after reghdfe with two absorbed FE: re-estimate with areg (unit x stack absorbed, pool x wave x
* stack as dummies), which gives the same coefficients, then bootstrap the same linear combination
local hyp = subinstr("`A_b0w_expr'", "+ ", "", 1)
quietly areg conflict_gate `A_regs' i.spw if s_A, absorb(us) vce(cluster kab4)
capture noisily boottest {`hyp' = 0}, cluster(kab4) weight(webb) reps(999) seed(42) nograph
if !_rc local A_wcb_p = r(p)
else local A_wcb_p = .
di as result "WCB (district, Webb, 999 reps) p for n-weighted k = 0: " %6.4f `A_wcb_p'

* ── randomization inference (placebo footprints) ─────────────────────────────
frame create pl
frame pl: import delimited using "4. cleandata/placebo_null_agg_v3_a3.csv", clear
foreach s in b0w b0le12 b0gt12 b1w {
    local pv = cond("`s'" == "b0w", "b0_w", cond("`s'" == "b0le12", "b0_le12_w", cond("`s'" == "b0gt12", "b0_gt12_w", "b1_w")))
    frame pl {
        quietly count
        local nd = r(N)
        quietly count if `pv' <= `A_`s''
        local lo_share = r(N) / `nd'
        quietly count if `pv' >= `A_`s''
        local hi_share = r(N) / `nd'
        _pctile `pv', p(2.5 97.5)
        local q025 = r(r1)
        local q975 = r(r2)
    }
    local ri_p_`s' = min(1, 2 * min(`lo_share', `hi_share'))
    local ri_lo_`s' = `A_`s'' - `q975'
    local ri_hi_`s' = `A_`s'' - `q025'
    di as result "RI `s': b = " %8.5f `A_`s'' "  p = " %6.4f `ri_p_`s'' "  95% RI CI [" %8.5f `ri_lo_`s'' ", " %8.5f `ri_hi_`s'' "]  (`nd' draws)"
    post `R' ("A primary RI") ("gate") ("`s'") (`A_`s'') (.) (`ri_lo_`s'') (`ri_hi_`s'') (`ri_p_`s'') (.) (.) (.)
}
* without the 2018-19 stacks (Lombok, Palu, Ambon): renormalised weights, placebo draws aggregated the same way
frame create pls
frame pls: import delimited using "4. cleandata/placebo_null_v3_a3.csv", clear
* (the bins of the primary regression are still in memory; re-estimate it so lincom refers to it)
quietly reghdfe conflict_gate `A_regs' if s_A, absorb(us spw) vce(cluster kab4)
local expr19 ""
local den19 = 0
foreach j of local A_J {
    if !inlist(`stack_`j'', 201807281, 201809281, 201909251) local den19 = `den19' + `An`j''
}
foreach j of local A_J {
    if !inlist(`stack_`j'', 201807281, 201809281, 201909251) local expr19 "`expr19' + `=`An`j''/`den19'' * qA`j'_0"
}
quietly lincom `expr19'
local b19 = r(estimate)
post `R' ("A no 2018-19") ("gate") ("b0w") (r(estimate)) (r(se)) (r(lb)) (r(ub)) (r(p)) (.) (.) (.)
frame pls {
    gen double wgt = .
    foreach j of local A_J {
        if !inlist(`stack_`j'', 201807281, 201809281, 201909251) {
            quietly replace wgt = `=`An`j''/`den19'' if stack == `stack_`j''
        }
    }
    quietly keep if !missing(wgt)
    gen double wb = wgt * b_k0
    collapse (sum) b0_w19 = wb, by(draw)
    quietly count
    local nd = r(N)
    quietly count if b0_w19 <= `b19'
    local lo_share = r(N) / `nd'
    quietly count if b0_w19 >= `b19'
    local hi_share = r(N) / `nd'
    _pctile b0_w19, p(2.5 97.5)
    local q025 = r(r1)
    local q975 = r(r2)
}
local ri_p19 = min(1, 2 * min(`lo_share', `hi_share'))
di as result "RI without 2018-19: b = " %8.5f `b19' "  p = " %6.4f `ri_p19' "  95% RI CI [" %8.5f `b19' - `q975' ", " %8.5f `b19' - `q025' "]"
post `R' ("A no 2018-19 RI") ("gate") ("b0w") (`b19') (.) (`b19' - `q975') (`b19' - `q025') (`ri_p19') (.) (.) (.)

* ── Ibragimov-Mueller over regional groups ───────────────────────────────────
use "`c(tmpdir)'/h1stack.dta", clear
gen double wb = n * b0
collapse (sum) wb n, by(grp)
gen double bg = wb / n
quietly summarize bg
local im_t = r(mean) / (r(sd) / sqrt(r(N)))
local im_p = 2 * ttail(r(N) - 1, abs(`im_t'))
di as result "Ibragimov-Mueller (" r(N) " groups): mean " %8.5f r(mean) "  t = " %6.3f `im_t' "  p = " %6.4f `im_p'
list grp bg n, noobs
export delimited using "5. output/tables/h1_stack_b0_v3`sfx'.csv", replace
use "4. cleandata/stack_v3_a3.dta", clear
if `dry' {
    drop if cls >= 1
    merge m:1 stack unit using `pd', keep(master match) nogen
    replace ptreat = 0 if missing(ptreat)
    replace cls = 2 if ptreat == 1
    set seed 1
    gen double r_ = runiform()
    bys stack unit (r_): replace r_ = r_[1]
    replace cls = 3 if cls == 2 & r_ < 0.5
    replace cls = 1 if cls == 0 & r_ < 0.10
    replace treated = cls >= 2
    replace felt = cls == 1
    drop kab_touched
    bys stack kab4: egen byte kab_touched = max(treated)
    drop ptreat r_
}
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
egen skw = group(stack kab4 year_podes)
gen byte s_A = cls != 1
gen byte s_B = cls <= 1
gen byte s_C = cls != 1 & kab_touched == 1
gen byte s_VI = inlist(cls, 0, 2)
gen byte s_VII = inlist(cls, 0, 3)
gen byte vi = cls == 2
gen byte vii = cls == 3

* ── (B) felt, (C) within district, (F) classes ───────────────────────────────
foreach spec in B C VI VII {
    if "`spec'" == "B"   h1est conflict_gate, grp(felt) fe(spw) touse(s_B) pfx(qB)
    if "`spec'" == "C"   h1est conflict_gate, grp(treated) fe(skw) touse(s_C) pfx(qC)
    if "`spec'" == "VI"  h1est conflict_gate, grp(vi) fe(spw) touse(s_VI) pfx(qV)
    if "`spec'" == "VII" h1est conflict_gate, grp(vii) fe(spw) touse(s_VII) pfx(qX)
    local lab = cond("`spec'" == "B", "B felt", cond("`spec'" == "C", "C within district", "F class `spec'"))
    foreach s in b0w b0eq b1w bm2w {
        capture post `R' ("`lab'") ("gate") ("`s'") (r(`s'_b)) (r(`s'_se)) (r(`s'_lo)) (r(`s'_hi)) (r(`s'_p)) ///
            (r(`s'_n)) (r(N)) (r(ntreat))
    }
    if "`spec'" == "C" di as result "C: joint pre-trend test p = " %6.4f r(pre_p)
    drop q`=cond("`spec'" == "B", "B", cond("`spec'" == "C", "C", cond("`spec'" == "VI", "V", "X")))'*_*
}

* ── (G) secondary outcomes, primary specification ────────────────────────────
foreach y in conflict_desa conflict_warga crime_theft crime_robbery crime_assault {
    h1est `y', grp(treated) fe(spw) touse(s_A) pfx(qG)
    foreach s in b0w b1w bm2w {
        capture post `R' ("G secondary") ("`y'") ("`s'") (r(`s'_b)) (r(`s'_se)) (r(`s'_lo)) (r(`s'_hi)) (r(`s'_p)) ///
            (r(`s'_n)) (r(N)) (r(ntreat))
    }
    drop qG*_*
}
postclose `R'

* ── outputs ──────────────────────────────────────────────────────────────────
use "`c(tmpdir)'/h1res.dta", clear
gen extra = ""
replace extra = "pre-trend p = " + string(`A_prep', "%5.3f") if spec == "A primary" & stat == "b0w"
replace extra = "WCB p = " + string(`A_wcb_p', "%5.3f") + "; IM p = " + string(`im_p', "%5.3f") if spec == "A primary" & stat == "b0eq"
format b se lo hi p_cl %9.5f
list spec outcome stat b se lo hi p_cl nstacks N, noobs sep(0) abbreviate(12)
export delimited using "5. output/tables/h1_main_v3`sfx'.csv", replace

* LaTeX table of the headline estimates (generated here; never edited by hand)
file open tf using "5. output/tables/tab_h1_main_v3`sfx'.tex", write replace text
file write tf "\begin{tabular}{lcccc}" _n "\toprule" _n
file write tf " & Estimate & 95\% CI & \(p\) & Stacks \\" _n "\midrule" _n
foreach row in "A primary|b0w|Shaken MMI VI+, \(k=0\), n-weighted (district clusters)" ///
               "A primary RI|b0w|\quad randomization inference (placebo footprints)" ///
               "A no 2018-19 RI|b0w|\quad without 2018--19 stacks (RI)" ///
               "A primary|b0eq|Equal-weighted, \(k=0\)" ///
               "A primary RI|b0le12|First window opens \(\le\)12 months after shock (RI)" ///
               "A primary RI|b0gt12|First window opens \(>\)12 months after shock (RI)" ///
               "A primary|b1w|Shaken, \(k=1\)" "A primary|bm2w|Shaken, \(k=-2\) (pre-period)" ///
               "C within district|b0w|Within touched districts, \(k=0\)" "B felt|b0w|Felt MMI IV--V, \(k=0\)" {
    tokenize "`row'", parse("|")
    quietly levelsof b if spec == "`1'" & stat == "`3'" & outcome == "gate", local(bb)
    if "`bb'" == "" continue
    quietly summarize b if spec == "`1'" & stat == "`3'" & outcome == "gate", meanonly
    local b_ = r(mean)
    quietly summarize lo if spec == "`1'" & stat == "`3'" & outcome == "gate", meanonly
    local l_ = r(mean)
    quietly summarize hi if spec == "`1'" & stat == "`3'" & outcome == "gate", meanonly
    local h_ = r(mean)
    quietly summarize p_cl if spec == "`1'" & stat == "`3'" & outcome == "gate", meanonly
    local p_ = r(mean)
    quietly summarize nstacks if spec == "`1'" & stat == "`3'" & outcome == "gate", meanonly
    local n_ = cond(missing(r(mean)), "", string(r(mean), "%2.0f"))
    file write tf "`5' & " %7.4f (`b_') " & [" %7.4f (`l_') ", " %7.4f (`h_') "] & " %5.3f (`p_') " & `n_' \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* event-study figure: n-weighted coefficients by event time, district-clustered 95% CI
keep if spec == "A primary" & inlist(stat, "bm3w", "bm2w", "b0w", "b1w")
gen k = cond(stat == "bm3w", -3, cond(stat == "bm2w", -2, cond(stat == "b0w", 0, 1)))
set obs `=_N + 1'
replace k = -1 in l
replace b = 0 in l
twoway (rcap lo hi k, lcolor(gs8)) (connected b k, mcolor(black) lcolor(black)), yline(0, lpattern(dash)) ///
    xlabel(-3(1)1) xtitle("Waves relative to first post-shock recall window") ytitle("Mass brawl (pp/100)") legend(off)
graph export "5. output/figures/fig_h1_es_v3`sfx'.pdf", replace
log close
