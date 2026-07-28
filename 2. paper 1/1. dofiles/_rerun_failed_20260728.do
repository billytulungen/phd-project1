********************************************************************************
* _rerun_failed_20260728.do
* Jalankan ulang HANYA tiga langkah yang gagal di master run 14:41 (28 Jul 2026).
* Ketiganya gagal karena perubahan saya sendiri:
*   B3.2 M2b  rc=110 -> panel kini sudah punya id_parent_2005, gen telanjang gagal
*   B5.0      rc=111 -> ditulis saat panel masih membawa D_treat; kini dibangun sendiri
*   B5.4      rc=111 -> idem, butuh g_wave
* `clear` antar langkah wajib: anak menjalankan `unicode encoding set` sebelum
* `clear all`, yang gagal r(4) bila ada data di memori.
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_rerun_failed_20260728.log", replace text

global NFAIL = 0
global WHICH ""

capture program drop _try
program define _try
    args tag file
    di as text _newline _dup(70) "-"
    di as text "[`tag'] `file'"
    di as text _dup(70) "-"
    clear
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] MASIH GAGAL rc=" _rc
        global NFAIL = $NFAIL + 1
        global WHICH "$WHICH `tag'(rc=`_rc')"
    }
    else di as text "[`tag'] OK"
end

_try "B3.2" "1. dofiles/12_reanchor2005/M2b_intensity_gradient_p2005.do"
_try "B5.0" "1. dofiles/09_mech_ctrlvars_firststage_nb2005.do"
_try "B5.4" "1. dofiles/09_mechanism_het_nb2005.do"

di as text _newline(2) _dup(70) "="
if $NFAIL == 0  di as text "  KETIGANYA LULUS"
else            di as error "  MASIH GAGAL: $NFAIL -> $WHICH"
di as text _dup(70) "="
di "==== RERUN SELESAI $S_DATE $S_TIME ===="
log close
