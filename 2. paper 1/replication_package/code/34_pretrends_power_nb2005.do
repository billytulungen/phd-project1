********************************************************************************
* 34_pretrends_power_nb2005.do
* ROTH (2022, "Pretest with Caution") power analysis of the pre-trend test.
*
* Created 2026-07-20. The paper's identification defence leans on the fact that
* the definition-stable WARGA outcome passes its pre-trend test while the
* composite does not. Roth's point is that PASSING a pre-trend test is weak
* evidence when the test has little power: conditioning on passing both selects
* on noise and biases the post-treatment estimate. HonestDiD (already in the
* paper) answers a different question, namely how large a violation the sign can
* survive; it does not say whether the test could have detected one.
*
* This file supplies, for each outcome:
*   (1) the linear pre-trend slope against which the pre-test has 50% power;
*   (2) the distortion from conditioning on passing, evaluated at that slope
*       (expected post-treatment bias, and the probability of passing).
*
* Event study: Sun-Abraham interaction-weighted (heterogeneity-robust), the same
* estimator as 08_analysis_sunab_nb2005.do, but with the leads UNBINNED so that
* pretrends sees evenly spaced pre-periods, which its linear-trend model assumes.
*
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta
* Output: 2. log/34_pretrends_power_nb2005.log
*         5. output/tables/tab_pretrends_power_nb2005.csv
*         5. output/figures/fig_pretrends_{sa,cs}_{any,warga}_nb2005.pdf
*
* Revised 2026-07-25: (i) added the 80% power slope alongside 50%; (ii) added the
*   README-style visualisation (hypothesised linear violation in red, expected
*   coefficients conditional on the pre-test not rejecting in dashed blue);
*   (iii) FIXED a silent bug: the Bayes factor and likelihood ratio were read as
*   r(BayesFactor) and r(LikelihoodRatio), names the package never returns, so
*   neither was ever recorded on any earlier run. They are r(Bayes) and r(LR).
*   (iv) graph export moved after all r() reads, since it can clear r().
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/34_pretrends_power_nb2005.log", replace text

di as text "==== Roth (2022) pretrends power analysis — $S_DATE $S_TIME ===="

capture which pretrends
if _rc {
    di as error "pretrends not installed — net install pretrends, from(...)"
    log close
    exit 199
}
capture which eventstudyinteract
if _rc {
    di as error "eventstudyinteract not installed"
    log close
    exit 199
}

* ---- panel + windowed first-exposure cohort (same construction as the paper) ----
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

* always-treated (first exposure at or before the 2005 baseline wave) are not
* identified under this design and are dropped, exactly as elsewhere
drop if g_wave == 2

gen cohort = g_wave
replace cohort = . if g_wave == 0
gen byte never_treat = (g_wave == 0)
xtset village_code year_podes

gen rel_time = wave_num - cohort

* ---- UNBINNED leads so the pre-periods are evenly spaced ----
* pretrends models a LINEAR pre-trend across consecutive pre-periods; a binned
* endpoint ("<= -3") is not a single period and would misstate the spacing.
gen byte g_Tm3 = (rel_time == -3) & !never_treat
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time ==  0) & !never_treat
gen byte g_Tp1 = (rel_time ==  1) & !never_treat
gen byte g_Tp2 = (rel_time ==  2) & !never_treat
gen byte g_Tp3 = (rel_time >=  3) & !never_treat & !missing(rel_time)

di as text ""
di as text "Event-time cell sizes (reference period is rel_time == -1):"
foreach v in g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3 {
    quietly count if `v' == 1
    di as text "  `v': " r(N)
}

