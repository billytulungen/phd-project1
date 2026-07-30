198/*=============================================================================
  generate_kode_wilayah_2025.do

  Generate kode wilayah administratif Indonesia (Kepmendagri 2025)
  beserta kode BPS dari crosswalk 2019-2025.

  INPUT (sesuaikan global rawdir):
  ┌─────────────────────────────────────────────────────────────────────┐
  │ 1. "Kepmendagri 2025 Pemutahiran Data .dta"                         │
  │    Obs: 101,560  |  Variabel: 6                                     │
  │    Kode              str13   kode wilayah (bisa kosong)             │
  │    ProvinsiKabu~a    str39   nama kab/kota (hanya baris level kab)  │
  │    Kecamatan         str34   nama kec (hanya baris level kec)       │
  │    Kelurahan         str30   jumlah kel / "-" (hanya level kec)     │
  │    Desa              str46   nama desa/kel dengan awalan nomor urut  │
  │    Keterangan        str800  catatan perubahan                       │
  │                                                                      │
  │    Level baris ditentukan dari pola variabel Kode:                   │
  │      XX.XX         = kab/kota   → nama di ProvinsiKabupatenKota     │
  │      XX.XX.XX      = kecamatan  → nama di Kecamatan                 │
  │      XX.XX.XX.XXXX = desa/kel   → nama di Desa                      │
  │      "" (kosong)   = catatan historis/keterangan → diabaikan        │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 2. "Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta"                │
  │    Obs: 505,327  |  Variabel: 7                                     │
  │    kode_bps      str38   kode BPS 10-digit (sudah string)           │
  │    kode_dagri    str13   kode Kepmendagri bertitik XX.XX.XX.XXXX    │
  │    periode_merge str11   difilter ke "2025_1.2025"                  │
  └─────────────────────────────────────────────────────────────────────┘

  OUTPUT VARIABEL:
    nama_prov_dagri  string  nama provinsi (sistem Kepmendagri)
    kode_prov        str2    kode provinsi Kepmendagri
    nama_prov_bps    string  nama provinsi (sistem BPS)
    kode_prov_bps    str2    kode provinsi BPS
    kode_kabkota     str4    kode kab/kota Kepmendagri
    nama_kabkota     string  nama kabupaten/kota
    kode_kec         str6    kode kecamatan Kepmendagri
    nama_kec         string  nama kecamatan
    kode_desa        str10   kode desa/kelurahan Kepmendagri (tanpa titik)
    nama_desa_kel    string  nama desa/kelurahan bersih
    tipe_wilayah     string  "Desa" / "Kelurahan" / "Desa Adat"
    kode_bps         str10   kode BPS (crosswalk periode 2025_1.2025)
    flag_no_bps      byte    =1 jika tidak ditemukan padanan kode BPS

  CATATAN:
    - Kode provinsi BPS dan Kepmendagri BERBEDA untuk 6 provinsi Papua:
        Papua Barat      : Kepmendagri=91, BPS=92
        Papua Barat Daya : Kepmendagri=92, BPS=96
        Papua            : Kepmendagri=94, BPS=91
        Papua Selatan    : Kepmendagri=95, BPS=93
        Papua Tengah     : Kepmendagri=96, BPS=94
        Papua Pegunungan : Kepmendagri=97, BPS=95
    - Untuk 32 provinsi lainnya kode BPS = kode Kepmendagri
    - kode_prov_bps diturunkan dari kode_bps (2 digit pertama)
    - Tipe wilayah dari digit ke-7 kode_desa: 1=Kelurahan, 2=Desa, 3=Desa Adat
    - Loop carry-forward ~101k iterasi, estimasi waktu ±1-2 menit

  Path file: /Users/billytulungen/PhD Project/2. paper 1/
             00. rawdata/Kode Relasi BPS Kemendagri/
=============================================================================*/

clear all
set more off


*------------------------------------------------------------------------------
* 0. PATH — sesuaikan jika folder berbeda
*------------------------------------------------------------------------------
global rawdir `"/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/Kode Relasi BPS Kemendagri"'
global outdir `"/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/Kode Relasi BPS Kemendagri"'


