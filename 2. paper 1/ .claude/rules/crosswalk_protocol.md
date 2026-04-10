# PROTOKOL CROSSWALK & HARMONISASI DESA

---

## 0. Struktur Kode Desa BPS (10 Digit)

Kode desa adalah komposit bertingkat — perubahan di level MANAPUN mengubah ID desa secara total:

```
[PP] [KK] [CCC] [DDD]
  │    │     │     └─ 3 digit: kode desa/kelurahan
  │    │     └─────── 3 digit: kode kecamatan
  │    └─────────────  2 digit: kode kabupaten/kota
  └──────────────────  2 digit: kode provinsi
```

**Implikasi kritis:** Jika kecamatan, kabupaten, atau provinsi mekar, desa yang tidak berubah pun
mendapat ID baru. Ini bukan pemekaran desa — perlakuannya berbeda (lihat Bagian 3).

---

## 1. Empat Baseline — Empat Universe Panel Alternatif

Setiap baseline mendefinisikan **universe desa yang berbeda** sebagai titik awal panel.
Ini bukan hierarki prioritas — keempatnya dibangun secara independen dan paralel.

| Baseline | Universe Desa | Cakupan Temporal Panel | Kegunaan |
|----------|---------------|------------------------|---------|
| `baseline_2003` | Semua desa di PODES 2003 | 2003 → 2024 (panel penuh) | **Analisis utama** |
| `baseline_2005` | Semua desa di PODES 2005 | 2005 → 2024 | Robustness: panel dimulai 2005 |
| `baseline_2008` | Semua desa di PODES 2008 | 2008 → 2024 | Robustness: panel dimulai 2008 |
| `baseline_2011` | Semua desa di PODES 2011 | 2011 → 2024 | Robustness: panel dimulai 2011; selaras dengan peta desa 2011 |

### Logika Masing-Masing Baseline

**`baseline_2003` (utama):**
- Universe = seluruh desa yang tercatat di PODES 2003
- Semua wave setelah 2003 diharmonisasi ke ID 2003
- Desa yang muncul setelah 2003 (hasil pemekaran) → dikembalikan ke induk 2003-nya
- Desa yang hilang setelah 2003 (penggabungan/perubahan status) → dokumentasikan sebagai `exit`

**`baseline_2005`:**
- Universe = seluruh desa yang tercatat di PODES 2005
- Wave 2005 menjadi titik awal; wave 2003 diabaikan/didrop dalam panel ini
- Desa yang muncul setelah 2005 → dikembalikan ke induk 2005-nya
- Manfaat: menghindari komposisi universe yang berubah akibat pemekaran besar 2003–2005

**`baseline_2008`:**
- Universe = seluruh desa yang tercatat di PODES 2008
- Wave 2008 menjadi titik awal, wave 2003 - 2005 diabaikan/didrop dalam panel ini

**`baseline_2011`:**
- Universe = seluruh desa yang tercatat di PODES 2011
- Wave 2011 menjadi titik awal, wave 2003 - 2008 diabaikan/didrop dalam panel ini


### Variabel Identifikasi Panel (buat untuk setiap baseline)

```stata
// Untuk baseline_2003 (ulangi dengan suffix _2005, _2008, _2011 untuk masing-masing)
gen id_b2003      = .   // ID desa di universe 2003 (jangkar)
gen id_parent_b2003 = . // ID induk 2003 (diisi jika desa adalah pecahan pasca-2003)
gen is_split_b2003  = . // 1 = desa adalah hasil pemekaran dari induk 2003; 0 = original
gen entry_wave    = .   // wave pertama desa muncul dalam data (2003/2005/2008/2011/dst)
gen exit_wave     = .   // wave terakhir desa muncul (jika hilang sebelum 2024)
```

### Aturan Agregasi Pemekaran ke Induk (berlaku untuk semua baseline)

Jika 1 desa di tahun baseline mekar menjadi N desa di wave berikutnya:

