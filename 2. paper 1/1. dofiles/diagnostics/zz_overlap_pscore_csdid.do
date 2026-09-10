********************************************************************************
* zz_overlap_pscore_csdid.do
* Covariate OVERLAP diagnostic for the CS(2021) design.
*
* Usage: do "1. dofiles/diagnostics/zz_overlap_pscore_csdid.do"
*
* WHY THIS FILE EXISTS. The DiD practitioner checklists both stop on the same
* question and the project has never answered it: "When using covariates, check
* for overlap. If control groups are small, problems with overlap will probably
* arise." The paper conditions on baseline covariates ($ctrl_base) and estimates
* with csdid method(dripw). Doubly-robust IPW leans on a propensity model, and
* if some control villages carry propensity scores near one their inverse-odds
* weights explode: the ATT is then effectively identified off a handful of
* control villages, whatever the nominal N says. Nothing in the pipeline has
* ever measured this.
*
* WHAT IS ESTIMATED. csdid with notyet controls compares, at each (g,t), cohort
* g against villages not yet treated at t. Because $ctrl_base is time-invariant
* by construction (baseline-2002 levels), the propensity score for cohort g
* against its own control pool is a CROSS-SECTIONAL object: one row per village.
* That is what is estimated here, cohort by cohort, which is the same comparison
* csdid draws its weights from.
*
* WHAT IS REPORTED, per cohort:
*   (1) support   - where the treated and control score distributions sit, and
*                   how many treated villages lie above every control village
*                   (strict support failure: no comparable control exists).
*   (2) trimming  - how much of each side a conventional [0.1, 0.9] rule removes.
*   (3) WEIGHT CONCENTRATION - the one that actually bites. Controls enter the
*       dripw estimator with odds weights p/(1-p). We report the Kish effective
*       sample size, ESS = (sum w)^2 / sum(w^2), as a percentage of the nominal
*       control count, plus the share of total control weight held by the top
*       1 percent of controls. An ESS far below the nominal N means the control
*       group is small in the only sense that matters, which is exactly the
*       failure mode the checklist warns about.
*
* This is a DIAGNOSTIC, not a re-estimation. It does not change any coefficient
* in the paper. It answers whether the covariate-adjusted estimates rest on a
* comparison that has enough common support to be credible.
*
* Output: 5. output/tables/tab_overlap_pscore_csdid.csv
*         5. output/figures/fig_overlap_pscore_csdid.pdf
*         2. log/zz_overlap_pscore_csdid.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_overlap_pscore_csdid.log", replace text

di as text _dup(78) "="
di as text "OVERLAP / COMMON SUPPORT for the CS(2021) covariate adjustment"
di as text "  $S_DATE $S_TIME"
di as text _dup(78) "="

* The covariate set the paper actually conditions csdid on. Kept verbatim from
* 08_analysis_csdid_nb2005.do:39 rather than re-derived, so the diagnostic and
* the estimator cannot drift apart. b0_contaminated is excluded there and here.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
di as text _newline "  covariates: $ctrl_base"

* ---- panel + window-aligned cohort ------------------------------------------
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta"
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    log close
    exit 601
}

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di as text _newline "  in-sample rows: " _N

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)      // never treated inside the panel

* One row per village: $ctrl_base is time-invariant, so the propensity model is
* cross-sectional and a village must not be counted seven times.
bysort village_code (year_podes): keep if _n == 1
quietly count
di as text "  villages: " r(N)

di as text _newline "  g_wave distribution (0=never, 2=always-treated, 3-8=cohorts):"
tabulate g_wave, missing

* Verify the covariates are actually present and non-degenerate before modelling
di as text _newline "  covariate availability:"
foreach v of global ctrl_base {
    capture confirm variable `v'
    if _rc {
        di as error "    `v' NOT IN PANEL - aborting"
        log close
        exit 111
    }
    quietly summarize `v'
    di as text "    " %-24s "`v'" " mean=" %9.4f r(mean) "  sd=" %9.4f r(sd) "  N=" %8.0f r(N)
}

