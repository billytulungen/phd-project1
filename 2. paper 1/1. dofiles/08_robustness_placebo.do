version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/08_robustness_placebo.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di "============================================================"
di "PARALLEL TRENDS ROBUSTNESS"
di "A. Main TWFE"
di "B. Province x Wave FE (Triple DiD)"
di "C. dCdH (did_multiplegt_dyn) excl. cohort 2008"
di "   C1. Main (conservative SE, no same_switchers)"
di "   C2. Robustness: same_switchers"
di "   C3. Robustness: trends_nonparam(prov_id_2003)"
di "   C4. Robustness: less_conservative_se"
di "D. Event Study Spec A & B"
di "============================================================"

* TIME VARIABLE NOTE:
* did_multiplegt_dyn requires evenly spaced time.
* year_podes = {2003,2005,2008,2011,2014,2018,2021,2024} is NOT evenly spaced.
* → Use wave_num = {1,2,...,N_waves} (ordinal survey wave number).
* Implication: effects are interpreted as "per PODES survey interval (wave)",
* NOT per calendar year. This must be stated explicitly in the paper.

* TRENDS_NONPARAM NOTE:
* trends_nonparam(prov_id_2003) allows province-specific nonparametric trends
* within the switcher vs. stayer comparison. This is NOT equivalent to
* province×wave FE in TWFE. It relaxes parallel trends within province
* but remains a within-dCdH restriction. Do not conflate these in narration.