| Jenis Variabel | Metode Agregasi | Contoh |
|----------------|----------------|--------|
| Dummy / konflik | `collapse (max)` | Conflict = 1 jika salah satu pecahan konflik |
| Kontinu — stok (populasi, rumah) | `collapse (sum)` | Total populasi = jumlah seluruh pecahan |
| Kontinu — rata-rata (income, harga) | `collapse (mean)` | Rata-rata tertimbang populasi |
| Proporsi (share lahan, rasio) | `collapse (mean)` | Rata-rata sederhana atau tertimbang |

---

## 2. Dua Tipe Perubahan ID — Perlakuan Berbeda

### Tipe A: ID berubah, desa fisik SAMA (pemekaran di atasnya)
**Penyebab:** Kecamatan, kabupaten, atau provinsi induk mekar → digit PP/KK/CCC berubah,
tapi desa tidak pecah.
**Penanganan:** Recode ID saja — **tanpa agregasi**. Observasi tetap 1-to-1.
```stata
// Contoh: desa di Kalimantan Timur yang masuk Kalimantan Utara 2012
replace desa_id = 6501xxx if desa_id == 6407xxx & tahun >= 2014
```

### Tipe B: Desa memang pecah (pemekaran level desa)
**Penyebab:** 1 desa di tahun T menjadi 2+ desa di tahun T+1.
**Penanganan:** Agregasi ke induk menggunakan `id_parent`:
- **Variabel dummy / konflik:** `collapse (max)` — jika salah satu pecahan konflik, desa induk = konflik
- **Variabel kontinu (populasi, fasilitas):** `collapse (sum)` — jumlahkan ke induk
- **Variabel rata-rata (income per kapita):** `collapse (mean)` — rata-ratakan ke induk

**Cara membedakan Tipe A vs Tipe B:**
- Tipe A: hanya digit PP, KK, atau CCC yang berubah; digit DDD tetap sama → recode
- Tipe B: digit DDD berubah dan ada desa baru dengan nama mirip di lokasi yang sama → pemekaran desa

---

## 3. Sumber Data Crosswalk yang Tersedia

Semua file berada di: `00. rawdata/Crosswalks/`
Referensi pemekaran kabupaten/kota s.d. 2014: `00. rawdata/Crosswalks/district_formation_details.pdf`

### Inventaris File

| Folder | File | Format | Cakupan | PODES Wave yang Dilayani |
|--------|------|--------|---------|--------------------------|
| `village_crosswalk_1998_2013` | `{prov}_1998_2013_1.dbf` (34 file, per provinsi) | .dbf | 1998–2013 | **2003, 2005, 2008, 2011** |
| `village_crosswalk_2010_2015` | `{prov}_2010_podes14_2015.dbf` (34 file, per provinsi) | .dbf | 2010–2015 | **2011, 2014** |
| `village_crosswalk_2013_2018` | `desa_2013_2018_1.xls` (1 file nasional) | .xls | 2013–2018 | **2014, 2018** |
| `village_crosswalk_2014_2021` | `data_histori_2014_2_hingga_2019_2.xlsx` + `hirarki_desa_{year}.dbf` | .xlsx/.dbf | 2014–2021 | **2014, 2018, 2021** |
| `village_crosswalk_2020_2024` | `mfd_{year}_*.csv` (5 file snapshot: 2020–2024) | .csv | 2020–2024 | **2021, 2024** (snapshot, bukan crosswalk eksplisit) |

**Kode provinsi dalam nama file:** menggunakan kode BPS 2-digit (11=Aceh, 12=Sumut, dst.)
**File Papua (prov 94)** di folder 2010–2015 memiliki cakupan khusus: `94_1998_podes14_2015.dbf`

### Kolom Kunci Per File (verifikasi dari data aktual)

