********************************************************************************
* _rerun_onset_20260913.do
*
* Menjalankan ulang klaster onset sesudah perbaikan 2026-09-13:
*   (a) penjaga sel kosong di seluruh berkas pemadanan. `egen group()` kosong
*       kalau salah satu komponen kosong, dan `bysort` lalu memperlakukan SEMUA
*       baris ber-sel-kosong sebagai SATU kelompok lintas gempa yang otomatis
*       memuat treated dan kontrol, sehingga lolos common support tanpa pernah
*       dipadankan. Asersi yang ada hanya menutup pop_t; road_b dan pol_b
*       didefinisikan `if !missing(...)` sehingga tetap bisa kosong.
*   (b) 84 Panel B: populasi dasar dihitung dari gelombang 2005 SEBELUM jendela
*       dipotong, bukan dari rel = -2 sesudahnya. Untuk kohort 2021 dan 2024
*       rel = -2 jatuh di 2014 atau 2018, tempat `pop` kosong secara struktural.
*   (c) 82: baris log populasi memakai base_pop05, bukan base_pop dari rel = -1
*       yang kosong untuk kohort akhir.
*
* Urutan mengikuti master: 22 -> 22b -> 70 -> 72 -> 74 -> 73 -> 75 -> 79 ->
* 80 -> 81 -> 82 -> 83 -> 86 -> 84. V.27 (74) mendahului V.23 (73) karena 73
* membaca undian yang ditulis 74.
*
* Output: 2. log/_rerun_onset_20260913.log plus log anak masing-masing.
********************************************************************************
version 19
set more off

global RERUN_FAILED ""
global RERUN_N 0

capture log close rerun
log using "2. log/_rerun_onset_20260913.log", replace text name(rerun)

di as text _dup(78) "="
di as text "RERUN KLASTER ONSET  $S_DATE $S_TIME"
di as text _dup(78) "="

capture program drop _rstep
program define _rstep
    args tag path
    di as text _n _dup(78) "-"
    di as text "[`tag'] `path'   mulai $S_TIME"
    di as text _dup(78) "-"
    * tiap anak memanggil `unicode encoding set` sebelum clear-nya sendiri, jadi
    * memori harus dibersihkan DI SINI, kalau tidak anak berikutnya mati rc=4.
    capture clear all
    capture noisily do "`path'"
    local rc = _rc
    if `rc' {
        di as error "[`tag'] GAGAL rc=`rc'"
        global RERUN_FAILED "$RERUN_FAILED `tag'(rc=`rc')"
    }
    else di as text "[`tag'] OK"
    global RERUN_N = $RERUN_N + 1
end

cd "/Users/billytulungen/PhD Project/2. paper 1"

_rstep "B2b.3"  "1. dofiles/22_local_matched_nb2005.do"
_rstep "B2b.3b" "1. dofiles/22b_onset_base_nb2005.do"
_rstep "W.39"   "1. dofiles/70_onset_shocklevel_nb2005.do"
_rstep "V.17"   "1. dofiles/72_onset_preferred_nb2005.do"
_rstep "V.27"   "1. dofiles/74_onset_randomization_inference_nb2005.do"
_rstep "V.23"   "1. dofiles/73_onset_inference_table_nb2005.do"
_rstep "V.28"   "1. dofiles/75_onset_trigger_mechanism_nb2005.do"
_rstep "V.32"   "1. dofiles/79_onset_fullhistory_nb2005.do"
_rstep "V.34"   "1. dofiles/80_onset_local_geography_nb2005.do"
_rstep "V.35"   "1. dofiles/81_onset_support_decomposition_nb2005.do"
_rstep "V.36"   "1. dofiles/82_local_balance_mde_nb2005.do"
_rstep "V.37"   "1. dofiles/83_onset_site_conditions_nb2005.do"
_rstep "V.37c"  "1. dofiles/86_onset_vs30_site_nb2005.do"
_rstep "V.38"   "1. dofiles/84_onset_placebo_timing_nb2005.do"

di as text _n _dup(78) "="
di as text "RINGKASAN: $RERUN_N langkah dijalankan"
if "$RERUN_FAILED" == "" di as text "  semua rc=0."
else di as error "  GAGAL: $RERUN_FAILED"
di as text _dup(78) "="

capture log close rerun
