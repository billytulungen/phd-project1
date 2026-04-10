********************************************************************************
* build_manual_review.do
* Membangun daftar unmatched villages untuk manual inspection
*
* TUJUAN:
*   Menghasilkan file Excel dengan semua village yang GAGAL di-match ke
*   id_parent_2003 di setiap wave (2003–2024), lengkap dengan:
*   - Nama desa/kec/kab untuk identifikasi
*   - Kandidat parent dari kecamatan yang sama (untuk bantuan review)
*   - Kolom kosong untuk reviewer mengisi id_parent_2003_manual
*
* INPUT:
*   3. temp/podes_full_preaggregate.dta   ← hasil Stage 1 clean_podes_0024.do
*   3. temp/chain_crosswalk_to_2003.csv   ← hasil build_chain_crosswalk.do
*
* OUTPUT:
*   5. output/tables/manual_review_all_waves.xlsx
*     Sheet "all_unmatched"    : semua wave, sorted prov → kab → wave → desa
*     Sheet "wave_2005"        : unmatched 2005 saja
*     Sheet "wave_2008"        : unmatched 2008 saja
*     ... dst per wave yang punya unmatched
*     Sheet "kec_context"      : semua desa MATCHED di kecamatan yang sama
*                                 (bantu reviewer menemukan parent yang benar)
*
* CARA PAKAI (manual review):
*   1. Buka manual_review_all_waves.xlsx di Excel
*   2. Sheet "all_unmatched": isi kolom id_parent_2003_manual (col O)
*      - Cari nama desa di sheet "kec_context" kolom kec_id_7 yang sama
*      - Atau cari di PODES 2003 dengan nama yang mirip
*   3. Isi kolom "status": RESOLVED / SKIP / UNCERTAIN
*   4. Isi kolom "catatan_reviewer": alasan / sumber temuan
*   5. Setelah selesai, file ini di-import ke clean_podes_0024.do sebagai
*      "manual_corrections_YYYYMMDD.csv" dan di-merge ke Stage 1
*
* LOGIKA IDENTIFIKASI "UNMATCHED":
*   Di podes_full_preaggregate.dta, setelah Stage 2 Step 1:
*     replace id_parent_2003 = id_raw_str if mi(id_parent_2003)
*   Sehingga: unmatched = obs di mana id_parent_2003 == id_raw_str
*             DAN year_podes > 2003 (bukan 2003 self-mapping yang memang benar)
*             DAN id_raw_str TIDAK ada di chain_crosswalk sebagai matched 2003 self
*
* CATATAN PENTING:
*   - 2003 self-mapped bukan unmatched (semua id_parent = self untuk 2003 wave)
*   - Untuk 2005: nama desa KOSONG di raw CSV → kolom nm_desa akan kosong banyak
*   - Prioritas review: Papua (prov 91-97), lalu Sulawesi (prov 72-76)
*
* AUTHOR: generated for PhD Project Paper 1
********************************************************************************

version 19
set more off
capture log close

cd "/Users/billytulungen/PhD Project/2. paper 1/"

cap mkdir "5. output"
cap mkdir "5. output/tables"

di ""
di "================================================================"
di "BUILD MANUAL REVIEW FILE -- dimulai: $S_TIME"
di "================================================================"


********************************************************************************
**# STEP 1: Load podes_full_preaggregate + identifikasi unmatched
********************************************************************************

di ""
di "STEP 1: Load podes_full_preaggregate..."

use "3. temp/podes_full_preaggregate.dta", clear

count
di "  Total obs di preaggregate: " r(N)

