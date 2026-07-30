* ==============================================================================
* 1. IMPORT DATA CSV (PANEL MMI)
* ==============================================================================
* Pastikan path file sesuai dengan lokasi di komputer Anda
import delimited "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/output_mmi_simplified/Panel_Data_MMI_Desa_Gabungan.csv", clear varnames(1)

* (Opsional) Cek tipe data awal
describe

* ==============================================================================
* 2. GENERATE ID DESA (10 DIGIT STRING)
* ==============================================================================
* Konversi variabel kode wilayah menjadi string agar bisa digabung
* Note: Jika variabel sudah string, perintah ini tidak akan error (force)
tostring provno kabkotno kecno desano, replace

* Bersihkan spasi jika ada
replace provno = trim(provno)
replace kabkotno = trim(kabkotno)
replace kecno = trim(kecno)
replace desano = trim(desano)

* Lakukan Padding (Tambah nol di depan)
* Provinsi & KabKot (Target: 2 digit)
replace provno = "0" + provno if length(provno) == 1
replace kabkotno = "0" + kabkotno if length(kabkotno) == 1

* Kecamatan & Desa (Target: 3 digit)
replace kecno = "0" + kecno if length(kecno) == 2
replace kecno = "00" + kecno if length(kecno) == 1

replace desano = "0" + desano if length(desano) == 2
replace desano = "00" + desano if length(desano) == 1

* Gabungkan menjadi ID Desa Unik
gen id_desa = provno + kabkotno + kecno + desano

* Pastikan ID Desa tersimpan sebagai string
tostring id_desa, replace

* Labeling (Opsional)
label var id_desa "Kode Desa BPS (10 Digit)"

* ==============================================================================
* 3. MEMBUAT MASTER DATA (UNIQUE VILLAGE)
* ==============================================================================
* Karena file asli adalah Panel (Desa x Tahun), kita perlu membuang duplikat
* agar menjadi Master File (hanya daftar desa).

* Simpan variabel identitas saja (Sesuaikan nama kolom dengan CSV Anda)
* Biasanya: id_desa, nama wilayah, dan variabel time-invariant lainnya
keep id_desa n_event mmi_max tahun_data

* Hapus duplikat berdasarkan ID Desa
duplicates drop id_desa, force

* Cek apakah sudah unik (hasil harus 0 duplicates)
duplicates report id_desa

rename tahun_data tahun 

* ==============================================================================
* 4. SAVE MASTER FILE
* ==============================================================================
* Simpan dalam format Stata (.dta) untuk master merge nanti
save "/Users/billytulungen/PhD Project/2. paper 1/00. master/master_id_desa_mmi.dta", replace

* Jika ingin menyimpan juga versi CSV-nya:
* export delimited "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/output_mmi_simplified/master_id_desa_mmi.csv", replace

di "✅ SUKSES! Master file ID Desa berhasil disimpan."
