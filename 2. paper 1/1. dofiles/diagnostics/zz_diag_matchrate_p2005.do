********************************************************************************
* zz_diag_matchrate_p2005.do
* Diagnostic ONLY (writes no analysis data): measure every match rate along the
* raw -> clean chain for the primary p2005/nb2005 panel.
*   (1) PODES raw village-wave -> id_parent_2005 crosswalk, per wave
*   (2) parent-wave cells -> balanced panel retention
*   (3) village -> boundary polygon (peta_desa_2005) coverage
*   (4) village-wave -> MMI exposure record (matched vs zero-filled)
*   (5) separation of TRUE zeros (polygon exists, no quake) from FALSE zeros
*       (no polygon, so no ShakeMap row could ever exist)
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
log using "2. log/zz_diag_matchrate_p2005.log", replace text

di _dup(70) "="
di "zz_diag_matchrate_p2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

*───────────────────────────────────────────────────────────────────────────────
* (1) Crosswalk: raw PODES village-wave -> id_parent_2005
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== (1) CROSSWALK MATCH RATE: raw village-wave -> id_parent_2005 ==="

import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
keep wave_id id_parent_2005 year_podes anchor_method
destring year_podes, replace
rename wave_id id_raw_str
replace id_raw_str     = string(real(id_raw_str),     "%010.0f") if !mi(real(id_raw_str))
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile cw2005
save `cw2005'

use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes >= 2005 & !mi(year_podes)
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
merge m:1 id_raw_str year_podes using `cw2005', keep(1 3) ///
    keepusing(id_parent_2005 anchor_method) gen(_mcw)

gen byte cw_matched = (_mcw == 3)
di _newline "  Overall crosswalk match rate (raw rows 2005-2024):"
tab cw_matched
di _newline "  Per-wave crosswalk match rate:"
table year_podes, stat(mean cw_matched) stat(sum cw_matched) stat(count cw_matched) nototals
di _newline "  UNMATCHED raw rows by province (top of list = worst):"
gen str2 prov2 = substr(id_raw_str, 1, 2)
tab prov2 if cw_matched == 0, sort
di _newline "  anchor_method among matched rows:"
tab anchor_method if cw_matched == 1

* 1b. Where do the unmatched rows end up? An unmatched row self-assigns as its own
* 2005 parent. For the 2005 wave that is harmless (it IS the anchor year); for a
* later wave it manufactures a phantom parent that cannot reach 7 waves and is
* therefore dropped by the balance rule. Quantify the two cases separately.
gen byte unmatched_anchor_yr = (cw_matched == 0 & year_podes == 2005)
gen byte unmatched_later_yr  = (cw_matched == 0 & year_podes >  2005)
qui count if unmatched_anchor_yr
di _newline "  UNMATCHED at the 2005 anchor wave (self-map is correct): " r(N)
qui count if unmatched_later_yr
di "  UNMATCHED at a later wave (creates a phantom 1-wave parent): " r(N)

* Do the unmatched 2005 ids at least appear as a parent somewhere in the crosswalk?
preserve
    keep if unmatched_anchor_yr
    keep id_raw_str
    duplicates drop id_raw_str, force
    rename id_raw_str id_parent_2005
    merge 1:m id_parent_2005 using `cw2005', keep(1 3) keepusing(year_podes) gen(_mp)
    qui levelsof _mp, local(_lv)
    di _newline "  unmatched-2005 ids that DO appear as id_parent_2005 elsewhere:"
    tab _mp
restore
drop unmatched_anchor_yr unmatched_later_yr

*───────────────────────────────────────────────────────────────────────────────
* (2) Retention: parent-wave cells -> balanced panel
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== (2) RETENTION: unbalanced parent panel -> balanced panel ==="
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
qui count
local n_unbal = r(N)
di "  unbalanced rows: `n_unbal'"
preserve
    bysort id_parent_2005: keep if _n == 1
    qui count
    di "  unbalanced distinct villages: " r(N)
