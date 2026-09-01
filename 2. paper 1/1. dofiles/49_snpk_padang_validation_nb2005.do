********************************************************************************
* 49_snpk_padang_validation_nb2005.do
*
* PERTANYAAN. Kohort Padang 2009 memasok variasi identifikasi paling banyak,
* tetapi tidak punya satu pun pemeriksaan eksternal: ACLED baru mulai 2015 dan
* tidak menjangkaunya. SNPK/NVMS mencakup 2005-2014 di tingkat kabupaten, jadi
* ia SATU-SATUNYA sumber independen yang bisa memvalidasi kohort itu.
*
* Paper saat ini memakai SNPK sebagai "perbandingan yang lebih kasar" atas
* seluruh kohort. Do-file ini memakainya secara berbeda: sebagai uji validasi
* untuk kohort Padang 2009 saja, dibandingkan dengan kabupaten yang tidak pernah
* terpapar dalam jendela.
*
* Output: 2. log/49_snpk_padang_validation_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/49_snpk_padang_validation_nb2005.log", replace text
di _dup(78) "="
di "49_snpk_padang_validation  START  $S_DATE $S_TIME"
di _dup(78) "="

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
drop if !missing(g_year) & g_year < 2005
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid

di _n "==== sebaran kohort paparan pertama di SNPK ===="
preserve
    bysort kab2003: keep if _n == 1
    tab g_use, missing
restore

* ---------------------------------------------------------------- kohort 2009 -
* Padang, 30 September 2009. Kabupaten yang paparan pertamanya jatuh di 2009.
gen byte cohort09 = (g_use == 2009)
gen byte nevertr  = (g_use == 0)
quietly count if cohort09 & year == 2005
di _n as text "  kabupaten kohort 2009      = " r(N)
quietly count if nevertr & year == 2005
di as text "  kabupaten tidak pernah kena = " r(N)

keep if cohort09 | nevertr
gen byte D_treat = cohort09 & year >= 2009
di as text "  sel kabupaten-tahun dipakai = " _N

di _n _dup(78) "-"
di "VALIDASI: efek kohort Padang 2009 pada outcome SNPK independen"
di _dup(78) "-"
foreach y in d_identitas n_identitas d_konflik d_mainhakim {
    quietly summarize `y' if D_treat == 0 & cohort09
    local base = r(mean)
    capture quietly reghdfe `y' D_treat, absorb(kab2003 year) vce(cluster kab2003)
    if _rc {
        di as error "  `y': gagal rc=" _rc
        continue
    }
    local b = _b[D_treat]
    local se = _se[D_treat]
    local p = 2*ttail(e(df_r), abs(`b'/`se'))
    di as text "  " %-14s "`y'" " b = " %8.4f `b' " (" %6.4f `se' ")  p = " %6.4f `p' ///
        "  basis pra = " %7.3f `base' "  N = " %6.0fc e(N)
}

di _n _dup(78) "-"
di "PRE-TREND: lead pada tahun sebelum Padang"
di _dup(78) "-"
gen byte lead1 = cohort09 & year == 2008
gen byte lead2 = cohort09 & year == 2007
foreach y in d_identitas d_konflik {
    quietly reghdfe `y' lead2 lead1 D_treat, absorb(kab2003 year) vce(cluster kab2003)
    di as text "  " %-14s "`y'" ///
        "  t-2 = " %7.4f _b[lead2] " (" %6.4f _se[lead2] ")" ///
        "   t-1 = " %7.4f _b[lead1] " (" %6.4f _se[lead1] ")" ///
        "   post = " %7.4f _b[D_treat] " (" %6.4f _se[D_treat] ")"
    quietly test lead2 lead1
    di as text "                  uji gabungan lead: F = " %6.2f r(F) "  p = " %6.4f r(p)
}

di _n _dup(78) "="
di "49_snpk_padang_validation  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
