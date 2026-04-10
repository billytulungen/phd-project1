**********************************************************************
/* 	DISSERTATION													*/			
/* 	"SHOCKS FROM THE GROUND UP: THE SOCIAL CAPITAL AND SPATIAL		*/
/* 	CONSEQUENCES OF EARTHQUAKE IN 		INDONESIA"					*/
/* 	Authors: Billy Thandy Tulungen, M. Halley Yudhistira			*/
/*				& Jahen Rezki										*/ 		
/*																	*/
/*	Name		: Billy Thandy Tulungen								*/
/*	NPM			: 2206125366										*/
/* 	Created		: 17 Juni 2025										*/
/* 	Updated		: 17 Juni 2025										*/
/*																	*/
**********************************************************************

	
**************************************
*		 DATA MANAGEMENT 			**
**************************************
	clear all
	set more off
 	*cap log close
	*log using data_management, replace

* Set global paths for project folder and data management folder
	gl project "/Users/ekaprisytiawagiu/Downloads/phd project"
	gl dmanage "$project/0. data management"

* Define subfolder structure
	gl do "$dmanage/1. do"
	gl log "$dmanage/2. log"
	gl raw "$dmanage/3. raw"
	gl temp "$dmanage/4. temp"
	gl master "$dmanage/5. temp"
	gl output "$dmanage/6. output"
	
	
* Define folder paths for raw PODES data
	gl podes "$raw/podes" //data PODES
	gl podes11 "$podes/2011" //data PODES 2011
	gl podes14 "$podes/2014" //data PODES 2014
	gl podes18 "$podes/2018" //data PODES 2018
	gl podes21 "$podes/2021" //data PODES 2021
	gl podes24 "$podes/2024/Podes 2024 (Desa)" //data PODES 2024
	
	
******************************************************
*	 	 Cleaning administrative data		**
******************************************************

** PODES 2011 **
	use "$podes11/podes11.dta", clear
	keep kode_des kode_kab kode_kec kode_pro nama_des nama_kab nama_kec nama_pro
	rename (kode_des kode_kab kode_kec kode_pro nama_des nama_kab nama_kec nama_pro) (kode_desa_2011 kode_kab_2011 kode_kec_2011 kode_prov_2011 nama_desa_2011 nama_kab_2011 nama_kec_2011 nama_prov_2011)
	
	* Standardization Names (Lowercase + Trim Formatting)	*
	*replace nama_desa_2011 = lower(trim(itrim(nama_desa_2011)))
	*replace nama_kec_2011 = lower(trim(itrim(nama_kec_2011)))
	*replace nama_kab_2011 = lower(trim(itrim(nama_kab_2011)))
	*replace nama_prov_2011 = lower(trim(itrim(nama_prov_2011)))
	
	* Convert codes to padded strings (e.g., 1 → "01", 5 → "005")
	*gen kode_prov_str11 = string(kode_prov_2011, "%02.0f")
	*gen kode_kab_str11  = string(kode_kab_2011, "%02.0f")
	*gen kode_kec_str11  = string(kode_kec_2011, "%03.0f")
	*gen kode_desa_str11 = string(kode_desa_2011, "%03.0f")
	
	keep nama_desa_2011 nama_kec_2011 nama_kab_2011 nama_prov_2011 kode_desa_2011 kode_kab_2011 kode_kec_2011 kode_prov_2011
	
	* Save as intermediate dataset
	save "$temp/podes11_id.dta", replace
	
	
	* Concatenate to form full village ID: prov + kab + kec + desa
	*gen iddesa_11 = kode_prov_str11 + kode_kab_str11 + kode_kec_str11 + kode_desa_str11
	

	*gen id_desa_stabil_11 = desa_std_11 + "_" + kec_std_11 + "_" + kab_std_11
	
	
	* Save as intermediate dataset
	save "$temp/podes11_id.dta", replace
	
	
