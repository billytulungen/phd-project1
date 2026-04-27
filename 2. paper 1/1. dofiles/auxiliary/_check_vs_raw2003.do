********************************************************************************
* _check_vs_raw2003.do
* Bandingkan coverage panel vs raw PODES 2003
* Berapa desa di raw PODES 2003 yang masuk panel?
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_vs_raw2003.log", replace text

di _dup(70) "="
di "RAW PODES 2003 vs PANEL COVERAGE  $S_DATE  $S_TIME"
di _dup(70) "="

* ── A. Raw PODES 2003 ─────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "A. RAW PODES 2003 (podes2003_iddesa_gab.csv)"
di _dup(60) "-"

import delimited "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.csv", ///
    clear varnames(1) stringcols(_all)
di "Total obs raw PODES 2003: " _N

* Pastikan iddesa_gab 10 digit
gen id_len = strlen(iddesa_gab)
di "Distribusi panjang iddesa_gab:"
tab id_len

* Filter valid 10-digit desa (bukan level kecamatan/kab)
gen valid10 = (id_len == 10) & (substr(iddesa_gab, 8, 3) != "000")
count if valid10
di "Valid 10-digit village IDs: " r(N)

duplicates report iddesa_gab if valid10
keep if valid10
duplicates drop iddesa_gab, force
di "Unique valid villages (raw PODES 2003): " _N

rename iddesa_gab raw_id
keep raw_id
tempfile raw2003
save `raw2003'
local idvar "ok"

* ── B. Panel unique parents ───────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "B. PANEL (podes_panel_harmonized.dta) — unique id_parent_2003"
di _dup(60) "-"

use "4. cleandata/podes_panel_harmonized.dta", clear
keep id_parent_2003
duplicates drop id_parent_2003, force
di "Unique parents dalam panel: " _N
rename id_parent_2003 raw_id
tempfile panel_ids
save `panel_ids'

* ── C. Crosswalk 2003 base ────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "C. CROSSWALK 2003 BASE (chain_crosswalk_to_2003.csv)"
di _dup(60) "-"

import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
keep if year_podes == 2003
keep id_parent_2003
duplicates drop id_parent_2003, force
di "Unique parents di crosswalk 2003 base: " _N
rename id_parent_2003 raw_id
tempfile xw2003
save `xw2003'

* ── D. Perbandingan langsung: raw PODES 2003 vs panel ────────────────────────
di _newline(1) _dup(60) "-"
di "D. RAW PODES 2003 vs PANEL (direct merge)"
di _dup(60) "-"

if "`idvar'" != "" {
    use `raw2003', clear
    di "Raw PODES 2003 unique villages: " _N

    merge 1:1 raw_id using `panel_ids', gen(_in_panel)

    quietly count if _in_panel == 3
    local matched = r(N)
    quietly count if _in_panel == 1
    local raw_only = r(N)
    quietly count if _in_panel == 2
    local panel_only = r(N)
    quietly count
    local total = r(N)

    di ""
    di "MERGE RAW PODES 2003 → PANEL:"
    di "  Raw PODES 2003 villages: " `matched' + `raw_only'
    di "  Dalam panel (matched):   `matched'"
    di "  Raw only (not in panel): `raw_only'"
    di "  Panel only (ghost):      `panel_only'"
    di "  Coverage rate:           " %5.2f `matched'/(`matched'+`raw_only')*100 "%"
    di "  (raw PODES villages yang berhasil masuk panel)"
}

* ── E. Raw PODES 2003 vs crosswalk 2003 base ─────────────────────────────────
di _newline(1) _dup(60) "-"
di "E. RAW PODES 2003 vs CROSSWALK BASE"
di _dup(60) "-"

if "`idvar'" != "" {
    use `raw2003', clear
    merge 1:1 raw_id using `xw2003', gen(_in_xw)

    quietly count if _in_xw == 3
    local xw_matched = r(N)
    quietly count if _in_xw == 1
    local raw_xw_only = r(N)
    quietly count if _in_xw == 2
    local xw_only = r(N)

    di ""
    di "MERGE RAW PODES 2003 → CROSSWALK BASE:"
    di "  Raw PODES 2003:             " `xw_matched' + `raw_xw_only'
    di "  Dalam crosswalk (matched):  `xw_matched'"
    di "  Raw only (not crosswalked): `raw_xw_only'"
    di "  Crosswalk only (ghost):     `xw_only'"
    di "  Crosswalk coverage:         " %5.2f `xw_matched'/(`xw_matched'+`raw_xw_only')*100 "%"
}

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
