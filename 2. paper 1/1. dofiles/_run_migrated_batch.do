********************************************************************************
* _run_migrated_batch.do
* Jalankan tiga do-file yang baru dimigrasikan dari kontrol ter-lag ($ctrl_base
* "L_*", panel podes_mmi_native) ke spesifikasi yang diadopsi (baseline x wave
* "bxw_*", panel analysis_panel_nb2005). Migrasi 2026-07-30.
*
* Dua pengaman yang sudah terbukti perlu di proyek ini:
*  - LOG BERNAMA. Setiap do-file anak membuka dengan `capture log close`, yang
*    menutup log TANPA NAMA, yaitu milik driver ini. Tanpa nama, driver berhenti
*    merekam sejak anak pertama.
*  - `capture noisily`, bukan `capture`. `capture` sendirian menyembunyikan pesan
*    error yang justru dibutuhkan untuk mendiagnosis; itu yang membuat kegagalan
*    dCdH pada 29 Jul dilaporkan sebagai rc kosong tanpa sebab.
* Output: 2. log/_run_migrated_batch.log + log masing-masing anak.
********************************************************************************
version 19
clear all
* clear all mendahului unicode: kalau ada data di memori, unicode gagal r(4).
unicode encoding set "utf-8"
set more off
capture log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_run_migrated_batch.log", replace text name(batch)

global N_FAIL = 0
global FAILED ""

capture program drop _one
program define _one
    args tag file
    di as text _newline(2) _dup(78) "="
    di as text "[`tag'] `file'   $S_DATE $S_TIME"
    di as text _dup(78) "="
    clear
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] GAGAL rc=" _rc
        global FAILED "$FAILED `tag'(rc=`_rc')"
        global N_FAIL = $N_FAIL + 1
    }
    else di as text "[`tag'] selesai rc=0"
end

_one "M1" "1. dofiles/08_slopebalance_nb2005.do"
_one "M2" "1. dofiles/08_nonlinear_clogit_nb2005.do"
_one "M3" "1. dofiles/08_altmmi_ctrl_nb2005.do"

di as text _newline(2) _dup(78) "="
di as text "RINGKASAN BATCH"
if $N_FAIL == 0 di as text "  Ketiga do-file selesai rc=0."
else di as error "  $N_FAIL gagal: $FAILED"
di as text _dup(78) "="

capture log close batch