* ---- Tandai unmatched ----
* DEFINISI BENAR: di podes_full_preaggregate.dta, Stage 1 menyimpan file
* SEBELUM default assignment "replace id_parent_2003 = id_raw_str if mi(id_parent_2003)".
* Assignment tersebut baru terjadi di Stage 2.
* Sehingga: obs yang GAGAL di-match oleh crosswalk Tier 1–5 masih memiliki
* id_parent_2003 == "" (missing). Kita cukup test mi(id_parent_2003).
*
* Catatan: kondisi year_podes > 2003 diperlukan karena PODES 2003 tidak
*   memerlukan crosswalk (menjadi anchor itu sendiri, id_parent_2003 == id_raw_str
*   sudah diisi secara eksplisit di Stage 1).
gen byte is_unmatched = (year_podes > 2003 & mi(id_parent_2003))

* Sekarang isi id_parent_2003 untuk keperluan display di Excel
replace id_parent_2003 = id_raw_str if mi(id_parent_2003)

count if is_unmatched
di "  Total truly unmatched obs (mi id_parent_2003, post-2003): " r(N)

tab year_podes if is_unmatched


********************************************************************************
**# STEP 2: Buat variabel bantu dari id_raw_str (digit parsing)
********************************************************************************

di ""
di "STEP 2: Parse geographic codes dari id_raw_str..."

* id_raw_str = 10-digit: PP KK KKK DDD
* PP  = prov_id (2 digit)
* KK  = kab/kota_id (2 digit)
* KKK = kec_id (3 digit)
* DDD = desa_id (3 digit)

gen str2  prov_id_str  = substr(id_raw_str, 1, 2)
gen str4  kab_id_str   = substr(id_raw_str, 1, 4)
gen str7  kec_id_str   = substr(id_raw_str, 1, 7)
gen str10 desa_id_str  = id_raw_str

gen int   prov_id_num  = real(prov_id_str)
gen int   kab_id_num   = real(kab_id_str)

* Label provinsi dari prov_id_num
gen str40 nm_prov_derived = ""
replace nm_prov_derived = "Aceh"                if prov_id_num == 11
replace nm_prov_derived = "Sumatera Utara"      if prov_id_num == 12
replace nm_prov_derived = "Sumatera Barat"      if prov_id_num == 13
replace nm_prov_derived = "Riau"                if prov_id_num == 14
replace nm_prov_derived = "Jambi"               if prov_id_num == 15
replace nm_prov_derived = "Sumatera Selatan"    if prov_id_num == 16
replace nm_prov_derived = "Bengkulu"            if prov_id_num == 17
replace nm_prov_derived = "Lampung"             if prov_id_num == 18
replace nm_prov_derived = "Kep. Bangka Belitung" if prov_id_num == 19
replace nm_prov_derived = "Kep. Riau"           if prov_id_num == 21
replace nm_prov_derived = "DKI Jakarta"         if prov_id_num == 31
replace nm_prov_derived = "Jawa Barat"          if prov_id_num == 32
replace nm_prov_derived = "Jawa Tengah"         if prov_id_num == 33
replace nm_prov_derived = "DI Yogyakarta"       if prov_id_num == 34
replace nm_prov_derived = "Jawa Timur"          if prov_id_num == 35
replace nm_prov_derived = "Banten"              if prov_id_num == 36
replace nm_prov_derived = "Bali"                if prov_id_num == 51
replace nm_prov_derived = "Nusa Tenggara Barat" if prov_id_num == 52
replace nm_prov_derived = "Nusa Tenggara Timur" if prov_id_num == 53
replace nm_prov_derived = "Kalimantan Barat"    if prov_id_num == 61
replace nm_prov_derived = "Kalimantan Tengah"   if prov_id_num == 62
replace nm_prov_derived = "Kalimantan Selatan"  if prov_id_num == 63
replace nm_prov_derived = "Kalimantan Timur"    if prov_id_num == 64
replace nm_prov_derived = "Kalimantan Utara"    if prov_id_num == 65
replace nm_prov_derived = "Sulawesi Utara"      if prov_id_num == 71
replace nm_prov_derived = "Sulawesi Tengah"     if prov_id_num == 72
replace nm_prov_derived = "Sulawesi Selatan"    if prov_id_num == 73
replace nm_prov_derived = "Sulawesi Tenggara"   if prov_id_num == 74
replace nm_prov_derived = "Gorontalo"           if prov_id_num == 75
replace nm_prov_derived = "Sulawesi Barat"      if prov_id_num == 76
replace nm_prov_derived = "Maluku"              if prov_id_num == 81
replace nm_prov_derived = "Maluku Utara"        if prov_id_num == 82
replace nm_prov_derived = "Papua Barat"         if prov_id_num == 91
replace nm_prov_derived = "Papua Barat Daya"    if prov_id_num == 92
replace nm_prov_derived = "Papua"               if prov_id_num == 94
replace nm_prov_derived = "Papua Selatan"       if prov_id_num == 95
replace nm_prov_derived = "Papua Tengah"        if prov_id_num == 96
replace nm_prov_derived = "Papua Pegunungan"    if prov_id_num == 97
replace nm_prov_derived = "[kode " + prov_id_str + " tidak dikenal]" if nm_prov_derived == ""

