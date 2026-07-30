********************************************************************************
* _run_newexporters_20260728.do
* Jalankan dua pengekspor yang baru didaftarkan (B5.0b, B5.0c).
* Log DIBERI NAMA: anak menjalankan `capture log close`, yang menutup log induk
* tak-bernama. Itu terjadi pada _rerun_failed_20260728.do dan membuat run tampak
* macet padahal berhasil. Master memakai name(master) untuk alasan yang sama.
********************************************************************************
version 19
clear all
set more off
capture log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_run_newexporters_20260728.log", replace text name(runner)

global NFAIL = 0
global WHICH ""
capture program drop _try
program define _try
    args tag file
    di as text _newline _dup(70) "-"
    di as text "[`tag'] `file'"
    clear
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] GAGAL rc=" _rc
        global NFAIL = $NFAIL + 1
        global WHICH "$WHICH `tag'(rc=`_rc')"
    }
    else di as text "[`tag'] OK"
end

_try "B5.0b" "1. dofiles/09_het_warga_and_pvsf_nb2005.do"
_try "B5.0c" "1. dofiles/08_robustness_alt_outcome_nb2005.do"

di as text _newline(2) _dup(70) "="
if $NFAIL == 0  di as text "  SEMUA LULUS"
else            di as error "  GAGAL: $NFAIL -> $WHICH"
di as text _dup(70) "="
di "==== RUNNER SELESAI $S_DATE $S_TIME ===="
log close runner