| File | Kolom PODES ID | Kolom Nama |
|------|---------------|------------|
| `1998_2013.dbf` | `ID2002` (PODES 2003), `ID2005`, `IDPODES` (PODES 2008), **`IDPODES11`** atau **`ID_PODES11`** (PODES 2011 — nama kolom bervariasi per provinsi!), `ID2013_1` | `NM2002`, `NM2005`, `NMPODES`, `NM_PODES11` |
| `2010_2015.dbf` | `ID2011_1`, `ID2013_1`, **`IDPODES14`** (PODES 2014), `ID2015_1` | `NM2011_1`, `NM2013_1`, `NMPODES14` |
| `2013_2018.xls` | `ID2013_1`, `ID2014_1`, `ID2014_2`, ..., **`ID2018_1`** (PODES 2018) | `NM2013_1`, ..., `NM2018_1` |
| `data_histori_2014_2_hingga_2019_2.xlsx` | `DESA2014_2`, `DESA2015_1/2`, ..., **`DESA2018_1`** (PODES 2018), ..., `DESA2019_2` | `NMDS2014_2`, ..., `NMDS2019_2` |
| `hirarki_desa_2019_2020.dbf` | `DESA2019_2`, `DESA2020_1` | `NMDS2019_2`, `NMDS2020_1` |
| `hirarki_desa_2020.dbf` | `DESA2020_1`, `DESA2020_2` | `NMDS2020_1`, `NMDS2020_2` |
| `hirarki_desa_2021.dbf` | `DESA2020_2`, **`DESA2021_1`** (PODES 2021) | `NMDS2020_2`, `NMDS2021_1` |
| `mfd_{year}.csv` | `iddesa` (10-digit), `kdprov`, `kdkab`, `kdkec`, `kddesa` | `nmprov`, `nmkab`, `nmkec`, `nmdesa` |

**PERHATIAN:** Kolom PODES 2011 di `1998_2013.dbf` nama kolom TIDAK KONSISTEN lintas provinsi:
- `IDPODES11` (tanpa underscore): 25 provinsi (Jawa, Kalimantan, Sulawesi, Maluku, Papua, Bali/NTB/NTT)
- `ID_PODES11` (dengan underscore): 9 provinsi (sebagian besar Sumatera + DKI Jakarta)
Script `build_chain_crosswalk.py` menggabungkan keduanya — coverage PODES 2011 menjadi ~97.1%.

### Catatan MFD 2020–2024 (Snapshot, Bukan Crosswalk)
- File CSV di `village_crosswalk_2020_2024/` adalah **snapshot daftar desa** per semester, bukan crosswalk induk-anak
- Kolom kunci: `iddesa` (10-digit gabungan) dan `kdprov/kdkab/kdkec/kddesa` (komponen)
- Filter desa-level: `kddesa != '000'`
- Kegunaan: (a) mengetahui iddesa mana yang ada di 2024 vs 2021 (coverage check); (b) supplement exact-match 2021→2024 via ID yang sama; (c) tidak memberikan informasi induk-anak untuk desa hasil pemekaran 2021–2024

### Cakupan Per Transisi Wave

| Transisi | Crosswalk yang Digunakan | Status |
|----------|--------------------------|--------|
| 2003 → 2005 | `village_crosswalk_1998_2013` | Tersedia |
| 2005 → 2008 | `village_crosswalk_1998_2013` | Tersedia |
| 2008 → 2011 | `village_crosswalk_1998_2013` | Tersedia |
| 2011 → 2014 | `village_crosswalk_2010_2015` (utama) + `1998_2013` (backup) | Tersedia |
| 2014 → 2018 | `village_crosswalk_2013_2018` + `2014_2021` | Tersedia |
| 2018 → 2021 | `village_crosswalk_2014_2021` | Tersedia |
| 2021 → 2024 | `village_crosswalk_2020_2024` (snapshot) | **Gap Parsial** — exact match via snapshot; desa baru 2021–2024 masih butuh fuzzy + manual |

**Implikasi gap 2021→2024:** Desa yang tidak berubah kode dari 2021→2024 sudah ter-cover via exact match.
Desa hasil pemekaran 2021–2024 (kode baru tanpa 2021 parent) harus ditangani via fuzzy matching (Tier 3–5)
dan verifikasi manual. Papua 2023 provincial splits sudah di-handle via `papua_recode_2024` di Python script.

