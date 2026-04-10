** merge data PODES 2021 dengan batas desa

// podes21_desa_4.dta. --> bentuk kode desa
*************************************
	clear all
	set more off
 	*cap log close
	*log using data_management, replace

* Set global paths for project folder and data management folder
	gl project "/Users/billytulungen/Desktop/PhD Project"
	gl dmanage "$project/1. data management"
	gl dtaset  "$project/0. dataset"

* Define subfolder structure
	gl do "$dmanage/1. do"
	gl log "$dmanage/2. log"
	gl temp "$dmanage/3. temp"
	gl master "$dmanage/4. temp"
	gl output "$dmanage/5. output"	
	
* Define folder paths for raw PODES data
	gl podes "$dtaset/non-gis/podes" //data PODES
	gl podes11 "$podes/2011" //data PODES 2011
	gl podes14 "$podes/2014" //data PODES 2014
	gl podes18 "$podes/2018" //data PODES 2018
	gl podes21 "$podes/2021" //data PODES 2021
	gl podes24 "$podes/2024/Podes 2024 (Desa)" //data PODES 2024
		
	
	
// STEP 1: Buka PODES 2021 dan buat iddesa
use "$podes21/podes21_desa_4.dta", clear

* Pastikan semua kode wilayah dikonversi ke string berformat nol di depan
gen str2 prov = substr("00" + r101, -2, .)
gen str2 kab  = substr("00" + r102, -2, .)
gen str3 kec  = substr("000" + r103, -3, .)
gen str3 desa = substr("000" + r104, -3, .)

* Gabungkan menjadi iddesa string 10 digit
gen str10 iddesa = prov + kab + kec + desa

drop prov kab kec desa
save "$temp/podes21_id.dta", replace

// STEP 2: Buka shapefile (KRB - desa.dta)
use "$dtaset/gis/gempa bumi/KRB - desa.dta", clear

* Pastikan cc_4 adalah string 10 digit (jangan pakai destring)
tostring cc_4, replace format("%010.0f") force
rename cc_4 iddesa

// STEP 3: Merge berbasis string iddesa
merge 1:1 iddesa using "$temp/podes21_id.dta"

* Cek hasil merge
tab _merge

save "$temp/merge-gis-podes21.dta", replace
	
	keep if _merge == 3
drop _merge
save "$output/peta_desa_with_podes2021.dta", replace
