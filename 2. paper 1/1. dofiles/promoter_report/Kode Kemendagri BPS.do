clear all

* ==============================================================================
* TAHAP 1: PREPARASI DATA KEMENDAGRI (PEMECAHAN 4, 6, 10 DIGIT)
* ==============================================================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/Kode Relasi BPS Kemendagri/Kepmendagri 2025 Pemutahiran Data .dta", clear

* Hapus spasi dan titik untuk mendapatkan kode numerik murni (digit lurus)
gen kode_clean = ustrregexra(Kode, "[^0-9]", "")
drop if kode_clean == ""
gen len = length(kode_clean)

* --- Master Kabupaten/Kota (4 Digit) ---
preserve
keep if len == 4
rename kode_clean kode_kabkota
* Menghilangkan nomor urut pada nama (misal "1. Aceh Selatan" -> "Aceh Selatan")
replace ProvinsiKabupatenKota = ustrregexra(ProvinsiKabupatenKota, "^[0-9]+[\.\s]+", "")
keep kode_kabkota ProvinsiKabupatenKota Keterangan
rename ProvinsiKabupatenKota nama_kab_dagri
rename Keterangan ket_kab
duplicates drop kode_kabkota, force
save "master_kab.dta", replace
restore

* --- Master Kecamatan (6 Digit) ---
preserve
keep if len == 6
rename kode_clean kode_kec
replace Kecamatan = ustrregexra(Kecamatan, "^[0-9]+[\.\s]+", "")
keep kode_kec Kecamatan Keterangan
rename Kecamatan nama_kec_dagri
rename Keterangan ket_kec
duplicates drop kode_kec, force
save "master_kec.dta", replace
restore

* --- Master Desa/Kelurahan (10 Digit) ---
preserve
keep if len == 10
rename kode_clean kode_desa
gen nama_desa_dagri = Desa
replace nama_desa_dagri = Kelurahan if (Desa == "" | Desa == "-") & Kelurahan != ""
replace nama_desa_dagri = ustrregexra(nama_desa_dagri, "^[0-9]+[\.\s]+", "")
keep kode_desa nama_desa_dagri Keterangan
rename Keterangan ket_desa
duplicates drop kode_desa, force
save "master_desa.dta", replace
restore


* ==============================================================================
* TAHAP 2: BUKA DATA RELASI BPS TERBARU (KODE_WILAYAH_2025)
* ==============================================================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/Kode Relasi BPS Kemendagri/kode_wilayah_2025.dta", clear

* Konversi tipe data ID Dagri menjadi format string yang presisi (tanpa koma/saintifik)
capture tostring kode_kabkota, format("%04.0f") replace force
capture tostring kode_kec, format("%06.0f") replace force
capture tostring kode_desa, format("%010.0f") replace force

* Bersihkan sisa karakter aneh / titik jika sebelumnya berformat string
replace kode_kabkota = ustrregexra(kode_kabkota, "[^0-9]", "")
replace kode_kec = ustrregexra(kode_kec, "[^0-9]", "")
replace kode_desa = ustrregexra(kode_desa, "[^0-9]", "")

* Pastikan kode BPS juga bersih 10 digit
capture tostring kode_bps, format("%010.0f") replace force
replace kode_bps = ustrregexra(kode_bps, "[^0-9]", "")


* ==============================================================================
* TAHAP 3: MERGE DATA KETERANGAN & NAMA DAGRI 
* ==============================================================================
* Karena ID sudah sama-sama lurus (4, 6, 10 digit), data dijamin akan menempel!

* Merge Kabupaten/Kota
merge m:1 kode_kabkota using "master_kab.dta", keep(master match) nogen
* Merge Kecamatan
merge m:1 kode_kec using "master_kec.dta", keep(master match) nogen
* Merge Desa/Kelurahan
merge m:1 kode_desa using "master_desa.dta", keep(master match) generate(_merge_desa)

* Tampilkan log kesuksesan merge desa
di "=== HASIL MERGE LEVEL DESA KEMENDAGRI ==="
tab _merge_desa

* Hapus file temp dari memori PC
erase "master_kab.dta"
erase "master_kec.dta"
erase "master_desa.dta"


* ==============================================================================
* TAHAP 4: PERAPIHAN VARIABEL & CEK DATA
* ==============================================================================
* Buktikan Keterangan Kemendagri berhasil masuk:
di "=== JUMLAH KETERANGAN DESA YANG DITARIK ==="
count if ket_desa != ""