* Isi nm_prov dari preaggregate jika ada, otherwise gunakan derived
replace nm_prov_derived = province if !mi(province) & province != ""
la var nm_prov_derived "Nama provinsi (dari data atau derived dari kode)"


********************************************************************************
**# STEP 3: Buat lookup tabel — matched villages per kecamatan (untuk konteks)
*
* Tujuan: untuk setiap unmatched village, reviewer perlu tahu
*   desa mana di kecamatan yang SAMA yang sudah berhasil di-match.
*   Ini membantu menemukan parent yang benar di 2003.
********************************************************************************

di ""
di "STEP 3: Build kecamatan context lookup..."

* Ambil semua obs yang MATCHED (bukan unmatched), simpan sebagai reference
preserve
    keep if !is_unmatched | year_podes == 2003
    keep id_raw_str id_parent_2003 year_podes desa region kec kec_id_str kab_id_str prov_id_str
    rename id_raw_str    ctx_wave_id
    rename id_parent_2003 ctx_parent_2003
    rename desa          ctx_nm_desa
    rename region        ctx_nm_kab
    rename kec           ctx_nm_kec
    * Hanya simpan wave 2003 dan wave yang sama dengan unmatched (untuk konteks)
    keep if year_podes == 2003
    rename year_podes    ctx_year
    sort kec_id_str ctx_nm_desa
    tempfile ctx_2003
    save `ctx_2003'
    di "  Matched 2003 villages saved: " _N
restore


********************************************************************************
**# STEP 4: Extract unmatched obs + enrich metadata
********************************************************************************

di ""
di "STEP 4: Extract unmatched observations..."

* Hanya ambil unmatched
keep if is_unmatched

count
di "  Unmatched obs to review: " r(N)

* ---- Variabel untuk export ----
* Gunakan nama dari preaggregate jika tersedia, fallback ke derived
gen str40 review_nm_prov = province if !mi(province) & province != ""
replace   review_nm_prov = nm_prov_derived if mi(review_nm_prov) | review_nm_prov == ""

gen str40 review_nm_kab  = region if !mi(region) & region != ""
replace   review_nm_kab  = "[kab " + kab_id_str + "]" if mi(review_nm_kab) | review_nm_kab == ""

gen str40 review_nm_kec  = kec if !mi(kec) & kec != ""
replace   review_nm_kec  = "[kec " + kec_id_str + "]" if mi(review_nm_kec) | review_nm_kec == ""

gen str60 review_nm_desa = desa if !mi(desa) & desa != ""
replace   review_nm_desa = "[nama kosong – PODES " + string(year_podes) + "]" ///
                          if mi(review_nm_desa) | review_nm_desa == ""

* ---- Kolom untuk reviewer ----
gen str10 id_parent_2003_manual = ""
la var id_parent_2003_manual "ISI MANUAL: 10-digit ID desa 2003 yang menjadi parent"

gen str100 catatan_reviewer = ""
la var catatan_reviewer "Catatan reviewer: sumber, alasan, dll."

gen str20 status = "UNMATCHED"
la var status "Status: UNMATCHED / RESOLVED / UNCERTAIN / SKIP"

* ---- Skor prioritas (untuk sorting: Papua dulu) ----
gen int priority = 3
replace priority = 1 if inrange(prov_id_num, 91, 97)  // Papua baru: prioritas tinggi
replace priority = 2 if inrange(prov_id_num, 81, 82)  // Maluku
replace priority = 3 if inrange(prov_id_num, 71, 76)  // Sulawesi
la var priority "Prioritas review: 1=Papua(tinggi), 2=Maluku, 3=Sulawesi, dll."

* ---- Sort: prioritas → prov → kab → kec → wave → desa ----
sort priority prov_id_num kab_id_num year_podes review_nm_desa


********************************************************************************
**# STEP 5: Tambahkan konteks dari matched 2003 villages di kecamatan sama
********************************************************************************

di ""
di "STEP 5: Merge kecamatan context (matched 2003 desa di kec yg sama)..."

* Merge: untuk setiap kec_id_str, cari desa 2003 yang sudah matched
* Ini adalah m:m join → kita pakai frlink/Python approach
* Di sini kita simpan kec_id_str untuk lookup nanti di Excel

la var kec_id_str  "Kode kecamatan (7 digit: PP+KK+KKK) — untuk lookup di sheet kec_context"
la var kab_id_str  "Kode kabupaten (4 digit: PP+KK)"
la var prov_id_str "Kode provinsi (2 digit)"


********************************************************************************
**# STEP 6: Export sheet "all_unmatched"
********************************************************************************

di ""
di "STEP 6: Export ke Excel..."

* Variabel yang akan di-export (ordered logically untuk reviewer)
keep year_podes id_raw_str ///
     prov_id_str kab_id_str kec_id_str ///
     review_nm_prov review_nm_kab review_nm_kec review_nm_desa ///
     priority ///
     id_parent_2003_manual catatan_reviewer status

* Rename untuk kolom Excel yang lebih readable
rename year_podes         WAVE
rename id_raw_str         ID_WAVE
rename prov_id_str        PROV_KODE
rename kab_id_str         KAB_KODE
rename kec_id_str         KEC_KODE_7DIG
rename review_nm_prov     NM_PROVINSI
rename review_nm_kab      NM_KABUPATEN
rename review_nm_kec      NM_KECAMATAN
rename review_nm_desa     NM_DESA
rename priority           PRIORITAS
rename id_parent_2003_manual  ID_PARENT_2003_MANUAL
rename catatan_reviewer   CATATAN_REVIEWER
rename status             STATUS

order WAVE ID_WAVE PROV_KODE KAB_KODE KEC_KODE_7DIG ///
      NM_PROVINSI NM_KABUPATEN NM_KECAMATAN NM_DESA ///
      PRIORITAS ID_PARENT_2003_MANUAL CATATAN_REVIEWER STATUS

* Export ke Excel — sheet "all_unmatched"
export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("all_unmatched") sheetreplace firstrow(variables)

di "  Sheet 'all_unmatched' exported: " _N " rows"

* ---- Export sheet per wave ----
* NOTE: save r(N) from count BEFORE preserve, because export excel resets r(N)
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    count if WAVE == `yr'
    local n_wave_`yr' = r(N)
    if `n_wave_`yr'' > 0 {
        preserve
            keep if WAVE == `yr'
            export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
                sheet("wave_`yr'") sheetreplace firstrow(variables)
        restore
        di "  Sheet 'wave_`yr'' exported: `n_wave_`yr'' rows"
    }
    else {
        di "  Sheet 'wave_`yr'': 0 unmatched — sheet skipped"
    }
}


