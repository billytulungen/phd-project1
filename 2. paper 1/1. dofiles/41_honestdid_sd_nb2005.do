********************************************************************************
* 41_honestdid_sd_nb2005.do
* HonestDiD (Rambachan & Roth 2023) SMOOTHNESS (Delta^SD) restriction breakdown
* for the PRIMARY CS(2021) estimator, built 2026-07-22 alongside the existing
* relative-magnitudes (Delta^RM) breakdown in diag_roth2023_impl_nb2005.do /
* 35_honestdid_csdid_nb2005.do. Roth et al. (2023) Sec 4.6 recommend reporting
* sensitivity under BOTH restriction families since they encode different prior
* knowledge (RM: post-treatment violations bounded by a multiple of the WORST
* observed pre-trend deviation; SD: the trend is not allowed to change too
* abruptly period-to-period, regardless of the pre-trend magnitude). Same
* aggregated-ATT l_vec target and same M grid logic as the RM file, so the two
* breakdown Mbars are directly comparable.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta
* Output: 2. log/41_honestdid_sd_nb2005.log
*         5. output/tables/tab_honestdid_sd_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/41_honestdid_sd_nb2005.log", replace text

di as text "==== HonestDiD SMOOTHNESS (Delta^SD) on CS(2021), primary estimator — $S_DATE $S_TIME ===="

capture which honestdid
if _rc {
    di as error "honestdid not installed"
    log close
    exit 199
}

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

tempname pf
postfile `pf' str16 outcome double mbar double lb double ub ///
    using "3. temp/honestdid_sd_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " HonestDiD Delta^SD on CS(2021) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet
    if _rc {
        di as error "  csdid failed for `y' rc=" _rc
        continue
    }
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "  csdid_estat event failed rc=" _rc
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
    di as text "  K=`K'  numpre=`npre'  numpost=`npost' (aggregated-ATT target)"

    * Fine M grid on the SAME 0-1 range as the RM breakdown file, for direct
    * comparability of the two breakdown Mbars.
    * NOTE: for delta(sd), honestdid does NOT populate r(table) (confirmed
    * empirically 2026-07-22: only r(k_omit)/r(omit) are set). The CI grid is
    * stored in the Mata results object instead, so pull it via matasave().
    capture noisily honestdid, numpre(`npre') b(bagg) vcov(vagg) l_vec(lvec) ///
        delta(sd) mvec(0 0.001 0.002 0.003 0.005 0.0075 0.01 0.015 0.02 0.03 0.05 0.075 0.1) omit ///
        matasave(HDSD_`y')
    if _rc {
        di as error "  honestdid delta(sd) failed for `y' rc=" _rc
        continue
    }
    mata: st_matrix("hd", HDSD_`y'.CI)
    di as text "  HonestDiD SD robust CIs (row1=original, rest=SD Mbar):"
    matrix list hd
    local nr = rowsof(hd)
    forvalues r = 1/`nr' {
        post `pf' ("`y'") (hd[`r',1]) (hd[`r',2]) (hd[`r',3])
    }
}
postclose `pf'

di as text ""
di as text "════════ SD BREAKDOWN Mbar SUMMARY ════════"
preserve
    use "3. temp/honestdid_sd_nb2005.dta", clear
    format mbar lb ub %9.4f
    bysort outcome (mbar): gen byte _admits0 = (ub >= 0 & mbar > 0)
    list outcome mbar lb ub _admits0, noobs clean sepby(outcome)
    di as text ""
    di as text "  Breakdown Mbar (SD restriction) per outcome (first mbar with CI including 0):"
    levelsof outcome, local(outs)
    foreach o of local outs {
        quietly summ mbar if outcome=="`o'" & _admits0==1
        if r(N) > 0 di as result "    `o': breakdown Mbar_SD = " %6.4f r(min)
        else        di as result "    `o': CI excludes 0 through the full SD grid (robust)"
    }
    export delimited using "5. output/tables/tab_honestdid_sd_nb2005.csv", replace
    di as text "  Saved: 5. output/tables/tab_honestdid_sd_nb2005.csv"
restore

di as text ""
di as text "41_honestdid_sd_nb2005.do DONE $S_DATE $S_TIME"
log close