* Pertahankan variabel penting Kemendagri dan BPS
order kode_prov kode_prov_bps kode_kabkota kode_kec kode_desa kode_bps ///
      nama_prov_dagri nama_prov_bps nama_kabkota nama_kec nama_desa_kel ///
      nama_kab_dagri nama_kec_dagri nama_desa_dagri ///
      ket_kab ket_kec ket_desa tipe_wilayah flag_no_bps
	  
* ==============================================================================
* TAHAP 5: TEXT PARSING - MENGEKSTRAK INFORMASI (TERMASUK TAHUN) DARI KETERANGAN
* ==============================================================================

* 1. Seragamkan teks menjadi huruf kecil (lowercase) agar mudah dibaca Regex
gen ket_lower = strlower(ket_desa)

* ------------------------------------------------------------------------------
* A. IDENTIFIKASI JENIS PERISTIWA (DUMMY VARIABLES)
* ------------------------------------------------------------------------------
* Flag 1: Desa hasil Pemekaran (Split)
gen is_pemekaran = ustrregexm(ket_lower, "pemekaran|pecahan|dibentuk dari")

* Flag 2: Perubahan Nama Desa
gen is_ganti_nama = ustrregexm(ket_lower, "perbaikan nama|perubahan nama|semula bernama|berubah menjadi")

* Flag 3: Pindah Wilayah Administrasi (Pindah Kecamatan / Kabupaten)
gen is_pindah_wilayah = ustrregexm(ket_lower, "masuk wilayah|pindah ke|dialihkan ke|penyesuaian wilayah")


* ------------------------------------------------------------------------------
* B. EKSTRAKSI NAMA DESA PARENT (DESA INDUK)
* ------------------------------------------------------------------------------
gen parent_desa_ekstrak = ""

* Skenario 1: "... pemekaran dari desa [NAMA DESA]"
replace parent_desa_ekstrak = ustrregexs(1) if ustrregexm(ket_lower, "dari desa ([a-z0-9\s]+)")

* Skenario 2: "... semula bernama desa [NAMA DESA]"
replace parent_desa_ekstrak = ustrregexs(1) if ustrregexm(ket_lower, "semula (?:bernama |nama )?desa ([a-z0-9\s]+)") & parent_desa_ekstrak == ""

* Rapikan teks hasil ekstraksi (Title Case)
replace parent_desa_ekstrak = strproper(trim(parent_desa_ekstrak))


* ------------------------------------------------------------------------------
* C. DETEKSI PINDAH KECAMATAN / KABUPATEN (BERDASARKAN KODE ID)
* ------------------------------------------------------------------------------
* 1. Cek apakah Kode Provinsi BPS vs Dagri berbeda
gen pindah_prov = (kode_prov_bps != kode_prov_dagri) & (kode_prov_dagri != "")

* 2. Cek apakah Kode Kab/Kota BPS vs Dagri berbeda
gen pindah_kab = (kode_kab_bps != kode_kab_dagri) & (kode_kab_dagri != "")

* 3. Cek apakah Kode Kecamatan BPS vs Dagri berbeda (Cek 6 digit awal)
gen pindah_kec = (substr(kode_kec_bps,1,6) != kode_kec_dagri) & (kode_kec_dagri != "")


* ------------------------------------------------------------------------------
* D. EKSTRAKSI TAHUN PERISTIWA (PEMEKARAN / PINDAH / GANTI NAMA)
* ------------------------------------------------------------------------------
* Menangkap 4 digit angka berurutan di kisaran tahun 1990 - 2029
gen tahun_peristiwa_str = ""
replace tahun_peristiwa_str = ustrregexs(1) if ustrregexm(ket_lower, "(19[9][0-9]|20[0-2][0-9])")

* Ubah menjadi tipe data numerik (angka) agar bisa diolah untuk analisis
destring tahun_peristiwa_str, generate(tahun_peristiwa)
drop tahun_peristiwa_str

label var tahun_peristiwa "Tahun peristiwa/pemekaran (Ekstraksi dari Dagri)"


* ------------------------------------------------------------------------------
* FINALISASI
* ------------------------------------------------------------------------------
* Bersihkan variabel temporary
drop ket_lower

* Tampilkan rekapitulasi peristiwa di layar
di "=== STATISTIK RIWAYAT PEMUTAKHIRAN KEMENDAGRI (LEVEL DESA) ==="
tab is_pemekaran
tab is_ganti_nama
tab is_pindah_wilayah

di "=== DISTRIBUSI TAHUN PEMEKARAN / PERUBAHAN ==="
tab tahun_peristiwa

di "=== DESA YANG PINDAH KECAMATAN BERDASARKAN ID ==="
tab pindah_kec
* Jika ingin disimpan sebagai dta yang sudah komplit dengan Dagri:
save "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata/kode_wilayah_2025_lengkap_dagri.dta", replace


