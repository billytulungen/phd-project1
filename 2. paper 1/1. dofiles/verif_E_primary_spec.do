********************************************************************************
* verif_E_primary_spec.do
* Menetapkan spesifikasi utama gempa -> konflik, lalu menguji dua ancaman
* terhadapnya. Tiga bagian:
*
*   E1. TANGGA SPESIFIKASI. Mensyaratkan $ctrl_base (seluruhnya kovariat ter-lag)
*       menghapus gelombang pertama, 53.544 obs, dan hampir melipatduakan
*       estimasi. Bandingkan penanganan yang mempertahankan gelombang 1.
*   E2. PRE-TREND. Lead t-2 positif signifikan. Uji arah biasnya: pre-trend naik
*       diikuti efek turun berarti efek DIREMEHKAN, bukan dilebihkan. Uji, jangan
*       diklaim.
*   E3. NAGARI. Tangga yang sama dengan/tanpa nagari, supaya keputusan diambil
*       atas dasar pengukuran dengan konsekuensinya terlihat penuh.
*
* Output: log saja (2. log/verif_E_primary_spec.log)
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_E_primary_spec.log", replace text

di _dup(78) "="
di "VERIF E: spesifikasi utama gempa -> konflik   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "3. temp/_VERIF_cs_panel.dta", clear
replace g_wave = 0 if mi(g_wave)
capture drop D_treat
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
di "  panel: N=" _N

* kontrol dengan indikator hilang: pertahankan gelombang 1
foreach v of global ctrl_base {
    gen byte miss_`v' = mi(`v')
    gen double z_`v'  = cond(mi(`v'), 0, `v')
}
global ctrl_mi ""
foreach v of global ctrl_base {
    global ctrl_mi "$ctrl_mi z_`v' miss_`v'"
}

* ===================================================== E1. TANGGA SPESIFIKASI
di _newline(2) _dup(78) "="
di "E1. TANGGA SPESIFIKASI — outcome conflict_any"
di _dup(78) "="

capture program drop _row
program define _row
    args lbl
    di "  " %-38s "`lbl'" "b=" %9.5f _b[D_treat] "  se=" %8.5f _se[D_treat] ///
       "  p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) "  N=" %9.0f e(N)
end

qui reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
_row "[1] tanpa kontrol, panel penuh"
qui reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
_row "[2] \$ctrl_base (buang gelombang 1)"
qui reghdfe conflict_any D_treat $ctrl_mi, absorb(village_code wave_num) vce(cluster village_code)
_row "[3] kontrol + indikator hilang"
qui reghdfe conflict_any D_treat if wave_num > 2, absorb(village_code wave_num) vce(cluster village_code)
_row "[4] tanpa kontrol, buang gel. 1"

di _newline "  Tafsir: kalau [3] mendekati [1] dan [4] mendekati [2], maka yang"
di "  menggerakkan angka adalah HILANGNYA GELOMBANG 1, bukan kovariatnya."

di _newline "  Ulangi untuk conflict_warga (outcome definisi-stabil):"
qui reghdfe conflict_warga D_treat, absorb(village_code wave_num) vce(cluster village_code)
_row "[1w] tanpa kontrol, panel penuh"
qui reghdfe conflict_warga D_treat $ctrl_mi, absorb(village_code wave_num) vce(cluster village_code)
_row "[3w] kontrol + indikator hilang"

* ============================================================== E2. PRE-TREND
di _newline(2) _dup(78) "="
di "E2. PRE-TREND pada spesifikasi panel-penuh"
di _dup(78) "="
gen rel  = wave_num - g_wave
gen relx = rel + 10
replace relx = 0 if g_wave == 0          // never-treated -> bin acuan
di "  sebaran relx (9 = rel -1 = basis):"
tab relx, m

di _newline "  event study, panel penuh tanpa kontrol:"
qui reghdfe conflict_any ib9.relx, absorb(village_code wave_num) vce(cluster village_code)
di "     N=" e(N)
foreach j in 6 7 8 {
    capture di "     lead relx=`j' (rel " %2.0f `j'-10 ") b=" %9.5f _b[`j'.relx] ///
        "  p=" %6.4f 2*ttail(e(df_r),abs(_b[`j'.relx]/_se[`j'.relx]))
}
di _newline "     uji gabungan lead:"
capture noisily testparm i(6 7 8).relx

di _newline "  ARAH BIAS. Kalau lead positif (konflik NAIK sebelum gempa) lalu"
di "  efek pasca negatif, maka tren naik itu bekerja MELAWAN temuan: efek"
di "  sebenarnya lebih negatif dari yang diestimasi. Uji dengan tren linear"
di "  spesifik-kohort yang menyerap gerakan pra-perlakuan:"
qui reghdfe conflict_any D_treat i.g_wave#c.wave_num, absorb(village_code wave_num) vce(cluster village_code)
_row "[5] + tren linear per kohort"
di "     Kalau |b| NAIK vs [1], pre-trend memang meremehkan efek."

* ================================================================ E3. NAGARI
di _newline(2) _dup(78) "="
di "E3. NAGARI pada spesifikasi utama"
di _dup(78) "="
qui reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
_row "[1] panel penuh (termasuk nagari)"
qui reghdfe conflict_any D_treat if nagari==0, absorb(village_code wave_num) vce(cluster village_code)
_row "[6] tanpa nagari"
gen byte Dt_nag = D_treat * nagari
qui reghdfe conflict_any D_treat Dt_nag, absorb(village_code wave_num) vce(cluster village_code)
di "  [7] dekomposisi: D_treat=" %9.5f _b[D_treat] " (p=" %5.3f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) ///
   ")   Dt_nag=" %9.5f _b[Dt_nag] " (p=" %5.3f 2*ttail(e(df_r),abs(_b[Dt_nag]/_se[Dt_nag])) ")"
di "     Kalau Dt_nag tidak signifikan, nagari BOLEH tetap di sampel utama:"
di "     memasukkannya tidak mengubah kesimpulan, dan membuangnya butuh"
di "     pembenaran pengukuran, bukan pembenaran hasil."

di _newline(2) "==== VERIF E SELESAI  $S_TIME ===="
log close
