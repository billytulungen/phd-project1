version 19
unicode encoding set "utf-8"
set more off
capture log close _reclink

* cd HARUS sebelum log using (log pakai relative path)
cd "/Users/billytulungen/PhD Project/2. paper 1/"

log using "2. log/run_reclink_stage1.log", replace text name(_reclink)

* =============================================================================
* run_reclink_stage1.do
* Standalone reclink2 fuzzy matching untuk unmatched obs di podes_full_preaggregate.dta
*
* Prasyarat:
*   - 3. temp/podes_full_preaggregate.dta  (output STAGE 1 clean_podes_0024.do)
*   - ssc install reclink2  (jika belum ada)
*
* Output:
*   - 3. temp/podes_full_preaggregate.dta         (updated id_parent_2003)
*   - 5. output/tables/matchrate_stage1.csv/.dta  (updated match rate)
*   - 2. log/unmatched_tier6_wave<yr>.xlsx         (sisa unmatched untuk manual check)
*
* Metodologi: Cassidy-style Tier 3–5 reclink2
*   Tier 3: reclink2 desa + kec + region  (>= 0.97)
*   Tier 4: reclink2 desa + region        (>= 0.95)
*   Tier 5: reclink2 desa saja, filter kab post-match  (>= 0.92)
*
* BUGS FIXED (2026-04-10):
*   Bug 1: Loop menimpa main data — fixed dengan save main_data_enriched sebelum loop
*          dan reload di awal setiap iterasi wave.
*   Bug 2: Merge di STEP 5 tanpa keep(1 3) → adds using-only obs dengan year_podes = .
*          Fixed: tambah keep(1 3).
* =============================================================================

di ""
di "================================================================"
di "RECLINK2 STAGE 1 — Fuzzy matching untuk unmatched desa"
di "Dimulai: $S_DATE $S_TIME"
di "================================================================"

* ---------- Cek dependency --------------------------------------------------
cap which reclink2
if _rc != 0 {
    di as error "reclink2 tidak ditemukan. Install dulu: ssc install reclink2"
    exit 111
}

cap confirm file "3. temp/podes_full_preaggregate.dta"
if _rc != 0 {
    di as error "FATAL: 3. temp/podes_full_preaggregate.dta tidak ditemukan."
    exit 601
}

* =============================================================================
* STEP 1: Load & prep
* =============================================================================

di _newline "STEP 1: Load podes_full_preaggregate.dta"
use "3. temp/podes_full_preaggregate.dta", clear

* Restore corrupted obs dari run sebelumnya yang buggy:
* 657 obs kehilangan year_podes (di-set ke .) karena Bug 2 (merge tanpa keep(1 3))
* Wave 2011 kehilangan tepat 657 obs (78618 → 77961), jadi restore ke 2011.
count if mi(year_podes)
if r(N) > 0 {
    di "  RESTORE: " r(N) " obs dengan year_podes = . → di-set kembali ke 2011"
    replace year_podes = 2011 if mi(year_podes)
}

count if mi(id_parent_2003)
di "  Total obs: " _N "  |  Unmatched sebelum reclink2: " r(N)

* Unique row ID — dibutuhkan oleh reclink2 merge di STEP 5
gen long _uid = _n

