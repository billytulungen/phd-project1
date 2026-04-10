* ==========================================
* PODES 2024
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta", clear

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename nama_prov nm_prov
rename nama_kab nm_kab
rename nama_kec nm_kec
rename nama_desa nm_desa

* Generate ulang ID Desa Gabungan (10 digit)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2024/podes2024_clean.dta", replace


* ==========================================
* PODES 2021
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2021/podes21_desa_1.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2021/podes2021_clean.dta", replace 


* ==========================================
* PODES 2018
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2018/podes18.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2018/podes2018_clean.dta", replace 


* ==========================================
* PODES 2014
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2014/podes14.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2014/podes2014_clean.dta", replace 


* ==========================================
* PODES 2011 (Asli Numeric, ada variabel bawaan 'iddesa' str10)
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2011/podes11.dta", clear

tostring kode_pro, gen(id_prov) format(%02.0f)
tostring kode_kab, gen(id_kab) format(%02.0f)
tostring kode_kec, gen(id_kec) format(%03.0f)
tostring kode_des, gen(id_desa) format(%03.0f)
rename nama_pro nm_prov
rename nama_kab nm_kab
rename nama_kec nm_kec
rename nama_des nm_desa

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2011/podes2011_clean.dta", replace


* ==========================================
* PODES 2008
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2008/podes08.dta", clear

rename prop id_prov
rename kab id_kab
rename kec id_kec
rename desa id_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""
gen nm_desa = ""

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2008/podes2008_clean.dta", replace


* ==========================================
* PODES 2005
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2005/podes05.dta", clear

rename r101b id_prov
rename r102b id_kab
rename r103b id_kec
rename r104b id_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""
gen nm_desa = ""

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2005/podes2005_clean.dta", replace


* ==========================================
* PODES 2003
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes03.dta", clear

rename prop id_prov
rename kab id_kab
rename kec id_kec
rename desa id_desa
rename nama nm_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes2003_clean.dta", replace


* ==========================================
* PODES 2000 (Asli Numeric)
* ==========================================
use "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2000/podes99.dta", clear

* Note: BPS menggunakan prop98 dan prop (untuk 1999). Kita pakai wilayah 1999
tostring prop, gen(id_prov) format(%02.0f)
tostring kab, gen(id_kab) format(%02.0f)
tostring kec, gen(id_kec) format(%03.0f)
tostring desa, gen(id_desa) format(%03.0f)
rename nama nm_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""

gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Memberikan label pada variabel
label variable iddesa_gab "ID Desa Gabungan (10 Digit)"
label variable id_prov "Kode Provinsi"
label variable id_kab "Kode Kabupaten/Kota"
label variable id_kec "Kode Kecamatan"
label variable id_desa "Kode Desa/Kelurahan"
label variable nm_prov "Nama Provinsi"
label variable nm_kab "Nama Kabupaten/Kota"
label variable nm_kec "Nama Kecamatan"
label variable nm_desa "Nama Desa/Kelurahan"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa
save "/Users/billytulungen/Downloads/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2000/podes2000_clean.dta", replace
