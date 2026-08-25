********************************************************************************
* zz_verify_fable_m1.do
* Independent re-check of Fable finding M1, which CONTRADICTS the project's own
* documentation. `.claude/rules/paper1-quickref.md` says the 2003/2005 waves
* "capture mass brawl only (narrower)" than the 2008+ composite. Fable reports
* the opposite: the 2005 gate is BROADER because every gate-positive village is
* coded conflict_intergroup==1 regardless of whether the incident type is
* communal, while 2008+ requires a communal subtype count > 0.
* Only one of these can be right, and it changes what the paper must say.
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
log using "2. log/zz_verify_fable_m1.log", replace text

local PDS "00. rawdata/PODES"

di _dup(70) "="
di "VERIFY M1  $S_DATE $S_TIME"
di _dup(70) "="

*── 2005 raw: is the gate coded 1 regardless of subtype? ───────────────────────
di _newline "=== 2005 RAW: gate r1202a vs type r1203a ==="
use r1202a r1203a using "`PDS'/PODES 2005/podes05.dta", clear
* raw 2005 stores these as strings; production destrings them at line ~7778
* before building the outcome, so the audit must do the same to compare like
* with like.
destring r1202a r1203a, replace
qui count
di "  raw 2005 villages: " r(N)
qui count if r1202a == 1
local gate = r(N)
di "  gate r1202a==1 (ada perkelahian massal): `gate'"
di _newline "  distribution of r1203a (jenis paling sering) among gate-positive:"
tab r1203a if r1202a == 1, missing

* communal = warga(1) and suku(4); non-communal = 2,3,5
qui count if r1202a == 1 & inlist(r1203a, 2, 3, 5)
local noncom = r(N)
qui count if r1202a == 1 & mi(r1203a)
local miss = r(N)
di _newline "  gate-positive with NON-COMMUNAL primary type (2/3/5): `noncom'"
di "  gate-positive with MISSING type: `miss'"
di "  => non-communal or unclassified share of the 2005 outcome: " ///
   %5.2f 100*(`noncom'+`miss')/`gate' "%"

*── the panel: does conflict_intergroup equal the raw gate exactly? ────────────
di _newline "=== HARMONIZED PANEL: is conflict_intergroup == the raw gate? ==="
use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes == 2005
qui count if conflict_intergroup == 1
di "  pre-aggregate 2005 conflict_intergroup==1: " r(N) "   (raw gate was `gate')"
qui count if conflict_warga == 1
di "  pre-aggregate 2005 conflict_warga==1     : " r(N)

*── 2008 for contrast: gate-positive but coded 0? ──────────────────────────────
di _newline "=== 2008 RAW: gate-positive villages coded 0 because no communal subtype ==="
use r1201a r1201ba_ r1201bb_ r1201bf_ using "`PDS'/PODES 2008/podes08.dta", clear
destring r1201a r1201ba_ r1201bb_ r1201bf_, replace ignore(" ")
qui count if r1201a == 1
local g8 = r(N)
gen byte _com = (r1201ba_ > 0 & !mi(r1201ba_)) | (r1201bb_ > 0 & !mi(r1201bb_)) ///
              | (r1201bf_ > 0 & !mi(r1201bf_))
qui count if r1201a == 1 & _com == 0
di "  gate r1201a==1: `g8'"
di "  of which NO communal subtype -> coded conflict_intergroup==0: " r(N) ///
   " (" %5.2f 100*r(N)/`g8' "%)"

di _newline "  READING: if the 2005 outcome keeps non-communal incidents that the"
di "  2008 outcome discards, the 2005 concept is BROADER, not narrower."

di _newline "DONE $S_TIME"
log close
