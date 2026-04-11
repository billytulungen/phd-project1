version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)

* ── 1. Buat dataset: 1 obs per parent×wave (collapse pemekaran) ──────────────
bysort id_parent_2003 year_podes: keep if _n == 1
bysort id_parent_2003: gen n_waves = _N

* ── 2. Identifikasi parent yang TIDAK balanced (< 8 wave) ────────────────────
* List semua 8 waves yang harus ada
levelsof year_podes, local(all_waves)
di "Waves dalam data: `all_waves'"

* Reshape ke wide: satu row per parent, kolom = tiap wave (1=hadir, 0=tidak)
preserve
    keep id_parent_2003 year_podes n_waves
    gen present = 1
    reshape wide present, i(id_parent_2003) j(year_podes)
    foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
        cap replace present`yr' = 0 if mi(present`yr')
    }

    * Hitung n_waves dari wide (cross-check)
    egen n_waves_check = rowtotal(present2003 present2005 present2008 ///
                                  present2011 present2014 present2018 ///
                                  present2021 present2024)

    di _newline "--- PARENT YANG TIDAK BALANCED: MISSING DI WAVE MANA? ---"
    di "(hanya parent dengan n_waves < 8)"

    * Per wave: berapa parent yang hilang di wave itu (tapi ada di wave lain)
    foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
        count if present`yr' == 0 & n_waves_check < 8
        di "  Missing di wave `yr': " %7.0fc r(N) " parents"
    }

    di _newline "--- BREAKDOWN: PARENTS YANG ADA DI 2003 TAPI HILANG DI WAVE LAIN ---"
    count if present2003 == 1 & n_waves_check < 8
    di "  Ada di 2003 tapi tidak balanced: " %7.0fc r(N)
    foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
        count if present2003 == 1 & present`yr' == 0
        di "    → Ada di 2003, tidak ada di `yr': " %7.0fc r(N)
    }

    di _newline "--- BREAKDOWN: PARENTS YANG TIDAK ADA DI 2003 ---"
    count if present2003 == 0
    di "  Tidak ada di wave 2003: " %7.0fc r(N) " (desa baru post-2003)"
    count if present2003 == 0 & n_waves_check == 7
    di "    → Ada di 7 wave lain (muncul ab 2005+): " %7.0fc r(N)
    count if present2003 == 0 & n_waves_check >= 6
    di "    → Ada di >= 6 wave lain: " %7.0fc r(N)

    * Simpan untuk cross-check dengan unmatched
    tempfile parent_wave_wide
    save `parent_wave_wide'
restore

* ── 3. Cross-check: apakah unmatched (2005 obs) bisa mengisi slot kosong? ────
di _newline "--- ANALISIS UNMATCHED: APAKAH BISA MENGISI SLOT KOSONG? ---"

* Ambil unmatched obs
preserve
    keep if mi(id_parent_2003)
    di "Total unmatched: " _N
    tab year_podes
    * Kabupaten dari unmatched (4 digit pertama id_raw_str)
    gen kab_unm = substr(id_raw_str, 1, 4)
    * Per wave: berapa unmatched per kabupaten
    di _newline "Unmatched per wave (distribusi):"
    tab year_podes
restore

* ── 4. Parents yang ada di 2003, hilang di beberapa wave, dan ada unmatched
*       di kabupaten yang sama di wave yang hilang → kandidat fix crosswalk ───
di _newline "--- POTENSI PERBAIKAN CROSSWALK ---"

* Parents dari 2003 yang hilang di wave tertentu
use "3. temp/podes_full_preaggregate.dta", clear

* Buat flag: parent ada di wave 2003?
preserve
    keep if year_podes == 2003 & !mi(id_parent_2003)
    keep id_parent_2003
    duplicates drop
    gen in_2003 = 1
    tempfile parents_2003
    save `parents_2003'
restore

* Untuk setiap wave, cek: parent dari 2003 yang tidak muncul di wave itu
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    * Parents yang ada di wave yr (via crosswalk)
    preserve
        keep if year_podes == `yr' & !mi(id_parent_2003)
        keep id_parent_2003
        duplicates drop
        gen in_`yr' = 1
        tempfile parents_`yr'
        save `parents_`yr''
    restore
}

* Merge semua ke parents_2003
use `parents_2003', clear
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    merge 1:1 id_parent_2003 using `parents_`yr'', nogen
    replace in_`yr' = 0 if mi(in_`yr')
}
replace in_2003 = 1

* Hitung berapa yang balanced dari parents_2003
gen n_waves_from2003 = in_2003 + in_2005 + in_2008 + in_2011 + ///
                       in_2014 + in_2018 + in_2021 + in_2024

di "Total parents yang ada di 2003: " _N
count if n_waves_from2003 == 8
di "  → Balanced (ada di semua 8 wave): " r(N)
count if n_waves_from2003 == 7
di "  → Ada di 7 wave: " r(N)
count if n_waves_from2003 < 8
di "  → Tidak balanced (< 8 wave): " r(N)

di _newline "Di wave mana parents_2003 sering hilang?"
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    count if in_`yr' == 0
    di "  Missing di `yr': " %7.0fc r(N) " parents (dari 2003 baseline)"
}

di _newline "================================================================"
di "SELESAI"
di "================================================================"