* Standardize nama: uppercase + trim, empty-safe
foreach v in desa kec region province {
    cap confirm variable `v'
    if !_rc {
        cap tostring `v', replace force
        replace `v' = "" if inlist(`v', ".", "nan", "NAN", "None", "none")
        replace `v' = strupper(strtrim(`v'))
    }
    else {
        gen str60 `v' = ""
    }
}

* =============================================================================
* STEP 2: PODES 2005 name enrichment dari Cassidy spine
* =============================================================================

di _newline "STEP 2: 2005 name enrichment dari spine_1998_2024.dta"

cap confirm file "3. temp/spine_1998_2024.dta"
if _rc == 0 {
    preserve
        use "3. temp/spine_1998_2024.dta", clear
        keep id2005 nm2005 nm2008_1
        drop if mi(id2005)
        gen id_raw_str = string(id2005, "%010.0f")
        gen nm_spine = strupper(strtrim(nm2005))
        replace nm_spine = strupper(strtrim(nm2008_1)) ///
            if (nm_spine == "" | mi(nm_spine)) & !mi(nm2008_1)
        drop if nm_spine == "" | mi(nm_spine)
        keep id_raw_str nm_spine
        duplicates drop id_raw_str, force
        tempfile spine_nm2005
        save `spine_nm2005'
        di "  Spine nm2005 loaded: " _N " entries"
    restore
    merge m:1 id_raw_str using `spine_nm2005', keepusing(nm_spine) nogen
    replace desa = nm_spine ///
        if year_podes == 2005 & mi(id_parent_2003) ///
        & (desa == "" | mi(desa)) & !mi(nm_spine)
    drop nm_spine
    count if year_podes == 2005 & mi(id_parent_2003) & desa != "" & !mi(desa)
    di "  2005 unmatched dengan nama setelah enrichment: " r(N)
}
else {
    di as text "  spine_1998_2024.dta tidak ada — skip 2005 enrichment."
}

* =============================================================================
* STEP 3: Build 2003 baseline names (anchor untuk reclink2)
* =============================================================================

di _newline "STEP 3: Build 2003 baseline names"

preserve
    keep if year_podes == 2003 & !mi(id_parent_2003)
    rename id_raw_str id_raw_str_2003
    keep id_raw_str_2003 desa kec region province
    drop if mi(id_raw_str_2003) | id_raw_str_2003 == ""
    drop if strlen(id_raw_str_2003) != 10
    drop if substr(id_raw_str_2003, 8, 3) == "000"
    duplicates drop id_raw_str_2003, force
    tempfile baseline2003_names
    save `baseline2003_names'
    di "  Baseline 2003 names: " _N " desa"
restore

* =============================================================================
* STEP 4: Reclink2 Tier 3–5 per wave
* =============================================================================

di _newline "STEP 4: Reclink2 Tier 3–5 per wave"

* Inisialisasi tempfile akumulasi semua match results (semua wave)
tempfile all_matches
preserve
    clear
    gen long   _uid          = .
    gen str10  id_parent_new = ""
    gen double score_new     = .
    gen int    tier_new      = .
    save `all_matches'
restore

* BUG 1 FIX: Simpan main data (sudah ter-enrich STEP 2) ke tempfile sebelum loop.
* Di setiap iterasi wave, reload dari sini agar main data tidak hilang.
* (Bug lama: `use \`unm_yr', clear` di dalam loop menimpa main data
*  → iterasi berikutnya hanya melihat subset wave sebelumnya → 0 unmatched → skip)
tempfile main_data_enriched
save `main_data_enriched'

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    * BUG 1 FIX: Reload main data di awal setiap iterasi wave
    use `main_data_enriched', clear

    count if year_podes == `yr' & mi(id_parent_2003)
    if r(N) == 0 {
        di "  Wave `yr': 0 unmatched — skip."
        continue
    }
    local n_unm = r(N)
    di _newline "  ── Wave `yr': `n_unm' unmatched ──"

    * Ekstrak unmatched obs untuk wave ini ke tempfile
    keep if year_podes == `yr' & mi(id_parent_2003)
    tempfile unm_`yr'
    save `unm_`yr''

    * -- TIER 3: desa + kec + region (>= 0.97) --
    use `unm_`yr'', clear
    keep if desa != "" & !mi(desa)
    local n_t3 = _N
    if `n_t3' > 0 {
        cap noi reclink2 desa kec region ///
            using `baseline2003_names', ///
            idmaster(_uid) idusing(id_raw_str_2003) ///
            minscore(0.97) gen(score_t3)
        if _rc == 0 & _N > 0 {
            keep if score_t3 >= 0.97
            bysort _uid (score_t3): keep if _n == _N
            cap rename Uid_raw_str_2003 id_parent_new
            if _rc cap rename id_raw_str_2003 id_parent_new
            gen int tier_new = 3
            rename score_t3 score_new
            keep _uid id_parent_new score_new tier_new
            drop if mi(id_parent_new)
            local n_t3_match = _N
            di "    Tier 3 wave `yr': `n_t3_match' matches"
            append using `all_matches'
            save `all_matches', replace
        }
        else {
            di as text "    Tier 3 wave `yr': 0 matches"
        }
    }
    else {
        di as text "    Tier 3 wave `yr': obs tanpa nama — skip"
    }

    * Update unmatched list setelah Tier 3
    use `unm_`yr'', clear
    merge 1:1 _uid using `all_matches', keepusing(id_parent_new) keep(1 3) nogen
    drop if !mi(id_parent_new)
    drop id_parent_new
    count
    if r(N) == 0 {
        di "    Wave `yr': semua matched setelah Tier 3"
        continue
    }
    save `unm_`yr'', replace

    * -- TIER 4: desa + region (>= 0.95) --
    keep if desa != "" & !mi(desa)
    local n_t4 = _N
    if `n_t4' > 0 {
        cap noi reclink2 desa region ///
            using `baseline2003_names', ///
            idmaster(_uid) idusing(id_raw_str_2003) ///
            minscore(0.95) gen(score_t4)
        if _rc == 0 & _N > 0 {
            keep if score_t4 >= 0.95
            bysort _uid (score_t4): keep if _n == _N
            cap rename Uid_raw_str_2003 id_parent_new
            if _rc cap rename id_raw_str_2003 id_parent_new
            gen int tier_new = 4
            rename score_t4 score_new
            keep _uid id_parent_new score_new tier_new
            drop if mi(id_parent_new)
            local n_t4_match = _N
            di "    Tier 4 wave `yr': `n_t4_match' matches"
            append using `all_matches'
            save `all_matches', replace
        }
        else {
            di as text "    Tier 4 wave `yr': 0 matches"
        }
    }
    else {
        di as text "    Tier 4 wave `yr': obs tanpa nama — skip"
    }

    * Update unmatched list setelah Tier 4
    use `unm_`yr'', clear
    merge 1:1 _uid using `all_matches', keepusing(id_parent_new) keep(1 3) nogen
    drop if !mi(id_parent_new)
    drop id_parent_new
    count
    if r(N) == 0 {
        di "    Wave `yr': semua matched setelah Tier 4"
        continue
    }
    save `unm_`yr'', replace

    * -- TIER 5: desa saja, filter post-match pada kabupaten (>= 0.92) --
    keep if desa != "" & !mi(desa)
    local n_t5 = _N
    if `n_t5' > 0 {
        cap noi reclink2 desa ///
            using `baseline2003_names', ///
            idmaster(_uid) idusing(id_raw_str_2003) ///
            minscore(0.92) gen(score_t5)
        if _rc == 0 & _N > 0 {
            keep if score_t5 >= 0.92
            bysort _uid (score_t5): keep if _n == _N
            cap rename Uid_raw_str_2003 id_parent_new
            if _rc cap rename id_raw_str_2003 id_parent_new
            * Post-filter: kabupaten (4-digit) harus sama antara master dan using
            * Ini cegah false positive untuk nama desa yang umum (SUKA MAJU dll)
            gen kab_master = substr(id_raw_str, 1, 4)
            gen kab_using  = substr(id_parent_new, 1, 4)
            keep if kab_master == kab_using
            drop kab_master kab_using
            gen int tier_new = 5
            rename score_t5 score_new
            keep _uid id_parent_new score_new tier_new
            drop if mi(id_parent_new)
            local n_t5_match = _N
            di "    Tier 5 wave `yr': `n_t5_match' matches (kab-filtered)"
            append using `all_matches'
            save `all_matches', replace
        }
        else {
            di as text "    Tier 5 wave `yr': 0 matches"
        }
    }
    else {
        di as text "    Tier 5 wave `yr': obs tanpa nama — skip"
    }

    use `unm_`yr'', clear
    merge 1:1 _uid using `all_matches', keepusing(id_parent_new) keep(1 3) nogen
    drop if !mi(id_parent_new)
    drop id_parent_new
    count
    di "    Wave `yr' setelah Tier 5: " r(N) " masih unmatched"
}

