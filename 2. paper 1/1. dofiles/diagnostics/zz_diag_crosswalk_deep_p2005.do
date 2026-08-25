********************************************************************************
* zz_diag_crosswalk_deep_p2005.do
* Deep audit of the id_parent_2005 crosswalk. The question behind it: "observed
* in all 7 waves" only means the SAME PARENT ID recurs. Under pemekaran a parent
* can be kept alive by successor villages rather than by the original village,
* and the collapse can lump units together. This file measures how much of the
* balanced panel is real continuity and how much is aggregation.
*
* A. Aggregation structure: children per parent, pemekaran over waves
* B. Chain consistency: unique keys, stable parent across waves, anchor_method
* C. Geographic sanity: province / kabupaten agreement between child and parent
* D. Continuity: is the parent's OWN id still among its children in each wave?
* E. Does the outcome definition drift with pemekaran? (max-collapse concern)
* Output: 5. output/tables/audit_crosswalk_* .csv (diagnostic, not paper tables)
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
log using "2. log/zz_diag_crosswalk_deep_p2005.log", replace text

di _dup(70) "="
di "zz_diag_crosswalk_deep_p2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

*───────────────────────────────────────────────────────────────────────────────
* Build the mapped raw file EXACTLY as 12a does, keeping names + method
*───────────────────────────────────────────────────────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
keep wave_id id_parent_2005 id_parent_2003 year_podes anchor_method
destring year_podes, replace
rename wave_id id_raw_str
replace id_raw_str     = string(real(id_raw_str),     "%010.0f") if !mi(real(id_raw_str))
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))

di _newline "=== B1. Is (wave_id, year_podes) a unique key in the crosswalk? ==="
duplicates report id_raw_str year_podes

di _newline "=== B2. Does one child ever map to two different parents in a wave? ==="
bysort id_raw_str year_podes: gen byte _np = (_n == 1)
egen _tagpp = tag(id_raw_str year_podes id_parent_2005)
bysort id_raw_str year_podes: egen _nparents = total(_tagpp)
qui count if _np == 1 & _nparents > 1
di "  child-waves mapped to >1 parent (must be 0): " r(N)
drop _np _tagpp _nparents

tempfile cw
save `cw'

use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes >= 2005 & !mi(year_podes)
capture confirm string variable id_raw_str
if _rc {
    tostring id_raw_str, replace format("%010.0f") force
}
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
keep id_raw_str year_podes desa kec region province prov_id region_id ///
     conflict_intergroup conflict_warga
merge m:1 id_raw_str year_podes using `cw', keep(1 3) ///
    keepusing(id_parent_2005 anchor_method) gen(_mcw)
replace id_parent_2005 = id_raw_str if _mcw == 1
replace anchor_method  = "unmatched_self" if _mcw == 1
drop _mcw
compress
tempfile mapped
save `mapped'

*───────────────────────────────────────────────────────────────────────────────
* B3. Is the chain stable? A raw id that survives across waves should keep the
*     same parent. A flip means the crosswalk re-points the same village.
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== B3. Same raw id in >=2 waves: does its parent ever change? ==="
preserve
    keep id_raw_str year_podes id_parent_2005
    egen _tag = tag(id_raw_str id_parent_2005)
    bysort id_raw_str: egen _n_parents = total(_tag)
    bysort id_raw_str: gen byte _first = (_n == 1)
    bysort id_raw_str: gen int _n_waves_seen = _N
    qui count if _first & _n_waves_seen >= 2
    local n_multi = r(N)
    qui count if _first & _n_waves_seen >= 2 & _n_parents > 1
    di "  raw ids seen in >=2 waves: `n_multi'"
    di "  of which parent CHANGES across waves: " r(N) " (" %5.2f 100*r(N)/`n_multi' "%)"
    tab _n_parents if _first & _n_waves_seen >= 2
restore

*───────────────────────────────────────────────────────────────────────────────
* B4. anchor_method by wave (self_2005 must appear only at the anchor wave)
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== B4. anchor_method x wave ==="
tab anchor_method year_podes, col nofreq
di _newline "  counts:"
tab anchor_method year_podes

*───────────────────────────────────────────────────────────────────────────────
* C. Geographic sanity: does the child sit in the same province / kabupaten as
*    the parent id says? Province and kabupaten codes DO change over time (new
*    provinces, new kabupaten), so a mismatch is not automatically an error, but
*    a high rate inside one anchor_method points at a broken link.
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== C. Province / kabupaten agreement between child id and parent id ==="
gen str2 _p_child  = substr(id_raw_str, 1, 2)
gen str2 _p_parent = substr(id_parent_2005, 1, 2)
gen str4 _k_child  = substr(id_raw_str, 1, 4)
gen str4 _k_parent = substr(id_parent_2005, 1, 4)
gen byte prov_ok = (_p_child == _p_parent)
gen byte kab_ok  = (_k_child == _k_parent)

di "  province agreement by wave:"
table year_podes, stat(mean prov_ok) stat(count prov_ok) nototals
di _newline "  kabupaten agreement by wave:"
table year_podes, stat(mean kab_ok) stat(count kab_ok) nototals
di _newline "  province agreement by anchor_method:"
table anchor_method, stat(mean prov_ok) stat(mean kab_ok) stat(count prov_ok) nototals

di _newline "  worst province mismatches (child prov -> parent prov), top 20:"
preserve
    keep if prov_ok == 0
    gen str6 _pair = _p_child + "->" + _p_parent
    contract _pair, freq(n)
    gsort -n
    local nshow = min(20, _N)
    list in 1/`nshow', noobs clean
