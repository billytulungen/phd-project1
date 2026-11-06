********************************************************************************
* 75_mech_eventstudy_figs.do   (2026-10-06)
* One event-study figure per mechanism candidate, with every estimator used for it, from saved coefficients
* (nothing is re-estimated):
*   PODES items      3. temp/es_poly_a3_mech_cov.dta (53: TWFE, TWFE + baseline x wave, CS)
*                    3. temp/es_battery_a3.dta (74: TWFE island / province / baseline), 3. temp/mech_cs_a3.dta (61: CS)
*   VIIRS annual     3. temp/es_viirs_a3.dta (55: TWFE prov x year, unit trends, BJS, BJS unit trends),
*                    3. temp/es_sat_cs_a3.dta part A (72: CS), 3. temp/es_ntl_dcdh_a3.dta part A (73: dCdH)
*   Annual 2000-25   3. temp/es_mech_satellite_a3.dta timing "full" (58: TWFE prov x year, BJS),
*                    3. temp/es_ntl_dcdh_a3.dta part C (73: dCdH, night lights only)
*   Open Buildings   3. temp/es_openbuildings_a3.dta (57: TWFE box x year, BJS), es_sat_cs_a3.dta part B (72: CS)
*   Black Marble     3. temp/es_bm_exposure_a3.dta (64: TWFE province x month, quarters)
*   GHS-SMOD         3. temp/es_smod_cs_a3.dta (72b: TWFE island x epoch "TD", CS "D", CS event time in years)
* Alignment (annual data): TWFE/BJS drop the quake year, so e0 = first full year after the quake. CS (72) and dCdH (73)
* keep the quake year as the first treated period; their quake-year coefficient is dropped here and later lags are
* shifted by one, so every estimator shows e0 = first full year. dCdH placebo l compares year F-1-l with F-1 and is
* plotted at e = -1-l (same orientation as a TWFE lead: positive = higher before, i.e. falling into the shock).
* BJS leads are measured against all untreated periods, not e = -1, and are not plotted (as in 50).
* Output: 5. output/figures/mech_es/fig_es_<outcome>.pdf, 2. log/75_mech_eventstudy_figs.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/75_mech_eventstudy_figs.log", replace text
set linesize 255
set varabbrev off
capture mkdir "5. output/figures/mech_es"

