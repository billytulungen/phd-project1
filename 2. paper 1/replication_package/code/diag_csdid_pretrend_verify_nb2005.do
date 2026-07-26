********************************************************************************
* diag_csdid_pretrend_verify_nb2005.do
* Independent re-verification of the CS(2021) primary estimator under long2,
* for the parallel-trends audit. Confirms: N, overall ATT (csdid_estat simple),
* Pre_avg (csdid_estat event), joint pre-trend Wald test (estat pretrend, with
* r(df) read explicitly), that Tm1 is absent from the event vector, the full
* ATT(g,t) table, and the g_wave cohort distribution. Both outcomes.
*
* Output: 2. log/diag_csdid_pretrend_verify_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/diag_csdid_pretrend_verify_nb2005.log", replace text

di as text "============================================================"
di as text " Independent re-verification: CS(2021), long2, both outcomes"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta"
    log close
    exit 601
}

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

di as text ""
di as text "g_wave cohort distribution:"
tab g_wave, missing

tempfile panel
save `panel', replace

foreach y in conflict_any conflict_warga {
    use `panel', clear
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " outcome = `y'"
    di as text "════════════════════════════════════════════════════════"
    set seed 42
    csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet long2
    di as text "  N (e(N)) = " e(N)

    di as text ""
    di as text "  -- csdid_estat simple (overall ATT) --"
    csdid_estat simple

    di as text ""
    di as text "  -- csdid_estat event (Pre_avg / event-time vector) --"
    csdid_estat event
    matrix E = r(table)
    local ecn : colnames E
    di as text "  Event-time coefficient names: `ecn'"
    if strpos(" `ecn' ", " Tm1 ") {
        di as error "  *** Tm1 IS PRESENT -- long2 convention NOT in force ***"
    }
    else {
        di as text "  CONFIRMED: Tm1 is ABSENT from the event vector (long2 in force)."
    }

    di as text ""
    di as text "  -- estat pretrend (joint Wald test over pre-treatment ATT(g,t) cells) --"
    estat pretrend
    di as text "  RESULT `y': chi2 = " %9.4f r(chi2) "   df = " r(df) "   p = " %9.4f r(pchi2)

    di as text ""
    di as text "  -- csdid_estat group (cohort ATTs) --"
    csdid_estat group
}

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
