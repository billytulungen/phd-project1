********************************************************************************
* 53_poly_a3_mech_cov.do   (2026-09-30)
* (A) PODES mechanisms on the a3 polygon panel: TWFE event study (without and with baseline level x wave) + CS (reg,
*     notyet, long2, island covariates), district clusters. Items and rules: 03_raw_mech_cov.py (revised 2026-10-04).
* (B) Conflict with time-invariant pre-treatment covariates (PODES 2005 + unit polygons, 03_raw_mech_cov.py):
*     TWFE (X x wave), SA (X x wave), CS (X directly = X x wave in the long difference), BJS timecontrols(X).
*     Comparison: specification without X (= 50_poly_a3_estimates.do). Sections 1-2 are copied from 50.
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
*         2. log/53_poly_a3_mech_cov.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
local RUNA : environment RUNA
if "`RUNA'" == "" local RUNA 1
local lsfx = cond("`RUNA'" == "0", "_partB", "")
log using "2. log/53_poly_a3_mech_cov`lsfx'.log", replace text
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


* ── merge mechanisms and covariates─────────────────────────────────────────────
merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_poly2005_a3.dta"
count if _merge == 1
di as text "  RESULT merge mechanisms: unmatched panel rows = " r(N)
assert r(N) == 0
drop if _merge == 2   // cohort-2005 units (already dropped from the sample)
drop _merge
merge m:1 id_parent_2005 using "4. cleandata/cov2005_poly_a3.dta"
count if _merge == 1
di as text "  RESULT merge covariates: unmatched panel rows = " r(N)
assert r(N) == 0
drop if _merge == 2   // units outside the sample
drop _merge
gen double ihs_linmas = asinh(n_linmas)
gen double ihs_tki = asinh(n_tki)
gen double ln_shops = ln(1 + n_shops)
gen double ln_transfer = ln(1 + transfer_ext)
local X "coastal topo_slope topo_valley forest_in forest_edge agri05 ln_pop05 c_lat c_lon ln_area"
* continuous covariates standardized (z) so the did_imputation SE iterations converge; changes TWFE/SA/CS only in scale
foreach v in ln_pop05 c_lat c_lon ln_area {
    qui su `v'
    replace `v' = (`v' - r(mean)) / r(sd)
}
* covariate balance: exposed units (cohorts 2008-2024) vs never exposed
preserve
bysort village_code: keep if _n == 1
gen byte exposed = g_wave > 0
foreach v of local X {
    qui su `v' if exposed == 1
    local m1 = r(mean)
    qui su `v' if exposed == 0
    local m0 = r(mean)
    qui su `v'
    di as text "  RESULT covariate `v': exposed = " %8.3f `m1' " | never = " %8.3f `m0' " | std diff = " %6.3f (`m1' - `m0') / r(sd)
}
restore
foreach v of local X {
    forvalues k = 3/8 {
        gen double `v'_w`k' = `v' * (wave_num == `k')
    }
}
local XW ""
foreach v of local X {
    local XW "`XW' `v'_w3-`v'_w8"
}
tempfile full2
save `full2'

tempname E
postfile `E' str18 y str8 est str4 spec int e double(b se) using "3. temp/es_poly_a3_mech_cov`lsfx'.dta", replace

* ── (A) mechanisms ───────────────────────────────────────────────────────────
if "`RUNA'" != "0" {
foreach y in crime_theft crime_theft_broad crime_robbery crime_assault signal_strong rd_asph police siskam_build ihs_linmas ///
        agri_income ihs_tki sec_patrol sec_linmas_add market_perm ln_shops mit_equip ln_transfer {
    use `full2', clear
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    * baseline level x wave: exposed units started from different levels and several items converge toward a ceiling
    * (asphalt road, signal), so the level at the first observed wave is interacted with wave dummies. Items first asked
    * in 2008 (mit_equip, ln_transfer) use 2008 as the baseline and drop cohort 2008, for which it is post-treatment.
    preserve
    qui su wave_num if !missing(`y')
    local w0 = r(min)
    gen double _b0 = `y' if wave_num == `w0'
    bysort village_code (_b0): replace _b0 = _b0[1]
    local bw ""
    forvalues k = `=`w0'+1'/8 {
        gen double _bw`k' = _b0 * (wave_num == `k')
        local bw "`bw' _bw`k'"
    }
    drop if wave_num == `w0'     // the baseline wave is conditioned on, so it must not also serve as a lead period
    if `w0' > 2 drop if g_wave == `w0'
    capture noisily reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 `bw', absorb(village_code islandwave) vce(cluster kab_g)
    if !_rc {
        local s ""
        forvalues k = 0/3 {
            local s = "`s' | e`k' " + string(_b[ev_p`k'], "%8.4f") + " (" + string(_se[ev_p`k'], "%6.4f") + ")"
        }
        foreach k in 6 5 4 3 2 {
            post `E' ("`y'") ("TWFE") ("base") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
        }
        forvalues k = 0/5 {
            post `E' ("`y'") ("TWFE") ("base") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
        }
        local sm2 = string(_b[ev_m2], "%8.4f") + " (" + string(_se[ev_m2], "%6.4f") + ")"
        capture test ev_m5 ev_m4 ev_m3 ev_m2
        local lp = cond(_rc, ., r(p))
        di as text "  RESULT MECH `y' TWFE + baseline x wave (baseline wave `w0'): e-2 `sm2' `s' | lead p " %6.4f `lp' " | N " e(N)
    }
    restore
    qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
    local N = e(N)
    foreach k in 6 5 4 3 2 {
        post `E' ("`y'") ("TWFE") ("none") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    forvalues k = 0/5 {
        post `E' ("`y'") ("TWFE") ("none") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    local s ""
    forvalues k = 0/3 {
        local s = "`s' | e`k' " + string(_b[ev_p`k'], "%8.4f") + " (" + string(_se[ev_p`k'], "%6.4f") + ")"
    }
    local sm2 = string(_b[ev_m2], "%8.4f") + " (" + string(_se[ev_m2], "%6.4f") + ")"
    qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
    di as text "  RESULT MECH `y' TWFE: mean " %6.3f `mu' " | e-2 `sm2' `s' | lead p " %6.4f r(p) " | N `N'"
    if "`y'" == "ln_transfer" continue      // three waves (2008-2014): too few periods for the CS event aggregation
    capture noisily csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
    if _rc {
        di as text "  RESULT MECH `y' CS FAILED rc = " _rc
        continue
    }
    qui csdid_estat pretrend
    local chi = r(chi2)
    local df = r(df)
    local pp = r(pchi2)
    qui csdid_estat event
    matrix T = r(table)
    local cn : colnames T
    local j = 0
    local s ""
    foreach c of local cn {
        local ++j
        if regexm("`c'", "^T([mp])([0-9]+)$") {
            local e = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
            post `E' ("`y'") ("CS") ("none") (`e') (T[1,`j']) (T[2,`j'])
            if inrange(`e', 0, 3) local s = "`s' | e`e' " + string(T[1,`j'], "%8.4f") + " (" + string(T[2,`j'], "%6.4f") + ")"
        }
        if "`c'" == "Pre_avg" local pa = string(T[1,`j'], "%8.4f") + " (" + string(T[2,`j'], "%6.4f") + ")"
    }
    di as text "  RESULT MECH `y' CS: mean lead `pa' `s' | pre-trend cells chi2(`df') = " %7.2f `chi' " p = " %6.4f `pp'
}

}
* ── (B) conflict with 2005 covariates ──────────────────────────────────────────
foreach y in conflict_gate conflict_any {
    foreach spec in none cov {
        use `full2', clear
        local xtw = cond("`spec'" == "cov", "`XW'", "")
        local xcs = cond("`spec'" == "cov", "`X'", "")
        * TWFE
        qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 `xtw', absorb(village_code islandwave) vce(cluster kab_g)
        foreach k in 6 5 4 3 2 {
            post `E' ("`y'") ("TWFE") ("`spec'") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
        }
        forvalues k = 0/5 {
            post `E' ("`y'") ("TWFE") ("`spec'") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
        }
        local b0 = _b[ev_p0]
        local s0 = _se[ev_p0]
        local b1 = _b[ev_p1]
        local s1 = _se[ev_p1]
        qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
        di as text "  RESULT COV `y' `spec' TWFE: e0 = " %8.5f `b0' " (" %7.5f `s0' ") p = " %6.4f 2*normal(-abs(`b0'/`s0')) " | e1 = " %8.5f `b1' " (" %7.5f `s1' ") | lead F p = " %6.4f r(p)
        * SA
        gen _sa_coh = g_wave if g_wave > 0
        gen byte _sa_never = g_wave == 0
        local cvo = cond("`spec'" == "cov", "covariates(`XW')", "")
        qui eventstudyinteract `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, cohort(_sa_coh) control_cohort(_sa_never) ///
            absorb(village_code islandwave) vce(cluster kab_g) `cvo'
        matrix SAb = e(b_iw)
        matrix SAV = e(V_iw)
        local cn : colnames SAb
        local j = 0
        local li ""
        foreach c of local cn {
            local ++j
            local e = cond(substr("`c'", 4, 1) == "m", -real(substr("`c'", 5, .)), real(substr("`c'", 5, .)))
            post `E' ("`y'") ("SA") ("`spec'") (`e') (SAb[1,`j']) (sqrt(SAV[`j',`j']))
            if `e' < 0 local li "`li' `j'"
            if `e' == 0 local j0 = `j'
        }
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
        di as text "  RESULT COV `y' `spec' SA: e0 = " %8.5f SAb[1,`j0'] " (" %7.5f sqrt(SAV[`j0',`j0']) ") p = " %6.4f 2*normal(-abs(SAb[1,`j0']/sqrt(SAV[`j0',`j0']))) ///
            " | lead chi2(`nl') p = " %6.4f chi2tail(`nl', W[1,1])
        drop _sa_coh _sa_never
        * CS
        qui csdid `y' isl2-isl7 `xcs', ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
        qui csdid_estat simple
        matrix T = r(table)
        local bC = T[1,1]
        local sC = T[2,1]
        local pC = T[4,1]
        qui csdid_estat pretrend
        local chi = r(chi2)
        local df = r(df)
        local pp = r(pchi2)
        qui csdid_estat event
        matrix T = r(table)
        local cn : colnames T
        local j = 0
        foreach c of local cn {
            local ++j
            if regexm("`c'", "^T([mp])([0-9]+)$") {
                local e = cond(regexs(1) == "m", -real(regexs(2)), real(regexs(2)))
                post `E' ("`y'") ("CS") ("`spec'") (`e') (T[1,`j']) (T[2,`j'])
                if `e' == 0 local c0 = string(T[1,`j'], "%8.5f") + " (" + string(T[2,`j'], "%7.5f") + ") p = " + string(T[4,`j'], "%6.4f")
            }
            if "`c'" == "Pre_avg" local pa = string(T[1,`j'], "%8.5f") + " (" + string(T[2,`j'], "%7.5f") + ")"
        }
        di as text "  RESULT COV `y' `spec' CS: e0 = `c0' | ATT = " %8.5f `bC' " (" %7.5f `sC' ") p = " %6.4f `pC' " | mean lead `pa' | pre-trend cells chi2(`df') = " %7.2f `chi' " p = " %6.4f `pp'
        * BJS
        local tc = cond("`spec'" == "cov", "timecontrols(`X')", "")
        qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/5) pretrends(5) ///
            autosample cluster(kab_g) `tc' maxit(1000) tol(0.00001)
        forvalues h = 0/5 {
            capture post `E' ("`y'") ("BJS") ("`spec'") (`h') (_b[tau`h']) (_se[tau`h'])
        }
        forvalues k = 1/5 {
            capture post `E' ("`y'") ("BJS") ("`spec'") (-`k') (_b[pre`k']) (_se[pre`k'])
        }
        di as text "  RESULT COV `y' `spec' BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") p = " %6.4f 2*normal(-abs(_b[tau0]/_se[tau0])) ///
            " | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ") | pre-trend(5) F = " %6.3f e(pre_F) " p = " %6.4f e(pre_p)
    }
}
postclose `E'
di as text "  RESULT done"
log close
