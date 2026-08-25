********************************************************************************
* zz_verify_2011_puskesmas.do
* Fake-zero verification for PODES 2011 n_puskesmas (audit follow-up 2026-07-24).
* Checks whether the ada/tidak flags r704dk2 / r704ek2 are complete 0/1 (never
* missing) in the raw 2011 file. If they have NO missing values, the
* "gen n_puskesmas=0; replace if flag==1" idiom at clean_podes_0024.do:11443-45
* is CORRECT (0 = genuinely no facility, not a fabricated zero). AGGREGATE COUNTS
* ONLY -- no rows, no IDs printed.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_verify_2011_puskesmas.log", replace text

local PDS "00. rawdata/PODES"
use "`PDS'/PODES 2011/podes11", clear
di as text "==== 2011 raw N = " _N " ===="

foreach v in r704dk2 r704ek2 {
    capture confirm variable `v'
    if _rc {
        di as text "  `v': VARIABLE NOT PRESENT in raw 2011 (would fabricate zeros!)"
        continue
    }
    quietly count if missing(`v')
    local nm = r(N)
    quietly count
    local nt = r(N)
    di as text "  `v': missing = `nm' of `nt'"
    tab `v', missing
}
di as text "==== DONE ===="
log close