### Cara Load File .dbf di Stata

```stata
// Load satu file DBF per provinsi, gabungkan ke satu file crosswalk nasional
frame create mfd_1998_2013
frame change mfd_1998_2013

local provlist 11 12 13 14 15 16 17 18 19 21 31 32 33 34 35 36 ///
               51 52 53 61 62 63 64 65 71 72 73 74 75 76 81 82 91 94

foreach prov of local provlist {
    // Cek nama file (prov 13 mulai 2005, bukan 1998)
    local fname "00. rawdata/Crosswalks/village_crosswalk_1998_2013/`prov'_1998_2013_1.dbf"
    capture confirm file "`fname'"
    if _rc != 0 {
        local fname "00. rawdata/Crosswalks/village_crosswalk_1998_2013/`prov'_2005_2013_1.dbf"
    }
    frame create prov`prov'
    frame change prov`prov'
    import dbase using "`fname'", clear
    frame change mfd_1998_2013
    frameappend prov`prov'
}
save "4. cleandata/mfd_1998_2013_nasional.dta", replace
```

---

## 4. Hierarki Pencocokan (Matching Hierarchy)

**Prinsip:** Gunakan MFD crosswalk sebagai sumber utama (otoritatif dari BPS).
Fuzzy matching hanya untuk sisa unmatched yang tidak tercakup crosswalk.
Jalankan dalam urutan ini — stop di tier pertama yang menghasilkan match.

### Tier 1 — Exact Match ID (langsung ke baseline)
```stata
merge m:1 desa_id using "4. cleandata/id_universe_`base_year'.dta", gen(_m1)
```
Jika match: selesai. Jika tidak match: lanjut ke Tier 2.

### Tier 2 — MFD Crosswalk BPS (otoritatif)
Gunakan file crosswalk yang sesuai dengan transisi wave yang sedang diproses.
MFD menyediakan: (a) recode ID Tipe A, (b) mapping induk-pecahan Tipe B.
```stata
// Contoh: mencocokkan desa wave 2018 ke baseline 2003
// Step 1: Cocokkan ke MFD 2013-2018 untuk dapat id_2013
merge m:1 desa_id using "4. cleandata/mfd_2013_2018.dta", ///
    keepusing(id_2013 id_parent_2013) gen(_m_mfd1)
// Step 2: Chain backward — cocokkan id_2013 ke MFD 1998-2013 untuk dapat id_2003
merge m:1 id_2013 using "4. cleandata/mfd_1998_2013_nasional.dta", ///
    keepusing(id_2003 id_parent_2003) gen(_m_mfd2)