* ── 1. one long file: key, est, e, b, se ─────────────────────────────────────
tempfile L
clear
gen str20 key = ""
gen str40 est = ""
gen double e = .
gen double b = .
gen double se = .
save `L'

* PODES items (53)
use "3. temp/es_poly_a3_mech_cov.dta", clear
drop if inlist(y, "conflict_gate", "conflict_any")
gen str40 est2 = cond(est == "CS", "Callaway-Sant'Anna", cond(spec == "base", "TWFE + baseline x wave", "TWFE"))
keep if (est == "TWFE" & inlist(spec, "none", "base")) | (est == "CS" & spec == "none")
rename (y est2) (key est_)
keep key est_ e b se
rename est_ est
append using `L'
save `L', replace

* battery items (74) and their CS (61)
use "3. temp/es_battery_a3.dta", clear
gen str40 est = cond(spec == "plain", "TWFE", cond(spec == "prov", "TWFE, province x wave", "TWFE + baseline x wave"))
rename y key
keep key est e b se
append using `L'
save `L', replace
use "3. temp/mech_cs_a3.dta", clear
keep if inlist(y, "mit_evac", "rd_agri_allyear")
gen str40 est = "Callaway-Sant'Anna"
rename y key
keep key est e b se
append using `L'
save `L', replace

* VIIRS annual (55); BJS leads not plotted
use "3. temp/es_viirs_a3.dta", clear
keep if inlist(est, "TWFEp", "TWFEtr", "BJS", "BJStr")
drop if inlist(est, "BJS", "BJStr") & e < 0
replace est = cond(est == "TWFEp", "TWFE", cond(est == "TWFEtr", "TWFE, unit trends", cond(est == "BJS", "BJS", "BJS, unit trends")))
replace y = "v_" + y
rename y key
keep key est e b se
append using `L'
save `L', replace

* annual 2000-25 (58, timing full)
use "3. temp/es_mech_satellite_a3.dta", clear
keep if tm == "full" & inlist(est, "TWFEp", "BJS")
replace est = cond(est == "TWFEp", "TWFE", "BJS")
replace y = "a_" + y
rename y key
keep key est e b se
append using `L'
save `L', replace

* Open Buildings (57)
use "3. temp/es_openbuildings_a3.dta", clear
keep if inlist(est, "TWFE", "BJS")
replace y = "ob_" + y
rename y key
keep key est e b se
append using `L'
save `L', replace

* CS for VIIRS and Open Buildings (72): drop the quake year, shift lags
capture confirm file "3. temp/es_sat_cs_a3.dta"
if !_rc {
    use "3. temp/es_sat_cs_a3.dta", clear
    keep if inlist(part, "A", "B")
    drop if e == 0                                 // quake year (partly treated)
    replace e = e - 1 if e > 0
    gen str20 key = cond(part == "A", "v_", "ob_") + y
    gen str40 est = "Callaway-Sant'Anna"
    keep key est e b se
    append using `L'
    save `L', replace
}

* dCdH (73): Effect_1 = quake year dropped, Effect_l -> e = l - 2; Placebo_l -> e = -1 - l
capture confirm file "3. temp/es_ntl_dcdh_a3.dta"
if !_rc {
    use "3. temp/es_ntl_dcdh_a3.dta", clear
    drop if missing(b)
    drop if kind == "eff" & l == 1
    gen double e = cond(kind == "eff", l - 2, -1 - l)
    gen str20 key = cond(part == "A", "v_lrad", "a_lntl")
    gen str40 est = cond(spec == "default", "dCdH", "dCdH, unit trends")
    expand 2 if kind == "eff" & l == 2, gen(_ref)  // reference point e = -1
    replace e = -1 if _ref
    replace b = 0 if _ref
    replace se = 0 if _ref
    keep key est e b se
    append using `L'
    save `L', replace
}

* Black Marble quarterly (64)
use "3. temp/es_bm_exposure_a3.dta", clear
rename q e
gen str20 key = "bm_lrad"
gen str40 est = "TWFE"
keep key est e b se
append using `L'
save `L', replace

* GHS-SMOD (72b): CS event time is in years (epochs 10 years apart)
use "3. temp/es_smod_cs_a3.dta", clear
replace e = e / 10 if part == "D" & e != -1
gen str40 est = cond(part == "TD", "TWFE", "Callaway-Sant'Anna")
gen str20 key = "s_" + y
keep key est e b se
append using `L'
duplicates drop key est e, force
save `L', replace

* reference period for every estimator that has leads relative to e = -1
use `L', clear
drop if b == 0 & se == 0 & e != -1                 // coefficients not identified (posted as 0 with SE 0)
bysort key est: egen _hasneg = max(e < 0)
bysort key est: egen _hasref = max(e == -1)
expand 2 if _hasneg & !_hasref & e == 0, gen(_r)
replace e = -1 if _r
replace b = 0 if _r
replace se = 0 if _r
drop _hasneg _hasref _r
gen double lo = b - 1.96 * se
gen double hi = b + 1.96 * se
save `L', replace
tab key est

* ── 2. figures ───────────────────────────────────────────────────────────────
* estimator order, colour and marker (CS navy circle, TWFE maroon diamond, BJS orange square as in 50)
local ESTS `""TWFE" "TWFE + baseline x wave" "TWFE, province x wave" "TWFE, unit trends" "Callaway-Sant'Anna" "BJS" "BJS, unit trends" "dCdH" "dCdH, unit trends""'
local COL  `""maroon" "purple" "gs8" "gs8" "navy" "orange" "orange" "teal" "teal""'
local SYM  `""D" "S" "Dh" "X" "O" "S" "Sh" "T" "Th""'

