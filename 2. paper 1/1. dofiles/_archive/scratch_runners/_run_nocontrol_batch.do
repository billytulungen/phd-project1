********************************************************************************
* _run_nocontrol_batch.do
* Jalankan ulang dua do-file yang memakai reghdfe/csdid TANPA kontrol sama sekali,
* sehingga imun terhadap perbaikan vektor kontrol 2026-07-28 dan tidak perlu
* dimigrasikan. Keduanya hanya perlu dijalankan ulang pada panel sekarang, karena
* log terakhirnya (21 dan 27 Juli) mendahului panel pasca-pemulihan nagari.
* Memasok klaim yang masih tanpa sumber: #467-469 (187,613), #326/#476 (p=0.25),
* #182 (p=0.32).
* Pengaman sama seperti _run_migrated_batch.do: log bernama + capture noisily.
* Output: 2. log/_run_nocontrol_batch.log + log masing-masing anak.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_run_nocontrol_batch.log", replace text name(nc)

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

_one "P1" "1. dofiles/08_placebo_reporting_nb2005.do"
_one "P2" "1. dofiles/24_preconflict_het_nb2005.do"

di as text _newline(2) _dup(78) "="
di as text "RINGKASAN BATCH"
if $N_FAIL == 0 di as text "  Kedua do-file selesai rc=0."
else di as error "  $N_FAIL gagal: $FAILED"
di as text _dup(78) "="

capture log close nc
