********************************************************************************
* 91_honestdid_v3.do
* EXPLORATORY (not in PAP v3; see quality_reports/PAP_v3_deviations.md): sensitivity of the H1 estimate to
* violations of parallel trends (Rambachan and Roth 2023, relative magnitudes, honestdid). Re-estimates the PAP v3
* primary specification exactly as 82_ (h1est, spec A), then builds composition-constant n-weighted aggregates of the
* k = -2 and k = 0 coefficients over the episodes that have a k = -2 bin (8 episodes; 5 without the 2018-19
* episodes), with their covariance from the district-clustered VCV (L V L'). Robust 95% intervals for
* Mbar = 0, 0.25, ..., 2: the post-shock violation may be up to Mbar times the pre-shock one.
* Limitation: district-clustered inference, not placebo footprints; one pre-shock period.
* Output: 5. output/tables/honestdid_v3.csv, tab_honestdid_v3.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/91_honestdid_v3.log", replace text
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
which honestdid

* ── primary specification, as in 82_ ────────────────────────────────────────
use "4. cleandata/stack_v3_a3.dta", clear
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
summarize sidx, meanonly
local S = r(max)
forvalues j = 1/`S' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
    quietly summarize stack if sidx == `j', meanonly
    local st_`j' = r(mean)
}
gen byte s_A = cls != 1
h1est conflict_gate, grp(treated) fe(spw) touse(s_A) pfx(qA)
local J "`r(J)'"
foreach j of local J {
    local n`j' = r(n`j')
}
di as result "  RESULT primary b0w (check against 82_: -0.0073919) = " %10.7f r(b0w_b)
assert abs(r(b0w_b) - (-0.0073918737)) < 1e-8
tempname B V
matrix `B' = e(b)
matrix `V' = e(V)
local K = colsof(`B')

tempname R
postfile `R' str10 sample double(mbar lb ub b_pre b_post se_post) int(neps) using "`c(tmpdir)'/hd.dta", replace

foreach sample in all nonpand {
    * episodes with an identified k = -2 bin (and k = 0)
    local P ""
    local den = 0
    foreach j of local J {
        local ok = 1
        if "`sample'" == "nonpand" & inlist(`st_`j'', 201807281, 201809281, 201909251) local ok = 0
        capture local s2 = _se[qA`j'_m2]
        if _rc local ok = 0
        else if `s2' < 1e-8 local ok = 0
        capture local s0 = _se[qA`j'_0]
        if _rc local ok = 0
        else if `s0' < 1e-8 local ok = 0
        if `ok' {
            local P "`P' `j'"
            local den = `den' + `n`j''
        }
    }
    local np : word count `P'
    di as result "  RESULT `sample': episodes with k = -2 = `np' (sidx: `P')"
    tempname L bb VV
    matrix `L' = J(2, `K', 0)
    foreach j of local P {
        matrix `L'[1, colnumb(`B', "qA`j'_m2")] = `n`j'' / `den'
        matrix `L'[2, colnumb(`B', "qA`j'_0")] = `n`j'' / `den'
    }
    matrix `bb' = (`L' * `B'')'
    matrix `VV' = `L' * `V' * `L''
    local bpre = `bb'[1, 1]
    local bpost = `bb'[1, 2]
    local sepost = sqrt(`VV'[2, 2])
    di as result "  RESULT `sample': k = -2 aggregate = " %9.5f `bpre' " (" %8.5f sqrt(`VV'[1, 1]) ")" ///
        " | k = 0 aggregate = " %9.5f `bpost' " (" %8.5f `sepost' ")"
    post `R' ("`sample'") (-1) (`bpost' - 1.96 * `sepost') (`bpost' + 1.96 * `sepost') (`bpre') (`bpost') (`sepost') (`np')
    honestdid, numpre(1) b(`bb') vcov(`VV') mvec(0(0.25)2) delta(rm) gridpoints(2000) mata(hd_`sample')
    tempname CI
    mata: st_matrix("`CI'", hd_`sample'.CI)
    matrix list `CI'
    forvalues r = 1/`=rowsof(`CI')' {
        * columns of CI (honestdid.ado: plotmatrix[., 1] = M, [., 2::3] = lb, ub); row 1 is the original interval
        post `R' ("`sample'") (`CI'[`r', 1]) (`CI'[`r', 2]) (`CI'[`r', 3]) (`bpre') (`bpost') (`sepost') (`np')
    }
}
postclose `R'

use "`c(tmpdir)'/hd.dta", clear
format lb ub b_pre b_post se_post %9.5f
list, noobs sepby(sample)
export delimited using "5. output/tables/honestdid_v3.csv", replace

* ── table: original interval (mbar = -1 row) and robust intervals ──────────
file open tf using "5. output/tables/tab_honestdid_v3.tex", write replace
file write tf "\begin{tabular}{lcc}" _n "\toprule" _n
file write tf " & Episodes with a \(k=-2\) wave & Without 2018--19 episodes \\" _n "\midrule" _n
foreach st in b_pre b_post {
    local lab = cond("`st'" == "b_pre", "\(k=-2\) coefficient (pre-shock)", "\(k=0\) coefficient")
    quietly summarize `st' if sample == "all", meanonly
    local a = r(mean)
    quietly summarize `st' if sample == "nonpand", meanonly
    local c = r(mean)
    file write tf "`lab' & " %7.4f (`a') " & " %7.4f (`c') " \\" _n
}
quietly summarize neps if sample == "all", meanonly
local a = r(mean)
quietly summarize neps if sample == "nonpand", meanonly
local c = r(mean)
file write tf "Episodes & " %2.0f (`a') " & " %2.0f (`c') " \\" _n "\midrule" _n
file write tf "\multicolumn{3}{l}{\emph{95 percent interval for the \(k=0\) effect}} \\" _n
levelsof mbar, local(ms)
foreach m of local ms {
    local lab = cond(`m' < 0, "Parallel trends (district clusters)", "\(\bar{M} = " + strofreal(`m', "%4.2f") + "\)")
    quietly summarize lb if sample == "all" & abs(mbar - `m') < 1e-9, meanonly
    local la = r(mean)
    quietly summarize ub if sample == "all" & abs(mbar - `m') < 1e-9, meanonly
    local ua = r(mean)
    quietly summarize lb if sample == "nonpand" & abs(mbar - `m') < 1e-9, meanonly
    local lc = r(mean)
    quietly summarize ub if sample == "nonpand" & abs(mbar - `m') < 1e-9, meanonly
    local uc = r(mean)
    file write tf "`lab' & [" %7.4f (`la') ", " %7.4f (`ua') "] & [" %7.4f (`lc') ", " %7.4f (`uc') "] \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
di as result "  RESULT done"
log close
