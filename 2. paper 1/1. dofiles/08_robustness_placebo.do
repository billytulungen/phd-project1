version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/08_robustness_placebo.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "PARALLEL TRENDS ROBUSTNESS"
di "A. MAIN TWFE"
di "B. Province x Wave FE (Triple DiD)"
di "C. dCdH (did_multiplegt_dyn) excl. cohort 2008"
di "D. Event Study Spec A & B"
di "============================================================"

* IMPORTANT: did_multiplegt_dyn requires an EVENLY SPACED time variable.
* year_podes = {2003,2005,2008,2011,2014,2018,2021,2024} is NOT evenly spaced.
* We use wave_num = {1,2,3,...,8} instead (generated first in each iteration).

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"
local baselines "2003 2005 2008 2011"

foreach base of local baselines {
    di ""
    di "=== BASELINE `base' ==="

    use "4. cleandata/podes_mmi_b`base'.dta", clear
    keep if in_sample == 1
    clonevar W2_D   = L3_D_mmi6
    clonevar W1_D   = L2_D_mmi6
    clonevar W2_mmi = L3_mmi_mean

    * Wave number (1 to N_waves): evenly spaced → required by did_multiplegt_dyn
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave number (1=first observed wave)"

    * ── A: MAIN TWFE ──────────────────────────────────────────────────────────
    qui reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)
    est store m_main_`base'
    di "A. TWFE: b=" %7.4f _b[W2_D] " SE=" %7.4f _se[W2_D] " N=" e(N)
    di "MAIN_b`base': b=" %7.4f _b[W2_D] " se=" %7.4f _se[W2_D]

    * ── B: Province x Wave FE (Triple DiD) ───────────────────────────────────
    capture reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)
    if !_rc {
        est store m_pxw_`base'
        di "B. PROV x WAVE: b=" %7.4f _b[W2_D] " SE=" %7.4f _se[W2_D] " N=" e(N)
        di "PXW_b`base': b=" %7.4f _b[W2_D] " se=" %7.4f _se[W2_D]
    }
    if _rc di "B. PROV x WAVE: failed (r=" _rc ")"

    * ── C: dCdH (did_multiplegt_dyn) excl. cohort 2008 ──────────────────────
    * Cohort identification (in year_podes units — for exclusion filter only)
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw = year_podes[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen gvar = min(_fw)
    replace gvar = 0 if missing(gvar)
    drop _tw _fw

    * Cohort 2008 = confounded by Helsinki Peace Accord (Aceh)
    gen byte excl_2008 = (gvar == 2008)
    di "C. gvar distribution (year_podes of first W2_D=1):"
    tab gvar

    * did_multiplegt_dyn call — time variable MUST be wave_num (evenly spaced)
    * Options:
    *   less_conservative_se : W2_D is non-absorbing (can flip across waves)
    *   graph_off            : suppress auto-graph; we save_results manually
    *   same_switchers       : restrict to switchers with all effects estimable
    *   placebo(2)           : test pre-trend assumption (placebo ≤ effects)
    di "C. dCdH excl. cohort 2008 (T=wave_num, evenly spaced):"
    capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
        if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
        cluster(village_code) less_conservative_se graph_off same_switchers
    if !_rc {
        mat dcdh_b = e(b)
        di "  OK (same_switchers). Effects/Placebos:"
        di "  E1=" %7.4f dcdh_b[1,1] " E2=" %7.4f dcdh_b[1,2] " E3=" %7.4f dcdh_b[1,3]
        di "  P1=" %7.4f dcdh_b[1,4] " P2=" %7.4f dcdh_b[1,5]
        di "DCDH_b`base': E1=" %7.4f dcdh_b[1,1] " E2=" %7.4f dcdh_b[1,2] ///
           " E3=" %7.4f dcdh_b[1,3] " P1=" %7.4f dcdh_b[1,4] " P2=" %7.4f dcdh_b[1,5]
    }
    if _rc di "  dCdH (same_switchers) failed (r=" _rc ") — trying without same_switchers"

    * Fallback without same_switchers if too few observations
    if _rc {
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) less_conservative_se graph_off
        if !_rc {
            mat dcdh_b = e(b)
            di "  OK (no same_switchers). E1=" %7.4f dcdh_b[1,1] ///
               " E2=" %7.4f dcdh_b[1,2] " E3=" %7.4f dcdh_b[1,3]
            di "DCDH_b`base'_ns: E1=" %7.4f dcdh_b[1,1] " E2=" %7.4f dcdh_b[1,2] ///
               " E3=" %7.4f dcdh_b[1,3] " P1=" %7.4f dcdh_b[1,4] " P2=" %7.4f dcdh_b[1,5]
        }
        if _rc di "  dCdH: both attempts failed (r=" _rc ")"
    }

    * dCdH robustness: trends_nonparam(prov_id_2003)
    * Equivalent to province x wave FE within dCdH framework
    di "C2. dCdH + trends_nonparam(prov_id_2003) [province-specific trends]:"
    capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
        if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
        cluster(village_code) less_conservative_se graph_off ///
        trends_nonparam(prov_id_2003)
    if !_rc {
        mat dcdh_pxw_b = e(b)
        di "  OK. E1=" %7.4f dcdh_pxw_b[1,1] " E2=" %7.4f dcdh_pxw_b[1,2] ///
           " E3=" %7.4f dcdh_pxw_b[1,3]
        di "DCDH_PXW_b`base': E1=" %7.4f dcdh_pxw_b[1,1] " E2=" %7.4f dcdh_pxw_b[1,2] ///
           " E3=" %7.4f dcdh_pxw_b[1,3]
    }
    if _rc di "  dCdH+trends_nonparam: failed (r=" _rc ")"

    * ── D: Event Study (Spec A & B) ──────────────────────────────────────────
    di "D. Event study:"
    gen byte _tw2 = (W2_D == 1)
    bysort id_parent_2003 (_tw2 year_podes): gen _fw2 = wave_num[_N] if _tw2[_N]==1
    bysort id_parent_2003: egen fwn = min(_fw2)
    replace fwn = 9999 if missing(fwn)
    drop _tw2 _fw2

    gen k = wave_num - fwn if fwn != 9999
    replace k = -3 if !missing(k) & k < -3
    replace k =  4 if !missing(k) & k >  4

    gen byte km3 = (k==-3) & !missing(k)
    gen byte km2 = (k==-2) & !missing(k)
    gen byte kp0 = (k== 0) & !missing(k)
    gen byte kp1 = (k== 1) & !missing(k)
    gen byte kp2 = (k== 2) & !missing(k)
    gen byte kp3 = (k== 3) & !missing(k)
    gen byte kp4 = (k== 4) & !missing(k)

    * Spec A: village + wave FE
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        est store evA_`base'
        di "  Spec A: k=-3=" %7.4f _b[km3] " k=-2=" %7.4f _b[km2] " k=0=" %7.4f _b[kp0]
        di "EVST_A_b`base': km3=" %7.4f _b[km3] " km2=" %7.4f _b[km2] ///
           " kp0=" %7.4f _b[kp0] " kp1=" %7.4f _b[kp1]
    }
    if _rc di "  Spec A: failed (r=" _rc ")"

    * Spec B: village + province x wave FE
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)
    if !_rc {
        est store evB_`base'
        di "  Spec B: k=-3=" %7.4f _b[km3] " k=-2=" %7.4f _b[km2] " k=0=" %7.4f _b[kp0]
        di "EVST_B_b`base': km3=" %7.4f _b[km3] " km2=" %7.4f _b[km2] ///
           " kp0=" %7.4f _b[kp0] " kp1=" %7.4f _b[kp1]
    }
    if _rc di "  Spec B: failed (r=" _rc ")"

    drop gvar excl_2008 wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

* ── Export robustness table (baseline 2011) ───────────────────────────────────
capture esttab m_main_2011 m_pxw_2011 ///
    using "5. output/tables/tab_fe_robustness.tex", replace ///
    booktabs label keep(W2_D) ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    mtitles("Village+Wave FE" "Village+Prov{$\times$}Wave FE") ///
    stats(N r2_within, fmt(%9.0fc %9.3f) labels("N" "Within R2")) ///
    nonotes addnotes("Clustered SEs at village level." ///
                     "Baseline: PODES 2011. KRB Medium/High." ///
                     "Province$\times$Wave FE controls for regional shocks (Aceh, Poso)." ///
                     "* p<0.1 ** p<0.05 *** p<0.01")
if !_rc di "Table saved: 5. output/tables/tab_fe_robustness.tex"

log close