* =============================================================================
* STEP 5: Merge reclink2 results back ke main data
* =============================================================================

di _newline "STEP 5: Merge reclink2 results ke main data"

* Dedup: jika satu _uid dapat lebih dari satu match (dari berbagai tier),
* keep tier terendah (Tier 3 > Tier 4 > Tier 5) dan score tertinggi
use `all_matches', clear
drop if mi(_uid) | mi(id_parent_new)
gsort _uid tier_new -score_new
bysort _uid: keep if _n == 1
di "  Total reclink2 matches unik: " _N
tab tier_new

tempfile reclink_final
save `reclink_final'

* Reload main data yang sudah di-enrich (STEP 2 name enrichment ter-preserve)
* Note: _uid sudah ada di main_data_enriched (di-generate di STEP 1)
use `main_data_enriched', clear

* BUG 2 FIX: tambah keep(1 3) untuk mencegah using-only obs masuk ke main data
* (Bug lama: tanpa keep(1 3), _uid dari reclink_final yang tidak ada di master
*  ditambahkan sebagai baris baru dengan year_podes = . → data corruption)
merge 1:1 _uid using `reclink_final', keepusing(id_parent_new score_new tier_new) keep(1 3) nogen

* Apply: isi id_parent_2003 yang masih kosong
count if mi(id_parent_2003) & !mi(id_parent_new)
di "  Obs baru ter-match via reclink2: " r(N)
replace id_parent_2003 = id_parent_new if mi(id_parent_2003) & !mi(id_parent_new)