********************************************************************************
**# STEP 7: Export sheet "kec_context" — desa matched 2003 per kecamatan
*
* Ini sheet REFERENSI untuk reviewer.
* Untuk setiap kecamatan yang punya unmatched village,
* tampilkan semua desa 2003 yang SUDAH matched di kecamatan itu.
* Reviewer bisa cari nama yang mirip → ID parent yang benar.
********************************************************************************

di ""
di "STEP 7: Export kec_context (matched 2003 desa per kec)..."

* Simpan daftar kec_id_str unik dari unmatched
keep KEC_KODE_7DIG
duplicates drop
rename KEC_KODE_7DIG kec_id_str
tempfile unm_kec
save `unm_kec'
di "  Unique kecamatan dengan unmatched: " _N

* Merge ke context 2003
use `ctx_2003', clear
merge m:1 kec_id_str using `unm_kec', keep(3) nogen

* Export
rename kec_id_str     KEC_KODE_7DIG
rename ctx_wave_id    ID_2003
rename ctx_parent_2003 ID_PARENT_2003
rename ctx_nm_desa    NM_DESA_2003
rename ctx_nm_kab     NM_KAB_2003
rename ctx_nm_kec     NM_KEC_2003
rename kab_id_str     KAB_KODE
rename prov_id_str    PROV_KODE
drop ctx_year

sort PROV_KODE KEC_KODE_7DIG NM_DESA_2003

export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("kec_context_2003") sheetreplace firstrow(variables)
di "  Sheet 'kec_context_2003' exported: " _N " rows (desa 2003 di kec yg punya unmatched)"


********************************************************************************
**# STEP 8: Summary sheets — jumlah unmatched per provinsi/kab/kec + nama ganda
*
* Menghasilkan 4 sheet tambahan di Excel:
*   "ringkasan_provinsi"  : jumlah unmatched per provinsi (total + per wave)
*   "ringkasan_kab"       : jumlah unmatched per kabupaten/kota
*   "ringkasan_kec"       : jumlah unmatched per kecamatan
*   "desa_nama_ganda"     : nama desa yang muncul >1 kali di all_unmatched
*                           (membantu identifikasi kasus serupa lintas wave/kab)
********************************************************************************

di ""
di "STEP 8: Export summary sheets ke Excel..."

use "3. temp/podes_full_preaggregate.dta", clear
gen byte is_unmatched = (year_podes > 2003 & mi(id_parent_2003))
replace id_parent_2003 = id_raw_str if mi(id_parent_2003)
keep if is_unmatched
drop is_unmatched

* Parse kode geografis
gen str2  prov_id_str = substr(id_raw_str, 1, 2)
gen str4  kab_id_str  = substr(id_raw_str, 1, 4)
gen str7  kec_id_str  = substr(id_raw_str, 1, 7)
gen int   prov_id_num = real(prov_id_str)

* Nama provinsi
gen str40 NM_PROVINSI = ""
replace NM_PROVINSI = "Aceh"                  if prov_id_num == 11
replace NM_PROVINSI = "Sumatera Utara"        if prov_id_num == 12
replace NM_PROVINSI = "Sumatera Barat"        if prov_id_num == 13
replace NM_PROVINSI = "Riau"                  if prov_id_num == 14
replace NM_PROVINSI = "Jambi"                 if prov_id_num == 15
replace NM_PROVINSI = "Sumatera Selatan"      if prov_id_num == 16
replace NM_PROVINSI = "Bengkulu"              if prov_id_num == 17
replace NM_PROVINSI = "Lampung"               if prov_id_num == 18
replace NM_PROVINSI = "Kep. Bangka Belitung"  if prov_id_num == 19
replace NM_PROVINSI = "Kep. Riau"             if prov_id_num == 21
replace NM_PROVINSI = "DKI Jakarta"           if prov_id_num == 31
replace NM_PROVINSI = "Jawa Barat"            if prov_id_num == 32
replace NM_PROVINSI = "Jawa Tengah"           if prov_id_num == 33
replace NM_PROVINSI = "DI Yogyakarta"         if prov_id_num == 34
replace NM_PROVINSI = "Jawa Timur"            if prov_id_num == 35
replace NM_PROVINSI = "Banten"                if prov_id_num == 36
replace NM_PROVINSI = "Bali"                  if prov_id_num == 51
replace NM_PROVINSI = "Nusa Tenggara Barat"   if prov_id_num == 52
replace NM_PROVINSI = "Nusa Tenggara Timur"   if prov_id_num == 53
replace NM_PROVINSI = "Kalimantan Barat"      if prov_id_num == 61
replace NM_PROVINSI = "Kalimantan Tengah"     if prov_id_num == 62
replace NM_PROVINSI = "Kalimantan Selatan"    if prov_id_num == 63
replace NM_PROVINSI = "Kalimantan Timur"      if prov_id_num == 64
replace NM_PROVINSI = "Kalimantan Utara"      if prov_id_num == 65
replace NM_PROVINSI = "Sulawesi Utara"        if prov_id_num == 71
replace NM_PROVINSI = "Sulawesi Tengah"       if prov_id_num == 72
replace NM_PROVINSI = "Sulawesi Selatan"      if prov_id_num == 73
replace NM_PROVINSI = "Sulawesi Tenggara"     if prov_id_num == 74
replace NM_PROVINSI = "Gorontalo"             if prov_id_num == 75
replace NM_PROVINSI = "Sulawesi Barat"        if prov_id_num == 76
replace NM_PROVINSI = "Maluku"                if prov_id_num == 81
replace NM_PROVINSI = "Maluku Utara"          if prov_id_num == 82
replace NM_PROVINSI = "Papua Barat"           if prov_id_num == 91
replace NM_PROVINSI = "Papua Barat Daya"      if prov_id_num == 92
replace NM_PROVINSI = "Papua"                 if prov_id_num == 94
replace NM_PROVINSI = "Papua Selatan"         if prov_id_num == 95
replace NM_PROVINSI = "Papua Tengah"          if prov_id_num == 96
replace NM_PROVINSI = "Papua Pegunungan"      if prov_id_num == 97
replace NM_PROVINSI = "[kode " + prov_id_str + " tidak dikenal]" if NM_PROVINSI == ""
* Override dari data jika ada
replace NM_PROVINSI = province if !mi(province) & province != ""

* Nama kab dari data (fallback ke kode)
gen str50 NM_KAB = region if !mi(region) & region != ""
replace   NM_KAB = "[kab " + kab_id_str + "]" if mi(NM_KAB) | NM_KAB == ""

* Nama kec dari data (fallback ke kode)
gen str50 NM_KEC = kec if !mi(kec) & kec != ""
replace   NM_KEC = "[kec " + kec_id_str + "]" if mi(NM_KEC) | NM_KEC == ""

* Nama desa dari data (fallback ke kode)
gen str60 NM_DESA = desa if !mi(desa) & desa != ""
replace   NM_DESA = "[desa " + id_raw_str + "]" if mi(NM_DESA) | NM_DESA == ""

* Simpan working copy untuk dipakai di 4 summary sheet
tempfile unm_work
save `unm_work'