* ---- output holder ----------------------------------------------------------
tempname R
postfile `R' str12 cohort long(n_treat n_ctrl) ///
    double(ps_t_min ps_t_p50 ps_t_max ps_c_min ps_c_p50 ps_c_max     ///
           n_above_ctrl sh_above_ctrl n_trim_t n_trim_c sh_trim      ///
           ess_ctrl ess_pct wmax_norm sh_top1) ///
    using "3. temp/_overlap_pscore.dta", replace

capture program drop _ovl
program define _ovl
    args g R lab
    * Control pool = csdid's `notyet` pool at t = g: never-treated plus cohorts
    * first treated strictly LATER than g. g_wave == 2 (always-treated) is
    * excluded because csdid drops it, and it must be excluded here too or the
    * diagnostic would describe a comparison the estimator never makes.
    tempvar smp trt
    if "`lab'" == "ever" {
        quietly gen byte `smp' = inrange(g_wave, 3, 8) | g_wave == 0
        quietly gen byte `trt' = inrange(g_wave, 3, 8) if `smp'
    }
    else {
        quietly gen byte `smp' = (g_wave == `g') | (g_wave == 0) | (g_wave > `g' & g_wave <= 8)
        quietly gen byte `trt' = (g_wave == `g') if `smp'
    }

    quietly count if `smp' & `trt' == 1
    local nt = r(N)
    quietly count if `smp' & `trt' == 0
    local nc = r(N)

    di as text _newline _dup(78) "-"
    di as text "COHORT `lab'   treated=" `nt' "   not-yet-treated controls=" `nc'
    di as text _dup(78) "-"

    if `nt' < 20 {
        di as text "  fewer than 20 treated villages - propensity model not estimated"
        exit
    }

    tempvar ps w w2
    capture noisily logit `trt' $ctrl_base if `smp', iterate(50)
    if _rc {
        di as error "  logit failed rc=" _rc " - cohort skipped"
        exit
    }
    quietly predict double `ps' if e(sample), pr

    * ---- (1) support ----
    quietly summarize `ps' if `trt' == 1, detail
    local tmin = r(min)
    local tp50 = r(p50)
    local tmax = r(max)
    quietly summarize `ps' if `trt' == 0, detail
    local cmin = r(min)
    local cp50 = r(p50)
    local cmax = r(max)

    di as text "  propensity score support"
    di as text "    treated : min=" %7.5f `tmin' "  median=" %7.5f `tp50' "  max=" %7.5f `tmax'
    di as text "    controls: min=" %7.5f `cmin' "  median=" %7.5f `cp50' "  max=" %7.5f `cmax'

    * treated villages with no comparable control anywhere above them
    quietly count if `trt' == 1 & `ps' > `cmax' & !missing(`ps')
    local nab = r(N)
    local shab = `nab' / `nt'
    di as text "    treated above the highest control score: " `nab' ///
        "  (" %5.2f (100*`shab') "%)"

    * ---- (2) conventional trimming ----
    quietly count if `trt' == 1 & !inrange(`ps', 0.1, 0.9) & !missing(`ps')
    local ntt = r(N)
    quietly count if `trt' == 0 & !inrange(`ps', 0.1, 0.9) & !missing(`ps')
    local ntc = r(N)
    local shtr = (`ntt' + `ntc') / (`nt' + `nc')
    di as text "  trimming at [0.1, 0.9]: drops " `ntt' " treated and " `ntc' " controls" ///
        "  (" %5.2f (100*`shtr') "% of the pair)"

    * ---- (3) weight concentration among controls (the binding diagnostic) ----
    * dripw gives each control the odds weight p/(1-p). Kish ESS answers how many
    * controls the weighted comparison is really worth.
    quietly gen double `w' = `ps' / (1 - `ps') if `trt' == 0 & !missing(`ps') & `ps' < 1
    quietly summarize `w'
    local sw = r(sum)
    local nw = r(N)
    local wmx = r(max)
    quietly gen double `w2' = `w'^2
    quietly summarize `w2'
    local sw2 = r(sum)

    if `sw2' > 0 {
        local ess = (`sw'^2) / `sw2'
        local esspct = 100 * `ess' / `nw'
        local wmxn = `wmx' / (`sw' / `nw')          // max weight in units of the mean

        * share of total control weight held by the heaviest 1 percent
        quietly _pctile `w', percentiles(99)
        local p99 = r(r1)
        quietly summarize `w' if `w' >= `p99'
        local shtop1 = r(sum) / `sw'

        di as text "  control weight concentration (odds weights p/(1-p))"
        di as text "    nominal controls        = " %9.0f `nw'
        di as text "    Kish effective N (ESS)  = " %9.1f `ess' ///
            "   (" %5.2f `esspct' "% of nominal)"
        di as text "    heaviest control weight = " %7.2f `wmxn' " x the mean weight"
        di as text "    weight share of top 1%  = " %5.2f (100*`shtop1') "%"
    }
    else {
        local ess = .
        local esspct = .
        local wmxn = .
        local shtop1 = .
        di as text "  control weights degenerate - concentration not computed"
    }

    post `R' ("`lab'") (`nt') (`nc') (`tmin') (`tp50') (`tmax') ///
        (`cmin') (`cp50') (`cmax') (`nab') (`shab') (`ntt') (`ntc') (`shtr') ///
        (`ess') (`esspct') (`wmxn') (`shtop1')

    * keep the score for the figure
    quietly gen double ps_`lab' = `ps' if `smp'
    quietly gen byte  trt_`lab' = `trt' if `smp'
end

* ---- the pooled comparison, then cohort by cohort ---------------------------
_ovl 0 `R' "ever"
forvalues g = 3/8 {
    _ovl `g' `R' "G`g'"
}

postclose `R'

* ---- table ------------------------------------------------------------------
preserve
    use "3. temp/_overlap_pscore.dta", clear
    order cohort n_treat n_ctrl ess_ctrl ess_pct sh_above_ctrl sh_trim wmax_norm sh_top1
    export delimited using "5. output/tables/tab_overlap_pscore_csdid.csv", replace
    di as text _newline "Saved: 5. output/tables/tab_overlap_pscore_csdid.csv"
    list cohort n_treat n_ctrl ess_pct sh_above_ctrl sh_trim, noobs clean
restore

* ---- figure: score densities, treated vs not-yet-treated --------------------
* Densities are drawn on the pooled ever-treated comparison, which is the one a
* reader can interpret without six panels. The cohort table carries the rest.
* Re-estimated inline rather than carried out of the program above: variables
* built inside an ado-style program did not survive to this point on the
* 2026-08-12 run, and a figure that silently disappears is worse than one that
* costs a second logit. This is the same model as the "ever" row of the table,
* so the figure and the table cannot drift apart.
capture drop ps_ever
capture drop trt_ever
quietly gen byte trt_ever = inrange(g_wave, 3, 8) if inrange(g_wave, 3, 8) | g_wave == 0
quietly logit trt_ever $ctrl_base
quietly predict double ps_ever if e(sample), pr

capture confirm variable ps_ever
if !_rc {
    twoway (kdensity ps_ever if trt_ever == 1, lwidth(medthick) lcolor(navy))    ///
           (kdensity ps_ever if trt_ever == 0, lwidth(medthick) lcolor(cranberry) ///
                lpattern(dash)),                                                 ///
        xtitle("Estimated propensity of first exposure")                         ///
        ytitle("Density")                                                        ///
        legend(order(1 "Ever treated (G3-G8)" 2 "Never treated") rows(1)         ///
               region(lstyle(none)))                                             ///
        graphregion(color(white)) plotregion(color(white))                       ///
        note("Propensity of ever being exposed, estimated on the baseline covariates the paper conditions on.")
    graph export "5. output/figures/fig_overlap_pscore_csdid.pdf", replace
    di as text "Saved: 5. output/figures/fig_overlap_pscore_csdid.pdf"
}
else di as error "ps_ever not created - figure skipped"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  The column that matters is ess_pct, the Kish effective sample size"
di as text "  of the control group as a percentage of its nominal size. Near 100"
di as text "  means the weighted comparison uses the controls roughly evenly and"
di as text "  overlap is not a problem. A low value means a small number of"
di as text "  control villages carry the estimate, which is the failure the"
di as text "  checklist has in mind when it says 'if control groups are small,"
di as text "  problems with overlap will probably arise'."
di as text "  sh_above_ctrl is the strict version: treated villages with a score"
di as text "  above EVERY control, for which no comparable control exists at all."
di as text _dup(78) "="
di as text "==== zz_overlap_pscore_csdid DONE  $S_DATE $S_TIME ===="
log close
