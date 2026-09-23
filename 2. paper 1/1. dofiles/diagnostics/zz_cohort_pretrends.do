*===============================================================================
* zz_cohort_pretrends.do -- DIAGNOSTIC
* Referee run #3 found that the cohort carrying 88.7% of the gate effect (G7,
* onset 2021) has significant PRE-treatment coefficients in the project's own
* CS log (08_analysis_csdid:501,504) that the manuscript never reports, while
* the POOLED pre-trend passes at p=0.68. This re-runs the pre-trend cohort by
* cohort under the paper's own preferred specification, and re-estimates the
* headline dropping G7 and dropping the 2021 wave.
*===============================================================================
version 19
clear all
set more off
cap log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_cohort_pretrends.log", replace text

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 0/6 {
    local yr : word `=`i'+1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `=`i'+2' if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen _pid = group(prov4)
egen provwave = group(_pid wave_num)

di _n "===== [0] HEADLINE REPRODUCTION (preferred: village + prov x wave) ====="
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' D_treat if g_wave != 2, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT base_`y' = " %9.5f _b[D_treat] " (" %8.5f _se[D_treat] ")  p=" %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))) "  N=" %9.0f e(N)
}

di _n "===== [1] COHORT SIZES ====="
preserve
keep if wave_num == 2
tab g_wave
restore

di _n "===== [2] PER-COHORT EVENT STUDY, preferred spec, gate + composite ====="
foreach y in conflict_gate conflict_any {
  di _n "  ---------- outcome: `y' ----------"
  forvalues g = 3/8 {
    preserve
    keep if g_wave == `g' | g_wave == 0
    quietly count if g_wave == `g' & wave_num == 2
    local nv = r(N)
    if `nv' > 0 {
        gen rel = wave_num - `g' if g_wave == `g'
        replace rel = -1 if g_wave == 0          // never-treated as reference
        * lead/lag dummies, omit rel == -1
        quietly levelsof rel if g_wave == `g' & rel != -1, local(RL)
        local terms ""
        foreach r of local RL {
            local tag = cond(`r' < 0, "m" + string(abs(`r')), "p" + string(`r'))
            quietly gen byte _d`tag' = (rel == `r') & g_wave == `g'
            local terms "`terms' _d`tag'"
        }
        quietly reghdfe `y' `terms', absorb(village_code provwave) vce(cluster village_code)
        di as text "    G`g' (n_desa=`nv'):"
        local leadlist ""
        foreach t of local terms {
            if strpos("`t'","_dm") {
                local leadlist "`leadlist' `t'"
                di as text "      `t' = " %9.5f _b[`t'] " (" %8.5f _se[`t'] ")  p=" %6.4f (2*ttail(e(df_r),abs(_b[`t']/_se[`t'])))
            }
        }
        if "`leadlist'" != "" {
            quietly test `leadlist'
            di as text "      RESULT G`g'_`y'_joint_leads F=" %8.3f r(F) "  p=" %6.4f r(p)
        }
        foreach t of local terms {
            if strpos("`t'","_dp") | "`t'" == "_dp0" {
                di as text "      `t' = " %9.5f _b[`t'] " (" %8.5f _se[`t'] ")  p=" %6.4f (2*ttail(e(df_r),abs(_b[`t']/_se[`t'])))
            }
        }
    }
    restore
  }
}

di _n "===== [3] HEADLINE DROPPING THE CARRYING COHORT (G7) ====="
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' D_treat if g_wave != 2 & g_wave != 7, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT noG7_`y' = " %9.5f _b[D_treat] " (" %8.5f _se[D_treat] ")  p=" %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))) "  N=" %9.0f e(N)
}

di _n "===== [4] HEADLINE DROPPING THE 2021 WAVE ====="
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' D_treat if g_wave != 2 & wave_num != 7, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT no2021w_`y' = " %9.5f _b[D_treat] " (" %8.5f _se[D_treat] ")  p=" %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))) "  N=" %9.0f e(N)
}

di _n "===== [5] PROPORTIONAL (Poisson) under preferred, and dropping G7 ====="
foreach y in conflict_gate conflict_any {
    capture quietly ppmlhdfe `y' D_treat if g_wave != 2, absorb(village_code provwave) cluster(village_code)
    if _rc == 0 di as text "  RESULT pois_`y' = " %9.5f _b[D_treat] "  setara " %6.1f 100*(exp(_b[D_treat])-1) " persen  p=" %6.4f (2*normal(-abs(_b[D_treat]/_se[D_treat])))
    capture quietly ppmlhdfe `y' D_treat if g_wave != 2 & g_wave != 7, absorb(village_code provwave) cluster(village_code)
    if _rc == 0 di as text "  RESULT pois_noG7_`y' = " %9.5f _b[D_treat] "  setara " %6.1f 100*(exp(_b[D_treat])-1) " persen  p=" %6.4f (2*normal(-abs(_b[D_treat]/_se[D_treat])))
}

log close
