********************************************************************************
* 50_poly_a3_estimates.do   (2026-09-30)
* First-exposure estimates on the reconstructed 2005 village POLYGON panel (crosswalk a3,
* complete units: if one child/split village cannot be traced, the parent is dropped; KRB; balanced over 7 waves).
* Specification = 20_firstexp_island_csdid.do (village FE + island x wave; csdid reg notyet long2
* with island covariates; SA eventstudyinteract with never-exposed controls; BJS did_imputation),
* but SEs clustered by DISTRICT (2005 code, 4 digits) + wild cluster bootstrap (Webb, 9999) for TWFE e0.
* Exposure: first MMI>=VI event since 1990 on the unit polygon (04a_mmi_unitpoly_a3.py).
* Cohort: first wave whose enumeration month starts after the event (April 2011/2014, June 2021, May otherwise); g = 2 is dropped.
* Input : 4. cleandata/panel_poly2005_a3.dta, 4. cleandata/mmi_event_native_a3.csv
* Output: 3. temp/es_poly_a3.dta, 3. temp/agg_poly_a3.dta,
*         5. output/figures/fig_es_poly_a3_{conflict_gate,conflict_any}.pdf
*         2. log/50_poly_a3_estimates.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/50_poly_a3_estimates.log", replace text
set linesize 255
which csdid
which reghdfe
which eventstudyinteract
which did_imputation
which boottest

