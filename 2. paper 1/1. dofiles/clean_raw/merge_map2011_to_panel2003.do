version 19
clear all
unicode encoding set utf-8
set more off
capture log close
log using "2. log/merge_map2011_to_panel2003.log", replace text

* merge_map2011_to_panel2003.do
* Link BPS 2011 village map to PODES 2003-based balanced panel.
* KODE2010 (map) -> ID2010_1 (crosswalk 1998-2013) -> ID2003 (panel baseline)
* Input: Admin_Desa_Indonesia_BPS_2011.dbf + BPS crosswalk .dbf files + panel
* Output: map2011_xwalk_to_2003.dta + panel_with_map2011.dta

cd "/Users/billytulungen/PhD Project/2. paper 1/"

local MAP_DIR "00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011"
local XW_98_13 "00. rawdata/Crosswalks/village_crosswalk_1998_2013"
local XW_10_15 "00. rawdata/Crosswalks/village_crosswalk_2010_2015"


* -----------------------------------------------------------------------
* STEP 1: Build KODE2010 -> ID2003 crosswalk from BPS MFD files
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 1: Building KODE2010 -> ID2003 crosswalk"
di "================================================================"

* --- 1a. Load 1998-2013 crosswalk: ID2010_1 -> ID2003 (direct) ---
* Also extract ID2013_1 -> ID2003 for the supplementary chain

clear
tempfile xw_9813_all
local first_9813 = 1

local files_9813 : dir "`XW_98_13'" files "*.dbf"
foreach f of local files_9813 {
    import dbase "`XW_98_13'/`f'", clear

    * Check if ID2003 exists; if not, use ID2005 as fallback
    * (province 13 = Sumatera Barat starts from 2005 only)
    capture confirm variable ID2003
    if _rc != 0 {
        capture confirm variable ID2005
        if _rc == 0 {
            di "  NOTE: `f' has no ID2003, using ID2005 as fallback"
            rename ID2005 ID2003
        }
        else {
            di "  WARNING: `f' has no ID2003 or ID2005, skipping"
            continue
        }
    }

    * Keep only village-level records (10-digit codes, non-aggregate)
    keep if strlen(ID2003) == 10 & substr(ID2003,5,6) != "000000" & substr(ID2003,8,3) != "000"

    * Keep relevant columns
    cap keep ID2003 ID2010_1 ID2010_2 ID2013_1

    if `first_9813' {
        save `xw_9813_all', replace
        local first_9813 = 0
    }
    else {
        append using `xw_9813_all'
        save `xw_9813_all', replace
    }
}

use `xw_9813_all', clear
di "  1998-2013 crosswalk: " _N " village-level records loaded"

* Build direct mapping: ID2010_1 -> ID2003
keep if strlen(ID2010_1) == 10 & substr(ID2010_1,5,6) != "000000" & substr(ID2010_1,8,3) != "000"
rename ID2010_1 kode2010
rename ID2003   id_parent_2003_direct
keep kode2010 id_parent_2003_direct ID2013_1
duplicates drop kode2010, force

tempfile direct_map
save `direct_map'
di "  Direct ID2010_1 -> ID2003: " _N " unique mappings"

* Also save ID2013_1 -> ID2003 reverse map for supplementary chain
use `xw_9813_all', clear
keep ID2003 ID2013_1
keep if strlen(ID2013_1) == 10 & substr(ID2013_1,5,6) != "000000" & substr(ID2013_1,8,3) != "000"
rename ID2013_1 id2013
rename ID2003   id_parent_2003_via13
duplicates drop id2013, force
tempfile map_2013_to_2003
save `map_2013_to_2003'
di "  ID2013 -> ID2003 reverse: " _N " entries"


* --- 1b. Load 2010-2015 crosswalk: supplement via ID2010_1 -> ID2013_1 -> ID2003 ---
clear
tempfile xw_1015_all
local first_1015 = 1

local files_1015 : dir "`XW_10_15'" files "*.dbf"
foreach f of local files_1015 {
    import dbase "`XW_10_15'/`f'", clear

    keep if strlen(ID2013_1) == 10 & substr(ID2013_1,5,6) != "000000" & substr(ID2013_1,8,3) != "000"
    cap keep ID2010_1 ID2013_1

    if `first_1015' {
        save `xw_1015_all', replace
        local first_1015 = 0
    }
    else {
        append using `xw_1015_all'
        save `xw_1015_all', replace
    }
}

use `xw_1015_all', clear
keep if strlen(ID2010_1) == 10 & substr(ID2010_1,5,6) != "000000" & substr(ID2010_1,8,3) != "000"
rename ID2010_1 kode2010
rename ID2013_1 id2013
duplicates drop kode2010, force

* Chain: kode2010 -> id2013 -> id_parent_2003
merge m:1 id2013 using `map_2013_to_2003', keep(1 3) nogen
rename id_parent_2003_via13 id_parent_2003_chain

