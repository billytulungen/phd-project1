version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

* =============================================================================
* export_untracked_desa.do
* Tujuan: Buat daftar lengkap desa yang TIDAK BISA di-tracking ke panel balanced
*
* Ada dua jenis:
*   Tipe 1 — "Orphan obs": obs di wave X yang tidak bisa di-trace ke 2003
*             (id_parent_2003 missing = 2,005 obs, sudah di unmatched_tier6)
*   Tipe 2 — "Ghost parents": desa 2003 yang hilang di ≥1 wave dan tidak bisa
*             dibalanced (n_waves < 8)
*
* Output:
*   2. log/untracked_tipe1_orphan.xlsx   — 2,005 obs tanpa parent 2003
*   2. log/untracked_tipe2_ghost.xlsx    — desa 2003 yang tidak balanced
*   2. log/untracked_combined.xlsx       — gabungan ringkasan
* =============================================================================

di "================================================================"
di "DAFTAR DESA TIDAK BISA DI-TRACKING"
di "================================================================"

use "3. temp/podes_full_preaggregate.dta", clear

* ── TIPE 1: Orphan obs (tidak bisa di-trace ke 2003) ─────────────────────────
di _newline "=== TIPE 1: Orphan obs (id_parent_2003 missing) ==="

preserve
    keep if mi(id_parent_2003)
    di "Total orphan obs: " _N
    tab year_podes

    * Standardize nama untuk export
    foreach v in desa kec region province {
        cap tostring `v', replace force
        replace `v' = "" if inlist(`v', ".", "nan", "NAN")
        replace `v' = strupper(strtrim(`v'))
        if "`v'" == "desa"    replace `v' = "DESA_"  + id_raw_str if mi(`v') | `v'==""
        if "`v'" == "kec"     replace `v' = "KEC_"   + substr(id_raw_str,1,7) if mi(`v') | `v'==""
        if "`v'" == "region"  replace `v' = "KAB_"   + substr(id_raw_str,1,4) if mi(`v') | `v'==""
        if "`v'" == "province" replace `v' = "PROV_" + substr(id_raw_str,1,2) if mi(`v') | `v'==""
    }

    gen kode_prov = substr(id_raw_str, 1, 2)
    gen kode_kab  = substr(id_raw_str, 1, 4)
    gen kode_kec  = substr(id_raw_str, 1, 7)

    keep id_raw_str year_podes desa kec region province kode_prov kode_kab kode_kec
    sort year_podes kode_kab desa

    label var id_raw_str  "ID raw (BPS, wave tersebut)"
    label var year_podes  "Wave PODES"
    label var desa        "Nama desa"
    label var kec         "Kecamatan"
    label var region      "Kabupaten"
    label var province    "Provinsi"
    label var kode_prov   "Kode provinsi (2 digit)"
    label var kode_kab    "Kode kabupaten (4 digit)"
    label var kode_kec    "Kode kecamatan (7 digit)"

    export excel using "2. log/untracked_tipe1_orphan.xlsx", ///
        firstrow(varlabels) replace
    di "→ Saved: 2. log/untracked_tipe1_orphan.xlsx"
restore

* ── TIPE 2: Ghost parents (desa 2003 tidak muncul di semua wave) ─────────────
di _newline "=== TIPE 2: Ghost parents (tidak balanced) ==="

* Ambil nama 2003
preserve
    keep if year_podes == 2003 & !mi(id_parent_2003)
    keep id_parent_2003 desa kec region province
    rename desa     desa_2003
    rename kec      kec_2003
    rename region   region_2003
    rename province province_2003
    duplicates drop id_parent_2003, force
    tempfile names_2003
    save `names_2003'
restore

* Buat wide presence matrix
keep if !mi(id_parent_2003)
bysort id_parent_2003 year_podes: keep if _n == 1
keep id_parent_2003 year_podes
gen present = 1
reshape wide present, i(id_parent_2003) j(year_podes)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    cap replace present`yr' = 0 if mi(present`yr')
}
egen n_waves = rowtotal(present2003 present2005 present2008 present2011 ///
                         present2014 present2018 present2021 present2024)

* Merge nama 2003
merge m:1 id_parent_2003 using `names_2003', nogen

* Hitung berapa wave absen
gen n_missing = 8 - n_waves

* Buat kolom: di wave mana dia absen (string)
gen str80 absen_di = ""
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    replace absen_di = absen_di + "`yr' " if present`yr' == 0
}
replace absen_di = strtrim(absen_di)

* Kategori
gen str30 kategori = ""
replace kategori = "Hanya ada di 2003"         if n_waves == 1 & present2003 == 1
replace kategori = "Tidak ada di 2003 (baru)"  if present2003 == 0
replace kategori = "Hampir balanced (7 wave)"  if n_waves == 7
replace kategori = "Banyak wave hilang (1-6)"  if n_waves >= 1 & n_waves <= 6 & mi(kategori)

di "Total id_parent_2003 unik: " _N
tab n_waves
di ""
tab kategori, miss

* Export semua yang tidak balanced
preserve
    keep if n_waves < 8
    gsort -n_waves id_parent_2003
    keep id_parent_2003 desa_2003 kec_2003 region_2003 province_2003 ///
         n_waves n_missing absen_di kategori ///
         present2003 present2005 present2008 present2011 ///
         present2014 present2018 present2021 present2024

    label var id_parent_2003 "ID desa 2003 (parent)"
    label var desa_2003      "Nama desa (wave 2003)"
    label var kec_2003       "Kecamatan (wave 2003)"
    label var region_2003    "Kabupaten (wave 2003)"
    label var province_2003  "Provinsi (wave 2003)"
    label var n_waves        "Jumlah wave hadir (maks 8)"
    label var n_missing      "Jumlah wave absen"
    label var absen_di       "Absen di wave tahun (spasi-separated)"
    label var kategori       "Kategori"

    di "Total ghost parents (tidak balanced): " _N
    export excel using "2. log/untracked_tipe2_ghost.xlsx", ///
        firstrow(varlabels) replace
    di "→ Saved: 2. log/untracked_tipe2_ghost.xlsx"
restore

* ── Ringkasan combined ────────────────────────────────────────────────────────
di _newline "================================================================"
di "RINGKASAN AKHIR"
di "================================================================"

count if n_waves == 8
di "Balanced panel (ada di semua 8 wave):      " %7.0fc r(N) " desa"
count if n_waves == 7
di "Hampir balanced (7 wave):                  " %7.0fc r(N) " desa"
count if n_waves < 8
di "Tidak balanced total (< 8 wave):           " %7.0fc r(N) " desa"
count if n_waves < 8 & present2003 == 1
di "  → Ada di 2003 tapi hilang di wave lain:  " %7.0fc r(N) " desa"
count if present2003 == 0
di "  → Tidak ada di 2003 (desa baru):         " %7.0fc r(N) " desa"

di _newline "Orphan obs (tidak bisa di-trace ke 2003):  " %7.0fc 2005 " obs"
di ""
di "File output:"
di "  2. log/untracked_tipe1_orphan.xlsx  — obs tanpa parent 2003"
di "  2. log/untracked_tipe2_ghost.xlsx   — desa 2003 tidak balanced"
di "================================================================"