* ---- postfile for the summary table ----
tempname pf
postfile `pf' str24 outcome str24 quantity double value ///
    using "3. temp/pretrends_power_nb2005.dta", replace

foreach y in conflict_any conflict_warga {

    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Roth (2022) pretrends — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    capture noisily eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc {
        di as error "  eventstudyinteract failed for `y' rc=" _rc
        continue
    }

    matrix b_iw = e(b_iw)
    matrix V_iw = e(V_iw)

    * pretrends expects the event-study vector with the reference period omitted
    * and the pre-periods FIRST. Our ordering is already Tm3, Tm2, Tp0..Tp3.
    local npre = 2

    di as text ""
    di as text "  event-study vector passed to pretrends (numpre = `npre'):"
    local nms "Tm3 Tm2 Tp0 Tp1 Tp2 Tp3"
    local i = 1
    foreach nm of local nms {
        di as text "    `nm' = " %9.5f b_iw[1,`i'] "   SE = " %8.5f sqrt(V_iw[`i',`i'])
        local ++i
    }

    * ---- (1) slope detectable with 50 percent power ----
    di as text ""
    di as text "  ---- (1) linear pre-trend slope with 50% power ----"
    capture noisily pretrends, power(0.50) numpre(`npre') b(b_iw) v(V_iw)
    if !_rc {
        local slope50 = r(slope)
        di as text "    RESULT `y' slope50 = " %9.6f `slope50'
        post `pf' ("`y'") ("slope_power50") (`slope50')

        * 80% power as well: Roth's README notes the threshold is the researcher's
        * choice, and 80% is the conventional RCT-style minimum detectable effect.
        capture noisily pretrends, power(0.80) numpre(`npre') b(b_iw) v(V_iw)
        if !_rc {
            di as text "    RESULT `y' slope80 = " %9.6f r(slope)
            post `pf' ("`y'") ("slope_power80") (r(slope))
        }

        * ---- (2) distortion from conditioning on passing, at that slope ----
        di as text ""
        di as text "  ---- (2) conditioning on passing the pre-test, at slope50 ----"
        capture noisily pretrends, slope(`slope50') numpre(`npre') b(b_iw) v(V_iw) coefplot ///
            title("Roth (2022) pre-trend power: Sun-Abraham, `y'") ///
            subtitle("Red: linear violation the pre-test detects half the time") ///
            xtitle("Waves relative to first exposure") ytitle("Coefficient")
        if !_rc {
            di as text ""
            di as text "    -- returned results from pretrends slope() --"
            return list
            * Roth reports: power of the pre-test against this trend, the
            * probability of passing it, and the expected post-treatment
            * coefficients CONDITIONAL on having passed.
            capture confirm matrix r(results)
            if !_rc {
                matrix _pt = r(results)
                matrix list _pt
                * column 6 is meanAfterPretesting: the expected coefficient
                * CONDITIONAL on having passed the pre-test, when the true trend
                * is the slope the test detects only half the time. Row 4 is t=0.
                local bias0 = _pt[4,6]
                local bias1 = _pt[5,6]
                di as text "    RESULT `y' condbias_t0 = " %9.6f `bias0'
                di as text "    RESULT `y' condbias_t1 = " %9.6f `bias1'
                post `pf' ("`y'") ("condbias_t0") (`bias0')
                post `pf' ("`y'") ("condbias_t1") (`bias1')
                * observed t0 for the comparison the paper needs
                local obs0 = _pt[4,2]
                di as text "    RESULT `y' observed_t0 = " %9.6f `obs0'
                post `pf' ("`y'") ("observed_t0") (`obs0')
            }
            * FIXED 2026-07-25: these were named BayesFactor / LikelihoodRatio,
            * which the package never returns, so both were silently skipped on
            * every prior run. pretrends returns r(Power), r(Bayes), r(LR).
            foreach s in Power Bayes LR {
                capture confirm scalar r(`s')
                if !_rc {
                    di as text "    RESULT `y' `s' = " %9.6f r(`s')
                    post `pf' ("`y'") ("`s'") (r(`s'))
                }
            }
            * Export LAST: graph export can clear r(), so every r() result above
            * must be read before this point.
            capture graph export ///
                "5. output/figures/fig_pretrends_sa_`=cond("`y'"=="conflict_warga","warga","any")'_nb2005.pdf", replace
            if _rc == 0 di as text "    Saved figure: fig_pretrends_sa_...pdf"
        }
    }
    else di as error "  pretrends power failed for `y' rc=" _rc
}

* ═══════════════════════════════════════════════════════════════════════════
* SAME ANALYSIS ON THE PRIMARY ESTIMATOR, CS(2021)   [added 2026-07-20]
* ═══════════════════════════════════════════════════════════════════════════
* csdid leaves the raw ATT(g,t) vector in e(b), but csdid_estat event stores the
* AGGREGATED event study in r(bb) / r(vv). Those are what pretrends needs, so the
* power analysis can be run on the estimator the paper actually calls primary.
* This also gives THREE evenly spaced pre-periods (Tm3, Tm2, Tm1) against the
* two the binned Sun-Abraham spec allows, so the linear-trend model is better
* supported here than in the SA version above.

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

