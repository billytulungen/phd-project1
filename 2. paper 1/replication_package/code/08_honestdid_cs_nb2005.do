********************************************************************************
* 08_honestdid_cs_nb2005.do
* HonestDiD (Rambachan & Roth 2023) on the PRIMARY estimator, CS(2021).
*
* Why this file exists. The paper's only HonestDiD evidence
* (08_honestdid_sa_nb2005.do) is computed on the Sun-Abraham event study with
* target l_vec = Tp0, the IMMEDIATE effect. The headline, however, is the CS
* aggregate post-treatment ATT. Those are different target parameters on
* different estimators, so the existing bound is not a bound on the headline,
* and the paper currently explains the divergence by lead tightness and Mbar
* scaling alone. Baker, Callaway, Cunningham, Goodman-Bacon and Sant'Anna (JEL)
* ask that sensitivity analysis be run against the estimand the study actually
* targets (their Steps 1 and 6).
*
* This file therefore runs HonestDiD on CS with TWO targets, so that the
* comparison with the Sun-Abraham numbers is apples to apples:
*   (a) l_vec = Tp0            -> directly comparable to the existing SA bound
*   (b) l_vec = mean(Tp0..Tp3) -> the aggregate post-treatment ATT, the headline
* Both under relative-magnitudes (RM) and smoothness (SD) restrictions, for both
* outcomes.
*
* The event-study vector is taken from csdid_estat event, window(-3 3), giving
* Tm3 Tm2 Tm1 | Tp0 Tp1 Tp2 Tp3, i.e. numpre(3) and numpost(4). This is the same
* vector 34_pretrends_power_nb2005.do feeds to the Roth (2022) power analysis, so
* power, sensitivity, and the uniform bands of 08_uniform_bands_nb2005.do all
* refer to one estimator and one window.
*
* Output: 2. log/08_honestdid_cs_nb2005.log
*         5. output/tables/tab_honestdid_cs_nb2005.csv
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
log using "2. log/08_honestdid_cs_nb2005.log", replace text

di as text "============================================================"
di as text " HonestDiD on CS(2021) primary — matched targets"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

capture which honestdid
if _rc {
    di as error "honestdid not installed"
    log close
    exit 111
}
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta"
    log close
    exit 601
}

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ── Panel, built exactly as in 08_analysis_csdid_nb2005.do ───────────────────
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
save "3. temp/honestcs_panel_nb2005.dta", replace

* ── Target vectors over the four post periods Tp0..Tp3 ───────────────────────
matrix lvec_t0  = (1 \ 0 \ 0 \ 0)
matrix lvec_avg = (0.25 \ 0.25 \ 0.25 \ 0.25)

tempname pf
postfile `pf' str14 outcome str8 target str4 delta double m lb ub ///
    using "3. temp/honestdid_cs_nb2005.dta", replace

foreach y in conflict_warga conflict_any {

    di as text ""
    di as text "════════════════════════════════════════════════════════════"
    di as text " outcome = `y'"
    di as text "════════════════════════════════════════════════════════════"

    use "3. temp/honestcs_panel_nb2005.dta", clear
    set seed 42
    * long2 is REQUIRED here, not optional. csdid's default uses SHORT
    * pre-treatment gaps (help lines 203-206): each pre-period ATT compares T-1 to
    * T, so the leads are period-to-period changes and the t-1 reference is
    * reported as a non-zero coefficient. HonestDiD models an event study of
    * deviations from a single OMITTED reference period. long2 delivers exactly
    * that: it drops Tm1 and returns cumulative leads (verified in
    * diag_csdid_basegap_nb2005.do, where Pre_avg moves from -0.0021 to +0.0148
    * while every post-treatment ATT is unchanged).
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

    matrix bcs = r(bb)
    matrix vcs = r(vv)
    local cn : colnames bcs
    di as text "  CS event vector: `cn'   (numpre = 3, numpost = 4)"

    foreach tgt in t0 avg {
        foreach d in rm sd {

            di as text ""
            di as text "  ──── target = `tgt' | delta = `d' ────"

            * RM is scaled by the largest observed pre-period deviation; SD is in
            * outcome units. Different grids are therefore appropriate.
            if "`d'" == "rm" local mgrid "mvec(0(0.25)2)"
            if "`d'" == "sd" local mgrid "mvec(0(0.005)0.04)"

            capture noisily honestdid, numpre(3) b(bcs) vcov(vcs) ///
                l_vec(lvec_`tgt') delta(`d') `mgrid'
            if _rc {
                di as error "    honestdid `y' `tgt' `d' FAILED rc=" _rc
                continue
            }

            * honestdid leaves a mata object whose .CI field holds the identified
            * sets (rows = M values, columns = lb, ub) and whose .options.Mvec
            * holds the M grid. e(HonestDiD) is NOT the table: it is a single row,
            * which silently wrote an empty CSV on the first attempt.
            local hs = s(HonestEventStudy)
            capture mata st_matrix("HCI", `hs'.CI)
            if _rc {
                di as error "    could not read `hs'.CI"
                continue
            }
            capture mata st_matrix("HM", `hs'.options.Mvec')
            if _rc {
                di as error "    could not read `hs'.options.Mvec"
                continue
            }
            local nCI = rowsof(HCI)
            local nM  = rowsof(HM)
            * .CI is nrow x 3 with columns (M, lb, ub) -- verified against the ado,
            * which builds its plot matrix as CI[., 2::3]'. Reading columns 1:2
            * instead silently wrote M into the lb column on an earlier attempt.
            * It carries one leading row for the original unrestricted CI when it
            * has one more row than the M grid; offset accordingly.
            local off = `nCI' - `nM'
            forvalues i = 1/`nM' {
                local r = `i' + `off'
                post `pf' ("`y'") ("`tgt'") ("`d'") ///
                    (HM[`i',1]) (HCI[`r',2]) (HCI[`r',3])
            }
        }
    }
}

postclose `pf'

use "3. temp/honestdid_cs_nb2005.dta", clear
gen byte excludes_zero = !(lb <= 0 & ub >= 0)
label var excludes_zero "1 = robust identified set excludes zero"
sort outcome target delta m
list, sepby(outcome target delta) noobs
export delimited using "5. output/tables/tab_honestdid_cs_nb2005.csv", replace

di as text ""
di as text "Breakdown Mbar = largest M whose identified set still excludes zero:"
bysort outcome target delta (m): egen byte _anyex = max(excludes_zero)
bysort outcome target delta (m): egen double _bd = max(cond(excludes_zero, m, .))
bysort outcome target delta (m): keep if _n == 1
list outcome target delta _anyex _bd, noobs

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