* If chain lookup failed, use id2013 itself as 2003 proxy
* (village code unchanged from 2003 to 2013)
replace id_parent_2003_chain = id2013 if mi(id_parent_2003_chain)
keep kode2010 id_parent_2003_chain
tempfile chain_map
save `chain_map'
di "  Chain ID2010_1 -> ID2013 -> ID2003: " _N " entries"


* --- 1c. Combine direct + chain maps, prioritizing direct ---
use `direct_map', clear
keep kode2010 id_parent_2003_direct
rename id_parent_2003_direct id_parent_2003
tempfile combined
save `combined'

* Add chain entries for kode2010 NOT already in direct map
use `chain_map', clear
rename id_parent_2003_chain id_parent_2003
merge 1:1 kode2010 using `combined', keep(1) nogen
* keep(1) = only chain entries NOT in direct map
append using `combined'
duplicates drop kode2010, force

di ""
di "  Combined KODE2010 -> ID2003 crosswalk: " _N " unique entries"

* Validate: id_parent_2003 must be 10-digit, village-level
drop if strlen(id_parent_2003) != 10
drop if substr(id_parent_2003,5,6) == "000000"
drop if substr(id_parent_2003,8,3) == "000"
di "  After validation: " _N " entries"

tempfile kode2010_to_2003
save `kode2010_to_2003'


* -----------------------------------------------------------------------
* STEP 2: Load map attribute table and merge crosswalk
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 2: Load map DBF and merge KODE2010 -> ID2003"
di "================================================================"

import dbase "`MAP_DIR'/Admin_Desa_Indonesia_BPS_2011.dbf", clear
di "  Map loaded: " _N " polygon records"

* Keep essential columns
keep PROVNO KABKOTNO KECNO DESANO KODE2010 PROVINSI KABKOT KECAMATAN DESA PANTAI

* Rename for clarity
rename KODE2010   kode2010
rename PROVINSI   map_prov
rename KABKOT     map_kab
rename KECAMATAN  map_kec
rename DESA       map_desa
rename PANTAI     map_pantai

la var kode2010    "BPS village code (2010 semester 1 coding, from peta desa 2011)"
la var map_prov    "Province name (from map)"
la var map_kab     "Kabupaten/Kota name (from map)"
la var map_kec     "Kecamatan name (from map)"
la var map_desa    "Desa/Kelurahan name (from map)"
la var map_pantai  "Coastal village indicator (from map)"

* Drop records with invalid kode2010 (9-digit or aggregate)
drop if strlen(kode2010) != 10
drop if substr(kode2010,5,6) == "000000"
drop if substr(kode2010,8,3) == "000"
di "  After filter (village-level only): " _N

* Handle duplicates in map (some polygons share kode2010 - multipart features)
* For attribute table, just keep first instance (spatial info is in .shp)
duplicates tag kode2010, gen(_dup)
tab _dup
di "  Duplicate KODE2010 entries: " _N - (_N - _dup) " (multipart polygons)"
duplicates drop kode2010, force
drop _dup
di "  Unique map polygons after dedup: " _N

* Merge with crosswalk
merge 1:1 kode2010 using `kode2010_to_2003', keep(1 3)
tab _merge
di ""
count if _merge == 3
di "  Matched (KODE2010 -> ID2003): " r(N)
count if _merge == 1
di "  Unmatched map polygons (no 2003 parent): " r(N)
drop _merge

la var id_parent_2003 "Parent village ID in PODES 2003 baseline (10-digit string)"


* -----------------------------------------------------------------------
* STEP 3: Diagnostics
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 3: Diagnostics"
di "================================================================"

* 3a. Match rate
count
local N_total = r(N)
count if !mi(id_parent_2003)
local N_matched = r(N)
di "  Map polygons total: `N_total'"
di "  Matched to 2003: `N_matched' (" %5.1f 100*`N_matched'/`N_total' "%)"
di "  Unmatched: " `N_total' - `N_matched'

* 3b. How many unique 2003 parents?
preserve
keep if !mi(id_parent_2003)
bysort id_parent_2003: gen _first = (_n == 1)
count if _first
di "  Unique id_parent_2003 in map: " r(N)
restore

* 3c. Pemekaran check: how many 2003 parents have >1 map polygon?
preserve
keep if !mi(id_parent_2003)
bysort id_parent_2003: gen n_children = _N
tab n_children if n_children <= 10
di "  2003 parents with 1 map polygon (no split): "
count if n_children == 1
di "  2003 parents with >1 map polygon (pemekaran): "
bysort id_parent_2003: gen _f = (_n == 1)
count if n_children > 1 & _f
restore


* -----------------------------------------------------------------------
* STEP 4: Save map-level crosswalk
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 4: Save map-level crosswalk"
di "================================================================"

sort kode2010
compress
save "3. temp/map2011_xwalk_to_2003.dta", replace
di "  Saved: 3. temp/map2011_xwalk_to_2003.dta"
di "  Use this file in QGIS: join to shapefile on kode2010,"
di "  then dissolve by id_parent_2003 to get 2003 parent boundaries."


* -----------------------------------------------------------------------
* STEP 5: Merge map info into balanced panel
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 5: Merge map info into balanced panel"
di "================================================================"

* Load balanced panel
use "4. cleandata/podes_panel_harmonized.dta", clear
di "  Panel loaded: " _N " obs, " _N/8 " villages x 8 waves"