cap drop id_parent_new score_new tier_new _uid

* =============================================================================
* STEP 6: Tier 6 — Export sisa unmatched per wave ke Excel
* =============================================================================

di _newline "STEP 6: Export unmatched (Tier 6) ke Excel"

* Standardize names for export
foreach v in desa kec region province {
    cap confirm variable `v'
    if !_rc {
        cap tostring `v', replace force
        replace `v' = "" if inlist(`v',".","nan","NAN")
        replace `v' = strupper(strtrim(`v'))
        * Proxy jika masih kosong
        if "`v'" == "desa"     replace `v' = "DESA_" + id_raw_str ///
            if (`v' == "" | mi(`v'))
        if "`v'" == "kec"      replace `v' = "KEC_"  + substr(id_raw_str,1,7) ///
            if (`v' == "" | mi(`v'))
        if "`v'" == "region"   replace `v' = "KAB_"  + substr(id_raw_str,1,4) ///
            if (`v' == "" | mi(`v'))
        if "`v'" == "province" replace `v' = "PROV_" + substr(id_raw_str,1,2) ///
            if (`v' == "" | mi(`v'))
    }
}

cap mkdir "2. log"
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr' & mi(id_parent_2003)
    local n_t6 = r(N)
    if `n_t6' > 0 {
        preserve
            keep if year_podes == `yr' & mi(id_parent_2003)
            keep id_raw_str year_podes desa kec region province
            cap keep id_raw_str year_podes desa kec region province prov_id region_id kec_id
            export excel using "2. log/unmatched_tier6_wave`yr'.xlsx", ///
                firstrow(variables) replace
        restore
        di as error "  Tier 6 Wave `yr': `n_t6' desa → 2. log/unmatched_tier6_wave`yr'.xlsx"
    }
    else {
        di "  Wave `yr': 0 unmatched — tidak ada Tier 6 export."
    }
}

* =============================================================================
* STEP 7: Match Rate Summary (updated)
* =============================================================================

di _newline "STEP 7: Match Rate Summary post-reclink2"

preserve
    gen byte _m = !mi(id_parent_2003)
    collapse (count) total_ids = _m (sum) matched = _m, by(year_podes)
    gen long  unmatched = total_ids - matched
    gen float match_pct = matched / total_ids * 100

    * Total row
    local N = _N + 1
    set obs `N'
    egen long tot_ids = total(total_ids)
    egen long tot_mat = total(matched)
    replace year_podes = 0             in `N'
    replace total_ids  = tot_ids[1]   in `N'
    replace matched    = tot_mat[1]   in `N'
    replace unmatched  = total_ids[`N'] - matched[`N'] in `N'
    replace match_pct  = matched[`N'] / total_ids[`N'] * 100 in `N'
    drop tot_ids tot_mat

    tostring year_podes, gen(wave)
    replace wave = "TOTAL" if year_podes == 0
    drop year_podes

    la var wave      "PODES wave year"
    la var total_ids "Total obs"
    la var matched   "Matched (id_parent_2003 non-missing)"
    la var unmatched "Unmatched after reclink2"
    la var match_pct "Match rate (%)"

    cap mkdir "5. output"
    cap mkdir "5. output/tables"
    save        "5. output/tables/matchrate_stage1.dta", replace
    export delimited "5. output/tables/matchrate_stage1.csv", replace

    di ""
    di "================================================================"
    di "MATCH RATE SUMMARY — Post-reclink2 (Tier 1–5)"
    di "================================================================"
    format match_pct %6.2f
    format total_ids matched unmatched %10.0fc
    list wave total_ids matched unmatched match_pct, noobs sep(8) abbrev(12)
    di "================================================================"
    di "File: 5. output/tables/matchrate_stage1.csv"
    di "================================================================"
restore

* =============================================================================
* STEP 8: Save updated podes_full_preaggregate.dta
* =============================================================================

di _newline "STEP 8: Save updated podes_full_preaggregate.dta"

compress
save "3. temp/podes_full_preaggregate.dta", replace

di ""
di "================================================================"
di "run_reclink_stage1.do SELESAI: $S_DATE $S_TIME"
di "================================================================"

log close _reclink
