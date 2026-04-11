version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

* =============================================================================
* export_ghost_parents.do
* Tujuan: Export "ghost parents" = desa yang ada di baseline 2003 tapi TIDAK
*         muncul di wave tertentu, padahal seharusnya ada.
*
* Output per wave: 2. log/ghost_parents_wave<yr>.xlsx
*   Kolom: id_parent_2003, desa_2003, kec_2003, region_2003, province_2003,
*           + semua wave yang dia hadir / absen (untuk konteks)
*
* Gunaan: manual cross-reference dengan raw PODES wave itu untuk cek apakah
*         desa tsb sebetulnya ada tapi ID-nya berubah (belum ter-crosswalk).
* =============================================================================

di "================================================================"
di "EXPORT GHOST PARENTS PER WAVE"
di "================================================================"

* ── Langkah 1: Ambil nama/lokasi baseline 2003 ──────────────────────────────
use "3. temp/podes_full_preaggregate.dta", clear

* Simpan info nama dari wave 2003 sebagai referensi
preserve
    keep if year_podes == 2003 & !mi(id_parent_2003)
    keep id_parent_2003 desa kec region province
    rename desa    desa_2003
    rename kec     kec_2003
    rename region  region_2003
    rename province province_2003
    duplicates drop id_parent_2003, force
    tempfile names_2003
    save `names_2003'
    di "Baseline 2003: " _N " desa dengan nama"
restore

* ── Langkah 2: Untuk setiap wave, cari mana parents 2003 yang absen ──────────

* Buat wide flag: satu baris per parent
keep if !mi(id_parent_2003)
bysort id_parent_2003 year_podes: keep if _n == 1
keep id_parent_2003 year_podes

gen present = 1
reshape wide present, i(id_parent_2003) j(year_podes)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    cap replace present`yr' = 0 if mi(present`yr')
    label var present`yr' "Ada di wave `yr'"
}
egen n_waves_total = rowtotal(present2003 present2005 present2008 present2011 ///
                               present2014 present2018 present2021 present2024)

* Gabung nama 2003
merge m:1 id_parent_2003 using `names_2003', nogen

* ── Langkah 3: Export per wave — hanya parents yang absen di wave itu ────────
cap mkdir "2. log"

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    count if present`yr' == 0 & present2003 == 1
    local n_ghost = r(N)
    di _newline "Wave `yr': `n_ghost' ghost parents (ada di 2003, absen di `yr')"

    if `n_ghost' > 0 {
        preserve
            keep if present`yr' == 0 & present2003 == 1
            keep id_parent_2003 desa_2003 kec_2003 region_2003 province_2003 ///
                 n_waves_total ///
                 present2003 present2005 present2008 present2011 ///
                 present2014 present2018 present2021 present2024

            * Sort: yang paling banyak muncul di wave lain dulu (lebih mungkin ada)
            gsort -n_waves_total desa_2003

            * Label informatif
            label var id_parent_2003  "ID desa 2003 (parent)"
            label var desa_2003       "Nama desa (dari wave 2003)"
            label var kec_2003        "Kecamatan (dari wave 2003)"
            label var region_2003     "Kabupaten (dari wave 2003)"
            label var province_2003   "Provinsi (dari wave 2003)"
            label var n_waves_total   "Total wave yang hadir (maks 8)"

            export excel using "2. log/ghost_parents_wave`yr'.xlsx", ///
                firstrow(varlabels) replace

            di as error "  → Saved: 2. log/ghost_parents_wave`yr'.xlsx"
        restore
    }
}

* ── Langkah 4: Summary ───────────────────────────────────────────────────────
di _newline "================================================================"
di "SUMMARY GHOST PARENTS"
di "================================================================"
di "Ghost = ada di 2003, absen di wave tersebut"
di ""
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    count if present`yr' == 0 & present2003 == 1
    local n  = r(N)
    * Berapa yang hadir di semua wave KECUALI yr itu (paling suspicious)
    * i.e. n_waves_total == 7 dan absen di yr
    count if present`yr' == 0 & present2003 == 1 & n_waves_total == 7
    local n7 = r(N)
    di "Wave `yr':  ghost = `n'  (di antaranya `n7' hadir di 7 wave lain = paling perlu dicek)"
}

di _newline "File: 2. log/ghost_parents_wave*.xlsx"
di "Kolom kunci untuk manual review:"
di "  id_parent_2003  → cari di raw PODES wave itu by nama + kecamatan + kabupaten"
di "  n_waves_total   → tinggi = kemungkinan besar memang ada tapi ID berubah"
di "================================================================"
