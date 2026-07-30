********************************************************************************
* Project: PhD Project - Paper 1
* Task: Cleans and Extends World Bank's District Proliferation Crosswalk
* Version: Final Script (Extended to 2025)
* Updated: Fix 2014 DOBs (Muna/Buton splits) and Papua Restructuring 2023
********************************************************************************

clear all
set more off 

* Set working directory
cd "/Users/billytulungen/PhD Project/2. paper 1"

** 1. Import and Clean Initial Crosswalk **

local subfolder "00. rawdata/Crosswalks"
	
import excel ///
    "`subfolder'/District_Proliferation_Crosswalk_Revised_YearEndBPS_v2.xlsx", ///
    clear firstrow
	
drop WB_Combined_Names	
	
rename FAO_Adm_Name FAO_adm_name  
rename Country_Code cross_region_code
rename GAUL_code 	gaul_code

* Standarisasi cross_region_code
replace cross_region_code = subinstr(cross_region_code,"Kota_","",.)

replace cross_region_code = "IDN_Banda_Aceh_73705" if cross_region_code == "IDN_Bandaaceh_73705"
replace cross_region_code = "IDN_Banten_ID.BT_73610_IDN031" if cross_region_code == "IDN_Banten_ID.BT_73610_IDN030"
replace cross_region_code = "IDN_Biak_Numfor_73655" if cross_region_code == "IDN_Biaknumfor_73655"
replace cross_region_code = "IDN_Bintan_73698" if cross_region_code == "IDN_Bintan_18241"
replace cross_region_code = "IDN_Bukittinggi_73716" if cross_region_code == "IDN_Bukitinggi_73716"
replace cross_region_code = "IDN_DI_Yogyakarta_ID.DY_1515_IDN005" if cross_region_code == "IDN_D_I_Yogyakarta_ID.DY_1515_IDN005"
replace cross_region_code = "IDN_DKI_Jakarta_ID.DJ_1516_IDN007" if cross_region_code == "IDN_Dki_Jakarta_ID.DJ_1516_IDN007"
replace cross_region_code = "IDN_Jawa_Timur_ID.TI_1521_IDN009" if cross_region_code == "IDN_Jawa_Timur_ID.JA_1521_IDN009"	
replace cross_region_code = "IDN_Kalimantan_Utara_ID.KU_1519_IDN039" if cross_region_code == "IND_Kalimantan_Utara_ID.KU_1519_IDN039"
replace cross_region_code = "IDN_Kendari_73695" if cross_region_code == "IDN_Kendari_73729"	
replace cross_region_code = "IDN_Kep_Bangka-Belitung_ID.BB_73609_IDN004" if cross_region_code == "IDN_Bangka_Belitung_ID.BB_73609_IDN004"
replace cross_region_code = "IDN_Kep_Siau_Tagulandang_Biaro_18296" if cross_region_code == "IDN_Kep._Siau_Tagulandang_Biaro_18296"	
replace cross_region_code = "IDN_Kepulauan_Selayar_18182" if cross_region_code == "IDN_Kepulauan_Selayar_73700.55"
replace cross_region_code = "IDN_Kepulauan_Talaud_73701" if cross_region_code == "IDN_Kepulauan-talaud_73701"	
replace cross_region_code = "IDN_Limapuluh_18208" if cross_region_code == "IDN_Limapuluhkoto_18208"
replace cross_region_code = "IDN_Lubuklinggau_73734" if cross_region_code == "IDN_Lubuk_Linggau_73734"	
replace cross_region_code = "IDN_Maluku_Utara_ID.MU_73616_IDN016" if cross_region_code == "IDN_Maluku_Utara_ID.LA_73616_IDN016"
replace cross_region_code = "IDN_Muara_Enim_73802" if cross_region_code == "IDN_Muara_Eenim_73802"	
replace cross_region_code = "IDN_Nanggroe_Aceh_Darussala_ID.AD_1512_IDN020" if cross_region_code == "IDN_Nangroe_Aceh_Darussalam_ID.AD_1512_IDN020"
replace cross_region_code = "IDN_Nusa_Tenggara_Barat_ID.NB_1528_IDN022" if cross_region_code == "IDN_Nusa_Tenggara_Barat_ID.NB_1528_IDN021"	
replace cross_region_code = "IDN_Nusa_Tenggara_Timur_ID.NT_1529_IDN025" if cross_region_code == "IDN_Nusa_Tenggara_Timur_ID.NT_1529_IDN022"	
replace cross_region_code = "IDN_Pangkajene_Kepulauan_18179" if cross_region_code == "IDN_Pangkajene_Dan_Kepulauan_18179"	
replace cross_region_code = "IDN_Pangkal_Pinang_73742" if cross_region_code == "IDN_Pangkalpinang_73742"	
replace cross_region_code = "IDN_Papua_ID.PA_73617_IDN030" if cross_region_code == "IDN_Papua_ID.PA_73617_IDN029"	
replace cross_region_code = "IDN_Sulawesi_Selatan_ID.SS_73620_IDN021" if cross_region_code == "IDN_Sulawesi_Selatan_ID.SS_73620_IDN020"	
replace cross_region_code = "IDN_Sulawesi_Tengah_ID.ST_1532_IDN023" if cross_region_code == "IDN_Sulawesi_Tengah_ID.ST_1532_IDN021"	
replace cross_region_code = "IDN_Sulawesi_Tenggara_ID.TE_1533_IDN029" if cross_region_code == "IDN_Sulawesi_Tenggara_ID.TE_1533_IDN022"	
replace cross_region_code = "IDN_Sulawesi_Utara_ID.SU_1537_IDN024" if cross_region_code == "IDN_Sulawesi_Utara_ID.SU_73621_IDN023"	
replace cross_region_code = "IDN_Sumatera_Barat_ID.BR_1535_IDN026" if cross_region_code == "IDN_Sumatera_Barat_ID.SB_1535_IDN024"	
replace cross_region_code = "IDN_Sumatera_Selatan_ID.SM_73622_IDN027" if cross_region_code == "IDN_Sumatera_Selatan_ID.SM_73622_IDN025"	
replace cross_region_code = "IDN_Sumatera_Utara_ID.SA_73621_IDN028" if cross_region_code == "IDN_Sumatera_Utara_ID.SA_1537_IDN026"
replace cross_region_code = "IDN_Tanah_Bumbu_73860" if cross_region_code == "IDN_Tanah_bumbu_73860"
replace cross_region_code = "IDN_Tanah_Datar_18215" if cross_region_code == "IDN_Tanahdatar_18215"
replace cross_region_code = "IDN_Tanjung_Jabung_Barat_73862" if cross_region_code == "IDN_Tanjungjabung_Barat_73862"