********************************************************************************
* LANGKAH 1 — Siapkan crosswalk BPS
*   Sumber: "Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta"
********************************************************************************

use `"$rawdir/Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta"', clear

*--- Filter periode terbaru
keep if periode_merge == "2025_1.2025"

*--- Bersihkan kode_dagri: drop baris invalid
replace kode_dagri = strtrim(kode_dagri)
drop if missing(kode_dagri) | kode_dagri == "0" | kode_dagri == ""

*--- Bersihkan kode_bps (sudah string)
replace kode_bps = strtrim(kode_bps)

*--- Deduplikasi: satu baris per kode_dagri
duplicates drop kode_dagri, force

keep kode_dagri kode_bps
tempfile xwalk
save `xwalk'


********************************************************************************
* LANGKAH 2 — Muat dan parse Kepmendagri 2025
*   Sumber: "Kepmendagri 2025 Pemutahiran Data .dta"
********************************************************************************

use `"$rawdir/Kepmendagri 2025 Pemutahiran Data .dta"', clear

*--- Trim semua kolom kunci
foreach v of varlist Kode ProvinsiKabupatenKota Kecamatan Desa {
    replace `v' = strtrim(`v')
}

*--- Identifikasi level baris dari pola variabel Kode
gen byte lv_kab  = regexm(Kode, "^[0-9]{2}\.[0-9]{2}$")
gen byte lv_kec  = regexm(Kode, "^[0-9]{2}\.[0-9]{2}\.[0-9]{2}$")
gen byte lv_desa = regexm(Kode, "^[0-9]{2}\.[0-9]{2}\.[0-9]{2}\.[0-9]{4}$")

*--- Inisialisasi variabel carry-forward hierarki
gen str20  _kab_kode = ""
gen str100 _kab_nama = ""
gen str20  _kec_kode = ""
gen str100 _kec_nama = ""

replace _kab_kode = Kode                   if lv_kab == 1
replace _kab_nama = ProvinsiKabupatenKota  if lv_kab == 1
replace _kec_kode = Kode                   if lv_kec == 1
replace _kec_nama = Kecamatan              if lv_kec == 1

