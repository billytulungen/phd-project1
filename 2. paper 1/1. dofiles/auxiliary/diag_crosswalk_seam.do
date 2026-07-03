********************************************************************************
* diag_crosswalk_seam.do
* Self-check crosswalk: assert 0 seam antara chain_crosswalk_to_2003.csv dan
* per-baseline CSVs (b2003 / nb2005); laporkan ghost & balanced diagnostics.
* Jalankan setelah SETIAP rebuild build_chain_crosswalk.do — fail loudly.
* Output: none (diagnostic log only)
********************************************************************************
version 19
unicode encoding set "utf-8"    // required for Indonesian village names (desa)
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"   // MUST come before log using
log using "2. log/diag_crosswalk_seam.log", replace text

di ""
di "================================================================"
di "DIAG CROSSWALK SEAM -- dimulai: $S_DATE $S_TIME"
di "================================================================"

********************************************************************************
**# CHECK 1: Load full crosswalk + structural asserts
********************************************************************************

import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(1 2)
qui count
di "  chain_crosswalk_to_2003.csv: " r(N) " rows"

* Satu parent per wave_id x year (crosswalk harus deterministik)
isid wave_id year_podes

* Format ID valid: 10-digit desa-level (posisi 8-10 bukan "000")
assert strlen(wave_id) == 10
assert strlen(id_parent_2003) == 10
assert substr(id_parent_2003, 8, 3) != "000"
di "  CHECK 1 PASSED: unique wave_id x year, valid 10-digit IDs"

tempfile full
save `full'

* Simpan universe parent 2003 (wave_ids di wave 2003 = ID2002-anchored base)
keep if year_podes == 2003
keep wave_id
tempfile base03
save `base03'
qui count
local n_base = r(N)
di "  2003 base (self-mapping): `n_base' desa"

********************************************************************************
**# CHECK 2: SEAM vs chain_crosswalk_nb2005.csv
* Seam = wave_id x year (2005+) dengan parent BERBEDA antara kedua file.
* Juga fail jika coverage berbeda (drift: salah satu file stale).
********************************************************************************

capture confirm file "3. temp/chain_crosswalk_nb2005.csv"
if !_rc {
    import delimited "3. temp/chain_crosswalk_nb2005.csv", ///
        clear varnames(1) stringcols(1 2)
    rename id_parent_2003 parent_nb2005
    keep wave_id year_podes parent_nb2005
    tempfile nb05
    save `nb05'

    use `full', clear
    keep if year_podes >= 2005
    merge 1:1 wave_id year_podes using `nb05'
    qui count if _merge == 1
    local n_only_full = r(N)
    qui count if _merge == 2
    local n_only_nb05 = r(N)
    qui count if _merge == 3 & id_parent_2003 != parent_nb2005
    local n_seam = r(N)

    di "  vs nb2005: only-in-full = `n_only_full', only-in-nb2005 = `n_only_nb05'"
    di "  SEAM (parent differs on matched rows): `n_seam'"
    if `n_seam' > 0 | `n_only_full' > 0 | `n_only_nb05' > 0 {
        di as error "SEAM CHECK FAILED vs chain_crosswalk_nb2005.csv -- rebuild kedua baseline dari build_chain_crosswalk.do yang sama"
    }
    assert `n_seam' == 0
    assert `n_only_full' == 0 & `n_only_nb05' == 0
    di "  CHECK 2 PASSED: 0 seam vs nb2005"
}
else {
    di as error "  CHECK 2 SKIPPED: chain_crosswalk_nb2005.csv tidak ditemukan"
}

********************************************************************************
**# CHECK 3: per-baseline copy chain_crosswalk_b2003.csv identik dengan full
********************************************************************************

capture confirm file "3. temp/chain_crosswalk_b2003.csv"
if !_rc {
    import delimited "3. temp/chain_crosswalk_b2003.csv", ///
        clear varnames(1) stringcols(1 2)
    rename id_parent_2003 parent_b2003
    keep wave_id year_podes parent_b2003
    tempfile b03
    save `b03'

    use `full', clear
    merge 1:1 wave_id year_podes using `b03'
    qui count if _merge != 3
    local n_unmatched = r(N)
    qui count if _merge == 3 & id_parent_2003 != parent_b2003
    local n_diff = r(N)
    di "  vs b2003 copy: unmatched = `n_unmatched', parent differs = `n_diff'"
    if `n_unmatched' > 0 | `n_diff' > 0 {
        di as error "SEAM CHECK FAILED: chain_crosswalk_b2003.csv != chain_crosswalk_to_2003.csv"
    }
    assert `n_unmatched' == 0 & `n_diff' == 0
    di "  CHECK 3 PASSED: b2003 copy identik dengan full crosswalk"
}
else {
    di as error "  CHECK 3 SKIPPED: chain_crosswalk_b2003.csv tidak ditemukan"
}

********************************************************************************
**# CHECK 4: Ghost & balanced diagnostics (report-only, sama dengan Step 6)
* Ghost != 0 BUKAN failure: sisa parent yang tidak ada di PODES 2003 raw
* (di luar jangkauan rescue Step 1b/5c). Angka dilaporkan untuk monitoring.
********************************************************************************

use `full', clear
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)
gen byte n_waves_present = has_2003 + has_2005 + has_2008 + has_2011 ///
                         + has_2014 + has_2018 + has_2021 + has_2024

qui count if n_waves_present == 8 & has_2003 == 1
local n_balanced = r(N)
qui count if has_2003 == 0
local n_ghost = r(N)
qui count if n_waves_present == 1 & has_2003 == 1
local n_orphan = r(N)

di ""
di "=== GHOST & BALANCED DIAGNOSTICS ==="
di "  Balanced (all 8 waves): `n_balanced' (" ///
    string(`n_balanced'/`n_base'*100, "%5.1f") "% of 2003 base `n_base')"
di "  Ghosts (no 2003 entry): `n_ghost'"
di "  Orphans (2003-only):    `n_orphan'"

********************************************************************************
**# CHECK 5: Reused-code remaps di boundary 2003<->2005 (informational)
* Wave_id 2005 yang kodenya ada di 2003 base tapi parent != dirinya sendiri:
* ini adalah permutasi renumbering ID2002<->ID2003 yang SENGAJA di-remap oleh
* rescue (Step 1b/5c) -- BUKAN inkonsistensi. Dilaporkan untuk monitoring.
********************************************************************************

use `full', clear
keep if year_podes == 2005
merge m:1 wave_id using `base03', keep(3) nogen
qui count if id_parent_2003 != wave_id
local n_reused = r(N)
qui count if id_parent_2003 != wave_id & !inlist(match_method, "chain_bps")
local n_reused_nonchain = r(N)
di ""
di "  Reused-code remaps (2005 wave_id in 2003 base, parent != self): `n_reused'"
di "    (of which non-chain_bps method: `n_reused_nonchain')"

di ""
di "================================================================"
di "SELF-CHECK PASSED: 0 seam inconsistencies -- $S_DATE $S_TIME"
di "================================================================"

log close
