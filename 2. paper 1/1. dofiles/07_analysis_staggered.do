version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/07_analysis_staggered.log", replace text

* ==============================================================================
* 07_analysis_staggered.do
* Purpose : Staggered DiD estimator comparison — TWFE vs CS2021 vs dCdH
*
* Baselines (PRIMARY first):
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta         (8-wave comparison)
*
* Treatment: W2_D = L3_D_mmi6 (MMI >= VI, lagged 3 waves)
* Outcome  : conflict_any
* Sample   : in_sample == 1 (KRB Medium/High)
*
* TIME NOTE: wave_num (1..N_waves) used as T for CSDID and dCdH.
*   Effects = per PODES survey interval, NOT per calendar year.
* COHORT 2008: excluded from dCdH (Helsinki Peace Accord).
* CSDID: run for nb2011 only (N ~200k — feasible runtime).
*   Other baselines: TWFE + dCdH only.
*
* Output:
*   5. output/tables/tab_estimator_comparison.xlsx
*   5. output/tables/tab_estimator_comparison.tex
*   2. log/07_analysis_staggered.log
* ==============================================================================

di as text _dup(60) "="
di as text "07_analysis_staggered.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* ── Baseline definitions ──────────────────────────────────────────────────────
local b_tags  "nb2005 nb2008 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"   // override from 00_master.do
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003, 8 waves"