* For each panel village (id_parent_2003), we want to know:
*   (a) how many map polygons it covers (n_map_polygons)
*   (b) whether it has map coverage at all (has_map)
*   (c) coastal indicator (pantai)
* Since multiple KODE2010 can map to one id_parent_2003, we aggregate.

* Build village-level map summary
preserve

use "3. temp/map2011_xwalk_to_2003.dta", clear
keep if !mi(id_parent_2003)

* Create numeric helper for counting
gen byte _one = 1
* Destring pantai if string
capture destring map_pantai, replace force

* Aggregate: per id_parent_2003, count polygons and take max of pantai
collapse (sum) n_map_polygons=_one ///
         (max)   map_pantai ///
         (firstnm) map_prov map_kab map_kec map_desa ///
         , by(id_parent_2003)

la var n_map_polygons "Number of map polygons (2010 children) in this 2003 parent"
la var map_pantai     "=1 if any child polygon is coastal (from map)"
la var map_prov       "Province name (from map, first child)"
la var map_kab        "Kabupaten/Kota name (from map, first child)"
la var map_kec        "Kecamatan name (from map, first child)"
la var map_desa       "Desa/Kelurahan name (from map, first child)"

tempfile map_summary
save `map_summary'
di "  Map summary: " _N " unique 2003 parents with map coverage"

restore

* Merge into panel
merge m:1 id_parent_2003 using `map_summary', keep(1 3)

* Diagnostics
tab _merge
di ""
count if _merge == 3
local N_matched = r(N)
count if _merge == 1
local N_unmatched = r(N)
di "  Panel obs with map coverage (_merge==3): `N_matched'"
di "  Panel obs without map coverage (_merge==1): `N_unmatched'"
drop _merge

* Generate binary indicator
gen has_map = !mi(n_map_polygons)
la var has_map "=1 if village has peta desa 2011 coverage"

* For villages without map coverage, set map vars to missing
replace n_map_polygons = 0 if mi(n_map_polygons)

* Per-village check (using first wave only)
preserve
bysort village_code (year_podes): keep if _n == 1
count
local N_panel = r(N)
count if has_map == 1
local N_map = r(N)
di ""
di "  ============================================"
di "  PANEL-MAP COVERAGE SUMMARY"
di "  ============================================"
di "  Balanced panel villages:     `N_panel'"
di "  With map coverage:           `N_map' (" %5.1f 100*`N_map'/`N_panel' "%)"
di "  Without map coverage:        " `N_panel' - `N_map'
di "  ============================================"
restore

* Also generate a kode2010 variable for direct QGIS linkage
* For 1:1 parents (no pemekaran), kode2010 = unique child code
* For 1:many parents, kode2010 = . (need dissolve in QGIS)
preserve
use "3. temp/map2011_xwalk_to_2003.dta", clear
keep if !mi(id_parent_2003)
bysort id_parent_2003: gen _n_children = _N
* Keep only 1:1 cases (single polygon per parent)
keep if _n_children == 1
keep kode2010 id_parent_2003
tempfile single_poly
save `single_poly'
di "  1:1 parents (single polygon): " _N
restore

merge m:1 id_parent_2003 using `single_poly', keep(1 3) nogen
la var kode2010 "Map polygon code (BPS 2010 s1) -- only for 1:1 parent-child"


* -----------------------------------------------------------------------
* STEP 6: Save final panel with map linkage
* -----------------------------------------------------------------------

di ""
di "================================================================"
di "STEP 6: Save panel with map linkage"
di "================================================================"

order village_code id_parent_2003 year_podes kode2010 has_map n_map_polygons ///
      map_prov map_kab map_kec map_desa map_pantai

compress
save "4. cleandata/panel_with_map2011.dta", replace
di "  Saved: 4. cleandata/panel_with_map2011.dta"
di "  Rows: " _N
di "  Villages: " _N/8

* Also export the crosswalk as CSV for QGIS
preserve
use "3. temp/map2011_xwalk_to_2003.dta", clear
keep kode2010 id_parent_2003
keep if !mi(id_parent_2003)
export delimited "3. temp/map2011_to_panel2003_for_qgis.csv", replace
di "  Exported CSV for QGIS: 3. temp/map2011_to_panel2003_for_qgis.csv"
di "  Use in QGIS: join this CSV to shapefile on kode2010 field,"
di "  then Dissolve by id_parent_2003 to create 2003 parent polygons."
restore

di ""
di "================================================================"
di "DONE: Map 2011 to Panel 2003 linkage complete."
di ""
di "Next steps for GIS pipeline:"
di "  1. In QGIS: open Admin_Desa_Indonesia_BPS_2011.shp"
di "  2. Join map2011_to_panel2003_for_qgis.csv on kode2010"
di "  3. Dissolve by id_parent_2003 to create 2003-boundary polygons"
di "  4. Overlay USGS ShakeMap MMI shapefile on dissolved boundaries"
di "  5. Compute zonal stats: mean MMI per id_parent_2003"
di "  6. Export to CSV -> merge into panel via 04_mmi_merge.do"
di "================================================================"

log close