* LESS_CONSERVATIVE_SE NOTE:
* Default SE in did_multiplegt_dyn is conservative (robust to complex serial
* correlation). less_conservative_se is more efficient but riskier when:
* (a) conflict is highly persistent (serially correlated), or
* (b) earthquake shocks are spatially clustered.
* → Main spec uses default (conservative) SE; less_conservative_se = robustness.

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

    * wave_num: evenly spaced ordinal time for did_multiplegt_dyn
    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave number (evenly spaced; use as T in dCdH)"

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
    * Cohort 2008 excluded: Aceh wave confounded by Helsinki Peace Accord (2005)
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw = year_podes[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen gvar = min(_fw)
    replace gvar = 0 if missing(gvar)
    drop _tw _fw
    gen byte excl_2008 = (gvar == 2008)

    di "C. gvar distribution (year_podes of first W2_D=1):"
    tab gvar

    * dCdH: run only for b2011 (N~5k — feasible runtime)
    * For b2003/2005/2008 (N>37k), did_multiplegt_dyn + controls is too slow.
    * Results from prior run (placebo_robustness.do) are used for those baselines.
    if "`base'" == "2011" {

        * C1. Main — conservative SE (default)
        di "C1. dCdH b2011 main (T=wave_num, conservative SE):"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off
        if !_rc {
            mat dcdh_b = e(b)
            di "  E1=" %7.4f dcdh_b[1,1] " E2=" %7.4f dcdh_b[1,2] " E3=" %7.4f dcdh_b[1,3]
            di "  P1=" %7.4f dcdh_b[1,4] " P2=" %7.4f dcdh_b[1,5]
            di "DCDH_b`base': E1=" %7.4f dcdh_b[1,1] " E2=" %7.4f dcdh_b[1,2] ///
               " E3=" %7.4f dcdh_b[1,3] " P1=" %7.4f dcdh_b[1,4] " P2=" %7.4f dcdh_b[1,5]
        }
        if _rc di "  C1 failed (r=" _rc ")"

        * C2. Robustness: same_switchers
        di "C2. dCdH b2011 robustness: same_switchers"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off same_switchers
        if !_rc {
            capture mat dcdh_sw = e(b_hat)
            if _rc capture mat dcdh_sw = e(b)
            if !_rc {
                di "  E1=" %7.4f dcdh_sw[1,1] " E2=" %7.4f dcdh_sw[1,2] " E3=" %7.4f dcdh_sw[1,3]
                di "DCDH_SW_b`base': E1=" %7.4f dcdh_sw[1,1] " E2=" %7.4f dcdh_sw[1,2] ///
                   " E3=" %7.4f dcdh_sw[1,3]
            }
            else di "  C2 ran but e(b)/e(b_hat) not found — check ereturn list"
        }
        if _rc di "  C2 same_switchers failed (r=" _rc ")"

        * C3. Robustness: trends_nonparam(prov_id_2003)
        * Province-specific nonparametric trends within switcher vs. stayer comparison.
        * NOT equivalent to province×wave FE in TWFE — different identification logic.
        di "C3. dCdH b2011 robustness: trends_nonparam(prov_id_2003)"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off trends_nonparam(prov_id_2003)
        if !_rc {
            capture mat dcdh_tnp = e(b_hat)
            if _rc capture mat dcdh_tnp = e(b)
            if !_rc {
                di "  E1=" %7.4f dcdh_tnp[1,1] " E2=" %7.4f dcdh_tnp[1,2] " E3=" %7.4f dcdh_tnp[1,3]
                di "DCDH_TNP_b`base': E1=" %7.4f dcdh_tnp[1,1] " E2=" %7.4f dcdh_tnp[1,2] ///
                   " E3=" %7.4f dcdh_tnp[1,3]
            }
            else di "  C3 ran but matrix not found — check ereturn list"
        }
        if _rc di "  C3 trends_nonparam failed (r=" _rc ")"

        * C4. Robustness: less_conservative_se (report alongside C1)
        di "C4. dCdH b2011 robustness: less_conservative_se"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off less_conservative_se
        if !_rc {
            capture mat dcdh_lc = e(b_hat)
            if _rc capture mat dcdh_lc = e(b)
            if !_rc {
                di "  E1=" %7.4f dcdh_lc[1,1] " E2=" %7.4f dcdh_lc[1,2] " E3=" %7.4f dcdh_lc[1,3]
                di "DCDH_LC_b`base': E1=" %7.4f dcdh_lc[1,1] " E2=" %7.4f dcdh_lc[1,2] ///
                   " E3=" %7.4f dcdh_lc[1,3]
            }
            else di "  C4 ran but matrix not found — check ereturn list"
        }
        if _rc di "  C4 less_conservative_se failed (r=" _rc ")"

    }
    else {
        di "C. dCdH skipped for b`base' (N too large for feasible runtime — see b2011 results)"
    }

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
        di "  Spec A: km3=" %7.4f _b[km3] " km2=" %7.4f _b[km2] " kp0=" %7.4f _b[kp0]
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
        di "  Spec B: km3=" %7.4f _b[km3] " km2=" %7.4f _b[km2] " kp0=" %7.4f _b[kp0]
        di "EVST_B_b`base': km3=" %7.4f _b[km3] " km2=" %7.4f _b[km2] ///
           " kp0=" %7.4f _b[kp0] " kp1=" %7.4f _b[kp1]
    }
    if _rc di "  Spec B: failed (r=" _rc ")"

    drop gvar excl_2008 wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

* ── Export table (baseline 2011) ──────────────────────────────────────────────
capture esttab m_main_2011 m_pxw_2011 ///
    using "5. output/tables/tab_fe_robustness.tex", replace ///
    booktabs label keep(W2_D) ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    mtitles("Village+Wave FE" "Village+Prov{$\times$}Wave FE") ///
    stats(N r2_within, fmt(%9.0fc %9.3f) labels("N" "Within R2")) ///
    nonotes addnotes("Clustered SEs at village level." ///
                     "Baseline: PODES 2011. KRB Medium/High." ///
                     "Province$\times$Wave FE absorbs regional shocks (Aceh, Poso)." ///
                     "* p<0.1 ** p<0.05 *** p<0.01")
if !_rc di "Table saved: 5. output/tables/tab_fe_robustness.tex"

log close
