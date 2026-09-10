********************************************************************************
* 95_overlap.do
* DiD checklist item 7: with covariates, is there OVERLAP?
*
* Usage: do "1. dofiles/12_reanchor_native/95_overlap.do"
*
* WHY THIS MATTERS HERE, AND WHY IT WAS MISSING. Every CS(2021) estimate we
* report uses method(dripw), which is doubly-robust inverse-probability
* weighting. It therefore fits a propensity score for each (cohort, period)
* comparison and weights controls by p/(1-p). When the treated group is small
* relative to the covariate space, some controls get scores near 1 and their
* weights explode, so a handful of villages can drive the whole estimate. The
* checklist warns about this precisely for small comparison groups, and our
* later anchors are exactly that case: v2011 identifies from 1,544 switchers,
* v2008 from about 2,900. Until now we had never looked at a single propensity
* score, so we could not tell whether those estimates rest on real comparisons
* or on extrapolation.
*
* WHAT IS COMPUTED. For each cohort g, a logit of "belongs to cohort g" on the
* seven baseline covariates, fitted on cohort g plus the villages not yet
* treated at g, using one observation per village. Then:
*   - the distribution of the fitted score in each group
*   - the share of CONTROLS with a score above the treated maximum, and vice
*     versa (mass outside common support)
*   - the largest IPW weight p/(1-p) any single control receives, and the share
*     of total control weight carried by the top 1% of controls
* A weight concentration above roughly 20% in the top 1% means a few villages
* are doing the work of thousands, which is the failure the checklist predicts.
*
* Output: 5. output/tables/tab_overlap.csv
********************************************************************************
version 19
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/95_overlap.log", replace text

local ANCHORS  "2003 2005 2008 2011"
local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"

tempname O
postfile `O' str8 anchor int coh_wave double(n_treat n_ctrl ///
    p_treat_mean p_ctrl_mean p_treat_max share_ctrl_above_tmax ///
    max_w top1pct_wshare) using "3. temp/_overlap.dta", replace

foreach A of local ANCHORS {

    local PANEL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] not built — skipped"
        continue
    }

    local WAVES ""
    foreach w of local ALLWAVES {
        if `w' >= `A' local WAVES "`WAVES' `w'"
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'"
    di as text _dup(78) "="

    use "`PANEL'", clear
    keep if in_sample == 1
    * one row per village: the propensity score is a village-level object
    bysort village_code: keep if _n == 1
    capture unab B0 : b0_*
    if _rc {
        di as error "  no baseline covariates — skipped"
        continue
    }

    qui levelsof g_wave, local(GG)
    foreach g of local GG {
        if `g' <= 2 continue          // cohort 2 is always-treated, never compared
        local pos = `g' - 1
        local cw : word `pos' of `WAVES'
        if "`cw'" == "" continue

        * treated = this cohort; controls = not yet treated when g is treated,
        * which is what `notyet` uses: later cohorts plus the never-exposed.
        capture drop _T
        capture drop _use
        capture drop _ps
        capture drop _w
        gen byte _T = (g_wave == `g')
        gen byte _use = (g_wave == `g') | (g_wave == 0) | (g_wave > `g')
        qui count if _T == 1 & _use == 1
        local nt = r(N)
        qui count if _T == 0 & _use == 1
        local nc = r(N)
        if `nt' < 20 | `nc' < 20 continue

        capture noisily logit _T `B0' if _use == 1, iter(50)
        if _rc {
            di as error "  cohort `cw': logit failed rc=" _rc
            continue
        }
        capture predict double _ps if _use == 1, pr
        if _rc continue

        qui summ _ps if _T == 1 & _use == 1, detail
        local pt_mean = r(mean)
        local pt_max  = r(max)
        qui summ _ps if _T == 0 & _use == 1
        local pc_mean = r(mean)

        qui count if _T == 0 & _use == 1 & _ps > `pt_max' & !mi(_ps)
        local above = r(N)
        local sh_above = `above' / `nc'

        * IPW weight the dripw estimator gives each control
        gen double _w = _ps / (1 - _ps) if _T == 0 & _use == 1 & _ps < 1
        qui summ _w
        local wmax = r(max)
        local wsum = r(sum)
        * share of total control weight held by the heaviest 1% of controls
        qui count if !mi(_w)
        local nw = r(N)
        local ntop = ceil(0.01 * `nw')
        gsort -_w
        qui summ _w in 1/`ntop'
        local topshare = cond(`wsum' > 0, r(sum) / `wsum', .)

        di as text "  cohort `cw': treated=" %6.0f `nt' "  controls=" %7.0f `nc'
        di as text "     pscore  treated mean=" %6.4f `pt_mean' "  max=" %6.4f `pt_max' ///
            "   control mean=" %6.4f `pc_mean'
        di as text "     controls above treated max: " %6.0f `above' " (" %5.2f 100*`sh_above' "%)"
        di as text "     max IPW weight=" %9.2f `wmax' ///
            "   top 1% of controls hold " %5.1f 100*`topshare' "% of weight"

        post `O' ("`A'") (`cw') (`nt') (`nc') (`pt_mean') (`pc_mean') (`pt_max') ///
            (`sh_above') (`wmax') (`topshare')
    }
}

postclose `O'

use "3. temp/_overlap.dta", clear
if _N == 0 {
    di as error "no overlap rows produced"
    log close
    exit 459
}

di as text _newline(2) _dup(78) "="
di as text "OVERLAP VERDICT"
di as text _dup(78) "="
gen byte flag_conc = (top1pct_wshare > 0.20) & !mi(top1pct_wshare)
gen byte flag_supp = (share_ctrl_above_tmax > 0.05) & !mi(share_ctrl_above_tmax)
list anchor coh_wave n_treat n_ctrl p_treat_max share_ctrl_above_tmax ///
     max_w top1pct_wshare flag_conc flag_supp, noobs sepby(anchor) abbrev(12)

qui count if flag_conc == 1
di as text _newline "  cohorts where the top 1% of controls hold >20% of the weight: " r(N) " of " _N
qui count if flag_supp == 1
di as text "  cohorts with >5% of controls outside the treated support        : " r(N) " of " _N

export delimited using "5. output/tables/tab_overlap.csv", replace
di as text _newline "Saved: 5. output/tables/tab_overlap.csv"
di as text "==== 95_overlap DONE  $S_DATE $S_TIME ===="
log close