* Storage matrices: [b se]
foreach tag of local b_tags {
    matrix TWFE_`tag' = J(1, 2, .)
    matrix CSDD_`tag' = J(5, 2, .)
    matrix DCDH_`tag' = J(5, 2, .)
}

capture mkdir "5. output/tables"
capture mkdir "5. output/figures"


* ==============================================================================
* MAIN LOOP
* ==============================================================================

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    use "`bfile'", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    * wave_num: ordinal survey index (evenly spaced for CSDID/dCdH)
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave ordinal (evenly spaced T)"

    * gvar_wave: wave_num of FIRST treatment wave (0 = never treated)
    * min() across W2_D==1 rows gives FIRST treatment, not last
    gen _fw_w = wave_num if W2_D == 1
    bysort id_parent_2003: egen gvar_wave = min(_fw_w)
    replace gvar_wave = 0 if missing(gvar_wave)

    * gvar_year: calendar year of FIRST treatment (for cohort 2008 exclusion)
    gen _fw_y = year_podes if W2_D == 1
    bysort id_parent_2003: egen gvar_year = min(_fw_y)
    replace gvar_year = 0 if missing(gvar_year)
    drop _fw_w _fw_y

    gen byte excl_2008 = (gvar_year == 2008)

    di as text "  Treatment cohort distribution (wave_num of first W2_D=1):"
    tab gvar_wave
    quietly count if excl_2008 == 1
    di as text "  Cohort 2008 (excluded from dCdH): " r(N)

    * ── 1. TWFE ───────────────────────────────────────────────────────────────
    di as text _newline "--- TWFE ---"
    capture qui reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        mat TWFE_`tag'[1,1] = _b[W2_D]
        mat TWFE_`tag'[1,2] = _se[W2_D]
        di as text "  TWFE: b=" %7.4f _b[W2_D] "  se=" %7.4f _se[W2_D] "  N=" e(N)
    }
    else di as text "  TWFE FAILED (rc=" _rc ")"

    * ── 2. CSDID (nb2011 only — feasible N ~200k) ────────────────────────────
    di as text _newline "--- CSDID (Callaway & Sant'Anna 2021) ---"
    if "`tag'" == "nb2011" {
        * NOTE: csdid requires Stata's csdid package AND R's DRDID package.
        * Install R DRDID: open R, run: install.packages("DRDID")
        * Python's d2cml-ai/DRDID does NOT enable Stata csdid — it is a separate package.
        capture csdid conflict_any, ///
            ivar(village_code) time(wave_num) gvar(gvar_wave) notyet
        if !_rc {
            capture estat simple
            if !_rc {
                mat _cs = r(table)
                mat CSDD_`tag'[1,1] = _cs[1,1]
                mat CSDD_`tag'[1,2] = _cs[2,1]
                di as text "  CSDID ATT(simple): b=" %7.4f _cs[1,1] "  se=" %7.4f _cs[2,1]
            }
            else di as text "  CSDID estat simple failed (rc=" _rc ")"

            capture estat event
            if !_rc {
                mat _cs_ev = r(table)
                local ncols = colsof(_cs_ev)
                di as text "  CSDID event periods: " `ncols'
                forval c = 1/`ncols' {
                    capture di as text "  t=" `c' "  b=" %7.4f _cs_ev[1,`c'] "  se=" %7.4f _cs_ev[2,`c']
                }
            }
        }
        else di as text "  CSDID FAILED (rc=" _rc ")"
    }
    else di as text "  Skipped for `tag' (N too large — see nb2011 for CSDID comparison)"

    * ── 3. dCdH (did_multiplegt_dyn) ─────────────────────────────────────────
    di as text _newline "--- dCdH (did_multiplegt_dyn) ---"
    capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
        if !excl_2008, effects(3) placebo(2) cluster(village_code) graph_off
    if !_rc {
        capture mat _bm = e(b)
        if !_rc {
            forval i = 1/5 {
                capture mat DCDH_`tag'[`i',1] = _bm[1,`i']
            }
        }
        capture mat _sem = e(se)
        if !_rc {
            forval i = 1/5 {
                capture mat DCDH_`tag'[`i',2] = _sem[1,`i']
            }
        }
        else {
            capture mat _Vm = e(V)
            if !_rc {
                forval i = 1/5 {
                    capture mat DCDH_`tag'[`i',2] = sqrt(_Vm[`i',`i'])
                }
            }
        }
        di as text "  dCdH E1=" %7.4f DCDH_`tag'[1,1] "  E2=" %7.4f DCDH_`tag'[2,1] ///
                   "  E3=" %7.4f DCDH_`tag'[3,1]
        di as text "  dCdH P1=" %7.4f DCDH_`tag'[4,1] "  P2=" %7.4f DCDH_`tag'[5,1]
    }
    else di as text "  dCdH FAILED (rc=" _rc ")"

    drop gvar_wave gvar_year excl_2008 wave_num
}


* ==============================================================================
* COMPARISON SUMMARY
* ==============================================================================

di as text _newline _dup(60) "="
di as text "ESTIMATOR COMPARISON SUMMARY"
di as text "TWFE: coef on W2_D  |  CSDID: aggregate ATT  |  dCdH: E1"
di as text _dup(60) "="
di as text ""
di as text "Tag      | TWFE b (se)         | CSDID ATT (se)      | dCdH E1 (se)"
di as text "---------|---------------------|---------------------|-------------------"
foreach tag of local b_tags {
    di as text "`tag'  | " ///
       %7.4f TWFE_`tag'[1,1] " (" %6.4f TWFE_`tag'[1,2] ")  | " ///
       %7.4f CSDD_`tag'[1,1] " (" %6.4f CSDD_`tag'[1,2] ")  | " ///
       %7.4f DCDH_`tag'[1,1] " (" %6.4f DCDH_`tag'[1,2] ")"
}

di as text _newline "dCdH dynamics (E1 E2 E3):"
foreach tag of local b_tags {
    di as text "  `tag': E1=" %7.4f DCDH_`tag'[1,1] ///
               "  E2=" %7.4f DCDH_`tag'[2,1] "  E3=" %7.4f DCDH_`tag'[3,1]
}
di as text _newline "dCdH placebo (should be ~0):"
foreach tag of local b_tags {
    di as text "  `tag': P1=" %7.4f DCDH_`tag'[4,1] "  P2=" %7.4f DCDH_`tag'[5,1]
}


* ==============================================================================
* EXPORT — Excel (all baselines)
* ==============================================================================

clear
qui set obs 52   // 4 baselines x (1 TWFE + 1 CSDID + 5 dCdH) = 4x7=28; set extra

gen str20 estimator = ""
gen str10 tag       = ""
gen str5  stat      = ""
gen double b        = .
gen double se       = .
gen double lb95     = .
gen double ub95     = .

local row = 1

foreach tag of local b_tags {
    qui replace estimator = "TWFE"      in `row'
    qui replace tag       = "`tag'"     in `row'
    qui replace stat      = "ATT"       in `row'
    qui replace b         = TWFE_`tag'[1,1] in `row'
    qui replace se        = TWFE_`tag'[1,2] in `row'
    local ++row

    qui replace estimator = "CSDID"     in `row'
    qui replace tag       = "`tag'"     in `row'
    qui replace stat      = "ATT"       in `row'
    qui replace b         = CSDD_`tag'[1,1] in `row'
    qui replace se        = CSDD_`tag'[1,2] in `row'
    local ++row

    local dcdh_stats "E1 E2 E3 P1 P2"
    forval i = 1/5 {
        local lbl : word `i' of `dcdh_stats'
        qui replace estimator = "dCdH"      in `row'
        qui replace tag       = "`tag'"     in `row'
        qui replace stat      = "`lbl'"     in `row'
        qui replace b         = DCDH_`tag'[`i',1] in `row'
        qui replace se        = DCDH_`tag'[`i',2] in `row'
        local ++row
    }
}

keep in 1/`=`row' - 1'
qui replace lb95 = b - 1.96 * se
qui replace ub95 = b + 1.96 * se

export excel using "5. output/tables/tab_estimator_comparison.xlsx", ///
    firstrow(variables) replace
di as text "Excel: 5. output/tables/tab_estimator_comparison.xlsx"


* ==============================================================================
* EXPORT — LaTeX (4 columns: nb2005 nb2008 nb2011 b2003)
* ==============================================================================

capture file close _tex
file open _tex using "5. output/tables/tab_estimator_comparison.tex", write replace
file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Estimator Comparison: TWFE, CS(2021), and dCdH}" _n
file write _tex "\label{tab:estimator_comparison}" _n
file write _tex "\begin{tabular}{lcccc}" _n
file write _tex "\toprule" _n
file write _tex " & \multicolumn{4}{c}{Baseline} \\" _n
file write _tex "\cmidrule(lr){2-5}" _n
file write _tex "Estimator & nb2005 & nb2008 & nb2011 & b2003 \\" _n
file write _tex "\midrule" _n

* TWFE row — file write cannot evaluate expressions; pre-compute into locals first
file write _tex "TWFE ($\hat{\beta}$, $W_{it}$)"
foreach tag of local b_tags {
    local bval = string(TWFE_`tag'[1,1], "%7.4f")
    file write _tex " & `bval'"
}
file write _tex " \\" _n
file write _tex " "
foreach tag of local b_tags {
    local seval = string(TWFE_`tag'[1,2], "%7.4f")
    file write _tex " & (`seval')"
}
file write _tex " \\" _n "\addlinespace" _n

* CSDID row
file write _tex "CS(2021) (Aggregate ATT)"
foreach tag of local b_tags {
    local bval = string(CSDD_`tag'[1,1], "%7.4f")
    file write _tex " & `bval'"
}
file write _tex " \\" _n
file write _tex " "
foreach tag of local b_tags {
    local seval = string(CSDD_`tag'[1,2], "%7.4f")
    file write _tex " & (`seval')"
}
file write _tex " \\" _n "\addlinespace" _n

* dCdH E1 E2 E3 rows
foreach stat in E1 E2 E3 {
    local i = substr("`stat'", 2, 1)
    file write _tex "dCdH (`stat')"
    foreach tag of local b_tags {
        local bval = string(DCDH_`tag'[`i',1], "%7.4f")
        file write _tex " & `bval'"
    }
    file write _tex " \\" _n
    file write _tex " "
    foreach tag of local b_tags {
        local seval = string(DCDH_`tag'[`i',2], "%7.4f")
        file write _tex " & (`seval')"
    }
    file write _tex " \\" _n
    if "`stat'" != "E3" file write _tex "\addlinespace" _n
}

file write _tex "\midrule" _n
file write _tex "\multicolumn{5}{l}{\textit{Notes:} SE clustered at village level.} \\" _n
file write _tex "\multicolumn{5}{l}{TWFE: village + year FE. CS(2021): not-yet-treated control.} \\" _n
file write _tex "\multicolumn{5}{l}{dCdH: cohort 2008 excluded (Helsinki Peace Accord).} \\" _n
file write _tex "\multicolumn{5}{l}{No controls in main spec. Time: PODES survey wave.} \\" _n
file write _tex "\multicolumn{5}{l}{nb2005 = native 2005 boundaries (PRIMARY). b2003 = id\_parent\_2003.} \\" _n
file write _tex "\multicolumn{5}{l}{CS(2021) estimated for nb2011 only (feasible N $\approx$ 200k).} \\" _n
file write _tex "\multicolumn{5}{l}{* p$<$0.1 ** p$<$0.05 *** p$<$0.01}" _n
file write _tex "\bottomrule" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n
file close _tex
di as text "LaTeX: 5. output/tables/tab_estimator_comparison.tex"

di as text _newline _dup(60) "="
di as text "07_analysis_staggered.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
