version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

* =============================================================================
* check_anomali_2011.do
* Tujuan: Cek 37 anomali wave 2011 —
*   Crosswalk punya mapping id_raw_str → id_parent_2003 = P (ghost),
*   id_raw_str itu ADA di podes_full wave 2011,
*   TAPI id_parent_2003 di podes_full untuk id_raw_str itu BUKAN P.
*   → Artinya anak ada, tapi ter-link ke parent yang SALAH di podes_full.
* =============================================================================

di "================================================================"
di "CEK 37 ANOMALI WAVE 2011"
di "================================================================"

* ── Buat list ghost parents wave 2011 ────────────────────────────────────────
use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)
bysort id_parent_2003 year_podes: keep if _n == 1
keep id_parent_2003 year_podes
gen present = 1
reshape wide present, i(id_parent_2003) j(year_podes)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    cap replace present`yr' = 0 if mi(present`yr')
}
keep if present2003 == 1 & present2011 == 0
keep id_parent_2003
* Simpan nama asli untuk merge key — tidak di-rename di sini
tempfile ghosts_2011
save `ghosts_2011'
di "Ghost parents wave 2011: " _N

* ── Crosswalk entries untuk ghost parents di wave 2011 ───────────────────────
use "3. temp/crosswalk_all_waves_to_2003.dta", clear
keep if year_podes == 2011
* Merge dulu pakai nama asli id_parent_2003 sebagai key
merge m:1 id_parent_2003 using `ghosts_2011', keep(3) nogen
rename id_parent_2003 parent_in_xwalk
keep id_raw_str year_podes parent_in_xwalk
* → Crosswalk entries: id_raw_str yang menurut crosswalk → ghost_parent
tempfile xwalk_ghosts
save `xwalk_ghosts'
di "Crosswalk entries untuk ghost parents di wave 2011: " _N

* ── Cek: id_raw_str ini ada di podes_full, dengan parent apa? ────────────────
use "3. temp/podes_full_preaggregate.dta", clear
keep if year_podes == 2011
keep id_raw_str year_podes id_parent_2003 desa kec region province
duplicates drop id_raw_str, force
rename id_parent_2003 parent_in_podes
gen byte in_podes = 1
tempfile podes_2011
save `podes_2011'

* Merge crosswalk entries dengan podes_full
use `xwalk_ghosts', clear
merge m:1 id_raw_str using `podes_2011', keepusing(parent_in_podes in_podes desa kec region province) keep(1 3) nogen

* Anomali = ada di podes tapi parent di podes BERBEDA dari crosswalk
count if in_podes == 1
di "Yang ada di podes_full: " r(N)
count if in_podes == 1 & parent_in_podes != parent_in_xwalk
di "Yang ada di podes tapi parent BERBEDA (anomali): " r(N)
count if in_podes == 1 & parent_in_podes == parent_in_xwalk
di "Yang ada di podes dan parent SAMA (seharusnya tidak ghost): " r(N)

* ── Export anomali ───────────────────────────────────────────────────────────
di _newline "--- DETAIL ANOMALI ---"

keep if in_podes == 1 & parent_in_podes != parent_in_xwalk

* Ambil nama parent di crosswalk (dari wave 2003)
preserve
    use "3. temp/podes_full_preaggregate.dta", clear
    keep if year_podes == 2003 & !mi(id_parent_2003)
    keep id_parent_2003 desa kec region
    rename id_parent_2003 parent_in_xwalk
    rename desa   desa_xwalk_parent
    rename kec    kec_xwalk_parent
    rename region region_xwalk_parent
    duplicates drop parent_in_xwalk, force
    tempfile names_xwalk
    save `names_xwalk'
restore

merge m:1 parent_in_xwalk using `names_xwalk', nogen

* Ambil nama parent di podes (dari wave 2003)
preserve
    use "3. temp/podes_full_preaggregate.dta", clear
    keep if year_podes == 2003 & !mi(id_parent_2003)
    keep id_parent_2003 desa kec region
    rename id_parent_2003 parent_in_podes
    rename desa   desa_podes_parent
    rename kec    kec_podes_parent
    rename region region_podes_parent
    duplicates drop parent_in_podes, force
    tempfile names_podes
    save `names_podes'
restore

merge m:1 parent_in_podes using `names_podes', nogen

di _newline "Kolom kunci:"
di "  id_raw_str       = ID desa di wave 2011"
di "  desa/kec/region  = nama dari wave 2011"
di "  parent_in_xwalk  = parent menurut crosswalk BPS"
di "  parent_in_podes  = parent yang ter-link di podes_full (salah?)"
di ""

* Sort dan list
gsort region kec desa
list id_raw_str desa kec region ///
     parent_in_xwalk desa_xwalk_parent ///
     parent_in_podes desa_podes_parent, ///
     noobs sep(0) abbrev(16)

* Export ke Excel
keep id_raw_str year_podes desa kec region province ///
     parent_in_xwalk desa_xwalk_parent kec_xwalk_parent region_xwalk_parent ///
     parent_in_podes desa_podes_parent kec_podes_parent region_podes_parent

label var id_raw_str           "ID raw wave 2011"
label var desa                 "Nama desa (wave 2011)"
label var kec                  "Kecamatan (wave 2011)"
label var region               "Kabupaten (wave 2011)"
label var parent_in_xwalk      "Parent menurut crosswalk BPS"
label var desa_xwalk_parent    "Nama desa parent (crosswalk)"
label var kec_xwalk_parent     "Kecamatan parent (crosswalk)"
label var region_xwalk_parent  "Kabupaten parent (crosswalk)"
label var parent_in_podes      "Parent di podes_full sekarang"
label var desa_podes_parent    "Nama desa parent (podes_full)"
label var kec_podes_parent     "Kecamatan parent (podes_full)"
label var region_podes_parent  "Kabupaten parent (podes_full)"

export excel using "2. log/anomali_wave2011.xlsx", firstrow(varlabels) replace
di _newline "→ Saved: 2. log/anomali_wave2011.xlsx"

di _newline "================================================================"
di "SELESAI"
di "================================================================"