replace bps_2008 = 6400 if cross_region_code == "IND_Kalimantan_Utara_ID.KU_1519_IDN039" & mi(bps_2008)

** 2. Penyelamatan DOB 2014 & Pembersihan Awal **

* Inisialisasi identitas DOB 2014 agar tidak terhapus filter missing code
replace cross_region_code = "IDN_Muna_Barat_7413" if strpos(FAO_adm_name, "Muna Barat") > 0
replace cross_region_code = "IDN_Buton_Tengah_7414" if strpos(FAO_adm_name, "Buton Tengah") > 0
replace cross_region_code = "IDN_Buton_Selatan_7415" if strpos(FAO_adm_name, "Buton Selatan") > 0

drop if mi(cross_region_code)

* Melengkapi missing bps_2008 (Carry Forward/Backward internal)
replace bps_2008 = bps_2007 if mi(bps_2008) & bps_2007 == bps_2009

** 3. Ekstensi Variabel KODE dan NAMA (2015 - 2025) **

* Inisialisasi awal menggunakan Carry Forward dari tahun sebelumnya
forval y = 2015/2025 {
    local prev = `y' - 1
    gen bps_`y' = bps_`prev'
    gen name_`y' = name_`prev'
}

** 4. Koreksi Pemekaran Muna & Buton (Mulai Efektif 2015) **
* (Tahun 2014 kebawah tetap mengikuti kode & nama induk)