*--- Carry-forward baris per baris
forvalues i = 2/`=_N' {
    if `"`=_kab_kode[`i']'"' == "" {
        quietly replace _kab_kode = _kab_kode[`i'-1] in `i'
        quietly replace _kab_nama = _kab_nama[`i'-1] in `i'
    }
    if lv_kab[`i'] == 1 {
        quietly replace _kec_kode = "" in `i'
        quietly replace _kec_nama = "" in `i'
    }
    if `"`=_kec_kode[`i']'"' == "" & lv_kab[`i'] != 1 {
        quietly replace _kec_kode = _kec_kode[`i'-1] in `i'
        quietly replace _kec_nama = _kec_nama[`i'-1] in `i'
    }
}

*--- Pertahankan HANYA baris level desa/kelurahan
keep if lv_desa == 1

*--- Nama desa/kelurahan bersih (hapus awalan nomor urut "N ")
gen nama_desa_kel = Desa
replace nama_desa_kel = ///
    substr(nama_desa_kel, strpos(nama_desa_kel, " ") + 1, .) ///
    if regexm(nama_desa_kel, "^[0-9]+ ")
replace nama_desa_kel = strtrim(nama_desa_kel)

*--- Nama kecamatan bersih
gen nama_kec = strtrim(_kec_nama)
replace nama_kec = ///
    substr(nama_kec, strpos(nama_kec, " ") + 1, .) ///
    if regexm(nama_kec, "^[0-9]+ ")
replace nama_kec = strtrim(nama_kec)

gen nama_kabkota = strtrim(_kab_nama)

*--- Kode hierarki tanpa titik
gen kode_prov    = substr(Kode, 1, 2)               // 2  digit (Kepmendagri)
gen kode_kabkota = subinstr(_kab_kode, ".", "", .)  // 4  digit
gen kode_kec     = subinstr(_kec_kode, ".", "", .)  // 6  digit
gen kode_desa    = subinstr(Kode,      ".", "", .)  // 10 digit

*--- Tipe wilayah dari digit ke-7 kode_desa
gen tipe_wilayah = "Desa"
replace tipe_wilayah = "Kelurahan" if substr(kode_desa, 7, 1) == "1"
replace tipe_wilayah = "Desa Adat" if substr(kode_desa, 7, 1) == "3"

*--- Siapkan kunci join
gen kode_dagri = Kode


********************************************************************************
* LANGKAH 3 — Gabungkan dengan crosswalk BPS
********************************************************************************

merge m:1 kode_dagri using `xwalk', keep(master match)

gen byte flag_no_bps = (_merge == 1)
label variable flag_no_bps "=1 jika tidak ada padanan kode BPS (2025_1.2025)"
drop _merge


********************************************************************************
* LANGKAH 4 — Tambah kode provinsi BPS dan nama provinsi
*
*   kode_prov_bps: 2 digit pertama dari kode_bps
*   Untuk 32 provinsi non-Papua: kode BPS = kode Kepmendagri
*   Untuk 6 provinsi Papua: kode BERBEDA (lihat tabel di header)
*
*   Nama provinsi di-assign via kode masing-masing sistem:
*     nama_prov_dagri  → dari kode_prov  (Kepmendagri)
*     nama_prov_bps    → dari kode_prov_bps (BPS)
********************************************************************************

*--- Kode provinsi BPS (dari 2 digit pertama kode_bps)
gen kode_prov_bps = substr(kode_bps, 1, 2)
* Jika kode_bps kosong (unmatched), turunkan dari kode_prov dengan mapping Papua
replace kode_prov_bps = kode_prov if missing(kode_prov_bps) | kode_prov_bps == ""

*--- Nama Provinsi sistem Kepmendagri (dari kode_prov)
gen nama_prov_dagri = ""
replace nama_prov_dagri = "Aceh"                       if kode_prov == "11"
replace nama_prov_dagri = "Sumatera Utara"             if kode_prov == "12"
replace nama_prov_dagri = "Sumatera Barat"             if kode_prov == "13"
replace nama_prov_dagri = "Riau"                       if kode_prov == "14"
replace nama_prov_dagri = "Jambi"                      if kode_prov == "15"
replace nama_prov_dagri = "Sumatera Selatan"           if kode_prov == "16"
replace nama_prov_dagri = "Bengkulu"                   if kode_prov == "17"
replace nama_prov_dagri = "Lampung"                    if kode_prov == "18"
replace nama_prov_dagri = "Kepulauan Bangka Belitung"  if kode_prov == "19"
replace nama_prov_dagri = "Kepulauan Riau"             if kode_prov == "21"
replace nama_prov_dagri = "DKI Jakarta"                if kode_prov == "31"
replace nama_prov_dagri = "Jawa Barat"                 if kode_prov == "32"
replace nama_prov_dagri = "Jawa Tengah"                if kode_prov == "33"
replace nama_prov_dagri = "DI Yogyakarta"              if kode_prov == "34"
replace nama_prov_dagri = "Jawa Timur"                 if kode_prov == "35"
replace nama_prov_dagri = "Banten"                     if kode_prov == "36"
replace nama_prov_dagri = "Bali"                       if kode_prov == "51"
replace nama_prov_dagri = "Nusa Tenggara Barat"        if kode_prov == "52"
replace nama_prov_dagri = "Nusa Tenggara Timur"        if kode_prov == "53"
replace nama_prov_dagri = "Kalimantan Barat"           if kode_prov == "61"
replace nama_prov_dagri = "Kalimantan Tengah"          if kode_prov == "62"
replace nama_prov_dagri = "Kalimantan Selatan"         if kode_prov == "63"
replace nama_prov_dagri = "Kalimantan Timur"           if kode_prov == "64"
replace nama_prov_dagri = "Kalimantan Utara"           if kode_prov == "65"
replace nama_prov_dagri = "Sulawesi Utara"             if kode_prov == "71"
replace nama_prov_dagri = "Sulawesi Tengah"            if kode_prov == "72"
replace nama_prov_dagri = "Sulawesi Selatan"           if kode_prov == "73"
replace nama_prov_dagri = "Sulawesi Tenggara"          if kode_prov == "74"
replace nama_prov_dagri = "Gorontalo"                  if kode_prov == "75"
replace nama_prov_dagri = "Sulawesi Barat"             if kode_prov == "76"
replace nama_prov_dagri = "Maluku"                     if kode_prov == "81"
replace nama_prov_dagri = "Maluku Utara"               if kode_prov == "82"
* 6 provinsi Papua — kode Kepmendagri
replace nama_prov_dagri = "Papua Barat"                if kode_prov == "91"
replace nama_prov_dagri = "Papua Barat Daya"           if kode_prov == "92"
replace nama_prov_dagri = "Papua"                      if kode_prov == "94"
replace nama_prov_dagri = "Papua Selatan"              if kode_prov == "95"
replace nama_prov_dagri = "Papua Tengah"               if kode_prov == "96"
replace nama_prov_dagri = "Papua Pegunungan"           if kode_prov == "97"

*--- Nama Provinsi sistem BPS (dari kode_prov_bps)
*    32 provinsi non-Papua: kode sama → nama identik
*    6 provinsi Papua: kode BPS berbeda
gen nama_prov_bps = ""
replace nama_prov_bps = "Aceh"                       if kode_prov_bps == "11"
replace nama_prov_bps = "Sumatera Utara"             if kode_prov_bps == "12"
replace nama_prov_bps = "Sumatera Barat"             if kode_prov_bps == "13"
replace nama_prov_bps = "Riau"                       if kode_prov_bps == "14"
replace nama_prov_bps = "Jambi"                      if kode_prov_bps == "15"
replace nama_prov_bps = "Sumatera Selatan"           if kode_prov_bps == "16"
replace nama_prov_bps = "Bengkulu"                   if kode_prov_bps == "17"
replace nama_prov_bps = "Lampung"                    if kode_prov_bps == "18"
replace nama_prov_bps = "Kepulauan Bangka Belitung"  if kode_prov_bps == "19"
replace nama_prov_bps = "Kepulauan Riau"             if kode_prov_bps == "21"
replace nama_prov_bps = "DKI Jakarta"                if kode_prov_bps == "31"
replace nama_prov_bps = "Jawa Barat"                 if kode_prov_bps == "32"
replace nama_prov_bps = "Jawa Tengah"                if kode_prov_bps == "33"
replace nama_prov_bps = "DI Yogyakarta"              if kode_prov_bps == "34"
replace nama_prov_bps = "Jawa Timur"                 if kode_prov_bps == "35"
replace nama_prov_bps = "Banten"                     if kode_prov_bps == "36"
replace nama_prov_bps = "Bali"                       if kode_prov_bps == "51"
replace nama_prov_bps = "Nusa Tenggara Barat"        if kode_prov_bps == "52"
replace nama_prov_bps = "Nusa Tenggara Timur"        if kode_prov_bps == "53"
replace nama_prov_bps = "Kalimantan Barat"           if kode_prov_bps == "61"
replace nama_prov_bps = "Kalimantan Tengah"          if kode_prov_bps == "62"
replace nama_prov_bps = "Kalimantan Selatan"         if kode_prov_bps == "63"
replace nama_prov_bps = "Kalimantan Timur"           if kode_prov_bps == "64"
replace nama_prov_bps = "Kalimantan Utara"           if kode_prov_bps == "65"
replace nama_prov_bps = "Sulawesi Utara"             if kode_prov_bps == "71"
replace nama_prov_bps = "Sulawesi Tengah"            if kode_prov_bps == "72"
replace nama_prov_bps = "Sulawesi Selatan"           if kode_prov_bps == "73"
replace nama_prov_bps = "Sulawesi Tenggara"          if kode_prov_bps == "74"
replace nama_prov_bps = "Gorontalo"                  if kode_prov_bps == "75"
replace nama_prov_bps = "Sulawesi Barat"             if kode_prov_bps == "76"
replace nama_prov_bps = "Maluku"                     if kode_prov_bps == "81"
replace nama_prov_bps = "Maluku Utara"               if kode_prov_bps == "82"
* 6 provinsi Papua — kode BPS
replace nama_prov_bps = "Papua"                      if kode_prov_bps == "91"
replace nama_prov_bps = "Papua Barat"                if kode_prov_bps == "92"
replace nama_prov_bps = "Papua Selatan"              if kode_prov_bps == "93"
replace nama_prov_bps = "Papua Tengah"               if kode_prov_bps == "94"
replace nama_prov_bps = "Papua Pegunungan"           if kode_prov_bps == "95"
replace nama_prov_bps = "Papua Barat Daya"           if kode_prov_bps == "96"


********************************************************************************
* LANGKAH 5 — Rapikan: urut variabel, beri label, drop kolom sementara
********************************************************************************

order nama_prov_dagri kode_prov                      ///
      nama_prov_bps   kode_prov_bps                  ///
      kode_kabkota    nama_kabkota                    ///
      kode_kec        nama_kec                        ///
      kode_desa       nama_desa_kel tipe_wilayah      ///
      kode_bps        flag_no_bps

drop Kode ProvinsiKabupatenKota Kecamatan Kelurahan Desa Keterangan ///
     lv_kab lv_kec lv_desa                                           ///
     _kab_kode _kab_nama _kec_kode _kec_nama                         ///
     kode_dagri

sort kode_desa

label variable nama_prov_dagri  "Nama Provinsi (sistem Kepmendagri)"
label variable kode_prov        "Kode Provinsi Kepmendagri (2 digit)"
label variable nama_prov_bps    "Nama Provinsi (sistem BPS)"
label variable kode_prov_bps    "Kode Provinsi BPS (2 digit)"
label variable kode_kabkota     "Kode Kab/Kota Kepmendagri (4 digit)"
label variable nama_kabkota     "Nama Kabupaten/Kota"
label variable kode_kec         "Kode Kecamatan Kepmendagri (6 digit)"
label variable nama_kec         "Nama Kecamatan"
label variable kode_desa        "Kode Desa/Kelurahan Kepmendagri (10 digit)"
label variable nama_desa_kel    "Nama Desa/Kelurahan (Kepmendagri 2025)"
label variable tipe_wilayah     "Tipe: Desa / Kelurahan / Desa Adat"
label variable kode_bps         "Kode BPS 10 digit (crosswalk 2025_1.2025)"


********************************************************************************
* LANGKAH 6 — Simpan
********************************************************************************

save `"$outdir/kode_wilayah_2025.dta"', replace
export delimited using `"$outdir/kode_wilayah_2025.csv"', replace


********************************************************************************
* LANGKAH 7 — Ringkasan
********************************************************************************

di _newline(1) "============================================================"
di             "  RINGKASAN HASIL"
di             "============================================================"

quietly count
di "Total desa/kelurahan  : " r(N)

di _newline(1) "--- Distribusi tipe wilayah ---"
tab tipe_wilayah

di _newline(1) "--- Cek perbedaan kode provinsi BPS vs Kepmendagri (Papua) ---"
list nama_prov_dagri kode_prov nama_prov_bps kode_prov_bps ///
     if inlist(kode_prov, "91","92","94","95","96","97")   ///
     in 1/6, clean noobs separator(0)

di _newline(1) "--- Unmatched (tidak ada kode BPS) ---"
quietly count if flag_no_bps == 1
di "Jumlah unmatched      : " r(N)

di _newline(1) "--- Cuplikan 10 baris pertama ---"
list nama_prov_dagri kode_prov kode_kabkota kode_kec kode_desa ///
     nama_desa_kel tipe_wilayah kode_bps                        ///
     in 1/10, clean noobs separator(0)

di _newline(1) "  Output tersimpan di: $outdir"
di             "============================================================"