** PODES 2014
	use "$podes14/podes14.dta", clear
	keep r101 r101n r102 r102n r103 r103n r104 r104n
	rename (r101 r101n r102	r102n r103 r103n r104 r104n) (kode_prov_2014 nama_prov_2014 kode_kab_2014 nama_kab_2014 kode_kec_2014 nama_kec_2014 kode_desa_2014 nama_desa_2014)
	
	* Standardization Names (Lowercase + Trim Formatting)	*
	*replace nama_desa_2014 = lower(trim(itrim(nama_desa_2014)))
	*replace nama_kec_2014 = lower(trim(itrim(nama_kec_2014)))
	*replace nama_kab_2014 = lower(trim(itrim(nama_kab_2014)))
	*replace nama_prov_2014 = lower(trim(itrim(nama_prov_2014)))
	
	destring kode_prov_2014 kode_kab_2014 kode_kec_2014 kode_desa_2014, replace force

	* Pad kiri dengan nol jika panjangnya kurang dari seharusnya
	*gen kode_prov_str14 = substr("00", 1, 2 - length(kode_prov_2014)) + kode_prov_2014
	*gen kode_kab_str14  = substr("00", 1, 2 - length(kode_kab_2014))  + kode_kab_2014
	*gen kode_kec_str14  = substr("000", 1, 3 - length(kode_kec_2014)) + kode_kec_2014
	*gen kode_desa_str14 = substr("000", 1, 3 - length(kode_desa_2014)) + kode_desa_2014
	
	
	keep kode_prov_2014 nama_prov_2014 kode_kab_2014 nama_kab_2014 kode_kec_2014 nama_kec_2014 kode_desa_2014 nama_desa_2014
	* Concatenate to form full village ID: prov + kab + kec + desa
	*gen iddesa_14 = kode_prov_str14 + kode_kab_str14 + kode_kec_str14 + kode_desa_str14

	* Save as intermediate dataset
	save "$temp/podes14_id.dta", replace
	
	/* drop duplicate name 
	* province
		use "$temp/podes14_id.dta", clear
		duplicates drop nama_prov_2014, force
		keep nama_prov_2014 kode_prov_2014
		save "$temp/podes14_prov.dta", replace
	* kab/kota
		use "$temp/podes14_id.dta", clear
		duplicates drop nama_kab_2014, force
		keep nama_kab_2014 kode_kab_2014
		save "$temp/podes14_kab.dta", replace
*/
	
	
** PODES 2018
	use "$podes18/podes18.dta", clear
	keep r101 r101n r102 r102n r103 r103n r104 r104n
	rename (r101 r101n r102	r102n r103 r103n r104 r104n) (kode_prov_2018 nama_prov_2018 kode_kab_2018 nama_kab_2018 kode_kec_2018 nama_kec_2018 kode_desa_2018 nama_desa_2018)
	
	* Standardization Names (Lowercase + Trim Formatting)	*
	*replace nama_desa_2018 = lower(trim(itrim(nama_desa_2018)))
	*replace nama_kec_2018 = lower(trim(itrim(nama_kec_2018)))
	*replace nama_kab_2018 = lower(trim(itrim(nama_kab_2018)))
	*replace nama_prov_2018 = lower(trim(itrim(nama_prov_2018)))

	* Pad kiri dengan nol jika panjangnya kurang dari seharusnya
	*gen kode_prov_str18 = substr("00", 1, 2 - length(kode_prov_2018)) + kode_prov_2018
	*gen kode_kab_str18  = substr("00", 1, 2 - length(kode_kab_2018))  + kode_kab_2018
	*gen kode_kec_str18  = substr("000", 1, 3 - length(kode_kec_2018)) + kode_kec_2018
	*gen kode_desa_str18 = substr("000", 1, 3 - length(kode_desa_2018)) + kode_desa_2018

	keep kode_prov_2018 nama_prov_2018 kode_kab_2018 nama_kab_2018 kode_kec_2018 nama_kec_2018 kode_desa_2018 nama_desa_2018
	
	* Concatenate to form full village ID: prov + kab + kec + desa
	*gen iddesa_18 = kode_prov_str18 + kode_kab_str18 + kode_kec_str18 + kode_desa_str18
	
	* Save as intermediate dataset
	save "$temp/podes18_id.dta", replace
	
	/* drop duplicate name 
	* province
		use "$temp/podes18_id.dta", clear
		duplicates drop nama_prov_2018, force
		keep nama_prov_2018 kode_prov_2018
		save "$temp/podes18_prov.dta", replace
	* kab/kota
		use "$temp/podes18_id.dta", clear
		duplicates drop nama_kab_2018, force
		keep nama_kab_2018 kode_kab_2018
		save "$temp/podes18_kab.dta", replace
	*/	
		