* ================================================================
* SHEET 1: ringkasan_provinsi — jumlah unmatched per provinsi
*          kolom: PROV_KODE | NM_PROVINSI | n_2005..n_2024 | TOTAL
* ================================================================
use `unm_work', clear

* Buat dummy per wave untuk reshape
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    gen byte w`yr' = (year_podes == `yr')
}

collapse (sum) w2005 w2008 w2011 w2014 w2018 w2021 w2024 ///
    , by(prov_id_str NM_PROVINSI)

gen long TOTAL = w2005 + w2008 + w2011 + w2014 + w2018 + w2021 + w2024
gsort -TOTAL

rename prov_id_str PROV_KODE
rename w2005 N_2005
rename w2008 N_2008
rename w2011 N_2011
rename w2014 N_2014
rename w2018 N_2018
rename w2021 N_2021
rename w2024 N_2024

order PROV_KODE NM_PROVINSI N_2005 N_2008 N_2011 N_2014 N_2018 N_2021 N_2024 TOTAL

export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("ringkasan_provinsi") sheetreplace firstrow(variables)
di "  Sheet 'ringkasan_provinsi' exported: " _N " provinsi"

* ================================================================
* SHEET 2: ringkasan_kab — jumlah unmatched per kabupaten/kota
*          kolom: PROV_KODE | KAB_KODE | NM_PROVINSI | NM_KAB | n_wave.. | TOTAL
* ================================================================
use `unm_work', clear

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    gen byte w`yr' = (year_podes == `yr')
}

