********************************************************************************
* verif_G_badcontrol.do
* Apakah $ctrl_base adalah BAD CONTROL (Angrist-Pischke)?
*
* Kecurigaan: kontrolnya infrastruktur fisik (jalan aspal, listrik, puskesmas,
* sekolah) yang bisa DIRUSAK gempa. Kalau gempa mempengaruhi kontrol, dan kita
* mengondisikan pada kontrol, kita menutup sebagian jalur kausal dan estimasi
* jadi bias.
*
* Me-lag TIDAK menyelamatkan: D_treat absorbing, jadi untuk desa yang sudah
* terpapar di t-1, kontrol ter-lag di t adalah nilai PASCA-perlakuan.
*
* Tiga bagian:
*   G1. FIRST STAGE. Regresikan tiap kontrol pada D_treat. Kalau signifikan,
*       kontrol itu terpengaruh gempa -> bad control.
*   G2. TANGGA. no-control (kebal) vs lagged (tersangka) vs baseline-x-wave
*       (koreksi baku: nilai PRA-perlakuan dibiarkan bertren bebas).
*   G3. TINGGALKAN yang terbukti bad, pertahankan yang bersih.
*
* Output: log saja (2. log/verif_G_badcontrol.log)
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_G_badcontrol.log", replace text

di _dup(78) "="
di "VERIF G: apakah kontrolnya bad control?   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "3. temp/_VERIF_cs_panel.dta", clear
replace g_wave = 0 if mi(g_wave)
capture drop D_treat
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
di "  panel: N=" _N

* ================================================== G1. FIRST STAGE per kontrol
di _newline(2) _dup(78) "="
di "G1. APAKAH GEMPA MEMPENGARUHI KONTROLNYA SENDIRI?"
di "    (reghdfe kontrol D_treat, absorb(desa gelombang) cluster(desa))"
di _dup(78) "="
di "  " %-24s "kontrol" %11s "b" %11s "SE" %9s "p" "   vonis"
di "  " _dup(66) "-"
foreach v of global ctrl_base {
    qui reghdfe `v' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local b  = _b[D_treat]
    local se = _se[D_treat]
    local p  = 2*ttail(e(df_r), abs(`b'/`se'))
    local vonis = cond(`p' < 0.05, "BAD CONTROL", "bersih")
    di "  " %-24s "`v'" %11.5f `b' %11.5f `se' %9.4f `p' "   `vonis'"
}
di _newline "  Catatan: p<0.05 berarti gempa menggerakkan kontrol itu, sehingga"
di "  mengondisikan padanya menutup sebagian jalur kausal."

* ========================================================= G2. TANGGA KONTROL
di _newline(2) _dup(78) "="
di "G2. TANGGA: seberapa besar pilihan kontrol menggerakkan estimasi?"
di _dup(78) "="

capture program drop _row
program define _row
    args lbl
    di "  " %-42s "`lbl'" "b=" %9.5f _b[D_treat] "  se=" %8.5f _se[D_treat] ///
       "  p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) "  N=" %9.0f e(N)
end

qui reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
_row "[1] TANPA kontrol (kebal bad control)"
qui reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
_row "[2] kontrol ter-lag (tersangka)"

* baseline x wave: nilai kontrol di gelombang PERTAMA desa itu, dibiarkan
* bertren bebas lewat interaksi dengan dummy gelombang. Nilai baseline tidak
* bisa terpengaruh perlakuan yang belum terjadi.
foreach v of global ctrl_base {
    qui bysort village_code (wave_num): gen double b0_`v' = `v'[2]   // nilai gelombang ke-2 (2008 lag = 2005)
}
global ctrl_bxw ""
foreach v of global ctrl_base {
    global ctrl_bxw "$ctrl_bxw c.b0_`v'#i.wave_num"
}
qui reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
_row "[3] baseline x gelombang (koreksi baku)"

* ==================================================== G3. buang yang terbukti
di _newline(2) _dup(78) "="
di "G3. HANYA KONTROL YANG LOLOS G1"
di _dup(78) "="
global ctrl_clean ""
foreach v of global ctrl_base {
    qui reghdfe `v' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local p = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    if `p' >= 0.05 global ctrl_clean "$ctrl_clean `v'"
}
di "  kontrol yang lolos: $ctrl_clean"
if "$ctrl_clean" != "" {
    qui reghdfe conflict_any D_treat $ctrl_clean, absorb(village_code wave_num) vce(cluster village_code)
    _row "[4] hanya kontrol bersih"
}
else {
    di "  (tidak ada kontrol yang lolos -- spesifikasi tanpa kontrol yang berlaku)"
}

di _newline(2) "==== VERIF G SELESAI  $S_TIME ===="
log close
