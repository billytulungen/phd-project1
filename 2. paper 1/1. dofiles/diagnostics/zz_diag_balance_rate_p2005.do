********************************************************************************
* zz_diag_balance_rate_p2005.do
* Diagnostic ONLY: what share of villages is observed in ALL 7 waves?
* Reports the rate against both candidate denominators, and splits the loss into
* (a) village not observed in every wave, (b) village observed 7x but dropped by
* the key-variable quality rule.
* Output: none (log only)
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_diag_balance_rate_p2005.log", replace text

di _dup(70) "="
di "zz_diag_balance_rate_p2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

* ── Denominator A: every id_parent_2005 that appears at all ────────────────────
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
bysort id_parent_2005 (year_podes): gen byte _first = (_n == 1)
qui count if _first
local n_all = r(N)
di _newline "  A. distinct id_parent_2005 in the unbalanced panel: `n_all'"

qui count if _first & n_waves == 7
local n_7 = r(N)
di "     of which observed in ALL 7 waves: `n_7' (" %5.2f 100*`n_7'/`n_all' "%)"

di _newline "  village counts by number of waves observed:"
tab n_waves if _first

* villages present at the 2005 anchor wave (the panel's own baseline universe)
qui count if year_podes == 2005
local n_2005 = r(N)
di _newline "  B. villages present at the 2005 anchor wave: `n_2005'"
qui count if year_podes == 2005 & n_waves == 7
local n_2005_7 = r(N)
di "     of which observed in ALL 7 waves: `n_2005_7' (" %5.2f 100*`n_2005_7'/`n_2005' "%)"

* ── Where the remaining loss comes from: the quality rule ──────────────────────
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
bysort id_parent_2005 (year_podes): gen byte _f = (_n == 1)
qui count if _f
local n_bal = r(N)
di _newline "  C. villages in the FINAL balanced panel: `n_bal'"
local n_qual = `n_7' - `n_bal'
di "     all-7-waves villages lost to the pop/conflict quality rule: `n_qual'"

di _newline "  FINAL RATES"
di "     vs all distinct parents (`n_all')        : " %5.2f 100*`n_bal'/`n_all' "%"
di "     vs villages seen at the 2005 anchor (`n_2005'): " %5.2f 100*`n_bal'/`n_2005' "%"

di _newline "zz_diag_balance_rate_p2005.do  DONE  $S_TIME"
log close