collapse (sum) w2005 w2008 w2011 w2014 w2018 w2021 w2024 ///
    (firstnm) NM_PROVINSI NM_KAB ///
    , by(prov_id_str kab_id_str)

gen long TOTAL = w2005 + w2008 + w2011 + w2014 + w2018 + w2021 + w2024
gsort -TOTAL

rename prov_id_str PROV_KODE
rename kab_id_str  KAB_KODE
rename w2005 N_2005
rename w2008 N_2008
rename w2011 N_2011
rename w2014 N_2014
rename w2018 N_2018
rename w2021 N_2021
rename w2024 N_2024

order PROV_KODE KAB_KODE NM_PROVINSI NM_KAB ///
      N_2005 N_2008 N_2011 N_2014 N_2018 N_2021 N_2024 TOTAL

export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("ringkasan_kab") sheetreplace firstrow(variables)
di "  Sheet 'ringkasan_kab' exported: " _N " kab/kota"

* ================================================================
* SHEET 3: ringkasan_kec — jumlah unmatched per kecamatan
*          kolom: PROV | KAB | KEC (7dig) | NM_PROVINSI | NM_KAB | NM_KEC | N_... | TOTAL
* ================================================================
use `unm_work', clear

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    gen byte w`yr' = (year_podes == `yr')
}

