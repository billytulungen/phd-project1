version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/07_analysis_staggered.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "ESTIMATOR COMPARISON: TWFE vs CSDID vs dCdH"
di ""
di "TWFE  : reghdfe — two-way fixed effects LPM"
di "CSDID : Callaway & Sant'Anna (2021) — het.-robust ATT"
di "dCdH  : de Chaisemartin & D'Haultfoeuille — het.-robust"
di ""
di "Baselines: 2003, 2005, 2008, 2011"
di "Treatment: W2_D = L3_D_mmi6 (MMI >= VI, lagged 3 waves)"
di "Outcome : conflict_any"
di "Sample  : in_sample == 1 (KRB Medium/High)"
di ""
di "TIME NOTE: wave_num (1..N_waves) used as T for both CSDID"
di "and dCdH — evenly spaced, consistent comparison."
di "Effects = per PODES survey interval, NOT per calendar year."
di ""
di "COHORT 2008: excluded from dCdH (Helsinki Peace Accord)."
di "             CSDID handles this via ATT(g,t) decomposition."
di "             TWFE includes all cohorts."
di "============================================================"

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"
local baselines "2003 2005 2008 2011"

* Storage matrices: [E1 E2 E3 P1 P2] x [b se]
foreach base of local baselines {
    matrix TWFE_`base'  = J(1, 2, .)   // [b se] for W2_D
    matrix CSDD_`base'  = J(5, 2, .)   // ATT aggregate + event e(1)..e(3) + pre p(-1) p(-2)
    matrix DCDH_`base'  = J(5, 2, .)   // E1 E2 E3 P1 P2
}

capture mkdir "5. output/tables"
capture mkdir "5. output/figures"


foreach base of local baselines {

    di ""
    di "============================================================"
    di "BASELINE `base'"
    di "============================================================"

    use "4. cleandata/podes_mmi_b`base'.dta", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    * wave_num: ordinal survey index (1..N waves), evenly spaced
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave ordinal (evenly spaced)"

    * gvar_wave: wave_num of first treatment (0 = never treated)
    * Used for: CSDID time variable consistency with dCdH
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw_w = wave_num[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen gvar_wave = min(_fw_w)
    replace gvar_wave = 0 if missing(gvar_wave)

    * gvar_year: year_podes of first treatment (0 = never treated)
    * Used for: cohort 2008 exclusion in dCdH
    bysort id_parent_2003 (_tw year_podes): gen _fw_y = year_podes[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen gvar_year = min(_fw_y)
    replace gvar_year = 0 if missing(gvar_year)
    drop _tw _fw_w _fw_y

    gen byte excl_2008 = (gvar_year == 2008)

    di "Treatment cohort distribution (wave_num of first W2_D=1, 0=never):"
    tab gvar_wave
    qui count if excl_2008 == 1
    di "Cohort 2008 (excluded from dCdH): " r(N) " units"
    di ""

    * ── 1. TWFE ─────────────────────────────────────────────────────────────────
    di "--- TWFE ---"
    capture qui reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        mat TWFE_`base'[1,1] = _b[W2_D]
        mat TWFE_`base'[1,2] = _se[W2_D]
        di "  TWFE: b=" %7.4f _b[W2_D] " se=" %7.4f _se[W2_D] " N=" e(N)
        di "TWFE_b`base': b=" %7.4f _b[W2_D] " se=" %7.4f _se[W2_D]
    }
    else {
        di "  TWFE FAILED (r=" _rc ")"
    }

    * ── 2. CSDID ────────────────────────────────────────────────────────────────
    * CSDID only runs for b2011 (N ~5k feasible).
    * b2003/2005/2008 (N >37k) too slow — ATT(g,t) computation is O(N * G * T).
    * Comparison: CSDID (b2011) vs TWFE/dCdH (all baselines) noted in paper.
    di ""
    di "--- CSDID (Callaway & Sant'Anna) ---"
    if "`base'" == "2011" {
        capture csdid conflict_any, ///
            ivar(village_code) time(wave_num) gvar(gvar_wave) ///
            notyet
        if !_rc {
            * Aggregate ATT
            capture estat simple
            if !_rc {
                mat _cs_agg = r(table)
                mat CSDD_`base'[1,1] = _cs_agg[1,1]
                mat CSDD_`base'[1,2] = _cs_agg[2,1]
                di "  CSDID ATT(simple): b=" %7.4f _cs_agg[1,1] " se=" %7.4f _cs_agg[2,1]
            }
            else di "  CSDID estat simple failed (r=" _rc ")"

            * Event-study periods
            capture estat event
            if !_rc {
                mat _cs_ev = r(table)
                local ncols = colsof(_cs_ev)
                di "  CSDID event periods available: " `ncols'
                forval c = 1/`ncols' {
                    capture di "  t=" `c' " b=" %7.4f _cs_ev[1,`c'] " se=" %7.4f _cs_ev[2,`c']
                }
            }
            else di "  CSDID estat event failed (r=" _rc ")"

            di "CSDD_b`base': ATT=" %7.4f CSDD_`base'[1,1] " se=" %7.4f CSDD_`base'[1,2]
        }
        else {
            di "  CSDID FAILED (r=" _rc ")"
        }
    }
    else {
        di "  CSDID skipped for b`base' (N too large — see b2011 for comparison)"
    }

    * ── 3. dCdH (did_multiplegt_dyn) ───────────────────────────────────────────
    di ""
    di "--- dCdH (did_multiplegt_dyn) ---"
    capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
        if !excl_2008, effects(3) placebo(2) ///
        cluster(village_code) graph_off
    if !_rc {
        * Diagnostic: show what did_multiplegt_dyn stores
        di "  ereturn list after did_multiplegt_dyn:"
        ereturn list

        * Extract b vector — did_multiplegt_dyn stores in e(b), layout:
        * [Effect_1, Effect_2, ..., Placebo_1, Placebo_2, ...]
        capture mat _bm = e(b)
        if !_rc {
            di "  e(b) found — dim=" rowsof(_bm) "x" colsof(_bm)
            mat list _bm
            * point estimates
            forval i = 1/5 {
                capture mat DCDH_`base'[`i',1] = _bm[1,`i']
            }
        }
        else di "  e(b) not found"

        * SE: try e(se) first (some versions), then sqrt(diag(e(V)))
        capture mat _sem = e(se)
        if !_rc {
            di "  e(se) found"
            forval i = 1/5 {
                capture mat DCDH_`base'[`i',2] = _sem[1,`i']
            }
        }
        else {
            capture mat _Vm = e(V)
            if !_rc {
                forval i = 1/5 {
                    capture mat DCDH_`base'[`i',2] = sqrt(_Vm[`i',`i'])
                }
            }
            else di "  Neither e(se) nor e(V) found — SE missing"
        }

        di "  dCdH E1=" %7.4f DCDH_`base'[1,1] " (se=" %6.4f DCDH_`base'[1,2] ")"
        di "  dCdH E2=" %7.4f DCDH_`base'[2,1] " (se=" %6.4f DCDH_`base'[2,2] ")"
        di "  dCdH E3=" %7.4f DCDH_`base'[3,1] " (se=" %6.4f DCDH_`base'[3,2] ")"
        di "  dCdH P1=" %7.4f DCDH_`base'[4,1] " P2=" %7.4f DCDH_`base'[5,1]
        di "DCDH_b`base': E1=" %7.4f DCDH_`base'[1,1] ///
           " E2=" %7.4f DCDH_`base'[2,1] " E3=" %7.4f DCDH_`base'[3,1] ///
           " P1=" %7.4f DCDH_`base'[4,1] " P2=" %7.4f DCDH_`base'[5,1]
    }
    else {
        di "  dCdH FAILED (r=" _rc ")"
    }

    drop gvar_wave gvar_year excl_2008 wave_num
}


* ── COMPARISON SUMMARY ─────────────────────────────────────────────────────────

di ""
di "========================================================"
di "ESTIMATOR COMPARISON SUMMARY"
di "TWFE: coefficient on W2_D (all cohorts)"
di "CSDID: aggregate ATT(g,t) with not-yet-treated comparison"
di "dCdH: E1 = first post-treatment wave effect"
di "All: no controls in main spec"
di "========================================================"
di ""
di "Baseline | TWFE b (se)         | CSDID ATT (se)      | dCdH E1 (se)"
di "---------|---------------------|---------------------|-------------------"
foreach base of local baselines {
    di "b`base'   | " ///
       %7.4f TWFE_`base'[1,1] " (" %6.4f TWFE_`base'[1,2] ")    | " ///
       %7.4f CSDD_`base'[1,1] " (" %6.4f CSDD_`base'[1,2] ")    | " ///
       %7.4f DCDH_`base'[1,1] " (" %6.4f DCDH_`base'[1,2] ")"
}

di ""
di "dCdH dynamics (E1 E2 E3 per baseline):"
foreach base of local baselines {
    di "b`base': E1=" %7.4f DCDH_`base'[1,1] " E2=" %7.4f DCDH_`base'[2,1] ///
       " E3=" %7.4f DCDH_`base'[3,1]
}
di ""
di "dCdH placebo (P1 P2 should be ~0):"
foreach base of local baselines {
    di "b`base': P1=" %7.4f DCDH_`base'[4,1] " P2=" %7.4f DCDH_`base'[5,1]
}


* ── Export comparison table ─────────────────────────────────────────────────────

clear
qui set obs 24

gen str20 estimator = ""
gen str10 baseline  = ""
gen str5  stat      = ""
gen double b        = .
gen double se       = .
gen double lb95     = .
gen double ub95     = .

local row = 1

* TWFE rows
foreach base of local baselines {
    qui replace estimator = "TWFE"         in `row'
    qui replace baseline  = "b`base'"      in `row'
    qui replace stat      = "ATT"          in `row'
    qui replace b         = TWFE_`base'[1,1] in `row'
    qui replace se        = TWFE_`base'[1,2] in `row'
    local ++row
}

* CSDID rows
foreach base of local baselines {
    qui replace estimator = "CSDID"        in `row'
    qui replace baseline  = "b`base'"      in `row'
    qui replace stat      = "ATT"          in `row'
    qui replace b         = CSDD_`base'[1,1] in `row'
    qui replace se        = CSDD_`base'[1,2] in `row'
    local ++row
}

* dCdH rows (E1 E2 E3 P1 P2)
foreach base of local baselines {
    local labels "E1 E2 E3 P1 P2"
    forval i = 1/5 {
        local lbl : word `i' of `labels'
        qui replace estimator = "dCdH"         in `row'
        qui replace baseline  = "b`base'"      in `row'
        qui replace stat      = "`lbl'"        in `row'
        qui replace b         = DCDH_`base'[`i',1] in `row'
        qui replace se        = DCDH_`base'[`i',2] in `row'
        local ++row
    }
}

keep in 1/`=`row' - 1'
qui replace lb95 = b - 1.96 * se
qui replace ub95 = b + 1.96 * se

export excel using "5. output/tables/tab_estimator_comparison.xlsx", ///
    firstrow(variables) replace
di ""
di "Comparison table: 5. output/tables/tab_estimator_comparison.xlsx"


* ── LaTeX comparison table (TWFE vs CSDID vs dCdH, b2011 for illustration) ───
* Shows: baseline 2011, TWFE b, CSDID ATT, dCdH E1/E2/E3

capture file close _tex
file open _tex using "5. output/tables/tab_estimator_comparison.tex", write replace
file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Estimator Comparison: TWFE, CSDID, and dCdH}" _n
file write _tex "\label{tab:estimator_comparison}" _n
file write _tex "\begin{tabular}{lcccc}" _n
file write _tex "\toprule" _n
file write _tex " & \multicolumn{4}{c}{Baseline} \\" _n
file write _tex "\cmidrule(lr){2-5}" _n
file write _tex "Estimator & 2003 & 2005 & 2008 & 2011 \\" _n
file write _tex "\midrule" _n

* TWFE
file write _tex "TWFE ($\hat{\beta}$ on $W_{it}$) &" _n
foreach base of local baselines {
    local b_  = string(TWFE_`base'[1,1], "%7.4f")
    local se_ = string(TWFE_`base'[1,2], "%7.4f")
    file write _tex " `b_' &"
}
file write _tex " \\" _n
file write _tex " &"
foreach base of local baselines {
    local se_ = string(TWFE_`base'[1,2], "%7.4f")
    file write _tex " (`se_') &"
}
file write _tex " \\" _n

file write _tex "\addlinespace" _n

* CSDID
file write _tex "CSDID (Aggregate ATT) &"
foreach base of local baselines {
    local b_  = string(CSDD_`base'[1,1], "%7.4f")
    file write _tex " `b_' &"
}
file write _tex " \\" _n
file write _tex " &"
foreach base of local baselines {
    local se_ = string(CSDD_`base'[1,2], "%7.4f")
    file write _tex " (`se_') &"
}
file write _tex " \\" _n

file write _tex "\addlinespace" _n

* dCdH E1 E2 E3
foreach stat in E1 E2 E3 {
    local i = substr("`stat'",2,1)
    file write _tex "dCdH (`stat') &"
    foreach base of local baselines {
        local b_ = string(DCDH_`base'[`i',1], "%7.4f")
        file write _tex " `b_' &"
    }
    file write _tex " \\" _n
    file write _tex " &"
    foreach base of local baselines {
        local se_ = string(DCDH_`base'[`i',2], "%7.4f")
        file write _tex " (`se_') &"
    }
    file write _tex " \\" _n
    if "`stat'" != "E3" file write _tex "\addlinespace" _n
}

file write _tex "\midrule" _n
file write _tex "\multicolumn{5}{l}{\textit{Notes:} Standard errors clustered at village level.} \\" _n
file write _tex "\multicolumn{5}{l}{TWFE: village + year FE. CSDID: not-yet-treated comparison group.} \\" _n
file write _tex "\multicolumn{5}{l}{dCdH: cohort 2008 excluded (Helsinki Peace Accord). No controls in main spec.} \\" _n
file write _tex "\multicolumn{5}{l}{Time unit: PODES survey wave ($T = \text{wave\_num}$). Effects per survey interval.} \\" _n
file write _tex "\multicolumn{5}{l}{* p$<$0.1 ** p$<$0.05 *** p$<$0.01}" _n
file write _tex "\bottomrule" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n
file close _tex

di "LaTeX table: 5. output/tables/tab_estimator_comparison.tex"

log close
