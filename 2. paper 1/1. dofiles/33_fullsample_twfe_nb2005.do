********************************************************************************
* 33_fullsample_twfe_nb2005.do
* Uji ketahanan: apakah efek bertahan tanpa pembatasan sampel KRB?
*
* DITULIS ULANG 2026-08-25. Versi lama ada di _archive/superseded_specs/,
* tidak terdaftar di master mana pun, dan lognya (15 Jul 2026) memakai
* kontrol TER-LAG, yaitu spesifikasi bad-control yang justru diganti pada
* 28 Juli oleh kontrol baseline PODES 2003 x gelombang. Angkanya
* (-0.017 / -0.007) masuk main.tex dan tidak pernah dihitung ulang.
*
* Versi ini memakai konvensi yang berlaku: panel dibangun 00b dengan
* $FULLSAMPLE=1 sehingga pembatasan in_sample dilewati, kontrol $ctrl_bxw
* (baseline x gelombang), FE desa + gelombang, klaster desa.
*
* Output: 2. log/33_fullsample_twfe_nb2005.log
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
log using "2. log/33_fullsample_twfe_nb2005.log", replace text

di as text "==== Sampel nasional penuh vs KRB in-sample ===="
di as text " Date: $S_DATE $S_TIME"

global ctrl_base ""
foreach v in any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap {
    forvalues w = 3/8 {
        global ctrl_base "$ctrl_base bxw_`v'_`w'"
    }
}

use "4. cleandata/analysis_panel_fullnational_nb2005.dta", clear
* 00b membuang wave_num/g_wave/D_treat sebelum menyimpan; skrip hilir
* membangunnya sendiri (lihat 23_preferred_nb2005.do:17-28). Kita ikut pola itu.
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
di as text "  N panel nasional = " _N
quietly count if in_sample == 1
di as text "  in_sample==1     = " r(N)
quietly count if in_sample != 1
di as text "  di luar KRB      = " r(N)

foreach samp in FULL_NATIONAL KRB_INSAMPLE {
    preserve
    if "`samp'" == "KRB_INSAMPLE" keep if in_sample == 1
    di as text _newline "==== SAMPLE: `samp' ===="
    foreach y in conflict_any conflict_warga {
        quietly reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        di as text "  RESULT `samp' `y' nocov: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
        quietly reghdfe `y' D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
        di as text "  RESULT `samp' `y' bxw:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
    }
    restore
}

di as text _newline "==== DONE ===="
log close