collapse (sum) w2005 w2008 w2011 w2014 w2018 w2021 w2024 ///
    (firstnm) NM_PROVINSI NM_KAB NM_KEC ///
    , by(prov_id_str kab_id_str kec_id_str)

gen long TOTAL = w2005 + w2008 + w2011 + w2014 + w2018 + w2021 + w2024
gsort -TOTAL

rename prov_id_str PROV_KODE
rename kab_id_str  KAB_KODE
rename kec_id_str  KEC_KODE
rename w2005 N_2005
rename w2008 N_2008
rename w2011 N_2011
rename w2014 N_2014
rename w2018 N_2018
rename w2021 N_2021
rename w2024 N_2024

order PROV_KODE KAB_KODE KEC_KODE NM_PROVINSI NM_KAB NM_KEC ///
      N_2005 N_2008 N_2011 N_2014 N_2018 N_2021 N_2024 TOTAL

export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("ringkasan_kec") sheetreplace firstrow(variables)
di "  Sheet 'ringkasan_kec' exported: " _N " kecamatan"

* ================================================================
* SHEET 4: desa_nama_ganda — nama desa yang sama muncul di ≥2 obs
*          (bantu cari pola: desa yang muncul di banyak wave/kab
*           kemungkinan punya parent yang sama atau pola yang sama)
* ================================================================
use `unm_work', clear

* Hitung berapa kali tiap nama desa muncul
* Hilangkan nama kosong / proxy terlebih dulu
gen byte nm_valid = (!mi(desa) & desa != "" ///
    & !strmatch(desa, "NAN") & !strmatch(desa, "[desa *]"))

* Buat nama uppercase untuk perbandingan case-insensitive
gen str60 nm_upper = upper(itrim(NM_DESA))

bysort nm_upper: gen int n_kemunculan = _N if nm_valid == 1
replace n_kemunculan = 0 if mi(n_kemunculan)

* Hanya simpan desa yang muncul ≥2 kali
keep if n_kemunculan >= 2

* Tambahkan info konteks
keep nm_upper id_raw_str year_podes prov_id_str kab_id_str kec_id_str ///
     NM_PROVINSI NM_KAB NM_KEC NM_DESA n_kemunculan

sort nm_upper prov_id_str kab_id_str year_podes

rename nm_upper          NM_DESA_UPPER
rename id_raw_str        ID_WAVE
rename year_podes        WAVE
rename prov_id_str       PROV_KODE
rename kab_id_str        KAB_KODE
rename kec_id_str        KEC_KODE
rename n_kemunculan      N_KEMUNCULAN

order NM_DESA_UPPER N_KEMUNCULAN WAVE ID_WAVE ///
      PROV_KODE KAB_KODE KEC_KODE NM_PROVINSI NM_KAB NM_KEC NM_DESA

count
di "  Sheet 'desa_nama_ganda': " r(N) " rows (" ///
   "desa dengan nama sama muncul di ≥2 obs)"

export excel using "5. output/tables/manual_review_all_waves.xlsx", ///
    sheet("desa_nama_ganda") sheetreplace firstrow(variables)


********************************************************************************
**# STEP 9: Summary statistik untuk log
********************************************************************************

di ""
di "==================================================================="
di "RINGKASAN UNMATCHED PER WAVE"
di "==================================================================="
di ""

use "3. temp/podes_full_preaggregate.dta", clear
* Correct definition: mi(id_parent_2003) = genuinely unmatched after all tiers
gen byte is_unmatched = (year_podes > 2003 & mi(id_parent_2003))

di "Unmatched per wave (cross-check vs matchrate_stage1.csv):"
tab year_podes if is_unmatched

di ""
di "Unmatched per provinsi:"
gen str2 prov2 = substr(id_raw_str, 1, 2)
bysort prov2 year_podes: gen n_unm = _N if is_unmatched
bysort prov2 year_podes: keep if _n == 1 & is_unmatched
gsort -n_unm
list prov2 year_podes n_unm, noobs clean

di ""
di "==================================================================="
di "OUTPUT SAVED:"
di "  5. output/tables/manual_review_all_waves.xlsx"
di "    Sheet: all_unmatched       ← MULAI DI SINI"
di "    Sheet: wave_2005/08/11/14/18/21/24 ← per wave"
di "    Sheet: kec_context_2003    ← referensi nama desa 2003 per kecamatan"
di "    Sheet: ringkasan_provinsi  ← jumlah unmatched per provinsi"
di "    Sheet: ringkasan_kab       ← jumlah unmatched per kabupaten/kota"
di "    Sheet: ringkasan_kec       ← jumlah unmatched per kecamatan"
di "    Sheet: desa_nama_ganda     ← nama desa yang muncul ≥2 kali"
di ""
di "CARA MENGISI:"
di "  1. Lihat sheet 'ringkasan_provinsi' untuk prioritas review"
di "  2. Buka sheet 'all_unmatched' atau sheet wave spesifik"
di "  3. Untuk setiap row: cari nama desa di sheet 'kec_context_2003'"
di "     dengan KEC_KODE_7DIG yang sama"
di "  4. Jika ketemu → isi kolom ID_PARENT_2003_MANUAL (10 digit)"
di "  5. Isi STATUS: RESOLVED / UNCERTAIN / SKIP"
di "  6. Simpan sebagai manual_corrections_YYYYMMDD.csv"
di "  7. Merge ke clean_podes_0024.do Stage 1 (lihat note di bawah)"
di ""
di "NOTE MERGE CORRECTIONS KE PIPELINE:"
di "  Di clean_podes_0024.do, tambahkan setelah Tier 5 loop:"
di "    merge 1:1 id_raw_str year_podes using manual_corrections.dta, nogen update"
di "  Ini akan fill id_parent_2003 untuk kasus yang berhasil di-resolve."
di "==================================================================="