forval y = 2015/2025 {
    * Muna Barat (Pemekaran dari Muna - 7402)
    replace bps_`y' = 7413 if cross_region_code == "IDN_Muna_Barat_7413"
    replace name_`y' = "Kabupaten Muna Barat" if cross_region_code == "IDN_Muna_Barat_7413"
    
    * Buton Tengah (Pemekaran dari Buton - 7404)
    replace bps_`y' = 7414 if cross_region_code == "IDN_Buton_Tengah_7414"
    replace name_`y' = "Kabupaten Buton Tengah" if cross_region_code == "IDN_Buton_Tengah_7414"
    
    * Buton Selatan (Pemekaran dari Buton - 7404)
    replace bps_`y' = 7415 if cross_region_code == "IDN_Buton_Selatan_7415"
    replace name_`y' = "Kabupaten Buton Selatan" if cross_region_code == "IDN_Buton_Selatan_7415"
}

** 5. Restrukturisasi Papua (Efektif Sejak 2023) **

forval y = 2023/2025 {
    
    * A. PAPUA INDUK (Berubah dari 94xx menjadi 91xx)
    * Logika: Kurangi 300 dari prefix 94xx (misal 9403 Jayapura jadi 9103)
    replace bps_`y' = bps_2022 - 300 if floor(bps_2022/100) == 94
    
    * B. PAPUA SELATAN (Kode Provinsi Baru: 93)
    replace bps_`y' = 9301 if bps_2022 == 9401 // Merauke
    replace bps_`y' = 9302 if bps_2022 == 9413 // Boven Digoel
    replace bps_`y' = 9303 if bps_2022 == 9414 // Mappi
    replace bps_`y' = 9304 if bps_2022 == 9415 // Asmat

    * C. PAPUA TENGAH (Kode Provinsi Baru: 94)
    replace bps_`y' = 9401 if bps_2022 == 9404 // Nabire
    replace bps_`y' = 9402 if bps_2022 == 9407 // Puncak Jaya
    replace bps_`y' = 9403 if bps_2022 == 9408 // Paniai
    replace bps_`y' = 9404 if bps_2022 == 9409 // Mimika
    replace bps_`y' = 9405 if bps_2022 == 9431 // Puncak
    replace bps_`y' = 9406 if bps_2022 == 9432 // Dogiyai
    replace bps_`y' = 9407 if bps_2022 == 9433 // Intan Jaya
    replace bps_`y' = 9408 if bps_2022 == 9434 // Deiyai

    * D. PAPUA PEGUNUNGAN (Kode Provinsi Baru: 95)
    replace bps_`y' = 9501 if bps_2022 == 9402 // Jayawijaya
    replace bps_`y' = 9502 if bps_2022 == 9412 // Peg. Bintang
    replace bps_`y' = 9503 if bps_2022 == 9416 // Yahukimo
    replace bps_`y' = 9504 if bps_2022 == 9418 // Tolikara
    replace bps_`y' = 9505 if bps_2022 == 9429 // Mamberamo Tengah
    replace bps_`y' = 9506 if bps_2022 == 9430 // Yalimo
    replace bps_`y' = 9507 if bps_2022 == 9427 // Lanny Jaya
    replace bps_`y' = 9508 if bps_2022 == 9428 // Nduga

    * E. PAPUA BARAT DAYA (Kode Provinsi Baru: 96)
    replace bps_`y' = 9601 if bps_2022 == 9201 // Sorong
    replace bps_`y' = 9602 if bps_2022 == 9204 // Sorong Selatan
    replace bps_`y' = 9603 if bps_2022 == 9205 // Raja Ampat
    replace bps_`y' = 9604 if bps_2022 == 9209 // Tambrauw
    replace bps_`y' = 9605 if bps_2022 == 9210 // Maybrat
    replace bps_`y' = 9671 if bps_2022 == 9271 // Kota Sorong
}

** 6. Finalisasi Dataset **

* Generate Tahun Pembentukan Definitif
gen year_est = year(Established_Date)
label var year_est "Year Established"

* Simpan hasil pembersihan
save "4. cleandata/district_crosswalk", replace