** PODES 2021
	use "$podes21/podes21_desa_1.dta", clear
	keep r101 r101n r102 r102n r103 r103n r104 r104n
	rename (r101 r101n r102	r102n r103 r103n r104 r104n)(kode_prov_2021 nama_prov_2021 kode_kab_2021 nama_kab_2021 kode_kec_2021 nama_kec_2021 kode_desa_2021 nama_desa_2021)

	* Standardization Names (Lowercase + Trim Formatting)	*
	*replace nama_desa_2021 = lower(trim(itrim(nama_desa_2021)))
	*replace nama_kec_2021 = lower(trim(itrim(nama_kec_2021)))
	*replace nama_kab_2021 = lower(trim(itrim(nama_kab_2021)))
	*replace nama_prov_2021 = lower(trim(itrim(nama_prov_2021)))

	* Pad kiri dengan nol jika panjangnya kurang dari seharusnya
	*gen kode_prov_str21 = substr("00", 1, 2 - length(kode_prov_2021)) + kode_prov_2021
	*gen kode_kab_str21  = substr("00", 1, 2 - length(kode_kab_2021))  + kode_kab_2021
	*gen kode_kec_str21  = substr("000", 1, 3 - length(kode_kec_2021)) + kode_kec_2021
	*gen kode_desa_str21 = substr("000", 1, 3 - length(kode_desa_2021)) + kode_desa_2021

	keep kode_prov_2021 nama_prov_2021 kode_kab_2021 nama_kab_2021 kode_kec_2021 nama_kec_2021 kode_desa_2021 nama_desa_2021
	
	* Concatenate to form full village ID: prov + kab + kec + desa
	*gen iddesa_21 = kode_prov_str21 + kode_kab_str21 + kode_kec_str21 + kode_desa_str21

	* Save as intermediate dataset
	save "$temp/podes21_id.dta", replace
	
	/* drop duplicate name 
	* province
		use "$temp/podes21_id.dta", clear
		duplicates drop nama_prov_2021, force
		keep nama_prov_2021 kode_prov_2021
		save "$temp/podes21_prov.dta", replace
	* kab/kota
		use "$temp/podes21_id.dta", clear
		duplicates drop nama_kab_2021, force
		keep nama_kab_2021 kode_kab_2021
		save "$temp/podes21_kab.dta", replace
	*/

** PODES 2024
	use "$podes24/podes2024_desa_01.dta", clear
	keep r101 r102 r103 r104 nama_prov nama_kab nama_kec nama_desa
	rename (r101 r102 r103 r104 nama_prov nama_kab nama_kec nama_desa) (kode_prov_2024 kode_kab_2024 kode_kec_2024 kode_desa_2024 nama_prov_2024 nama_kab_2024 nama_kec_2024 nama_desa_2024)
	
	* Standardization Names (Lowercase + Trim Formatting)	*
	*replace nama_desa_2024 = lower(trim(itrim(nama_desa_2024)))
	*replace nama_kec_2024 = lower(trim(itrim(nama_kec_2024)))
	*replace nama_kab_2024 = lower(trim(itrim(nama_kab_2024)))
	*replace nama_prov_2024 = lower(trim(itrim(nama_prov_2024)))

	* Pad kiri dengan nol jika panjangnya kurang dari seharusnya
	*gen kode_prov_str24 = substr("00", 1, 2 - length(kode_prov_2024)) + kode_prov_2024
	*gen kode_kab_str24  = substr("00", 1, 2 - length(kode_kab_2024))  + kode_kab_2024
	*gen kode_kec_str24  = substr("000", 1, 3 - length(kode_kec_2024)) + kode_kec_2024
	*gen kode_desa_str24 = substr("000", 1, 3 - length(kode_desa_2024)) + kode_desa_2024

	keep kode_prov_2024 kode_kab_2024 kode_kec_2024 kode_desa_2024 nama_prov_2024 nama_kab_2024 nama_kec_2024 nama_desa_2024
	
	* Save as intermediate dataset
	save "$temp/podes24_id.dta", replace

