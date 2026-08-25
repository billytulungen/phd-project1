********************************************************************************
* zz_diag_cw_attrition_p2005.do
* Diagnostic ONLY: what happens to the raw village-waves that the
* chain_crosswalk_to_2005 cannot map? 12a self-assigns them as their own 2005
* parent. At the 2005 anchor wave that is correct by construction; at a later
* wave it manufactures a parent that can never reach 7 waves. Measure how much
* of the balanced-panel attrition is driven by crosswalk failure.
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
log using "2. log/zz_diag_cw_attrition_p2005.log", replace text

di _dup(70) "="
di "zz_diag_cw_attrition_p2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

* crosswalk keyed as in 12a
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
keep wave_id id_parent_2005 year_podes
destring year_podes, replace
rename wave_id id_raw_str
tempfile cw
save `cw'

* raw 2005-wave villages, matched vs self-assigned
use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes == 2005
keep id_raw_str year_podes
di _newline "  duplicate raw ids inside PODES wave 2005 (collapse to one parent cell):"
duplicates report id_raw_str
merge m:1 id_raw_str year_podes using `cw', keep(1 3) keepusing(id_parent_2005) gen(_m)
gen byte cw_selfassigned = (_m == 1)
qui count
di "  raw PODES 2005 villages: " r(N)
qui count if cw_selfassigned
di "  of which NOT in the crosswalk (self-assigned as own parent): " r(N)

* their 2005 parent id is themselves
replace id_parent_2005 = id_raw_str if cw_selfassigned
keep id_parent_2005 cw_selfassigned
duplicates drop id_parent_2005, force
tempfile roster05
save `roster05'

* who survives into the balanced panel?
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
keep if year_podes == 2005
keep id_parent_2005
gen byte in_balanced = 1
merge 1:1 id_parent_2005 using `roster05', gen(_mb)

di _newline "  merge of balanced-panel villages against the raw-2005 roster:"
tab _mb

di _newline "  survival into the balanced panel, by crosswalk status:"
gen byte survived = (_mb == 3)
tab cw_selfassigned survived if !mi(cw_selfassigned), row

di _newline "  balanced-panel villages that are NOT raw 2005 villages (_mb==1):"
qui count if _mb == 1
di "    " r(N)

di _newline "zz_diag_cw_attrition_p2005.do  DONE  $S_TIME"
log close
