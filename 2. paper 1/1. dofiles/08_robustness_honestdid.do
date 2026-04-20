version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/08_robustness_honestdid.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

local baselines "2003 2005 2008 2011"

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
    replace k = 4  if !missing(k) & k > 4

    gen byte km3 = (k == -3) & !missing(k)
    gen byte km2 = (k == -2) & !missing(k)
    gen byte kp0 = (k ==  0) & !missing(k)
    gen byte kp1 = (k ==  1) & !missing(k)
    gen byte kp2 = (k ==  2) & !missing(k)
    gen byte kp3 = (k ==  3) & !missing(k)
    gen byte kp4 = (k ==  4) & !missing(k)

    * Event study regression (k=-1 is implicit reference)
    qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl ///
        if !missing(k), absorb(village_code year_podes) vce(cluster village_code)

    di "Event Study (Spec A, village+wave FE):"
    di "  Pre: km3=" %7.4f _b[km3] " (se=" %6.4f _se[km3] ")  km2=" %7.4f _b[km2] " (se=" %6.4f _se[km2] ")"
    di "  Post: kp0=" %7.4f _b[kp0] "  kp1=" %7.4f _b[kp1] "  kp2=" %7.4f _b[kp2]

    * Standard CI for k=0
    local ci_lo = _b[kp0] - 1.96*_se[kp0]
    local ci_hi = _b[kp0] + 1.96*_se[kp0]
    di "  Standard 95% CI for kp0: [" %7.4f `ci_lo' ", " %7.4f `ci_hi' "]"
    di "EVST_b`base': kp0=" %7.4f _b[kp0] " se=" %7.4f _se[kp0] " ci_lo=" %7.4f `ci_lo' " ci_hi=" %7.4f `ci_hi'

    * ---- HonestDiD: Smoothness Deviation ----
    di ""
    di "--- HonestDiD Smoothness Deviation (DeltaSD) ---"
    honestdid, pre(1/2) post(3/7) delta(sd) mvec(0(0.01)0.05) alpha(0.05)
    di "HDID_SD_b`base': see table above"

    * ---- HonestDiD: Relative Magnitudes ----
    di ""
    di "--- HonestDiD Relative Magnitudes (DeltaRM) ---"
    honestdid, pre(1/2) post(3/7) delta(rm) mvec(0(0.25)2) alpha(0.05)
    di "HDID_RM_b`base': see table above"

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

log close
