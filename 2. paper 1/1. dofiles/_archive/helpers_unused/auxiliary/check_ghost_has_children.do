version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

* =============================================================================
* check_ghost_has_children.do
*
* Pertanyaan: Untuk ghost parent (ada di 2003, tidak muncul di wave X dalam
* podes_full), apakah anak-desanya ADA di raw podes_full wave X tapi
* crosswalk-nya belum ter-link ke parent itu?
*
* Logika:
*   podes_full sudah berisi SEMUA obs raw + id_parent_2003 (hasil crosswalk).
*   Kalau parent P "absen" di wave X dalam podes_full, ada 3 kemungkinan:
*
*   [A] Tidak ada satu pun id_raw_str di wave X yang punya id_parent_2003 = P
*       → Crosswalk tidak tahu anak-nya. Bisa:
*          (a) Memang tidak di-survey (dissolved)
*          (b) Anak ada tapi belum di-crosswalk → ini yang berbahaya
*
*   [B] Ada id_raw_str di wave X dengan id_parent_2003 = P
*       → Anak sudah ter-crosswalk → parent TIDAK seharusnya ghost
*       → Ini harusnya tidak terjadi (kontradiksi) → flag sebagai anomali
*
* Cek tambahan: di crosswalk_all_waves_to_2003, apakah ada entry
*   id_parent_2003 = P untuk wave X? Jika ya tapi tidak di podes_full →
*   artinya crosswalk punya mapping tapi raw PODES tidak punya desa itu
*   (surveyed di crosswalk source tapi tidak di PODES → dissolved sebelum survey)
* =============================================================================

di "================================================================"
di "CEK GHOST PARENTS: APAKAH ANAK ADA DI PODES TAPI BELUM TER-LINK?"
di "================================================================"

* ── Step 1: Buat presence matrix dari podes_full ─────────────────────────────
use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)

* 1 obs per parent × wave
bysort id_parent_2003 year_podes: keep if _n == 1
keep id_parent_2003 year_podes
gen present = 1
reshape wide present, i(id_parent_2003) j(year_podes)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    cap replace present`yr' = 0 if mi(present`yr')
}
keep if present2003 == 1   // hanya parent yang ada di 2003
tempfile presence
save `presence'

di "Parents baseline 2003: " _N

* ── Step 2: Load crosswalk — semua entries ───────────────────────────────────
use "3. temp/crosswalk_all_waves_to_2003.dta", clear
keep id_raw_str year_podes id_parent_2003
drop if mi(id_parent_2003)
tempfile xwalk_full
save `xwalk_full'

* ── Step 3: Load podes_full — id_raw_str yang ADA di data ───────────────────
use "3. temp/podes_full_preaggregate.dta", clear
keep id_raw_str year_podes
* Deduplikasi — hanya butuh flag apakah id_raw_str×wave ada di podes
duplicates drop id_raw_str year_podes, force
gen byte in_podes = 1
tempfile podes_raw
save `podes_raw'

* ── Step 4: Per wave — cek ghost parents ─────────────────────────────────────
di _newline "HASIL PER WAVE:"
di "─────────────────────────────────────────────────────────────────────────"

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    * Ghost parents: ada di 2003, tidak di wave `yr' dalam podes_full
    use `presence', clear
    keep if present`yr' == 0
    keep id_parent_2003
    local n_ghost = _N
    tempfile ghosts
    save `ghosts'

    * Dari crosswalk: ambil semua entries untuk wave `yr'
    use `xwalk_full', clear
    keep if year_podes == `yr'
    * Merge: apakah ada entry di crosswalk untuk ghost parents ini?
    merge m:1 id_parent_2003 using `ghosts', keep(3) nogen
    * → Tersisa: crosswalk entries wave `yr' yang parent-nya adalah ghost

    local n_xwalk_for_ghost = _N

    if `n_xwalk_for_ghost' > 0 {
        * Dari crosswalk entries ini, apakah id_raw_str-nya ada di podes_full?
        merge m:1 id_raw_str year_podes using `podes_raw', ///
            keepusing(in_podes) keep(1 3) nogen
        * (podes_raw sudah deduplikasi jadi 1:1 merge aman)
        replace in_podes = 0 if mi(in_podes)

        count if in_podes == 1
        local n_in_podes = r(N)   // raw obs yang ada di podes + crosswalk → sudah ter-link
        count if in_podes == 0
        local n_not_in_podes = r(N)  // crosswalk punya mapping tapi raw obs tidak di podes

        * Berapa UNIQUE ghost parents yang anaknya ada di podes?
        preserve
            keep if in_podes == 1
            bysort id_parent_2003: keep if _n == 1
            local n_ghost_child_in_podes = _N
        restore
        preserve
            keep if in_podes == 0
            bysort id_parent_2003: keep if _n == 1
            local n_ghost_xwalk_only = _N
        restore
    }
    else {
        local n_in_podes = 0
        local n_not_in_podes = 0
        local n_ghost_child_in_podes = 0
        local n_ghost_xwalk_only = 0
    }

    local n_no_xwalk = `n_ghost' - `n_ghost_child_in_podes' - `n_ghost_xwalk_only'

    di _newline "WAVE `yr'  (ghost parents = `n_ghost')"
    di "  [A] Tidak ada di crosswalk wave `yr':        " %6.0fc `n_no_xwalk'
    di "      → crosswalk gap / dissolved sebelum wave"
    di "  [B] Ada di crosswalk, anak di podes (anomali):" %6.0fc `n_ghost_child_in_podes'
    di "      → seharusnya tidak ghost — perlu dicek!"
    di "  [C] Ada di crosswalk, anak TIDAK di podes:   " %6.0fc `n_ghost_xwalk_only'
    di "      → dissolved sebelum survey / tidak ter-cakup PODES"
}

di _newline "================================================================"
di "KESIMPULAN:"
di "  [A] = crosswalk tidak cover → perlu manual rescue atau memang dissolved"
di "  [B] = anomali crosswalk → harus debug (seharusnya 0)"
di "  [C] = crosswalk ada tapi tidak di-survey → dissolved/excluded dari PODES"
di "================================================================"
