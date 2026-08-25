********************************************************************************
* zz_pretrend_post2013.do
* Does the pre-trend violation come from MEASUREMENT or from GEOGRAPHY?
*
* USGS ShakeMap coverage breaks at 2013: 54.8% of M>=5.5 events before, 100.0%
* after (verified against the live ComCat API, 2026-08-15). Pre-2013 MMI is also
* a MODEL RECONSTRUCTION (Atlas v4, built 14-25 years after the events, zero
* seismic stations), not a measurement. So "untreated" in the early waves partly
* means "unmeasured", and treatment status becomes mechanically more likely over
* time. That is shaped exactly like a trend and would show up as a pre-trend
* violation even if the design were sound.
*
* TEST: re-run the pre-trend and the future-exposure placebo on waves 2014-2024
* only, where coverage is 100%.
*   clean  -> the violation is a measurement artifact, fixable by restricting
*             the period
*   still rejects -> the cause is geographic non-comparability, and the
*             panel-wide design cannot be defended
*
* Two sample definitions, identical specification:
*   FULL      waves 2-8 (2005-2024)          = current design
*   POST2013  waves 5-8 (2014-2024), dropping villages first exposed before
*             wave 5 (they are already-treated inside the window)
*
* No controls: $ctrl_base is baseline(2005) x wave and would delete wave 2 and
* every rel=-2 observation. See CLAUDE.md "Catatan penting yang mudah menjebak".
*
* Output: 5. output/tables/tab_pretrend_post2013.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_pretrend_post2013.log", replace text

di as text "==== Pre-trend: measurement vs geography — $S_DATE $S_TIME ===="

* ── panel ─────────────────────────────────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

qui count if g_wave > 0 & wave_num == 2
di as text "villages ever treated: " r(N)
tab g_wave if wave_num == 2

* ── event time ────────────────────────────────────────────────────────────────
gen rel = wave_num - g_wave if g_wave > 0

tempname pf
postfile `pf' str10 sample str14 outcome str12 stat double b se chi2 df p n ///
    using "3. temp/_pretrend_p13.dta", replace

foreach S in FULL POST2013 {

    preserve
    if "`S'" == "POST2013" {
        keep if wave_num >= 5
        drop if g_wave > 0 & g_wave < 5      // already treated when window opens
        local leads "lead3 lead2"
        local lags  "lag0 lag1 lag2 lag3"
        local relmin = -3
        local relmax = 3
    }
    else {
        local leads "lead4 lead3 lead2"
        local lags  "lag0 lag1 lag2 lag3 lag4"
        local relmin = -4
        local relmax = 4
    }

    * bin endpoints so sparse tails do not drive the test
    replace rel = `relmin' if rel < `relmin' & !mi(rel)
    replace rel = `relmax' if rel > `relmax' & !mi(rel)

    * dummies; never-treated (rel missing) are the omitted comparison group
    forvalues k = 2/4 {
        capture drop lead`k'
        gen byte lead`k' = (rel == -`k') if !mi(rel)
        replace lead`k' = 0 if mi(rel)
    }
    forvalues k = 0/4 {
        capture drop lag`k'
        gen byte lag`k' = (rel == `k') if !mi(rel)
        replace lag`k' = 0 if mi(rel)
    }
    * rel == -1 omitted

    qui count
    di as text ""
    di as text "──── `S' : N=" r(N) " ────"
    qui count if wave_num == `=cond("`S'"=="POST2013",5,2)'
    di as text "  villages = " r(N)

    foreach y in conflict_any conflict_gate conflict_desa {
        qui count if !mi(`y')
        if r(N) == 0 continue

        * ── event study, joint test on the leads ──────────────────────────────
        qui reghdfe `y' `leads' `lags', ///
            absorb(village_code wave_num) vce(cluster village_code)
        local NN = e(N)
        qui test `leads'
        local chi = r(F)
        local dfn = r(df)
        local pv  = r(p)
        post `pf' ("`S'") ("`y'") ("leads_joint") (.) (.) (`chi') (`dfn') (`pv') (`NN')
        di as text "  `y' leads joint: F(" `dfn' ")=" %6.3f `chi' "  p=" %6.4f `pv' "  N=" `NN'

        foreach L of local leads {
            qui reghdfe `y' `leads' `lags', ///
                absorb(village_code wave_num) vce(cluster village_code)
            post `pf' ("`S'") ("`y'") ("`L'") (_b[`L']) (_se[`L']) (.) (.) ///
                (2*normal(-abs(_b[`L']/_se[`L']))) (`NN')
            di as text "    `L': b=" %9.6f _b[`L'] " se=" %8.6f _se[`L'] ///
                " p=" %6.4f 2*normal(-abs(_b[`L']/_se[`L']))
        }

        * ── future-exposure placebo, on NOT-YET-TREATED observations only ─────
        capture drop D_future
        gen byte D_future = (g_wave == wave_num + 1) if g_wave == 0 | wave_num < g_wave
        qui reghdfe `y' D_future if g_wave == 0 | wave_num < g_wave, ///
            absorb(village_code wave_num) vce(cluster village_code)
        post `pf' ("`S'") ("`y'") ("placebo_lead") (_b[D_future]) (_se[D_future]) ///
            (.) (.) (2*normal(-abs(_b[D_future]/_se[D_future]))) (e(N))
        di as text "  `y' PLACEBO future: b=" %9.6f _b[D_future] " se=" %8.6f _se[D_future] ///
            " p=" %6.4f 2*normal(-abs(_b[D_future]/_se[D_future])) " N=" e(N)

        * ── post-treatment ATT for reference ──────────────────────────────────
        capture drop D_treat
        gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
        qui reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        post `pf' ("`S'") ("`y'") ("ATT") (_b[D_treat]) (_se[D_treat]) (.) (.) ///
            (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
        di as text "  `y' ATT: b=" %9.6f _b[D_treat] " se=" %8.6f _se[D_treat] ///
            " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
    }
    restore
}
postclose `pf'

use "3. temp/_pretrend_p13.dta", clear
format b se %9.6f
format chi2 p %8.4f
list, sepby(sample outcome) noobs
export delimited using "5. output/tables/tab_pretrend_post2013.csv", replace

log close