foreach y in conflict_any conflict_warga {

    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Roth (2022) pretrends on CS(2021) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    set seed 42
    * long2 REQUIRED: csdid's default uses SHORT pre-treatment gaps, so the leads
    * are period-to-period changes and the t-1 reference is reported rather than
    * omitted. pretrends models a linear violation in an event study of deviations
    * from ONE omitted reference period. Verified in diag_csdid_basegap_nb2005.do.
    * Every earlier CS run in this file used the default and therefore fed
    * pretrends the wrong object; those numbers are superseded.
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "  csdid failed for `y' rc=" _rc
        continue
    }
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "  csdid_estat event failed rc=" _rc
        continue
    }

    matrix bcs = r(bb)
    matrix vcs = r(vv)
    local Kcs = colsof(bcs)
    local cncs : colnames bcs
    di as text "  CS event-study vector (K = `Kcs'): `cncs'"

    * count pre-periods from the names rather than assuming
    local npre_cs = 0
    forvalues j = 1/`Kcs' {
        local nm : word `j' of `cncs'
        if strpos("`nm'", "m") local ++npre_cs
    }
    di as text "  detected numpre = `npre_cs'"

    di as text ""
    di as text "  ---- slope with 50% power (CS primary) ----"
    capture noisily pretrends, power(0.50) numpre(`npre_cs') b(bcs) v(vcs)
    if !_rc {
        local s50cs = r(slope)
        di as text "    RESULT CS `y' slope50 = " %9.6f `s50cs'
        post `pf' ("cs_`y'") ("slope_power50") (`s50cs')

        capture noisily pretrends, power(0.80) numpre(`npre_cs') b(bcs) v(vcs)
        if !_rc {
            di as text "    RESULT CS `y' slope80 = " %9.6f r(slope)
            post `pf' ("cs_`y'") ("slope_power80") (r(slope))
        }

        * Visualisation as in the pretrends README: the hypothesised linear
        * violation in red, and in dashed blue what the coefficients would look
        * like ON AVERAGE conditional on the pre-test not rejecting, if that
        * violation were the truth. Three evenly spaced CS pre-periods support the
        * linear-trend model better than the binned Sun-Abraham leads above.
        capture noisily pretrends, slope(`s50cs') numpre(`npre_cs') b(bcs) v(vcs) coefplot ///
            title("Roth (2022) pre-trend power: CS(2021) primary, `y'") ///
            subtitle("Red: linear violation detected only half the time") ///
            xtitle("Waves relative to first exposure") ytitle("Coefficient")
        if !_rc {
            capture confirm matrix r(results)
            if !_rc {
                matrix ptcs = r(results)
                matrix list ptcs
                * first post-treatment row is numpre+2 (pre rows, then the
                * normalised reference row, then the post rows)
                local r0 = `npre_cs' + 2
                di as text "    RESULT CS `y' condbias_t0 = " %9.6f ptcs[`r0',6]
                di as text "    RESULT CS `y' observed_t0 = " %9.6f ptcs[`r0',2]
                post `pf' ("cs_`y'") ("condbias_t0") (ptcs[`r0',6])
                post `pf' ("cs_`y'") ("observed_t0") (ptcs[`r0',2])
            }
            foreach s in Power Bayes LR {
                capture confirm scalar r(`s')
                if !_rc {
                    di as text "    RESULT CS `y' `s' = " %9.6f r(`s')
                    post `pf' ("cs_`y'") ("`s'") (r(`s'))
                }
            }
            * Export LAST: graph export can clear r().
            capture graph export ///
                "5. output/figures/fig_pretrends_cs_`=cond("`y'"=="conflict_warga","warga","any")'_nb2005.pdf", replace
            if _rc == 0 di as text "    Saved figure: fig_pretrends_cs_...pdf"
        }
    }
    else di as error "  pretrends failed on CS for `y' rc=" _rc
}

postclose `pf'

preserve
    use "3. temp/pretrends_power_nb2005.dta", clear
    list, noobs clean
    export delimited using "5. output/tables/tab_pretrends_power_nb2005.csv", replace
    di as text "  Saved: 5. output/tables/tab_pretrends_power_nb2005.csv"
restore

di as text ""
di as text "34_pretrends_power_nb2005.do DONE $S_DATE $S_TIME"
log close
