version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/07_analysis_staggered.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "MAIN STAGGERED DiD — de Chaisemartin & D'Haultfoeuille"
di "did_multiplegt_dyn: Heterogeneity-robust event-study"
di ""
di "Baselines: 2003, 2005, 2008, 2011"
di "Outcome: conflict_any"
di "Treatment: W2_D = L3_D_mmi6 (MMI >= VI, lagged 3 waves)"
di ""
di "A. Main: all baselines, NO controls (feasible runtime)"
di "B. Robustness b2011: WITH controls (N ~5k, feasible)"
di ""
di "TIME NOTE: wave_num (1..N_waves) used as T — evenly spaced."
di "Effects interpreted as 'per PODES survey interval', NOT per year."
di "Cohort 2008 excluded: Helsinki Peace Accord (2005) confounds Aceh."
di "============================================================"

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* Store results for table export
* Rows: E1 E2 E3 P1 P2 | Cols: b se
foreach base in 2003 2005 2008 2011 {
    matrix DYN_`base'    = J(5, 2, .)  // main (no controls)
    matrix DYN_C_`base'  = J(5, 2, .)  // with controls (b2011 only)
}

foreach base of numlist 2003 2005 2008 2011 {

    di ""
    di "============================================================"
    di "BASELINE `base'"
    di "============================================================"

    use "4. cleandata/podes_mmi_b`base'.dta", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    * wave_num: ordinal survey index (evenly spaced, required by did_multiplegt_dyn)
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave ordinal (evenly spaced; T for dCdH)"

    * gvar: year_podes of first treatment wave (0 = never treated)
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw = year_podes[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen gvar = min(_fw)
    replace gvar = 0 if missing(gvar)
    drop _tw _fw

    * excl_2008: cohort whose first treatment was in PODES 2008 wave
    gen byte excl_2008 = (gvar == 2008)

    di "gvar distribution (first treatment year_podes, 0=never):"
    tab gvar
    qui count if excl_2008 == 1
    di "Cohort 2008 excluded: " r(N) " units"

    * ── A. MAIN: did_multiplegt_dyn, no controls ─────────────────────────────
    di ""
    di "A. Main dCdH (no controls):"
    capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
        if !excl_2008, effects(3) placebo(2) ///
        cluster(village_code) graph_off

    if !_rc {
        mat _b = e(b)
        di "  Stored e(b) — dim: " colsof(_b)

        * did_multiplegt_dyn e(b) layout: E1 E2 E3 [P1 P2] possibly after
        * Try e(b_hat) first (newer package versions), fall back to e(b)
        capture mat _bh = e(b_hat)
        if !_rc local bmat "_bh"
        else     local bmat "_b"

        capture {
            mat DYN_`base'[1,1] = `bmat'[1,1]  // E1
            mat DYN_`base'[2,1] = `bmat'[1,2]  // E2
            mat DYN_`base'[3,1] = `bmat'[1,3]  // E3
            mat DYN_`base'[4,1] = `bmat'[1,4]  // P1
            mat DYN_`base'[5,1] = `bmat'[1,5]  // P2
        }
        capture mat _V = e(V)
        if !_rc {
            capture {
                mat DYN_`base'[1,2] = sqrt(_V[1,1])
                mat DYN_`base'[2,2] = sqrt(_V[2,2])
                mat DYN_`base'[3,2] = sqrt(_V[3,3])
                mat DYN_`base'[4,2] = sqrt(_V[4,4])
                mat DYN_`base'[5,2] = sqrt(_V[5,5])
            }
        }

        di "  E1=" %7.4f DYN_`base'[1,1] " (se=" %6.4f DYN_`base'[1,2] ")"
        di "  E2=" %7.4f DYN_`base'[2,1] " (se=" %6.4f DYN_`base'[2,2] ")"
        di "  E3=" %7.4f DYN_`base'[3,1] " (se=" %6.4f DYN_`base'[3,2] ")"
        di "  P1=" %7.4f DYN_`base'[4,1] " (se=" %6.4f DYN_`base'[4,2] ")"
        di "  P2=" %7.4f DYN_`base'[5,1] " (se=" %6.4f DYN_`base'[5,2] ")"
        di "DCDH_MAIN_b`base': E1=" %7.4f DYN_`base'[1,1] ///
           " E2=" %7.4f DYN_`base'[2,1] " E3=" %7.4f DYN_`base'[3,1] ///
           " P1=" %7.4f DYN_`base'[4,1] " P2=" %7.4f DYN_`base'[5,1]
    }
    else {
        di "  A. did_multiplegt_dyn FAILED (r=" _rc ")"
    }

    * ── B. ROBUSTNESS b2011: with controls ───────────────────────────────────
    if `base' == 2011 {
        di ""
        di "B. Robustness dCdH b2011 (with controls):"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off

        if !_rc {
            capture mat _bh2 = e(b_hat)
            if !_rc local bmat2 "_bh2"
            else {
                capture mat _b2 = e(b)
                if !_rc local bmat2 "_b2"
                else    local bmat2 ""
            }

            if "`bmat2'" != "" {
                capture {
                    mat DYN_C_2011[1,1] = `bmat2'[1,1]
                    mat DYN_C_2011[2,1] = `bmat2'[1,2]
                    mat DYN_C_2011[3,1] = `bmat2'[1,3]
                    mat DYN_C_2011[4,1] = `bmat2'[1,4]
                    mat DYN_C_2011[5,1] = `bmat2'[1,5]
                }
                capture mat _V2 = e(V)
                if !_rc {
                    capture {
                        mat DYN_C_2011[1,2] = sqrt(_V2[1,1])
                        mat DYN_C_2011[2,2] = sqrt(_V2[2,2])
                        mat DYN_C_2011[3,2] = sqrt(_V2[3,3])
                        mat DYN_C_2011[4,2] = sqrt(_V2[4,4])
                        mat DYN_C_2011[5,2] = sqrt(_V2[5,5])
                    }
                }
                di "  E1=" %7.4f DYN_C_2011[1,1] " (se=" %6.4f DYN_C_2011[1,2] ")"
                di "  E2=" %7.4f DYN_C_2011[2,1] " (se=" %6.4f DYN_C_2011[2,2] ")"
                di "  E3=" %7.4f DYN_C_2011[3,1] " (se=" %6.4f DYN_C_2011[3,2] ")"
                di "  P1=" %7.4f DYN_C_2011[4,1] " (se=" %6.4f DYN_C_2011[4,2] ")"
                di "  P2=" %7.4f DYN_C_2011[5,1] " (se=" %6.4f DYN_C_2011[5,2] ")"
                di "DCDH_CTRL_b2011: E1=" %7.4f DYN_C_2011[1,1] ///
                   " E2=" %7.4f DYN_C_2011[2,1] " E3=" %7.4f DYN_C_2011[3,1] ///
                   " P1=" %7.4f DYN_C_2011[4,1] " P2=" %7.4f DYN_C_2011[5,1]
            }
            else {
                di "  B. ran but matrix not found — check ereturn list"
            }
        }
        else {
            di "  B. with-controls FAILED (r=" _rc ")"
        }
    }

    drop gvar excl_2008 wave_num
}


* ── COEFFICIENT SUMMARY ────────────────────────────────────────────────────────

di ""
di "========================================================"
di "dCdH COEFFICIENT SUMMARY (main = no controls)"
di "effects = per PODES survey interval (not per year)"
di "========================================================"
di ""
di "Baseline | E1 (se)          E2 (se)          E3 (se)"
di "---------|--------------------------------------------------"
foreach base of numlist 2003 2005 2008 2011 {
    di "b`base'   | " ///
       %7.4f DYN_`base'[1,1] " (" %6.4f DYN_`base'[1,2] ")   " ///
       %7.4f DYN_`base'[2,1] " (" %6.4f DYN_`base'[2,2] ")   " ///
       %7.4f DYN_`base'[3,1] " (" %6.4f DYN_`base'[3,2] ")"
}
di ""
di "Placebo (parallel trends test):"
di "Baseline | P1 (se)          P2 (se)"
di "---------|----------------------------------"
foreach base of numlist 2003 2005 2008 2011 {
    di "b`base'   | " ///
       %7.4f DYN_`base'[4,1] " (" %6.4f DYN_`base'[4,2] ")   " ///
       %7.4f DYN_`base'[5,1] " (" %6.4f DYN_`base'[5,2] ")"
}
di ""
di "b2011 robustness (with controls):"
di "  E1=" %7.4f DYN_C_2011[1,1] " E2=" %7.4f DYN_C_2011[2,1] ///
   " E3=" %7.4f DYN_C_2011[3,1]
di "  P1=" %7.4f DYN_C_2011[4,1] " P2=" %7.4f DYN_C_2011[5,1]


* ── Export results table to Excel ─────────────────────────────────────────────
* Build a dataset with all results for putexcel

capture mkdir "5. output/tables"

clear
qui set obs 25
gen str20 estimator = ""
gen str10 baseline  = ""
gen str5  stat      = ""
gen double b        = .
gen double se       = .

local row = 1
foreach base of numlist 2003 2005 2008 2011 {
    foreach i of numlist 1/5 {
        local lbl = cond(`i' <= 3, "E`i'", "P" + string(`i' - 3))
        qui replace estimator = "dCdH (no controls)"    in `row'
        qui replace baseline  = "b`base'"               in `row'
        qui replace stat      = "`lbl'"                 in `row'
        qui replace b         = DYN_`base'[`i', 1]      in `row'
        qui replace se        = DYN_`base'[`i', 2]      in `row'
        local ++row
    }
}
* b2011 with controls
foreach i of numlist 1/5 {
    local lbl = cond(`i' <= 3, "E`i'", "P" + string(`i' - 3))
    qui replace estimator = "dCdH (with controls)" in `row'
    qui replace baseline  = "b2011"                in `row'
    qui replace stat      = "`lbl'"                in `row'
    qui replace b         = DYN_C_2011[`i', 1]     in `row'
    qui replace se        = DYN_C_2011[`i', 2]     in `row'
    local ++row
}

keep in 1/`=`row' - 1'
gen double lb95 = b - 1.96 * se
gen double ub95 = b + 1.96 * se

export excel using "5. output/tables/tab_dcdh_results.xlsx", ///
    firstrow(variables) replace
di "Results exported: 5. output/tables/tab_dcdh_results.xlsx"

log close
