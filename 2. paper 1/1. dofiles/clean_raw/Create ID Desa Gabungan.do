
**# 2024
* ==========================================
* PODES 2024
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta", clear

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename nama_prov nm_prov
rename nama_kab nm_kab
rename nama_kec nm_kec
rename nama_desa nm_desa

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2024/podes2024_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2024/podes2024_iddesa_gab.csv", replace


**# 2021
* ==========================================
* PODES 2021
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2021/podes21_desa_1.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2021/podes2021_iddesa_gab.dta", replace 
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2021/podes2021_iddesa_gab.csv", replace 


**# 2018
* ==========================================
* PODES 2018
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2018/podes18.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2018/podes2018_iddesa_gab.dta", replace 
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2018/podes2018_iddesa_gab.csv", replace 


**# 2014
* ==========================================
* PODES 2014
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2014/podes14.dta", clear  

rename r101 id_prov
rename r102 id_kab
rename r103 id_kec
rename r104 id_desa
rename r101n nm_prov
rename r102n nm_kab
rename r103n nm_kec
rename r104n nm_desa

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2014/podes2014_iddesa_gab.dta", replace 
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2014/podes2014_iddesa_gab.csv", replace 


**# 2011
* ==========================================
* PODES 2011
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2011/podes11.dta", clear

* Originally Numeric, convert to string with leading zeros
tostring kode_pro, gen(id_prov) format(%02.0f)
tostring kode_kab, gen(id_kab) format(%02.0f)
tostring kode_kec, gen(id_kec) format(%03.0f)
tostring kode_des, gen(id_desa) format(%03.0f)
rename nama_pro nm_prov
rename nama_kab nm_kab
rename nama_kec nm_kec
rename nama_des nm_desa

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2011/podes2011_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2011/podes2011_iddesa_gab.csv", replace


**# 2008
* ==========================================
* PODES 2008
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2008/podes08.dta", clear

rename prop id_prov
rename kab id_kab
rename kec id_kec
rename desa id_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""
gen nm_desa = ""

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2008/podes2008_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2008/podes2008_iddesa_gab.csv", replace


**# 2005
* ==========================================
* PODES 2005
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2005/podes05.dta", clear

rename r101b id_prov
rename r102b id_kab
rename r103b id_kec
rename r104b id_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""
gen nm_desa = ""

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv", replace


**# 2003
* ==========================================
* PODES 2003
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes03.dta", clear

rename prop id_prov
rename kab id_kab
rename kec id_kec
rename desa id_desa
rename nama nm_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.csv", replace


**# 2000
* ==========================================
* PODES 2000
* ==========================================
use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2000/podes99.dta", clear

* Note: BPS uses prop98 and prop (for 1999). We use 1999 borders.
* Originally Numeric, convert to string with leading zeros
tostring prop, gen(id_prov) format(%02.0f)
tostring kab, gen(id_kab) format(%02.0f)
tostring kec, gen(id_kec) format(%03.0f)
tostring desa, gen(id_desa) format(%03.0f)
rename nama nm_desa
gen nm_prov = ""
gen nm_kab = ""
gen nm_kec = ""

* Re-generate Combined Village ID (10 digits)
gen iddesa_gab = trim(id_prov) + trim(id_kab) + trim(id_kec) + trim(id_desa)

* Assign labels to variables
label variable iddesa_gab "Combined Village ID (10 Digits)"
label variable id_prov "Province Code"
label variable id_kab "District/City Code"
label variable id_kec "Subdistrict Code"
label variable id_desa "Village Code"
label variable nm_prov "Province Name"
label variable nm_kab "District/City Name"
label variable nm_kec "Subdistrict Name"
label variable nm_desa "Village Name"

keep iddesa_gab id_prov id_kab id_kec id_desa nm_prov nm_kab nm_kec nm_desa

* Save in .dta and .csv formats
save "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2000/podes2000_iddesa_gab.dta", replace
export delimited using "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2000/podes2000_iddesa_gab.csv", replace
