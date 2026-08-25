********************************************************************************
* zz_pretrend_regionwave_fe.do
* Can REGION x WAVE fixed effects rescue the panel-wide design?
*
* DIAGNOSIS (2026-08-16). Earthquakes are exogenous, but the panel design still
* fails its pre-trend test, and the reason is calendar confounding:
*   - 75.4% of ever-treated villages sit in cohort 2005 and are already treated
*     when the panel opens, so village FE absorb them entirely. Identification
*     rests on 3,207 of 43,351 villages (7.4%).
*   - The largest usable late cohort is 2021 (721 villages). Its PRE period is
*     waves 2014+2018 (conflict peak, 0.0319/0.0316) and its POST period is
*     2021+2024 (collapse, 0.0172/0.0187). The "effect" is mechanically the
*     difference between the peak era and the COVID era.
*   - Wave FE remove the AVERAGE collapse, not a DIFFERENTIAL one. Seismic
*     Indonesia is the outer islands (Aceh, Maluku, Sulawesi), post-conflict
*     regions that were higher in 2014-2018 and had further to fall.
*
* THE TEST. Replace year FE with region x wave FE, so a village is compared to
* other villages in the SAME region in the SAME wave. Any differential regional
* conflict trajectory is then absorbed.
*   clean  -> the panel design survives as supporting evidence with a tighter
*             FE structure
*   still rejects -> the violation is not regional composition either, and the
*             panel design should be reported as descriptive only
*
* Region = province (2-digit) and kabupaten (4-digit) from id_parent_2005.
* No controls: $ctrl_base is baseline(2005) x wave and deletes rel=-2.
*
* Output: 5. output/tables/tab_pretrend_regionwave.csv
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
log using "2. log/zz_pretrend_regionwave_fe.log", replace text

di as text "==== Region x wave FE — $S_DATE $S_TIME ===="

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

* region codes from the 10-digit BPS key: PP KK CCC DDD
gen str2 prov_s = substr(id_parent_2005, 1, 2)
gen str4 kab_s  = substr(id_parent_2005, 1, 4)
destring prov_s, gen(prov) force
destring kab_s,  gen(kab)  force
qui levelsof prov, local(pl)
qui levelsof kab,  local(kl)
di as text "  provinces: " `: word count `pl'' "   kabupaten: " `: word count `kl''

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen rel = wave_num - g_wave if g_wave > 0

tempname pf
postfile `pf' str10 sample str12 fe str14 outcome str12 stat ///
    double b se chi2 df p n using "3. temp/_pretrend_rw.dta", replace

foreach S in FULL POST2013 {
    preserve
    if "`S'" == "POST2013" {
        keep if wave_num >= 5
        drop if g_wave > 0 & g_wave < 5
        local leads "lead3 lead2"
        local lags  "lag0 lag1 lag2 lag3"
        local rmin = -3
        local rmax = 3
    }
    else {
        local leads "lead4 lead3 lead2"
        local lags  "lag0 lag1 lag2 lag3 lag4"
        local rmin = -4
        local rmax = 4
    }
    replace rel = `rmin' if rel < `rmin' & !mi(rel)
    replace rel = `rmax' if rel > `rmax' & !mi(rel)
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
    capture drop D_treat
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
    capture drop D_future
    gen byte D_future = (g_wave == wave_num + 1) if g_wave == 0 | wave_num < g_wave

    foreach FE in wave provwave kabwave {
        if "`FE'" == "wave"     local ABS "village_code wave_num"
        if "`FE'" == "provwave" local ABS "village_code prov#wave_num"
        if "`FE'" == "kabwave"  local ABS "village_code kab#wave_num"

        di as text ""
        di as text "──── `S' / FE = `FE' ────"

        foreach y in conflict_any conflict_gate conflict_desa {
            qui count if !mi(`y')
            if r(N) == 0 continue

            qui reghdfe `y' `leads' `lags', absorb(`ABS') vce(cluster village_code)
            local NN = e(N)
            qui test `leads'
            post `pf' ("`S'") ("`FE'") ("`y'") ("leads_joint") (.) (.) ///
                (r(F)) (r(df)) (r(p)) (`NN')
            di as text "  `y' leads joint: F=" %6.3f r(F) "  p=" %6.4f r(p) "  N=" `NN'

            qui reghdfe `y' `leads' `lags', absorb(`ABS') vce(cluster village_code)
            foreach L of local leads {
                post `pf' ("`S'") ("`FE'") ("`y'") ("`L'") (_b[`L']) (_se[`L']) ///
                    (.) (.) (2*normal(-abs(_b[`L']/_se[`L']))) (`NN')
            }
            di as text "    lead2: b=" %9.6f _b[lead2] " p=" %6.4f 2*normal(-abs(_b[lead2]/_se[lead2]))

            qui reghdfe `y' D_future if g_wave == 0 | wave_num < g_wave, ///
                absorb(`ABS') vce(cluster village_code)
            post `pf' ("`S'") ("`FE'") ("`y'") ("placebo_lead") (_b[D_future]) ///
                (_se[D_future]) (.) (.) (2*normal(-abs(_b[D_future]/_se[D_future]))) (e(N))
            di as text "    PLACEBO: b=" %9.6f _b[D_future] " p=" %6.4f ///
                2*normal(-abs(_b[D_future]/_se[D_future]))

            qui reghdfe `y' D_treat, absorb(`ABS') vce(cluster village_code)
            post `pf' ("`S'") ("`FE'") ("`y'") ("ATT") (_b[D_treat]) (_se[D_treat]) ///
                (.) (.) (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
            di as text "    ATT: b=" %9.6f _b[D_treat] " se=" %8.6f _se[D_treat] ///
                " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat]))
        }
    }
    restore
}
postclose `pf'

use "3. temp/_pretrend_rw.dta", clear
format b se %9.6f
format chi2 p %8.4f
export delimited using "5. output/tables/tab_pretrend_regionwave.csv", replace
list if stat == "leads_joint" | stat == "placebo_lead" | stat == "ATT", ///
    sepby(sample fe) noobs

log close
