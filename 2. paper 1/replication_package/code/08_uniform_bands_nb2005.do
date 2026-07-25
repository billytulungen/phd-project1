********************************************************************************
* 08_uniform_bands_nb2005.do
* SIMULTANEOUS (uniform / sup-t) CONFIDENCE BANDS for the CS(2021) event study.
*
* Motivation. Baker, Callaway, Cunningham, Goodman-Bacon and Sant'Anna,
*   "Difference-in-Differences Designs: A Practitioner's Guide" (JEL), Section
*   5.1.3: reading an entire event-study path off POINTWISE confidence intervals
*   performs many hypothesis tests at once without adjusting critical values.
*   The object that supports statements about the whole path is a uniform band.
*   This matters here because the paper's reading of the composite leads turns on
*   whether the individually significant lead two waves before exposure survives
*   joint inference.
*
* csdid's wboot option returns UNIFORM confidence intervals by default (the
*   multiplier bootstrap of Callaway and Sant'Anna 2021); "pointwise" is the
*   opt-out. We report both so the widening is visible.
*
* Specification is identical to the primary 08_analysis_csdid_nb2005.do:
*   dripw, not-yet-treated controls, window-aligned first exposure, $ctrl_base.
* Nothing here changes the headline estimate; only the inference reported around
* the event-study path.
*
* Output: 2. log/08_uniform_bands_nb2005.log
*         5. output/tables/tab_uniform_bands_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close

* $root is normally set by 00_master.do -> config.do. Fallback for standalone runs
* mirrors the value in config.do; edit there, not here, when relocating the project.
if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/08_uniform_bands_nb2005.log", replace text

di as text "============================================================"
di as text " CS(2021) event study: pointwise vs UNIFORM confidence bands"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ── Dependency check ─────────────────────────────────────────────────────────
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta"
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    log close
    exit 601
}

* ── Build the analysis panel once, exactly as the primary do-file does ───────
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
save "3. temp/uniband_panel_nb2005.dta", replace
di as text "Analysis panel saved. N = " _N

* ── Results storage ──────────────────────────────────────────────────────────
tempname pf
postfile `pf' str14 outcome str10 band str10 term double b se ll ul ///
    using "3. temp/uniform_bands_nb2005.dta", replace

foreach y in conflict_warga conflict_any {

    di as text ""
    di as text "════════════════════════════════════════════════════════════"
    di as text " outcome = `y'"
    di as text "════════════════════════════════════════════════════════════"

    use "3. temp/uniband_panel_nb2005.dta", clear
    set seed 42

    * RIF file lets the wild bootstrap run on saved influence functions rather
    * than re-estimating every ATT(g,t), which is what makes 999 reps feasible.
    capture noisily csdid `y' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet ///
        saverif("3. temp/rif_uniband_`y'") replace
    if _rc {
        di as error "csdid `y' FAILED (rc=" _rc ")"
        continue
    }
    di as text "  N = " e(N) "   Control: " e(control_group)

    use "3. temp/rif_uniband_`y'", clear

    * ---- (a) asymptotic, POINTWISE: reproduces what the paper plots ----------
    di as text ""
    di as text "  ── (a) POINTWISE 95% CI (asymptotic influence-function SEs) ──"
    capture noisily csdid_stats event
    if _rc == 0 {
        capture matrix E = r(table)
        if _rc == 0 {
            local cn : colnames E
            local j = 1
            foreach c of local cn {
                post `pf' ("`y'") ("pointwise") ("`c'") ///
                    (E[1,`j']) (E[2,`j']) (E[5,`j']) (E[6,`j'])
                local ++j
            }
        }
    }

    * ---- (b) wild bootstrap, UNIFORM band (csdid default under wboot) -------
    di as text ""
    di as text "  ── (b) UNIFORM 95% band (multiplier bootstrap, 999 reps) ──"
    capture noisily csdid_stats event, wboot reps(999) seed(42)
    if _rc == 0 {
        capture matrix U = r(table)
        if _rc == 0 {
            local cn : colnames U
            local j = 1
            foreach c of local cn {
                post `pf' ("`y'") ("uniform") ("`c'") ///
                    (U[1,`j']) (U[2,`j']) (U[5,`j']) (U[6,`j'])
                local ++j
            }
        }
    }
}

postclose `pf'

* ── Export ───────────────────────────────────────────────────────────────────
use "3. temp/uniform_bands_nb2005.dta", clear
gen byte covers_zero = (ll <= 0 & ul >= 0)
label var covers_zero "1 = interval contains zero"
list, sepby(outcome band) noobs
export delimited using "5. output/tables/tab_uniform_bands_nb2005.csv", replace
di as text ""
di as text "Saved: 5. output/tables/tab_uniform_bands_nb2005.csv"

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
