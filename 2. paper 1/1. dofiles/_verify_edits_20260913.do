********************************************************************************
* _verify_edits_20260913.do
*
* Menjalankan ulang berkas yang disunting 2026-09-13 SESUDAH rerun klaster onset,
* supaya suntingan terakhirnya ikut terverifikasi berjalan:
*
*   25, 52, 70, 73, 75, 79  blok peringatan kegagalan per-gempa. Sebelumnya
*                           `capture reghdfe ... / if _rc continue` melewati gempa
*                           yang gagal tanpa jejak, sehingga himpunan gempa bisa
*                           menyusut diam-diam sementara jumlah yang dilaporkan
*                           tabel tetap terlihat wajar.
*   70                      presisi rata-rata equal-event dinaikkan ke tujuh
*                           desimal, karena pembangun memparsing baris itu lalu
*                           membulatkannya lagi; dengan lima desimal pembulatan
*                           kedua bisa berbeda dari pembulatan Stata atas nilai
*                           presisi penuh, dan itulah sebabnya tab_onset mencetak
*                           +0.0102 untuk besaran yang tab_onset_inference cetak
*                           sebagai 0.0101.
*   73                      label Panel D diperbaiki: blok itu tidak memadankan
*                           apa pun, hanya membelah menurut riwayat konflik.
*   70                      cd memakai PROJECT_ROOT, bukan path yang dipatok.
*
* Urutan mengikuti master. 25 dan 52 di luar rantai onset dan berdiri sendiri.
*
* Output: 2. log/_verify_edits_20260913.log plus log anak masing-masing.
********************************************************************************
version 19
set more off

global VER_FAILED ""
global VER_N 0

capture log close verify
log using "2. log/_verify_edits_20260913.log", replace text name(verify)

di as text _dup(78) "="
di as text "VERIFIKASI SUNTINGAN 2026-09-13  $S_DATE $S_TIME"
di as text _dup(78) "="

capture program drop _vstep
program define _vstep
    args tag path
    di as text _n _dup(78) "-"
    di as text "[`tag'] `path'   mulai $S_TIME"
    di as text _dup(78) "-"
    capture clear all
    capture noisily do "`path'"
    local rc = _rc
    if `rc' {
        di as error "[`tag'] GAGAL rc=`rc'"
        global VER_FAILED "$VER_FAILED `tag'(rc=`rc')"
    }
    else di as text "[`tag'] OK"
    global VER_N = $VER_N + 1
end

cd "/Users/billytulungen/PhD Project/2. paper 1"

_vstep "W.39"  "1. dofiles/70_onset_shocklevel_nb2005.do"
_vstep "V.23"  "1. dofiles/73_onset_inference_table_nb2005.do"
_vstep "V.28"  "1. dofiles/75_onset_trigger_mechanism_nb2005.do"
_vstep "V.32"  "1. dofiles/79_onset_fullhistory_nb2005.do"
_vstep "B5x"   "1. dofiles/25_composition_shocklevel_nb2005.do"
_vstep "W.x52" "1. dofiles/52_spatial_divergence_nb2005.do"

di as text _n _dup(78) "="
di as text "RINGKASAN: $VER_N langkah dijalankan"
if "$VER_FAILED" == "" di as text "  semua rc=0."
else di as error "  GAGAL: $VER_FAILED"
di as text _dup(78) "="

capture log close verify