// Hasil: id_b2003 terisi untuk semua desa yang ada di crosswalk
replace id_b`base_year' = id_2003 if missing(id_b`base_year') & !missing(id_2003)
```
Desa yang berhasil match di Tier 2: **tidak perlu fuzzy matching**.

### Tier 3 — Fuzzy Match: nama_desa + nama_kec + nama_kab (threshold 0.97)
Hanya untuk unmatched setelah Tier 1 dan 2. Utamanya berguna untuk gap 2021→2024.
```stata
reclink2 nama_desa nama_kec nama_kab ///
    using "4. cleandata/id_universe_`base_year'.dta", ///
    idmaster(desa_id) idusing(id_b`base_year') ///
    minscore(0.97) gen(score_t3)
```

### Tier 4 — Fuzzy Match: nama_desa + nama_kab (threshold 0.95)
Fallback jika kecamatan mekar atau ganti nama — kabupaten lebih stabil.
```stata
reclink2 nama_desa nama_kab ///
    using "4. cleandata/id_universe_`base_year'.dta", ///
    idmaster(desa_id) idusing(id_b`base_year') ///
    minscore(0.95) gen(score_t4)
```

### Tier 5 — Fuzzy Match: nama_desa saja dalam kabupaten (threshold 0.92)
Last resort sebelum manual. Filter ke kabupaten historis yang relevan.
```stata
reclink2 nama_desa using "4. cleandata/id_universe_`base_year'.dta" ///
    if kab_hist == kab_id, minscore(0.92) gen(score_t5)
```

### Tier 6 — Manual Check
- Export semua unmatched setelah Tier 5 ke Excel
- Verifikasi menggunakan: (a) koordinat GPS, (b) peta BPS, (c) `district_formation_details.pdf`
- Dokumentasikan di `2. log/crosswalk_manual_decisions.xlsx`

**Threshold keputusan:**
- ≥ 0.97: auto-accept
- 0.90–0.96: flag untuk manual review
- < 0.90: auto-reject → masuk unmatched pile

---

## 5. Pemekaran Kabupaten/Kota — Daftar yang Mempengaruhi Panel

Daftar ini mencakup pemekaran **yang tidak sepenuhnya tercakup oleh file crosswalk yang ada**
(terutama yang terjadi 2012 dan 2023) atau yang perlu recode manual.
Perlakuan: Tipe A — recode ID, tanpa agregasi.
Untuk pemekaran 2003–2014: gunakan `district_formation_details.pdf` sebagai referensi lengkap.

### Kalimantan Utara (prov 65) — mekar dari Kalimantan Timur (62), berlaku 2012
Mempengaruhi PODES 2014, 2018, 2021, 2024.

| Kabupaten | Kode Baru | Kode Lama |
|-----------|-----------|-----------|
| Kab. Bulungan | 6501 | 6407 |
| Kab. Malinau | 6502 | 6409 |
| Kab. Nunukan | 6503 | 6410 |
| Kab. Tana Tidung | 6504 | 6411 |
| Kota Tarakan | 6571 | 6471 |

### Papua Barat Daya (prov 92) — mekar dari Papua Barat (91), berlaku 2023
Mempengaruhi PODES 2024.

| Kabupaten | Kode Baru | Kode Lama |
|-----------|-----------|-----------|
| Kab. Sorong | 9202 | 9107 |
| Kab. Sorong Selatan | 9203 | 9106 |
| Kab. Raja Ampat | 9201 | 9108 |
| Kab. Tambrauw | 9205 | 9109 |
| Kab. Maybrat | 9204 | 9110 |
| Kota Sorong | 9271 | 9171 |

### Papua Selatan (prov 95) — mekar dari Papua (94), berlaku 2023
Mempengaruhi PODES 2024.

| Kabupaten | Kode Baru | Kode Lama |
|-----------|-----------|-----------|
| Kab. Merauke | 9501 | 9401 |
| Kab. Boven Digoel | 9502 | 9413 |
| Kab. Mappi | 9503 | 9414 |
| Kab. Asmat | 9504 | 9415 |

### Papua Tengah (prov 96) — mekar dari Papua (94), berlaku 2023
Mempengaruhi PODES 2024.

| Kabupaten | Kode Baru | Kode Lama |
|-----------|-----------|-----------|
| Kab. Nabire | 9604 | 9404 |
| Kab. Puncak Jaya | 9608 | 9411 |
| Kab. Paniai | 9605 | 9410 |
| Kab. Mimika | 9601 | 9412 |
| Kab. Puncak | 9607 | 9433 |
| Kab. Dogiyai | 9602 | 9434 |
| Kab. Intan Jaya | 9606 | 9435 |
| Kab. Deiyai | 9603 | 9436 |

### Papua Pegunungan (prov 97) — mekar dari Papua (94), berlaku 2023
Mempengaruhi PODES 2024.

| Kabupaten | Kode Baru | Kode Lama |
|-----------|-----------|-----------|
| Kab. Jayawijaya | 9702 | 9402 |
| Kab. Pegunungan Bintang | 9708 | 9417 |
| Kab. Yahukimo | 9707 | 9416 |
| Kab. Tolikara | 9704 | 9418 |
| Kab. Mamberamo Tengah | 9705 | 9431 |
| Kab. Yalimo | 9706 | 9432 |
| Kab. Lanny Jaya | 9703 | 9430 |
| Kab. Nduga | 9701 | 9429 |

**PERINGATAN:** Daftar di atas belum exhaustive untuk seluruh Indonesia 2003–2024.
Sebelum finalisasi, validasi dengan BPS Kode Referensi Wilayah (KRW) terbaru.
Kabupaten baru yang belum terdaftar di sini kemungkinan akan muncul sebagai unmatched di Tier 1 — tangani di Tier 2–4 atau manual.

---

## 5. Kasus Khusus

- **Nias Island:** Drop semua desa di Kabupaten Nias (ID 1204, 1275, 1213, 1276)
  karena inkonsistensi data berat di PODES 2005 pasca-gempa 2004.
  Dokumentasikan jumlah desa yang di-drop di log.

- **Desa dengan nama duplikat dalam kabupaten:** Jika ada dua desa bernama sama
  dalam satu kabupaten (mungkin berbeda kecamatan), tandai sebagai ambiguous —
  jangan auto-assign, lakukan manual check menggunakan koordinat.

- **Kelurahan vs Desa:** Beberapa unit beralih status (desa → kelurahan atau sebaliknya)
  antar wave. Status tidak mempengaruhi ID; jika ID sama, treat sebagai unit yang sama.

---

## 7. Logika Stata: Skeleton Do-File

Empat baseline dibangun **secara independen** via satu loop.
Setiap iterasi menghasilkan satu file `panel_b{year}.dta` yang lengkap dan berdiri sendiri.

**Urutan preprocessing wajib:**
1. Load & gabungkan semua file MFD crosswalk (.dbf) menjadi concordance table nasional
2. Recode Tipe A dari MFD (kab/prov splits)
3. Loop baseline: exact match → MFD lookup (Tier 2) → fuzzy fallback → manual

```stata
// file: 02_harmonize_podes.do
// Tujuan: Bangun empat panel independen — baseline 2003, 2005, 2008, 2011

version 19
unicode encoding utf-8
set more off
capture log close
log using "2. log/02_harmonize_podes.log", replace text

* ============================================================
* PRE-LANGKAH: Bangun concordance table dari file MFD crosswalk
* Jalankan sekali, hasilnya digunakan oleh semua baseline
* ============================================================

// --- Load MFD 1998-2013 (per provinsi, gabungkan nasional) ---
// Covers: PODES 2003→2005→2008→2011 transitions
frame create mfd_9813
frame change mfd_9813
local provlist 11 12 14 15 16 17 18 19 21 31 32 33 34 35 36 ///
               51 52 53 61 62 63 64 65 71 72 73 74 75 76 81 82 91 94
foreach prov of local provlist {
    local f1 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/`prov'_1998_2013_1.dbf"
    local f2 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/`prov'_2005_2013_1.dbf"
    capture confirm file "`f1'"
    local fname = cond(_rc==0, "`f1'", "`f2'")
    frame create tmp_`prov'
    frame change tmp_`prov'
    import dbase using "`fname'", clear
    frame change mfd_9813
    frameappend tmp_`prov'
}
save "4. cleandata/mfd_1998_2013.dta", replace
frame change default

// --- Load MFD 2010-2015 (per provinsi) ---
// Covers: PODES 2011→2014 transition
frame create mfd_1015
frame change mfd_1015
foreach prov of local provlist {
    local f "00. rawdata/Crosswalks/village_crosswalk_2010_2015/`prov'_2010_podes14_2015.dbf"
    capture confirm file "`f'"
    if _rc == 0 {
        frame create tmp2_`prov'
        frame change tmp2_`prov'
        import dbase using "`f'", clear
        frame change mfd_1015
        frameappend tmp2_`prov'
    }
}
save "4. cleandata/mfd_2010_2015.dta", replace
frame change default

// --- Load MFD 2013-2018 (file tunggal nasional) ---
// Covers: PODES 2014→2018 transition
frame create mfd_1318
frame change mfd_1318
import excel "00. rawdata/Crosswalks/village_crosswalk_2013_2018/desa_2013_2018_1.xls", ///
    firstrow clear
save "4. cleandata/mfd_2013_2018.dta", replace
frame change default

// --- Load MFD 2014-2021 (file histori + hirarki per tahun) ---
// Covers: PODES 2014→2018→2021 transitions
frame create mfd_1421
frame change mfd_1421
import excel "00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/data_histori_2014_2_hingga_2019_2.xlsx", ///
    firstrow clear
save "4. cleandata/mfd_2014_2021.dta", replace
frame change default

// NOTE: Gap 2021→2024 tidak ada crosswalk — ditangani via fuzzy + manual di bawah

* ============================================================
* LANGKAH 1: Load semua wave mentah, gabung jadi satu file panjang
* ============================================================
frame create raw
frame change raw

foreach wave in 2003 2005 2008 2011 2014 2018 2021 2024 {
    frame create w`wave'
    frame change w`wave'
    use "4. cleandata/podes_`wave'_clean.dta", clear
    gen podes_wave = `wave'
    frame change raw
    frameappend w`wave'
}

* ============================================================
* LANGKAH 2: Recode Tipe A — ID berubah karena pemekaran kab/prov
* Gunakan MFD sebagai acuan. Kaltim→Kalut dan Papua 2023 tidak ada
* di crosswalk yang tersedia → recode manual sesuai Bagian 5
* ============================================================

// Kalimantan Utara (prov 65) mekar dari Kaltim (62), berlaku 2012
// Mempengaruhi PODES 2014, 2018, 2021, 2024
local kaltim_old  6407 6409 6410 6411 6471
local kalut_new   6501 6502 6503 6504 6571
forvalues i = 1/5 {
    local old : word `i' of `kaltim_old'
    local new : word `i' of `kalut_new'
    replace desa_id = "`new'" + substr(desa_id, 5, .) ///
        if substr(desa_id, 1, 4) == "`old'" & podes_wave >= 2014
}

// Papua splits (berlaku 2023, mempengaruhi PODES 2024 saja)
// Lihat tabel recode lengkap di Bagian 5 protokol ini
// (implementasi loop serupa Kalimantan di atas)

* ============================================================
* LANGKAH 3: Loop — bangun setiap panel secara independen
* id_universe_{year}.dta = daftar desa di PODES {year}
*   variabel: desa_id, id_b{year}, nama_desa, nama_kec, nama_kab
* ============================================================

foreach base_year in 2003 2005 2008 2011 {

    di as text _newline "================================"
    di as text "Membangun panel_b`base_year'.dta"
    di as text "================================"

    frame copy raw panel_b`base_year'
    frame change panel_b`base_year'

    // Hanya gunakan wave >= base_year (definisi panel ini)
    keep if podes_wave >= `base_year'

    // --- Tier 1: Exact match ID ke universe baseline ---
    merge m:1 desa_id using "4. cleandata/id_universe_`base_year'.dta", ///
        keepusing(id_b`base_year') gen(_m1)

    // --- Tier 2: MFD Crosswalk BPS (otoritatif) ---
    // Pilih crosswalk yang sesuai per wave berdasarkan cakupan (lihat Bagian 3)
    // Contoh chain untuk base_year=2003: wave 2018 → MFD 2013-2018 → MFD 1998-2013
    // Implementasi: merge bertahap per wave atau pre-build concordance table flat
    // (kode rinci bergantung pada struktur variabel aktual di file MFD setelah dibuka)
    // → Setelah Tier 2, sebagian besar desa 2003-2021 sudah teridentifikasi

    // --- Tier 3: Fuzzy — nama_desa + nama_kec + nama_kab (threshold 0.97) ---
    // Utamanya untuk gap 2021→2024; juga backup Tier 2 yang tidak tercakup
    preserve
        keep if _m1 == 1 & missing(id_b`base_year')
        reclink2 nama_desa nama_kec nama_kab ///
            using "4. cleandata/id_universe_`base_year'.dta", ///
            idmaster(desa_id) idusing(id_b`base_year') ///
            minscore(0.97) gen(score_t3)
        keep if score_t3 >= 0.97
        keep desa_id podes_wave id_b`base_year'
        save "3. temp/t3_b`base_year'.dta", replace
    restore
    merge m:1 desa_id podes_wave using "3. temp/t3_b`base_year'.dta", update gen(_m3)

    // --- Tier 4: Fuzzy — nama_desa + nama_kab (threshold 0.95) ---
    preserve
        keep if missing(id_b`base_year')
        reclink2 nama_desa nama_kab ///
            using "4. cleandata/id_universe_`base_year'.dta", ///
            idmaster(desa_id) idusing(id_b`base_year') ///
            minscore(0.95) gen(score_t4)
        keep if score_t4 >= 0.95
        keep desa_id podes_wave id_b`base_year'
        save "3. temp/t4_b`base_year'.dta", replace
    restore
    merge m:1 desa_id podes_wave using "3. temp/t4_b`base_year'.dta", update gen(_m4)

    // --- Tier 5 & 6: Export unmatched untuk manual check ---
    preserve
        keep if missing(id_b`base_year')
        export excel desa_id podes_wave nama_desa nama_kec nama_kab ///
            using "2. log/unmatched_b`base_year'.xlsx", replace firstrow(variables)
        di as error "`=_N' desa unmatched di baseline `base_year' — wajib cek manual"
    restore

    // --- Agregasi Tipe B: desa pecahan dikembalikan ke induk baseline ---
    // (id_parent dari MFD crosswalk harus sudah diisi sebelum tahap ini)
    bysort id_b`base_year' podes_wave: egen conflict = max(conflict_raw)
    bysort id_b`base_year' podes_wave: egen pop      = total(population_raw)
    // Tambah variabel lain: mean untuk rata-rata, sum untuk stok

    // Collapse ke satu observasi per id_b{year} x podes_wave
    collapse (firstnm) conflict pop nama_desa nama_kab, ///
        by(id_b`base_year' podes_wave)

    // --- Diagnostik merge rate per kabupaten ---
    gen kab_id  = substr(id_b`base_year', 1, 4)
    gen matched = !missing(id_b`base_year')
    bysort kab_id podes_wave: egen match_rate = mean(matched)
    qui count if match_rate < 0.95
    if r(N) > 0 {
        di as error "PERINGATAN: match rate < 95% di baseline `base_year':"
        list kab_id podes_wave match_rate if match_rate < 0.95, sep(0) noobs
    }

    save "4. cleandata/panel_b`base_year'.dta", replace
    di as text "Selesai: `=_N' observasi (desa x wave)"
    frame change raw
}

log close
```

**Output yang dihasilkan:**

| File | Universe Desa | Panel | Digunakan di |
|------|--------------|-------|-------------|
| `panel_b2003.dta` | Desa PODES 2003 | 2003–2024 | Analisis utama (`06_analysis_main.do`) |
| `panel_b2005.dta` | Desa PODES 2005 | 2005–2024 | Robustness: panel dimulai 2005 |
| `panel_b2008.dta` | Desa PODES 2008 | 2008–2024 | Robustness: panel dimulai 2008 |
| `panel_b2011.dta` | Desa PODES 2011 | 2011–2024 | Robustness: panel dimulai 2011; selaras peta desa GIS |

---

## 7. Kriteria Keberhasilan

| Metrik | Target | Tindakan jika tidak terpenuhi |
|--------|--------|-------------------------------|
| Match rate per kabupaten | ≥ 95% | Manual review seluruh unmatched di kabupaten itu |
| Match rate nasional | ≥ 98% | Audit ulang recode Tipe A dan fuzzy threshold |
| Unmatched yang tersisa | Dokumentasikan semua | Jangan drop tanpa komentar eksplisit |

Semua keputusan drop atau manual assignment wajib dicatat di:
`2. log/crosswalk_decisions.log` dan `2. log/crosswalk_manual_decisions.xlsx`