* ── 1. first exposure from unit polygons ──────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
* guard: the 04a run of 30-09 17:25 was cut off (BILLY disk disconnected) and silently stopped at 2018-03-02
qui su ev
di as text "  events: " %td r(min) " to " %td r(max) "; rows " _N
assert r(max) >= mdy(1, 1, 2024)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
gen double ev_hit = ev if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev_hit, by(unit_id2005)
format first_event %td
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
tempfile fx
save `fx'

* ── 2. panel ─────────────────────────────────────────────────────────────────
use "4. cleandata/panel_poly2005_a3.dta", clear
isid id_parent_2005 wave_num
merge m:1 id_parent_2005 using `fx'
count if _merge == 1
di as text "  RESULT panel unit-waves without an event-file record = " r(N)
* Units with no ShakeMap footprint in the 1990-2024 catalog are never exposed (g_wave = 0). On 2026-09-30 these were
* 68 Kutai Kartanegara/Kutai Barat units; since the 30 Sep 21:15 exposure rerun every panel unit has a record.
replace g_wave = 0 if _merge == 1
assert inlist(substr(id_parent_2005, 1, 4), "6402", "6403", "6404") if _merge == 1
count if _merge == 2
di as text "  units in the event file outside the panel (dropped) = " r(N)
drop if _merge == 2   // units outside the panel sample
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
preserve
bysort village_code: keep if _n == 1
di as text "  Units per cohort (before dropping the 2005 cohort):"
tab g_wave
tab island g_wave
restore
egen byte _t2 = tag(village_code) if g_wave == 2
count if _t2 == 1
di as text "  RESULT cohort 2005 (exposed <= May 2005) dropped: units = " r(N)
drop _t2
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
local nvil = r(N)
qui tab kab_g
di as text "  RESULT sample: rows = " _N "; units = `nvil'; districts = " r(r)
qui tab kab_g if g_wave > 0
di as text "  RESULT districts with exposed units = " r(r)
preserve
keep if _t == 1
tab g_wave
restore
drop _t
tempfile full
save `full'

* ── 3. estimation ────────────────────────────────────────────────────────────
tempname E R
postfile `E' str14 y str5 est int e double(b se) using "3. temp/es_poly_a3.dta", replace
postfile `R' str14 y str10 est double(b se p ciL ciU pre_stat pre_p mu N) using "3. temp/agg_poly_a3.dta", replace

foreach y in conflict_gate conflict_any {
    use `full', clear
    di as text _n "================ outcome = `y' ================"
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    di as text "  RESULT `y' pre-exposure mean (exposed, rel = -1) = " %6.4f `mu'

    * Static TWFE
    reghdfe `y' D_post, absorb(village_code islandwave) vce(cluster kab_g)
    local b = _b[D_post]
    local s = _se[D_post]
    local p = 2 * ttail(e(df_r), abs(`b' / `s'))
    post `R' ("`y'") ("TWFE_stat") (`b') (`s') (`p') (.) (.) (.) (.) (`mu') (e(N))
    di as text "  RESULT `y' TWFE static: b = " %9.5f `b' " se(kab) = " %9.5f `s' " p = " %6.4f `p' " N = " e(N) " clusters = " e(N_clust)

    * TWFE event study
    reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    foreach k in 6 5 4 3 2 {
        post `E' ("`y'") ("TWFE") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    post `E' ("`y'") ("TWFE") (-1) (0) (0)
    forvalues k = 0/5 {
        post `E' ("`y'") ("TWFE") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    local b0 = _b[ev_p0]
    local s0 = _se[ev_p0]
    local N = e(N)
    test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    local F = r(F)
    local pF = r(p)
    di as text "  RESULT `y' TWFE-ES e0 = " %9.5f `b0' " se(kab) = " %9.5f `s0' " | joint leads F = " %7.3f `F' " p = " %6.4f `pF'
    qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster village_code)
    di as text "  RESULT `y' TWFE-ES e0 comparison se(village) = " %9.5f _se[ev_p0]
    qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 i.islandwave, absorb(village_code) vce(cluster kab_g)
    boottest ev_p0, cluster(kab_g) weight(webb) reps(9999) seed(42) nograph
    local wp = r(p)
    matrix _CI = r(CI)
    di as text "  RESULT `y' TWFE-ES e0 WCB kab: p = " %6.4f `wp' " CI95 = [" %8.5f _CI[1,1] ", " %8.5f _CI[1,2] "]"
    post `R' ("`y'") ("TWFE_e0") (`b0') (`s0') (`wp') (_CI[1,1]) (_CI[1,2]) (`F') (`pF') (`mu') (`N')

    * Sun & Abraham
    gen _sa_coh = g_wave if g_wave > 0
    gen byte _sa_never = g_wave == 0
    eventstudyinteract `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, cohort(_sa_coh) ///
        control_cohort(_sa_never) absorb(village_code islandwave) vce(cluster kab_g)
    matrix SAb = e(b_iw)
    matrix SAV = e(V_iw)
    local cn : colnames SAb
    local j = 0
    local li ""
    foreach c of local cn {
        local ++j
        local e = cond(substr("`c'", 4, 1) == "m", -real(substr("`c'", 5, .)), real(substr("`c'", 5, .)))
        post `E' ("`y'") ("SA") (`e') (SAb[1,`j']) (sqrt(SAV[`j',`j']))
        if `e' < 0 local li "`li' `j'"
        if `e' == 0 local j0 = `j'
    }
    post `E' ("`y'") ("SA") (-1) (0) (0)
    local nl : word count `li'
    matrix bl = J(1, `nl', .)
    matrix Vl = J(`nl', `nl', .)
    local a = 0
    foreach r of local li {
        local ++a
        matrix bl[1,`a'] = SAb[1,`r']
        local c = 0
        foreach q of local li {
            local ++c
            matrix Vl[`a',`c'] = SAV[`r',`q']
        }
    }
    matrix W = bl * invsym(Vl) * bl'
    local sb = SAb[1,`j0']
    local ss = sqrt(SAV[`j0',`j0'])
    di as text "  RESULT `y' SA e0 = " %9.5f `sb' " se(kab) = " %9.5f `ss' " p = " %6.4f 2*normal(-abs(`sb'/`ss')) ///
        " | joint leads chi2(`nl') = " %7.3f W[1,1] " p = " %6.4f chi2tail(`nl', W[1,1])
    post `R' ("`y'") ("SA_e0") (`sb') (`ss') (2*normal(-abs(`sb'/`ss'))) (.) (.) (W[1,1]) (chi2tail(`nl', W[1,1])) (`mu') (.)
    drop _sa_coh _sa_never

    * Callaway & Sant'Anna
    csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
    matrix bb = e(b)
    matrix VV = e(V)
    local eqs : coleq bb
    local nomit = 0
    local j = 0
    foreach q of local eqs {
        local ++j
        if "`q'" != "wgt" & bb[1,`j'] == 0 & VV[`j',`j'] == 0 local ++nomit
    }
    di as text "  RESULT `y' csdid ATT(g,t) cells omitted = `nomit'"
    assert `nomit' == 0
    csdid_estat simple
    matrix T = r(table)
    local bC = T[1,1]
    local sC = T[2,1]
    local pC = T[4,1]
    local lC = T[5,1]
    local uC = T[6,1]
    csdid_estat pretrend
    local chi = r(chi2)
    local pp = r(pchi2)
    local df = r(df)
    di as text "  RESULT `y' CS average ATT = " %9.5f `bC' " se(kab) = " %9.5f `sC' " p = " %6.4f `pC' ///
        " | pre-trend chi2(`df') = " %7.3f `chi' " p = " %6.4f `pp'
    post `R' ("`y'") ("CS_simple") (`bC') (`sC') (`pC') (`lC') (`uC') (`chi') (`pp') (`mu') (.)
    csdid_estat event
    matrix T = r(table)
    local cn : colnames T
    local j = 0
    foreach c of local cn {
        local ++j
        if regexm("`c'", "^T([mp])([0-9]+)$") {
            local e = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
            post `E' ("`y'") ("CS") (`e') (T[1,`j']) (T[2,`j'])
            if `e' == 0 {
                di as text "  RESULT `y' CS e0 = " %9.5f T[1,`j'] " se(kab) = " %9.5f T[2,`j'] " p = " %6.4f T[4,`j']
                post `R' ("`y'") ("CS_e0") (T[1,`j']) (T[2,`j']) (T[4,`j']) (T[5,`j']) (T[6,`j']) (.) (.) (`mu') (.)
            }
        }
    }
    matlist T, format(%9.5f)

    * Borusyak, Jaravel & Spiess
    use `full', clear
    did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/5) pretrends(5) ///
        autosample cluster(kab_g)
    forvalues h = 0/5 {
        capture post `E' ("`y'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    forvalues k = 1/5 {
        capture post `E' ("`y'") ("BJS") (-`k') (_b[pre`k']) (_se[pre`k'])
    }
    di as text "  RESULT `y' BJS e0 = " %9.5f _b[tau0] " se(kab) = " %9.5f _se[tau0] " p = " %6.4f 2*normal(-abs(_b[tau0]/_se[tau0])) ///
        " | pre-trend(5) F = " %7.3f e(pre_F) " p = " %6.4f e(pre_p)
    post `R' ("`y'") ("BJS_e0") (_b[tau0]) (_se[tau0]) (2*normal(-abs(_b[tau0]/_se[tau0]))) (.) (.) (e(pre_F)) (e(pre_p)) (`mu') (.)
    forvalues k = 1/5 {
        capture di as text "  RESULT `y' BJS pre`k' = " %9.5f _b[pre`k'] " (" %8.5f _se[pre`k'] ")"
    }
}
postclose `E'
postclose `R'

* ── 4. summary and figures ────────────────────────────────────────────────────
use "3. temp/agg_poly_a3.dta", clear
list, noobs sepby(y) abbreviate(10)
use "3. temp/es_poly_a3.dta", clear
gen z = b / se if se > 0
sort y est e
list y est e b se z, noobs sepby(y est)
gen double lo = b - invnormal(0.975) * se
gen double hi = b + invnormal(0.975) * se
gen double x = e + cond(est == "CS", -0.27, cond(est == "SA", -0.09, cond(est == "TWFE", 0.09, 0.27)))
foreach y in conflict_gate conflict_any {
    twoway (rcap lo hi x if y == "`y'" & est == "CS", lcolor(navy)) ///
           (scatter b x if y == "`y'" & est == "CS", mcolor(navy) msymbol(O)) ///
           (rcap lo hi x if y == "`y'" & est == "SA", lcolor(dkgreen)) ///
           (scatter b x if y == "`y'" & est == "SA", mcolor(dkgreen) msymbol(T)) ///
           (rcap lo hi x if y == "`y'" & est == "TWFE", lcolor(maroon)) ///
           (scatter b x if y == "`y'" & est == "TWFE", mcolor(maroon) msymbol(D)) ///
           (rcap lo hi x if y == "`y'" & est == "BJS" & e >= 0, lcolor(dkorange)) ///
           (scatter b x if y == "`y'" & est == "BJS" & e >= 0, mcolor(dkorange) msymbol(S)), ///
        yline(0, lcolor(gs10)) xline(-0.5, lpattern(dash) lcolor(gs10)) xlabel(-6(1)5) ///
        xtitle("Census waves relative to first exposure") ytitle("Effect on `y'") ///
        legend(order(2 "Callaway-Sant'Anna" 4 "Sun-Abraham" 6 "TWFE" 8 "BJS imputation") rows(1) position(6)) ///
        graphregion(color(white)) note("Polygon panel (2005 units, complete children), KRB; 95% CI, SE clustered by district." "BJS leads are measured against all untreated periods, not e = -1, and are not plotted.")
    graph export "5. output/figures/fig_es_poly_a3_`y'.pdf", replace
}
di as text "  RESULT done"
log close
