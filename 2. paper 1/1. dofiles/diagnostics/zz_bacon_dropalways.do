********************************************************************************
* zz_bacon_dropalways.do
* Does the de Chaisemartin / Goodman-Bacon critique bite on the prov x wave spec?
*
* THE CRITIQUE. de Chaisemartin and D'Haultfoeuille (2020) show that TWFE under
* staggered adoption with heterogeneous effects is a weighted sum of ATTs whose
* weights can be NEGATIVE, because already-treated units act as controls for
* later-treated ones ("forbidden comparisons"). Goodman-Bacon (2021) decomposes
* TWFE into every 2x2 DiD and reports how much weight those comparisons carry.
*
* WHY IT IS A LIVE CONCERN HERE. 9,856 in-sample villages (22.7%) are in cohort
* 2005: already treated when the panel opens, so they can NEVER serve as a treated
* unit and enter only as controls, i.e. purely through forbidden comparisons. That
* is aggravating, not reassuring. Working the other way, 30,288 villages (69.9%)
* are never treated and form a large clean control group. Which force dominates is
* an empirical question, so it is measured here rather than asserted.
*
* Also relevant: the estimated effect does NOT fade (still full strength near 13
* years), and a non-constant effect path is exactly the condition under which
* forbidden comparisons bias TWFE.
*
* TWO ANSWERS:
*   1. Goodman-Bacon decomposition on the panel as it actually exists now (the
*      recorded 96.2% clean-comparison share dates from July and predates the
*      rebuilds, so it is re-measured).
*   2. The direct fix: DROP the always-treated cohort. With no already-treated
*      units in the sample there are no forbidden comparisons, and the estimate
*      can then carry province x wave FE, which csdid cannot easily accommodate.
*      If the estimate survives, the critique does not overturn the result.
*
* Output: 5. output/tables/tab_bacon_dropalways.csv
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
log using "2. log/zz_bacon_dropalways.log", replace text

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
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen byte always  = (g_wave == 2)          // treated in the panel's first wave
gen byte never   = (g_wave == 0)

qui count if wave_num == 2
local NV = r(N)
qui count if wave_num == 2 & always
di as text "  always-treated (cohort 2005): " r(N) " of `NV'  (" %5.2f 100*r(N)/`NV' "%)"
qui count if wave_num == 2 & never
di as text "  never-treated               : " r(N) " of `NV'  (" %5.2f 100*r(N)/`NV' "%)"
qui count if wave_num == 2 & !always & !never
di as text "  cohorts 3-8 (identifying)   : " r(N) " of `NV'  (" %5.2f 100*r(N)/`NV' "%)"

tempname pf
postfile `pf' str22 spec str16 outcome double b se p n using "3. temp/_bacon.dta", replace

* ── 1. Goodman-Bacon decomposition ────────────────────────────────────────────
di as text _newline _dup(76) "="
di as text "1. DEKOMPOSISI GOODMAN-BACON (diukur ulang pada panel sekarang)"
di as text _dup(76) "="
capture which bacondecomp
if _rc {
    di as error "  bacondecomp tidak terpasang -- lewati"
}
else {
    xtset village_code wave_num
    foreach y in conflict_any conflict_desa {
        di as text _newline "  `y':"
        capture noisily bacondecomp `y' D_treat, ddetail
        if _rc di as error "    bacondecomp gagal rc=" _rc
    }
}

* ── 2. drop the always-treated: no forbidden comparisons remain ───────────────
di as text _newline _dup(76) "="
di as text "2. BUANG KOHORT SELALU-TERPAPAR (tidak ada perbandingan terlarang)"
di as text _dup(76) "="
foreach S in ALL DROP_ALWAYS {
    if "`S'" == "ALL"          local IF ""
    if "`S'" == "DROP_ALWAYS"  local IF "if always == 0"
    foreach FE in wave provwave {
        if "`FE'" == "wave"     local ABS "village_code wave_num"
        if "`FE'" == "provwave" local ABS "village_code prov#wave_num"
        foreach y in conflict_any conflict_gate conflict_desa {
            qui reghdfe `y' D_treat `IF', absorb(`ABS') vce(cluster village_code)
            post `pf' ("`S'_`FE'") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
            di as text "  " %-12s "`S'" %-9s "`FE'" %-15s "`y'" ///
                " b=" %10.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
                " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) ///
                "  N=" %9.0fc e(N)
        }
    }
}

* ── 3. pre-trend on the clean (no-forbidden-comparison) sample ────────────────
di as text _newline _dup(76) "="
di as text "3. PRE-TREND pada sampel bersih + FE prov x gelombang"
di as text _dup(76) "="
gen rel = wave_num - g_wave if g_wave > 0
replace rel = -4 if rel < -4 & !mi(rel)
replace rel =  4 if rel >  4 & !mi(rel)
forvalues k = 2/4 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(rel)
}
forvalues k = 0/4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(rel)
}
foreach y in conflict_any conflict_gate conflict_desa {
    qui reghdfe `y' lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    qui test lead4 lead3 lead2
    di as text "  `y': leads joint F=" %6.3f r(F) "  p=" %6.4f r(p) "  N=" e(N)
    post `pf' ("3_pretrend_clean") ("`y'") (.) (.) (r(p)) (e(N))
}

postclose `pf'
use "3. temp/_bacon.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(spec) noobs
export delimited using "5. output/tables/tab_bacon_dropalways.csv", replace

log close
