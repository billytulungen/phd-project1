********************************************************************************
* 54_poly_a3_sample_rule.do   (2026-10-03)
* Checks the complete-children rule of 34_orphan_parents.py (a unit is dropped when one of its split
* villages cannot be located, so that the outcome always covers the fixed unit polygon).
*   A. Selection: does later exposure predict being dropped, and do dropped units differ in pre-exposure
*      conflict (2005 level, 2005-2008 change) within province / district?
*   B. Estimates on the main panel and on the relaxed panel (dropped units put back), same specification
*      as 50_poly_a3_estimates.do: TWFE static, TWFE event study e0, CS, BJS; SEs clustered by district.
* Input : 4. cleandata/panel_poly2005_a3.dta, panel_poly2005_a3_relaxed.dta, mmi_event_native_a3.csv
*         3. temp/trace2005/sample_rule_units_a3.dta (04_build_panel_sample_rules.py)
* Output: 3. temp/sample_rule_a3.dta, 2. log/54_poly_a3_sample_rule.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/54_poly_a3_sample_rule.log", replace text
set linesize 255

* ── 0. first exposure per unit (same rule as 50) ──────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
gen double ev_hit = ev if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev_hit, by(unit_id2005)
gen byte g_wave = 0
local i = 1
* cohort = first wave whose enumeration starts after the event. Field months (questionnaires and manuals, checked
* 2026-10-05): 2011 and 2014 April (Pedoman Pencacah 2011; 2014 form dated April 2014), 2021 June (its disaster item
* covers Jan-May 2021), 2018 and 2024 May; 2005 and 2008 undocumented, May assumed. Until 2026-10-05 the cutoff was
* 1 May for every wave, which put 28 units hit on 24 Apr 2011 (during enumeration) into cohort 2011.
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    local ++i
    local m0 = cond(inlist(`w', 2011, 2014), 4, cond(`w' == 2021, 6, 5))
    replace g_wave = `i' if g_wave == 0 & !missing(first_event) & first_event < mdy(`m0', 1, `w')
}
rename unit_id2005 id_parent_2005
keep id_parent_2005 g_wave
tempfile fx
save `fx'

* ── A. selection ─────────────────────────────────────────────────────────────
use "3. temp/trace2005/sample_rule_units_a3.dta", clear
merge m:1 id_parent_2005 using `fx', keep(master match)
replace g_wave = 0 if _merge == 1   // no ShakeMap footprint: never exposed
drop _merge
gen byte dropped = 1 - in_main
gen byte exp_pre = g_wave == 2              // exposed before the panel (dropped from estimation anyway)
gen byte exp_new = g_wave >= 3              // first exposed during the panel: the identifying units
egen kab_g = group(kab4)
egen prov_g = group(prov2)
preserve
keep if wave_num == 2
count if dropped
di as text _n "  RESULT units: " _N "; dropped = " r(N)
tab dropped exp_new, row
foreach fe in prov_g kab_g {
    reghdfe dropped exp_new exp_pre, absorb(`fe') vce(cluster kab_g)
    di as text "  RESULT dropped ~ exposure, FE `fe': newly exposed " %8.4f _b[exp_new] " (" %7.4f _se[exp_new] ")"
}
restore

* pre-exposure conflict: 2005 level (all units observed in 2005) and 2005-2008 change (units not exposed by 2008)
foreach y in conflict_gate conflict_any {
    preserve
    keep if wave_num == 2 & g_wave != 2
    foreach fe in prov_g kab_g {
        reghdfe `y' c.dropped##c.exp_new, absorb(`fe') vce(cluster kab_g)
        di as text "  RESULT 2005 level `y', FE `fe': dropped " %8.4f _b[dropped] " (" %7.4f _se[dropped] ///
            ") | dropped x newly exposed " %8.4f _b[c.dropped#c.exp_new] " (" %7.4f _se[c.dropped#c.exp_new] ")"
    }
    restore
    preserve
    keep if inlist(wave_num, 2, 3) & (g_wave == 0 | g_wave >= 4)
    keep id_parent_2005 wave_num `y' dropped exp_new kab_g prov_g
    reshape wide `y', i(id_parent_2005) j(wave_num)
    gen d_`y' = `y'3 - `y'2
    foreach fe in prov_g kab_g {
        reghdfe d_`y' c.dropped##c.exp_new, absorb(`fe') vce(cluster kab_g)
        di as text "  RESULT 2005-08 change `y', FE `fe': dropped " %8.4f _b[dropped] " (" %7.4f _se[dropped] ///
            ") | dropped x newly exposed " %8.4f _b[c.dropped#c.exp_new] " (" %7.4f _se[c.dropped#c.exp_new] ")"
    }
    restore
}

* ── B. estimates: main vs relaxed panel ──────────────────────────────────────
tempname R
postfile `R' str8 panel str14 y str10 est double(b se p N units) using "3. temp/sample_rule_a3.dta", replace
foreach pn in main relaxed {
    local f = cond("`pn'" == "main", "4. cleandata/panel_poly2005_a3.dta", "4. cleandata/panel_poly2005_a3_relaxed.dta")
    use "`f'", clear
    isid id_parent_2005 wave_num
    merge m:1 id_parent_2005 using `fx', keep(master match)
    count if _merge == 1
    di as text "  RESULT `pn': unit-waves without an event record (never exposed) = " r(N)
    replace g_wave = 0 if _merge == 1
    drop _merge
    egen long village_code = group(id_parent_2005)
    egen kab_g = group(kab4)
    gen byte island = .
    replace island = 1 if inrange(real(prov2), 11, 21)
    replace island = 2 if inrange(real(prov2), 31, 36)
    replace island = 3 if inrange(real(prov2), 51, 53)
    replace island = 4 if inrange(real(prov2), 61, 65)
    replace island = 5 if inrange(real(prov2), 71, 76)
    replace island = 6 if inrange(real(prov2), 81, 82)
    replace island = 7 if inrange(real(prov2), 91, 94)
    assert !missing(island)
    egen islandwave = group(island wave_num)
    forvalues k = 2/7 {
        gen byte isl`k' = island == `k'
    }
    drop if g_wave == 2   // no pre-period
    gen byte D_post = g_wave > 0 & wave_num >= g_wave
    gen int rel = wave_num - g_wave if g_wave > 0
    forvalues k = 6(-1)2 {
        gen byte ev_m`k' = rel == -`k'
    }
    forvalues k = 0/5 {
        gen byte ev_p`k' = rel == `k'
    }
    gen int Ei = g_wave if g_wave > 0
    egen byte _t = tag(village_code)
    count if _t == 1
    local nu = r(N)
    count if _t == 1 & g_wave > 0
    di as text "  RESULT `pn': rows = " _N "; units = `nu'; exposed units = " r(N)
    drop _t
    tempfile full
    save `full'

    foreach y in conflict_gate conflict_any {
        use `full', clear
        reghdfe `y' D_post, absorb(village_code islandwave) vce(cluster kab_g)
        post `R' ("`pn'") ("`y'") ("TWFE_stat") (_b[D_post]) (_se[D_post]) (2*ttail(e(df_r), abs(_b[D_post]/_se[D_post]))) (e(N)) (`nu')
        reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        local b0 = _b[ev_p0]
        local s0 = _se[ev_p0]
        test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
        post `R' ("`pn'") ("`y'") ("TWFE_e0") (`b0') (`s0') (2*ttail(e(df_r), abs(`b0'/`s0'))) (e(N)) (`nu')
        di as text "  RESULT `pn' `y' TWFE e0 = " %9.5f `b0' " (" %8.5f `s0' ") | leads F p = " %6.4f r(p)
        csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
        csdid_estat event
        matrix T = r(table)
        local cn : colnames T
        local j = 0
        foreach c of local cn {
            local ++j
            if "`c'" == "Tp0" {
                post `R' ("`pn'") ("`y'") ("CS_e0") (T[1,`j']) (T[2,`j']) (T[4,`j']) (.) (`nu')
                di as text "  RESULT `pn' `y' CS e0 = " %9.5f T[1,`j'] " (" %8.5f T[2,`j'] ")"
            }
        }
        use `full', clear
        did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/5) ///
            autosample cluster(kab_g)
        post `R' ("`pn'") ("`y'") ("BJS_e0") (_b[tau0]) (_se[tau0]) (2*normal(-abs(_b[tau0]/_se[tau0]))) (.) (`nu')
        di as text "  RESULT `pn' `y' BJS e0 = " %9.5f _b[tau0] " (" %8.5f _se[tau0] ")"
    }
}
postclose `R'

use "3. temp/sample_rule_a3.dta", clear
reshape wide b se p N units, i(y est) j(panel) string
gen diff = brelaxed - bmain
list y est bmain semain brelaxed serelaxed diff unitsmain unitsrelaxed, noobs sepby(y) abbreviate(12)
di as text "  RESULT done"
log close
