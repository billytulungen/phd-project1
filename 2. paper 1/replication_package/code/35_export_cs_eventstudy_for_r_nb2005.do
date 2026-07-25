********************************************************************************
* 35_export_cs_eventstudy_for_r_nb2005.do
* Export the CS(2021) event-study betahat and VCV for Roth's R pretrends package.
*
* Roth's R package (jonathandroth/pretrends) is the reference implementation; the
* Stata port is a translation of it. The R version returns two plots the Stata
* port does not expose separately, event_plot and event_plot_pretest, plus a
* df_power table with Power, Bayes Factor and Likelihood Ratio.
*
* CRITICAL: long2 is required. csdid's default uses SHORT pre-treatment gaps, so
* the leads are period-to-period changes and the t-1 reference is reported as a
* non-zero coefficient. pretrends models deviations from ONE omitted reference
* period. Under long2 the vector is Tm4 Tm3 Tm2 | Tp0..Tp3, i.e. event times
* -4,-3,-2 and 0..3 with -1 omitted, exactly the structure of the He and Wang
* example in the README. See diag_csdid_basegap_nb2005.do.
*
* Output: 3. temp/cs_es_beta_{any,warga}_nb2005.csv   (columns: t, beta)
*         3. temp/cs_es_sigma_{any,warga}_nb2005.csv  (7x7 VCV, same order)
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
log using "2. log/35_export_cs_eventstudy_for_r_nb2005.log", replace text

di as text "============================================================"
di as text " Export CS(2021) event study (long2) for R pretrends"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
xtset village_code year_podes
save "3. temp/cs_es_panel_nb2005.dta", replace

foreach y in conflict_any conflict_warga {

    local tag = cond("`y'" == "conflict_warga", "warga", "any")

    di as text ""
    di as text "════════ outcome = `y'  (tag `tag') ════════"

    use "3. temp/cs_es_panel_nb2005.dta", clear
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "  csdid `y' FAILED rc=" _rc
        continue
    }
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "  csdid_estat event FAILED rc=" _rc
        continue
    }

    matrix bb = r(bb)
    matrix vv = r(vv)
    local cn : colnames bb
    local K = colsof(bb)
    di as text "  vector (K = `K'): `cn'"

    * Map csdid's names to event time: Tm# -> -#, Tp# -> +#. Parsed rather than
    * assumed, so a change in csdid's labelling shows up as an error not a silent
    * mislabelling.
    local tlist ""
    foreach nm of local cn {
        local pre2 = substr("`nm'", 1, 2)
        local num  = substr("`nm'", 3, .)
        if "`pre2'" == "Tm"      local tval = -1 * real("`num'")
        else if "`pre2'" == "Tp" local tval =      real("`num'")
        else {
            di as error "  UNEXPECTED coefficient name `nm' — stopping"
            exit 198
        }
        local tlist "`tlist' `tval'"
    }
    di as text "  event times: `tlist'"
    di as text "  reference period is -1 (omitted by long2)"

    * ---- beta ----
    matrix bt = bb'
    clear
    svmat double bt, names(beta)
    gen double t = .
    local i = 1
    foreach tv of local tlist {
        quietly replace t = `tv' in `i'
        local ++i
    }
    order t beta1
    rename beta1 beta
    list, noobs clean
    export delimited using "3. temp/cs_es_beta_`tag'_nb2005.csv", replace
    di as text "  wrote 3. temp/cs_es_beta_`tag'_nb2005.csv"

    * ---- sigma ----
    clear
    svmat double vv, names(v)
    export delimited using "3. temp/cs_es_sigma_`tag'_nb2005.csv", replace
    di as text "  wrote 3. temp/cs_es_sigma_`tag'_nb2005.csv"
}

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