*****************************************************************************
* 			Standardization Names (Lowercase + Trim Formatting) 			*
* 				Across All PODES Waves 2011 - 2024  						*
*****************************************************************************
	foreach tahun in 11 14 18 21 24 {
	
	use "$temp/podes`tahun'_id.dta", clear
	replace nama_desa_20`tahun' = lower(trim(itrim(nama_desa_20`tahun')))
	replace nama_kec_20`tahun' = lower(trim(itrim(nama_kec_20`tahun')))
	replace nama_kab_20`tahun' = lower(trim(itrim(nama_kab_20`tahun')))
	replace nama_prov_20`tahun' = lower(trim(itrim(nama_prov_20`tahun')))

	destring kode_prov_20`tahun' kode_kab_20`tahun' kode_kec_20`tahun' kode_desa_20`tahun', replace force

	* Simpan versi standard
	save "$temp/podes`tahun'_id_standard.dta", replace

}
	
*********************************************************
* 			Harmonize Province Names and Codes 			*
* 			Across All PODES Waves Post-2011   			*
*********************************************************

	foreach tahun in 11 14 18 21 24 {
	
	use "$temp/podes`tahun'_id_standard.dta", clear
	
	* Ganti nama provinsi baru ke nama provinsi lama (baseline)
	*replace nama_prov_20`tahun' = "papua" if inlist(nama_prov_20`tahun', "papua selatan", "papua tengah", "papua pegunungan")
	*replace nama_prov_20`tahun' = "papua barat" if nama_prov_20`tahun' == "papua barat daya"
	*replace nama_prov_20`tahun' = "kalimantan timur" if nama_prov_20`tahun' == "kalimantan utara"
	
	* Ganti kode provinsi baru ke kode provinsi lama (baseline)
	*replace kode_prov_20`tahun' = 94 if inlist(kode_prov_20`tahun', 95, 96, 97)   // Papua
	*replace kode_prov_20`tahun' = 91 if kode_prov_20`tahun' == 92                // Papua Barat
	*replace kode_prov_20`tahun' = 64 if kode_prov_20`tahun' == 65                // Kaltim

	gen kode_prov_str`tahun' = string(kode_prov_20`tahun', "%02.0f")
	
	
	* Simpan versi harmonisasi provinsi
	save "$temp/podes`tahun'_id_prov.dta", replace
}
*/
*********************************************************
* 			Harmonize District Names and Codes 			*
* 			Across All PODES Waves Post-2011   			*
*********************************************************

	foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_prov.dta", clear
	gen kode_kab_str`tahun' = string(kode_prov_20`tahun', "%02.0f") + string(kode_kab_20`tahun', "%02.0f")

	
* Simpan versi harmonisasi kab/kota
	save "$temp/podes`tahun'_id_kab.dta", replace
}




*********************************************************
* 			Harmonize Sub-District/Village Names and Codes 		*
* 			Across All PODES Waves Post-2011   			*
*********************************************************


	foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_prov.dta", clear
	gen kode_kec_str`tahun' = ///
    string(kode_prov_20`tahun', "%02.0f") + ///
    string(kode_kab_20`tahun', "%02.0f") + ///
    string(kode_kec_20`tahun', "%03.0f")

	

	
* Simpan versi harmonisasi kecamatan
	save "$temp/podes`tahun'_id_kec.dta", replace
}


foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_kec.dta", clear
	gen kode_desa_str`tahun' = ///
    string(kode_prov_20`tahun', "%02.0f") + ///
    string(kode_kab_20`tahun', "%02.0f") + ///
    string(kode_kec_20`tahun', "%03.0f") + ///
	string(kode_desa_20`tahun', "%03.0f") 
	
	* Simpan versi harmonisasi kecamatan
	save "$temp/podes`tahun'_id_desa.dta", replace

}

*********************************************************
* 			Drop Duplicate ID Province, District/sub	*
* 			Across All PODES Waves Post-2011   			*
*********************************************************

** ID Prov
foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_prov.dta", clear
	duplicates drop kode_prov_str`tahun', force

	
* Simpan versi drop duplicate prov
	save "$temp/podes`tahun'_prov.dta", replace
}

** ID District
foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_kab.dta", clear
	duplicates drop kode_kab_str`tahun', force
	keep kode_kab_str`tahun' nama_kab_20`tahun'
	
* Simpan versi drop duplicate kab
	save "$temp/podes`tahun'_kab.dta", replace
}


** ID sub-district
foreach tahun in 11 14 18 21 24 {
	use "$temp/podes`tahun'_id_kec.dta", clear
	duplicates drop kode_kec_str`tahun', force
	keep kode_kec_str`tahun' nama_kec_20`tahun'
	
* Simpan versi drop duplicate kab
	save "$temp/podes`tahun'_kec.dta", replace
}


*********************************************************
* 			Merge ID DESA								*
* 			Across All PODES Waves Post-2011   			*
*********************************************************

*--------------------------------------------------------------*
* 1. Set direktori output
*--------------------------------------------------------------*
global pprov "$temp/0.panel_nama_kode_desa_str_per_provinsi_full"
cap mkdir "$pprov"

*--------------------------------------------------------------*
* 2. Loop per provinsi
*--------------------------------------------------------------*
foreach p in 11 12 13 14 15 16 17 18 19 21 31 32 33 34 35 36 51 52 53 61 62 63 64 65 71 72 73 74 75 76 81 82 91 92 94 95 96 97 {

    display "🔄 Mengolah provinsi `p'"

    * === Ambil data dari tahun 2011 === *
    use "$temp/podes11_id_desa.dta", clear
    keep if kode_prov_2011 == `p'
    gen kode_desa_str_2011 = kode_desa_str11
    rename kode_desa_str11 kode_desa_str
    keep kode_desa_str kode_desa_str_2011 nama_desa_2011 nama_kec_2011
    tempfile merged
    save `merged', replace

    * === Gabungkan tahun lainnya secara penuh === *
    foreach tahun in 14 18 21 24 {
        use "$temp/podes`tahun'_id_desa.dta", clear
        keep if kode_prov_20`tahun' == `p'

        gen kode_desa_str_`tahun' = kode_desa_str`tahun'
        rename kode_desa_str`tahun' kode_desa_str
        gen nama_desa_`tahun' = nama_desa_20`tahun'
        gen nama_kec_`tahun'  = nama_kec_20`tahun'
        keep kode_desa_str kode_desa_str_`tahun' nama_desa_`tahun' nama_kec_`tahun'

        merge 1:1 kode_desa_str using `merged', keep(1 2 3) nogen
        tempfile updated
        save `updated', replace
        copy "`updated'" "`merged'", replace
    }

    * Load hasil akhir
    use `merged', clear

    * Susun dan simpan
    order kode_desa_str ///
          kode_desa_str_2011 nama_desa_2011 nama_kec_2011 ///
          kode_desa_str_14   nama_desa_14   nama_kec_14   ///
          kode_desa_str_18   nama_desa_18   nama_kec_18   ///
          kode_desa_str_21   nama_desa_21   nama_kec_21   ///
          kode_desa_str_24   nama_desa_24   nama_kec_24

    save "$pprov/prov_`p'_panel_kodestr_full.dta", replace
    display "✅ Selesai: Provinsi `p' disimpan (dengan semua kode & nama desa per tahun)"
}


