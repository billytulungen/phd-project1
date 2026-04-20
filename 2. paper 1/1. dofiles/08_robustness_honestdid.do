version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/08_robustness_honestdid.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

* honestdid v1.3.4 (Feb 2025) — Rambachan & Roth (2022)
* pre(1/2)  = indices of km3, km2 in e(b)  (2 pre-treatment periods)
* post(3/7) = indices of kp0–kp4 in e(b)   (5 post-treatment periods)
* No omit option needed: we use explicit dummies (no factor-variable notation),
*   so e(b) contains exactly km3 km2 kp0 kp1 kp2 kp3 kp4 + controls.
*   Controls come AFTER the event-study dummies → pre/post indices are stable.

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"
local baselines "2003 2005 2008 2011"

capture mkdir "5. output/figures"

foreach base of local baselines {
    di ""
    di "============================================================"
    di "BASELINE `base'"
    di "============================================================"

    use "4. cleandata/podes_mmi_b`base'.dta", clear
    keep if in_sample == 1
    clonevar W2_D = L3_D_mmi6

    bysort id_parent_2003 (year_podes): gen wave_num = _n
    gen byte _tw = (W2_D == 1)
    bysort id_parent_2003 (_tw year_podes): gen _fw = wave_num[_N] if _tw[_N] == 1
    bysort id_parent_2003: egen fwn = min(_fw)
    replace fwn = 9999 if missing(fwn)
    drop _tw _fw

    gen k = wave_num - fwn if fwn != 9999
    replace k = -3 if !missing(k) & k < -3
    replace k =  4 if !missing(k) & k >  4

    gen byte km3 = (k == -3) & !missing(k)
    gen byte km2 = (k == -2) & !missing(k)
    gen byte kp0 = (k ==  0) & !missing(k)
    gen byte kp1 = (k ==  1) & !missing(k)
    gen byte kp2 = (k ==  2) & !missing(k)
    gen byte kp3 = (k ==  3) & !missing(k)
    gen byte kp4 = (k ==  4) & !missing(k)

    * Event study regression — k=-1 is implicit reference (omitted)
    qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), absorb(village_code year_podes) vce(cluster village_code)

    di "Event Study (Spec A, village+wave FE):"
    di "  Pre: km3=" %7.4f _b[km3] " (se=" %6.4f _se[km3] ")" ///
           "  km2=" %7.4f _b[km2] " (se=" %6.4f _se[km2] ")"
    di "  Post: kp0=" %7.4f _b[kp0] "  kp1=" %7.4f _b[kp1] "  kp2=" %7.4f _b[kp2]

    local ci_lo = _b[kp0] - 1.96*_se[kp0]
    local ci_hi = _b[kp0] + 1.96*_se[kp0]
    di "  Standard 95% CI for kp0: [" %7.4f `ci_lo' ", " %7.4f `ci_hi' "]"
    di "EVST_b`base': kp0=" %7.4f _b[kp0] " se=" %7.4f _se[kp0] ///
       " ci_lo=" %7.4f `ci_lo' " ci_hi=" %7.4f `ci_hi'

    * ── HonestDiD: Smoothness Deviation (DeltaSD) ─────────────────────────────
    * M = max change in slope of trend across consecutive periods
    * FLCI method. mvec(0(0.01)0.05) covers M=0 to M=0.05 in outcome units.
    di ""
    di "--- HonestDiD: Smoothness Deviation (DeltaSD, FLCI) ---"
    honestdid, pre(1/2) post(3/7) delta(sd) mvec(0(0.01)0.05) alpha(0.05) ///
        coefplot                                                             ///
        xtitle("M (max slope change)", size(small))                         ///
        ytitle("95% Robust CI: P(Conflict)", size(small))                   ///
        title("DeltaSD — Baseline `base'", size(medsmall))                  ///
        yline(0, lcolor(black) lwidth(thin))
    graph export "5. output/figures/fig_honestdid_sd_b`base'.pdf", replace
    graph export "5. output/figures/fig_honestdid_sd_b`base'.png", replace width(1600)
    di "HDID_SD_b`base': figure exported."

    * ── HonestDiD: Relative Magnitudes (DeltaRM) ──────────────────────────────
    * M = ratio of max post-treatment violation to max pre-treatment deviation
    * C-LF method. mvec(0(0.25)2) covers M=0 to M=2 (up to 2× pre-trend size).
    * M=0: exact post-treatment parallel trends (physically justified for earthquakes).
    di ""
    di "--- HonestDiD: Relative Magnitudes (DeltaRM, C-LF) ---"
    honestdid, pre(1/2) post(3/7) delta(rm) mvec(0(0.25)2) alpha(0.05) ///
        coefplot                                                          ///
        xtitle("M-bar (relative magnitude bound)", size(small))          ///
        ytitle("95% Robust CI: P(Conflict)", size(small))                ///
        title("DeltaRM — Baseline `base'", size(medsmall))               ///
        yline(0, lcolor(black) lwidth(thin))
    graph export "5. output/figures/fig_honestdid_rm_b`base'.pdf", replace
    graph export "5. output/figures/fig_honestdid_rm_b`base'.png", replace width(1600)
    di "HDID_RM_b`base': figure exported."

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

log close