restore

use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
qui count
local n_bal = r(N)
di "  balanced rows: `n_bal'  (" %5.2f 100*`n_bal'/`n_unbal' "% of unbalanced rows)"
preserve
    bysort id_parent_2005: keep if _n == 1
    qui count
    di "  balanced distinct villages: " r(N)
restore

*───────────────────────────────────────────────────────────────────────────────
* (3) + (4) + (5) Geometry and MMI exposure coverage on the analysis panel
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== (3) GEOMETRY COVERAGE: panel village -> peta_desa_2005 polygon ==="

* KRB csv carries one row per polygon in peta_desa_2005 -> use as polygon roster
import delimited "4. cleandata/krb_flag_native_b2005.csv", clear ///
    stringcols(1) varnames(1)
keep id_parent_2005
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
duplicates drop id_parent_2005, force
gen byte has_polygon = 1
qui count
di "  polygons in peta_desa_2005 (KRB roster): " r(N)
tempfile poly
save `poly'

* MMI annual roster: which village-years actually carry a ShakeMap record
import delimited "3. temp/mmi_annual_raster_native_b2005.csv", clear ///
    stringcols(1) varnames(1)
keep id_parent_2005 year
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
duplicates drop id_parent_2005 year, force
gen byte mmi_record = 1
qui count
di "  MMI annual records (village x year): " r(N)
tempfile mmirec
save `mmirec'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
qui count
local N = r(N)
di "  analysis panel rows: `N'"

merge m:1 id_parent_2005 using `poly', keep(1 3) nogen
replace has_polygon = 0 if mi(has_polygon)

preserve
    bysort id_parent_2005: keep if _n == 1
    qui count
    local nv = r(N)
    qui count if has_polygon == 0
    di "  panel villages WITHOUT any polygon: " r(N) " / `nv' (" %5.2f 100*r(N)/`nv' "%)"
restore

di _newline "  cross-tab has_polygon x in_sample (village-waves):"
tab has_polygon in_sample, missing

di _newline "=== (4) MMI EXPOSURE RECORD COVERAGE (L1 window = field_year-1) ==="
gen int year = field_year - 1
merge m:1 id_parent_2005 year using `mmirec', keep(1 3) nogen
replace mmi_record = 0 if mi(mmi_record)
drop year

di "  L1 window carries a real ShakeMap record vs zero-filled (all rows):"
tab mmi_record
di _newline "  same, restricted to the estimation sample (in_sample==1):"
tab mmi_record if in_sample == 1

di _newline "=== (5) TRUE vs FALSE zeros among zero-filled rows ==="
di "  zero-filled rows split by whether the village even has a polygon:"
tab has_polygon mmi_record, row

qui count if mmi_record == 0 & has_polygon == 0
local n_false = r(N)
qui count if mmi_record == 0 & has_polygon == 0 & in_sample == 1
local n_false_ins = r(N)
di _newline "  FALSE zeros (no polygon -> no ShakeMap row possible): `n_false' rows"
di "    of which in_sample==1 (i.e. inside the estimation sample): `n_false_ins'"

qui count if L1_D_mmi6 == 1 & in_sample == 1
di _newline "  treated village-waves (L1_D_mmi6==1 & in_sample==1): " r(N)
qui count if D_exposure_interval == 1 & in_sample == 1
di "  windowed-exposed village-waves (in_sample==1): " r(N)

* interval-window coverage: any real MMI record inside the inter-wave window?
di _newline "=== (6) INTER-WAVE WINDOW: share of window-years with a record ==="
sum window_length if in_sample == 1, detail
qui count if window_length == 0 & in_sample == 1
di "  in-sample rows with window_length==0 (first wave, by construction): " r(N)

di _newline "zz_diag_matchrate_p2005.do  DONE  $S_TIME"
log close