* key | title | x-axis title
local K1  `"signal_strong|Strong mobile-phone signal|Census waves relative to first exposure"'
local K2  `"rd_asph|Main road asphalted|Census waves relative to first exposure"'
local K3  `"market_perm|Permanent or semi-permanent market|Census waves relative to first exposure"'
local K4  `"ln_shops|Shops and stalls, ln(1+n)|Census waves relative to first exposure"'
local K5  `"agri_income|Agriculture is the main income source|Census waves relative to first exposure"'
local K6  `"ihs_tki|Migrant workers abroad, asinh|Census waves relative to first exposure"'
local K7  `"ln_transfer|Transfers from government, ln(1+Rp m)|Census waves relative to first exposure"'
local K8  `"mit_equip|Disaster safety equipment|Census waves relative to first exposure"'
local K9  `"mit_evac|Evacuation signs or routes|Census waves relative to first exposure"'
local K10 `"rd_agri_allyear|All-year road to farming area|Census waves relative to first exposure"'
local K11 `"police|Police post in the village|Census waves relative to first exposure"'
local K12 `"siskam_build|Security post built or maintained|Census waves relative to first exposure"'
local K13 `"sec_patrol|Residents formed a security squad|Census waves relative to first exposure"'
local K14 `"sec_linmas_add|Residents added linmas members|Census waves relative to first exposure"'
local K15 `"ihs_linmas|Linmas members, asinh|Census waves relative to first exposure"'
local K16 `"crime_theft|Theft|Census waves relative to first exposure"'
local K17 `"crime_theft_broad|Theft or looting|Census waves relative to first exposure"'
local K18 `"crime_robbery|Robbery|Census waves relative to first exposure"'
local K19 `"crime_assault|Assault|Census waves relative to first exposure"'
local K20 `"v_lrad|VIIRS ln(1 + radiance), 2013-2025|Full years relative to the quake (quake year excluded)"'
local K21 `"v_lit_share|VIIRS lit share of area, 2013-2025|Full years relative to the quake (quake year excluded)"'
local K22 `"a_lntl|ln(1 + night lights), NPP-VIIRS-like 2000-2024|Full years relative to the quake (quake year excluded)"'
local K23 `"a_ndvi_max|Maximum NDVI, 2000-2025|Full years relative to the quake (quake year excluded)"'
local K24 `"a_ndvi_agri|Maximum NDVI, agricultural units|Full years relative to the quake (quake year excluded)"'
local K25 `"a_lpop|ln(1 + population), WorldPop 2000-2020|Full years relative to the quake (quake year excluded)"'
local K26 `"ob_lb|ln(1 + building count), Open Buildings|Full years relative to the quake (quake year excluded)"'
local K27 `"ob_presence|Building presence, Open Buildings|Full years relative to the quake (quake year excluded)"'
local K28 `"ob_height|Mean building height, Open Buildings|Full years relative to the quake (quake year excluded)"'
local K29 `"bm_lrad|Black Marble monthly ln(1 + radiance), 2014-2023|Quarters relative to the quake"'
local K30 `"s_sh_urban|Urban share of unit (GHS-SMOD class >= 21)|Epochs (decades) relative to first exposure"'
local K31 `"s_sh_settled|Settled share of unit (GHS-SMOD class >= 13)|Epochs (decades) relative to first exposure"'
local K32 `"s_smod_mean|Mean GHS-SMOD class|Epochs (decades) relative to first exposure"'

forvalues i = 1/32 {
    tokenize `"`K`i''"', parse("|")
    local key `1'
    local ttl `"`3'"'
    local xt `"`5'"'
    use `L', clear
    keep if key == "`key'"
    if _N == 0 {
        di as text "  RESULT figure `key': no coefficients, skipped"
        continue
    }
    * estimators present, in the fixed order
    local present ""
    local np = 0
    local j = 0
    foreach s of local ESTS {
        local ++j
        qui count if est == "`s'"
        if r(N) > 0 {
            local present `"`present' `j'"'
            local ++np
        }
    }
    local gap = cond(`np' > 1, min(0.12, 0.6 / `np'), 0)
    local cmd ""
    local leg ""
    local k = 0
    foreach j of local present {
        local ++k
        local s : word `j' of `ESTS'
        local c : word `j' of `COL'
        local m : word `j' of `SYM'
        local off = (`k' - (`np' + 1) / 2) * `gap'
        gen double x`j' = e + `off' if est == "`s'"
        local cmd `"`cmd' (rcap hi lo x`j', lcolor(`c') lwidth(medthin)) (scatter b x`j', mcolor(`c') msymbol(`m') msize(small))"'
        local leg `"`leg' `=2*`k'' "`s'""'
    }
    qui su e
    local xmin = r(min)
    local xmax = r(max)
    twoway `cmd', yline(0, lcolor(gs10) lpattern(dash)) xline(-0.5, lcolor(gs10) lpattern(dash)) ///
        xlabel(`xmin'(1)`xmax') xtitle(`"`xt'"') ytitle("Effect") title(`"`ttl'"', size(medium)) ///
        legend(order(`leg') cols(3) size(small) position(6)) graphregion(color(white)) plotregion(color(white)) ///
        note("95% confidence intervals; standard errors clustered by district.", size(vsmall))
    graph export "5. output/figures/mech_es/fig_es_`key'.pdf", replace
    di as text "  RESULT figure `key': estimators `np'"
}
di as text "  RESULT done"
log close