restore

*───────────────────────────────────────────────────────────────────────────────
* D. Continuity: in each wave, is the parent's OWN id still one of its children?
*    If not, the parent-wave cell is carried entirely by successor villages.
*───────────────────────────────────────────────────────────────────────────────
di _newline "=== D. Is the parent's own id present among its children, by wave? ==="
gen byte self_child = (id_raw_str == id_parent_2005)
preserve
    collapse (max) self_present = self_child (count) n_children = self_child, ///
        by(id_parent_2005 year_podes)
    tempfile cont
    save `cont'

    di "  share of parent-waves where the parent's own id is present:"
    table year_podes, stat(mean self_present) stat(count self_present) nototals
    di _newline "  children per parent-wave, by wave:"
    table year_podes, stat(mean n_children) stat(max n_children) nototals

    * restrict to the balanced-panel parents only
    merge 1:1 id_parent_2005 year_podes using "4. cleandata/podes_panel_p2005_harmonized.dta", ///
        keep(3) keepusing(n_raw_villages had_pemekaran conflict_any) nogen
    di _newline "  SAME, restricted to the 62,283 balanced-panel villages:"
    table year_podes, stat(mean self_present) stat(count self_present) nototals
    di _newline "  children per parent-wave (balanced panel):"
    table year_podes, stat(mean n_children) stat(max n_children) nototals

    * how many balanced villages EVER lose their own id?
    bysort id_parent_2005: egen byte _min_self = min(self_present)
    bysort id_parent_2005: gen byte _f = (_n == 1)
    qui count if _f
    local nv = r(N)
    qui count if _f & _min_self == 0
    di _newline "  balanced villages that lose their own id in >=1 wave: " r(N) ///
        " / `nv' (" %5.2f 100*r(N)/`nv' "%)"

    export delimited id_parent_2005 year_podes self_present n_children ///
        using "5. output/tables/audit_crosswalk_continuity.csv", replace
restore

*───────────────────────────────────────────────────────────────────────────────
* E. Outcome drift: the collapse takes (max) over children, so a parent that
*    splits into many villages has more chances to record a conflict. If
*    pemekaran trends up over waves, the outcome definition drifts with it.
*───────────────────────────────────────────────────────────────────────────────
* the MMI-merged panel, so in_sample / L1_D_mmi6 are available for the last check
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
di _newline "=== E. Pemekaran structure in the balanced panel ==="
di "  children per parent-wave, and share with >1 child, by wave:"
table year_podes, stat(mean n_raw_villages) stat(mean had_pemekaran) ///
    stat(max n_raw_villages) nototals

di _newline "  distribution of n_raw_villages (all balanced rows):"
tab n_raw_villages

di _newline "  conflict_any rate by wave x had_pemekaran:"
table year_podes had_pemekaran, stat(mean conflict_any) stat(freq)

di _newline "  villages that NEVER split vs ever split:"
bysort village_code: egen byte ever_split = max(had_pemekaran)
bysort village_code: gen byte _f = (_n == 1)
qui count if _f
local nv = r(N)
qui count if _f & ever_split == 1
di "  balanced villages that ever aggregate >1 raw village: " r(N) ///
    " / `nv' (" %5.2f 100*r(N)/`nv' "%)"

di _newline "  conflict_any by wave, NEVER-split villages only:"
table year_podes if ever_split == 0, stat(mean conflict_any) stat(freq) nototals

di _newline "  is pemekaran correlated with the estimation sample / treatment?"
table ever_split, stat(mean in_sample) stat(mean L1_D_mmi6) stat(freq) nototals

di _newline "zz_diag_crosswalk_deep_p2005.do  DONE  $S_TIME"
log close
