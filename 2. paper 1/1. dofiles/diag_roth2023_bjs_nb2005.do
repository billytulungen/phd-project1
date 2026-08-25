********************************************************************************
* diag_roth2023_bjs_nb2005.do
* BJS imputation estimator (Borusyak-Jaravel-Spiess 2024; Roth et al. 2023
* Table 2, did_imputation) on the headline absorbing windowed design. This is
* the efficient heterogeneity-robust estimator currently MISSING from the
* paper's CS/SA/dCdH/Bacon suite. Reported with the BJS pre-trend test.
* Output: 2. log/diag_roth2023_bjs_nb2005.log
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
log using "2. log/diag_roth2023_bjs_nb2005.log", replace text

di as text "==== BJS IMPUTATION (did_imputation) — $S_DATE $S_TIME ===="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
local yrs "2005 2008 2011 2014 2018 2021 2024"
forvalues i = 1/7 {
    local y : word `i' of `yrs'
    replace wave_num = `i'+1 if year_podes == `y'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen ei = g_wave
replace ei = . if g_wave == 0
xtset village_code wave_num

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "──── BJS overall ATT: `y' (no controls) ────"
    capture noisily did_imputation `y' village_code wave_num ei, delta(1) autosample
    if !_rc di as result "  RESULT BJS `y' (noctrl): b=" %8.4f _b[tau] " SE=" %7.4f _se[tau] ///
        " p=" %6.4f 2*normal(-abs(_b[tau]/_se[tau])) " N=" %12.0fc e(N)

    di as text ""
    di as text "──── BJS overall ATT: `y' (with controls) ────"
    capture noisily did_imputation `y' village_code wave_num ei, delta(1) ///
        controls($ctrl_base) autosample
    if !_rc di as result "  RESULT BJS `y' (ctrl): b=" %8.4f _b[tau] " SE=" %7.4f _se[tau] ///
        " p=" %6.4f 2*normal(-abs(_b[tau]/_se[tau])) " N=" %12.0fc e(N)

    di as text ""
    di as text "──── BJS pre-trend test: `y' (3 leads) ────"
    capture noisily did_imputation `y' village_code wave_num ei, delta(1) ///
        controls($ctrl_base) autosample pretrends(3)
}

di as text ""
di as text "diag_roth2023_bjs_nb2005.do DONE $S_DATE $S_TIME"
log close
