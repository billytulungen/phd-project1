********************************************************************************
* verif_C_csdid_postfix.do
* BLOK 1/2: angka CS(2021) PASCA-perbaikan West Sumatra — belum pernah dihitung.
*
* Paper melaporkan CS overall ATT = -0.0108 (SE 0.0055, p=0.049, N=217,506).
* Angka itu dihitung pada panel 61.826 desa. Panel kini 62.283 desa.
* Do-file ini menghitungnya ulang pada panel terperbaiki.
*
* Catatan: csdid perlu opsi long2 sebelum estat pretrend (default = short gaps
* dan melaporkan t-1 yang tidak nol). Lihat [[project_long2_migration]].
*
* Input : 3. temp/_VERIF_cs_panel.dta (dibangun di sesi verifikasi)
* Output: log saja
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_C_csdid_postfix.log", replace text

di _dup(78) "="
di "VERIF C: CS(2021) pasca-perbaikan   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "3. temp/_VERIF_cs_panel.dta", clear
di "  panel: N=" _N
qui levelsof village_code
di "  desa  : " r(r)
di "  sebaran kohort g_wave:"
tab g_wave, m

* -------------------------------------------------- C1. SAMPEL PENUH (primer)
di _newline(2) _dup(78) "="
di "C1. CS(2021) — conflict_any, SAMPEL PENUH (termasuk nagari)"
di _dup(78) "="
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) ///
    method(dripw) long2
estat simple
di _newline "  --- agregat event-study ---"
estat event

* ------------------------------------------------------- C2. TANPA NAGARI
di _newline(2) _dup(78) "="
di "C2. CS(2021) — conflict_any, TANPA NAGARI (uji sensitivitas unit)"
di _dup(78) "="
preserve
    keep if nagari == 0
    di "  N=" _N
    csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) long2
    estat simple
restore

* ------------------------------------------ C3. outcome definisi-stabil
di _newline(2) _dup(78) "="
di "C3. CS(2021) — conflict_warga (definisi stabil), sampel penuh"
di _dup(78) "="
csdid conflict_warga $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) ///
    method(dripw) long2
estat simple

di _newline(2) "==== VERIF C SELESAI  $S_TIME ===="
log close
