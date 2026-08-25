********************************************************************************
* build_crosswalk_flags_nb2005.do
* Rebuild 3. temp/crosswalk_flags_nb2005.csv, the input to B4.14
* (08_crosswalk_robust_nb2005.do).
*
* [2026-08-04] That file had NO producer anywhere in the codebase, live or
* archived. It survived only as a leftover in 3. temp/ from some run whose script
* is gone, and the 2026-07-31 cleanup removed it. Everything it contains is
* derivable from data that is still here, so it is reconstructed rather than
* mourned. Reconstructing it also makes the appendix reflect the CORRECTED
* crosswalk: the self-anchor fix of 2026-08-01 changed which parents are
* pemekaran-affected, so a restored copy of the old file would have been wrong.
*
* Two flags, matching the names 08_crosswalk_robust_nb2005.do expects:
*   ever_split    = 1 if the 2005 parent ever absorbed more than one raw PODES
*                   village in any wave (pemekaran-affected)
*   any_fallback  = 1 if the parent's crosswalk ever resolved via the weakest
*                   method, anchor_method == "fallback_2003"
*
* The key is written as id_parent_2003, the LEGACY NAME the consumer merges on.
* Output: 3. temp/crosswalk_flags_nb2005.csv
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
log using "2. log/build_crosswalk_flags_nb2005.log", replace text

di as text "==== rebuild crosswalk_flags_nb2005  $S_DATE $S_TIME ===="

* ── ever_split, from the collapsed panel's own child count ────────────────────
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
keep id_parent_2005 n_raw_villages
gen byte _split = (n_raw_villages > 1) if !mi(n_raw_villages)
collapse (max) ever_split = _split, by(id_parent_2005)
replace ever_split = 0 if mi(ever_split)
qui count
di as text "  parents in panel: " r(N)
qui count if ever_split == 1
di as text "  ever_split == 1 : " r(N)
tempfile split
save `split'

* ── any_fallback, from the crosswalk's own method label ───────────────────────
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
keep id_parent_2005 anchor_method
gen byte _fb = (anchor_method == "fallback_2003")
collapse (max) any_fallback = _fb, by(id_parent_2005)
replace any_fallback = 0 if mi(any_fallback)
qui count if any_fallback == 1
di as text "  any_fallback == 1 (parents): " r(N)

merge 1:1 id_parent_2005 using `split', keep(2 3) nogenerate
replace any_fallback = 0 if mi(any_fallback)
replace ever_split   = 0 if mi(ever_split)

* consumer merges on the legacy name
rename id_parent_2005 id_parent_2003
order id_parent_2003 ever_split any_fallback
qui count
di as text "  rows written: " r(N)
export delimited using "3. temp/crosswalk_flags_nb2005.csv", replace
di as text "  saved: 3. temp/crosswalk_flags_nb2005.csv"

log close
