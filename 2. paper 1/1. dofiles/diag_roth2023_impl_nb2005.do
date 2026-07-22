********************************************************************************
* diag_roth2023_impl_nb2005.do
* Implements two Roth-Sant'Anna-Bilinski-Poe (2023, J.Econometrics) checklist
* gaps, verified on data:
*   (1) BJS imputation estimator (Borusyak-Jaravel-Spiess 2024), the efficient
*       heterogeneity-robust estimator listed in Roth et al. Table 2
*       (did_imputation) and currently MISSING from the paper's CS/SA/dCdH/Bacon
*       suite. Reported alongside a pre-trend test (Roth et al. Sec 4.3-4.4).
*   (2) HonestDiD breakdown Mbar for the PRIMARY CS(2021) estimator (Roth et al.
*       Sec 4.5-4.6): the smallest relative-magnitudes Mbar at which the robust
*       CI for the aggregated ATT first includes zero. Reported as a NUMBER, per
*       Roth et al.'s explicit recommendation, not just "admits zero at Mbar=0.5".
* Absorbing windowed first-exposure design, matching the headline.
* Output: 2. log/diag_roth2023_impl_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_roth2023_impl_nb2005.log", replace text

di as text "==== ROTH ET AL (2023) IMPLEMENTATION — $S_DATE $S_TIME ===="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
local yrs "2005 2008 2011 2014 2018 2021 2024"
forvalues i = 1/7 {
    local y : word `i' of `yrs'
    replace wave_num = `i'+1 if year_podes == `y'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2

* cohort var for BJS: period of first treatment; missing = never-treated
gen ei = g_wave
replace ei = . if g_wave == 0
label var ei "first-treatment wave (BJS cohort; . = never)"

di as text ""
di as text "════════ (1) BJS IMPUTATION ESTIMATOR (did_imputation) ════════"
di as text " g_wave cohort distribution:"
tab g_wave

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "  ---- BJS overall ATT: `y' (with controls) ----"
    capture noisily did_imputation `y' village_code wave_num ei, ///
        fe(village_code wave_num) controls($ctrl_base) cluster(village_code) autosample
    if !_rc {
        di as text "    RESULT BJS `y' (ctrl): b=" %8.4f _b[tau] " SE=" %7.4f _se[tau] ///
            " p=" %6.4f 2*normal(-abs(_b[tau]/_se[tau])) " N=" %12.0fc e(N)
    }
    else di as error "    did_imputation failed rc=`_rc'"

    di as text "  ---- BJS pre-trend test: `y' (leads -3..-2) ----"
    capture noisily did_imputation `y' village_code wave_num ei, ///
        fe(village_code wave_num) controls($ctrl_base) cluster(village_code) ///
        autosample pretrends(2) minn(0)
}

di as text ""
di as text "════════ (2) HonestDiD BREAKDOWN Mbar for CS(2021) ════════"

tempname pf
postfile `pf' str16 outcome double mbar double lb double ub ///
    using "3. temp/honestdid_breakdown_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "  ---- CS(2021) event study: `y' ----"
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet
    if _rc {
        di as error "    csdid failed rc=`_rc'"
        continue
    }
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "    csdid_estat event failed rc=`_rc'"
        continue
    }
    matrix bagg = r(bb)
    matrix vagg = r(vv)
    local K = colsof(bagg)
    local cn : colnames bagg
    local npre = 0
    forvalues j = 1/`K' {
        local nm : word `j' of `cn'
        if strpos("`nm'", "m") | strpos("`nm'", "-") local ++npre
    }
    local npost = `K' - `npre'
    matrix lvec = J(`npost', 1, 1/`npost')
    di as text "    K=`K'  numpre=`npre'  numpost=`npost' (aggregated-ATT target)"

    * Fine Mbar grid to locate the breakdown value
    * BUG FOUND & FIXED 2026-07-22: this honestdid install (v1.3.4) never
    * populates r(table) for either delta(rm) or delta(sd) -- confirmed
    * empirically (capture confirm matrix r(table) returns r(111) every time).
    * The original `matrix hd = r(table)' therefore silently produced an
    * ALL-MISSING hd (via the outer `capture noisily'), which fed an
    * all-missing postfile and printed the false "CI excludes 0 through
    * Mbar=1 (robust)" conclusion below -- even though the ON-SCREEN printed
    * M/lb/ub grid (still visible above in this log) shows the CI already
    * includes zero at M=0. Fixed by pulling the CI matrix from the Mata
    * results object via matasave() instead of r(table).
    capture noisily honestdid, numpre(`npre') b(bagg) vcov(vagg) l_vec(lvec) ///
        mvec(0 0.05 0.1 0.15 0.2 0.25 0.3 0.35 0.4 0.45 0.5 0.6 0.8 1) omit ///
        matasave(HDRM_`y')
    if _rc {
        di as error "    honestdid failed rc=`_rc'"
        continue
    }
    mata: st_matrix("hd", HDRM_`y'.CI)
    di as text "    HonestDiD robust CIs (row1=original, rest=RM Mbar):"
    matrix list hd
    local nr = rowsof(hd)
    forvalues r = 1/`nr' {
        post `pf' ("`y'") (hd[`r',1]) (hd[`r',2]) (hd[`r',3])
    }
}
postclose `pf'

di as text ""
di as text "════════ BREAKDOWN Mbar SUMMARY ════════"
preserve
    use "3. temp/honestdid_breakdown_nb2005.dta", clear
    format mbar lb ub %9.4f
    * breakdown = smallest mbar>0 with ub >= 0 (effect is negative)
    bysort outcome (mbar): gen byte _admits0 = (ub >= 0 & mbar > 0)
    list outcome mbar lb ub _admits0, noobs clean sepby(outcome)
    di as text ""
    di as text "  Breakdown Mbar per outcome (first mbar with CI including 0):"
    levelsof outcome, local(outs)
    foreach o of local outs {
        quietly summ mbar if outcome=="`o'" & _admits0==1
        if r(N) > 0 di as result "    `o': breakdown Mbar = " %5.3f r(min)
        else        di as result "    `o': CI excludes 0 through Mbar=1 (robust)"
    }
restore

di as text ""
di as text "diag_roth2023_impl_nb2005.do DONE $S_DATE $S_TIME"
log close
