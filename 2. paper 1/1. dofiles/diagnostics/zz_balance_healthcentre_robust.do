********************************************************************************
* zz_balance_healthcentre_robust.do
* Does the one covariate that fails balance drive the result?
*
* The balance discussion was corrected on 2026-08-17: nine of ten normalized
* differences fall below the conventional 0.25 threshold, but the number of
* health centers is 0.378 and exceeds it. The paper now says so. A reader will
* immediately ask whether that imbalance is doing the work, and leaving the
* question open is worse than never having disclosed it.
*
* The existing baseline x wave control set carries pusk_avail, a BINARY
* availability flag, not the health-centre COUNT that fails balance. So the
* covariate that actually fails balance is not currently conditioned on.
*
* This file adds the baseline (wave 2) health-centre count interacted with wave
* to the primary specification, so any differential trend associated with
* baseline health infrastructure is absorbed. If the estimate is unchanged, the
* imbalance is not driving it and the paper can say so with a number. Also
* reported: dropping the imbalance from the sample side by trimming villages in
* the top decile of baseline health centres.
*
* Primary specification (established 2026-08-16/17): TWFE D_treat, always-treated
* cohort excluded, absorb(village_code prov#wave_num), cluster village_code.
*
* Output: 5. output/tables/tab_balance_hc_robust.csv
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
log using "2. log/zz_balance_healthcentre_robust.log", replace text

di as text "==== Health-centre imbalance robustness — $S_DATE $S_TIME ===="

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
gen byte always  = (g_wave == 2)

* which variable is the health-centre COUNT?
capture confirm variable n_puskesmas
if !_rc  local HC n_puskesmas
else {
    capture confirm variable n_pusk
    if !_rc local HC n_pusk
}
if "`HC'" == "" {
    ds *pusk*
    di as error "  health-centre count variable not identified; inspect list above"
    log close
    exit 111
}
di as text "  health-centre count variable: `HC'"

* baseline (wave 2) value, carried to all waves
gen double _hc0 = `HC' if wave_num == 2
bysort village_code (wave_num): egen double hc_base = max(_hc0)
drop _hc0
qui summ hc_base, detail
di as text "  baseline health centres: mean=" %6.3f r(mean) "  p90=" %6.3f r(p90) ///
    "  maks=" %6.0f r(max)
local p90 = r(p90)

* baseline x wave interactions
forvalues w = 3/8 {
    gen double hcxw_`w' = hc_base * (wave_num == `w')
}
local HCX hcxw_3 hcxw_4 hcxw_5 hcxw_6 hcxw_7 hcxw_8

tempname pf
postfile `pf' str30 spec str16 outcome double b se p n using "3. temp/_hcrob.dta", replace

foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
    di as text _newline _dup(74) "="
    di as text "OUTCOME = `y'"
    di as text _dup(74) "="

    qui reghdfe `y' D_treat if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    local b0 = _b[D_treat]
    post `pf' ("1_primary") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
        (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
    di as text "  primer                 b=" %10.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) "  N=" %9.0fc e(N)

    qui reghdfe `y' D_treat `HCX' if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    post `pf' ("2_hc_baseline_x_wave") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
        (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
    di as text "  + baseline HC x wave   b=" %10.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) ///
        "   pergeseran=" %8.2f 100*(_b[D_treat]-`b0')/abs(`b0') "%"

    qui reghdfe `y' D_treat if always == 0 & hc_base <= `p90', ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    post `pf' ("3_trim_top_decile_HC") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
        (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
    di as text "  buang desil atas HC    b=" %10.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) ///
        "   pergeseran=" %8.2f 100*(_b[D_treat]-`b0')/abs(`b0') "%"
}

postclose `pf'
use "3. temp/_hcrob.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(spec) noobs
export delimited using "5. output/tables/tab_balance_hc_robust.csv", replace

log close
