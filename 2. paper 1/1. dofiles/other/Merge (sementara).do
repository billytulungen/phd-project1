* ==============================================================================
* DO-FILE: HYBRID MERGE (MMI DARI CSV, SISANYA DARI DTA)
* ==============================================================================
clear all
set more off

* ------------------------------------------------------------------------------
* 1. DEFINISI PATH (Pastikan path CSV MMI benar)
* ------------------------------------------------------------------------------
* File DTA (Sudah Benar)
local path_krb      "/Users/billytulungen/PhD Project/2. paper 1/00. master/KRB Desa.dta"
local path_acled    "/Users/billytulungen/PhD Project/2. paper 1/00. master/master_id_desa_acled.dta"

* File CSV (GUNAKAN INI UNTUK MMI AGAR TAHUN LENGKAP)
local path_mmi_csv  "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/output_mmi_simplified/Panel_Data_MMI_Desa_Gabungan.csv"

* Output
local output_file   "/Users/billytulungen/PhD Project/2. paper 1/00. master/Final_Dataset_Merged_Fix.dta"

* ------------------------------------------------------------------------------
* 2. SIAPKAN DATA KRB (DARI DTA)
* ------------------------------------------------------------------------------
di ">>> [1/4] MEMPROSES KRB (Dari DTA)..."
use "`path_krb'", clear
capture rename kode_bps id_desa

* Standarisasi ID String
capture confirm numeric variable id_desa
if _rc == 0 {
    tostring id_desa, replace format(%15.0f) force
}
replace id_desa = trim(id_desa)

duplicates drop id_desa, force
sort id_desa
tempfile data_krb
save `data_krb'

* ------------------------------------------------------------------------------
* 3. SIAPKAN DATA ACLED (DARI DTA)
* ------------------------------------------------------------------------------
di ">>> [2/4] MEMPROSES ACLED (Dari DTA)..."
use "`path_acled'", clear
capture rename kode_bps id_desa
capture rename tahun_data tahun

* Standarisasi ID String
capture confirm numeric variable id_desa
if _rc == 0 {
    tostring id_desa, replace format(%15.0f) force
}
replace id_desa = trim(id_desa)

* Filter Tahun (2015-2024)
capture destring tahun, replace force
keep if tahun >= 2015 & tahun <= 2024

collapse (sum) conflict_count, by(id_desa tahun)
sort id_desa tahun
tempfile data_acled
save `data_acled'

* ------------------------------------------------------------------------------
* 4. SIAPKAN DATA MMI (IMPORT ULANG DARI CSV) - SOLUSI ERROR KOSONG
* ------------------------------------------------------------------------------
di ">>> [3/4] MEMPROSES MMI (Import Ulang dari CSV agar Tahun Lengkap)..."
import delimited "`path_mmi_csv'", clear varnames(1)

* A. Konstruksi ID Desa Manual (Agar format String 10 digit sempurna)
* Kita harus menggabungkan prov+kab+kec+desa
tostring provno kabkotno kecno desano, replace force

* Padding (Menambah angka 0 di depan jika digit kurang)
replace provno   = "0" + trim(provno)   if length(trim(provno)) == 1
replace kabkotno = "0" + trim(kabkotno) if length(trim(kabkotno)) == 1
replace kecno    = "0" + trim(kecno)    if length(trim(kecno)) == 2
replace kecno    = "00" + trim(kecno)   if length(trim(kecno)) == 1
replace desano   = "0" + trim(desano)   if length(trim(desano)) == 2
replace desano   = "00" + trim(desano)  if length(trim(desano)) == 1

gen id_desa = provno + kabkotno + kecno + desano
replace id_desa = trim(id_desa)

* B. Filter Tahun (2014-2024)
* Di CSV biasanya namanya 'tahun', kita pastikan jadi angka
capture rename tahun_data tahun
capture destring tahun, replace force
keep if tahun >= 2014 & tahun <= 2024

* C. Aggregasi (Max Gempa per tahun)
capture destring mmi_max, replace force
collapse (max) mmi_max, by(id_desa tahun)

sort id_desa tahun

* ------------------------------------------------------------------------------
* 5. PROSES MERGE
* ------------------------------------------------------------------------------
di ">>> [4/4] MELAKUKAN MERGE..."

* Merge 1: MMI (Master) + ACLED (Using)
merge 1:1 id_desa tahun using `data_acled'

* Isi 0 jika desa ada gempa tapi tidak ada konflik
replace conflict_count = 0 if _merge == 1

* Drop jika hanya ada di ACLED (Using only - Data konflik tanpa data gempa)
drop if _merge == 2
drop _merge

* Merge 2: Hasil + KRB (Using)
merge m:1 id_desa using `data_krb'

* Keep Matched (Desa yang punya data Gempa DAN data KRB)
keep if _merge == 3
drop _merge

* ------------------------------------------------------------------------------
* 6. FINALISASI
* ------------------------------------------------------------------------------
order id_desa tahun mmi_max conflict_count krb_mean krb_max
sort id_desa tahun

* Setup Panel Data
capture drop id_desa_num
encode id_desa, gen(id_desa_num)
xtset id_desa_num tahun

di "✅ SUKSES! File Final tersimpan di:"
di "`output_file'"
save "`output_file'", replace

* Cek sekilas isi data (Pastikan tahun 2014-2024 muncul)
tab tahun
