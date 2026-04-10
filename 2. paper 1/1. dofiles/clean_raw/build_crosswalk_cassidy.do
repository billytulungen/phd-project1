version 19
unicode encoding set "utf-8"
set more off

* =============================================================================
* build_crosswalk_cassidy.do
* Spine-based crosswalk following Cassidy (2024) methodology
* Extended from 1998-2014 to 1998-2024 for earthquake-conflict panel
*
* Input:  BPS crosswalk .dbf files (1998-2013, 2010-2015)
*         data_histori_2014_2_hingga_2019_2.xlsx
*         hirarki_desa_2019_2020.dbf, hirarki_desa_2020.dbf, hirarki_desa_2021.dbf
*         MFD 2024 CSV
*         iddesa_gab CSVs (for village names)
*
* Output: 3. temp/crosswalk_all_waves_to_2003.dta
*         3. temp/spine_1998_2024.dta (full spine for diagnostics)
*
* Called by: clean_podes_0024.do (replaces old crosswalk section)
* =============================================================================

capture log close _crosswalk
log using "2. log/build_crosswalk_cassidy.log", replace text name(_crosswalk)

clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

local RAW    "00. rawdata"
local dodir  "1. dofiles/auxiliary"
local TEMP   "3. temp"

timer clear
timer on 1

di ""
di "============================================================"
di "BUILDING CASSIDY-STYLE CROSSWALK SPINE (1998-2024)"
di "============================================================"
di ""


* =============================================================================
* SECTION A: Load BPS 1998-2013 crosswalk spine
* Adapted from Cassidy clean_podes.do lines 11654-11693
* =============================================================================

di "SECTION A: Loading BPS 1998-2013 crosswalk .dbf files..."

foreach n of numlist 11/19 21 31/36 51/53 61/65 71/76 81 82 91 94 {
	if `n' == 13 {
		local y = 2005
	}
	else {
		local y = 1998
	}
	tempfile cross`n'
	qui import dbase ///
		"`RAW'/Crosswalks/village_crosswalk_1998_2013/`n'_`y'_2013_1", ///
		clear case(lower)
	foreach v of varlist * {
		cap destring `v', replace
	}
	if inlist(`n',32,34) {
		qui tostring dashuk, replace
	}
	if `n' == 33 {
		qui replace id2008_1 = "" if real(id2008_1) == .
		qui destring id2008_1, replace
	}
	cap confirm variable klas_
	if !_rc {
		qui gen type = 1 if klas_ == "D"
		qui replace type = 2 if klas_ == "K"
	}
	else {
		cap confirm variable klas
		if !_rc {
			qui gen type = 1 if klas == "D"
			qui replace type = 2 if klas == "K"
		}
	}
	qui save `cross`n''
}

use `cross11', clear
foreach n of numlist 12/19 21 31/36 51/53 61/65 71/76 81 82 91 94 {
	qui append using `cross`n''
}

di "  Spine loaded: " _N " rows from 34 province .dbf files"


* =============================================================================
* SECTION B: Clean spine — types, consolidate IDs, names
* Adapted from Cassidy clean_podes.do lines 11695-11762
* =============================================================================

di "SECTION B: Cleaning spine..."

* Village Types
la var type "Village Organizational Type"
la def type 1 "Desa" 2 "Kelurahan" 3 "Nagari" 4 "Other" 6 "UPT/SPT"
la val type type

cap drop jml_desa jml_kec jml_kab ibukota kd_dashuk dashuk klas klas_ ubah newfield1

replace type = 1 if mi(type) & u_r2005 == 0
replace type = 2 if mi(type) & u_r2005 == 1
replace type = 3 if mi(type) & u_r2005 == 2

* Consolidating IDs
foreach x in id nm {
	foreach y in 1998 1999 {
		cap replace `x'`y' = `x'_`y' if mi(`x'`y')
		cap drop `x'_`y'
	}
}

replace id1998 = id1999 if inlist(id1998,3,5)

cap replace id_sp2010 = idsp2010 if mi(id_sp2010)
cap replace id_sp2010 = idsp2010_ if mi(id_sp2010)
cap drop idsp2010 idsp2010_
cap ren nmsp2010 nm_sp2010

cap replace id_podes11 = idpodes11 if mi(id_podes11)
cap replace id_ppls11 = idppls11 if mi(id_ppls11)
cap drop idpodes11 idppls11

cap replace nm_podes11 = nmpodes11 if mi(nm_podes11)
cap replace nm_ppls11 = nmppls11 if mi(nm_ppls11)
cap drop nmpodes11 nmppls11

* Cleaning village names
foreach v of varlist nm* {
	qui replace `v' = strupper(`v')
	qui replace `v' = subinstr(`v',"  "," ",.)
	qui replace `v' = subinstr(`v',"   "," ",.)
	qui replace `v' = subinstr(`v',"    "," ",.)
}

* BPS code to help with merge
tempvar id
tostring id1998, gen(`id')
gen bps_1998 = substr(`id',1,4)
destring bps_1998, replace

* Extra version of names to aid in merging when "Nagari" is inconsistently added
gen nm2005_nagari = nm2005


* =============================================================================
* SECTION C: Manual corrections on spine
* Adapted from Cassidy clean_podes.do lines 11763-12666
* These are CRITICAL for correct matching — built iteratively by Cassidy
* =============================================================================

di "SECTION C: Applying manual corrections to spine..."

* --- Fix typos, tweak names (Cassidy line 11762+) ---

recode id2013_1 (1175040010 = 1175040019) if id2011_1 == 1175040008

foreach v of varlist id2005 id2006 id2007* id2008* {
	qui recode `v' (1311010000 = 1311010001) if id2013_1 == 1311012002
}

foreach v of varlist nm2005 nm2006 nm2007* nm2008* {
	qui replace `v' = "NAGARI SEI LIMAU" if id2013_1 == 1311012002
}

* Fixing incorrect split timing that prevents merge of 2005 PODES

foreach i of numlist 1672020003 1672020005 1672030002 1672030006 1701050022 ///
		1701060041 1708030059 1708010007 1708010015 1708010005 1708010008 ///
		1708040001 1708040009 1708030054 1708040018 1802020038 1802080004 ///
		1807031005 1808030007 3201231003 3308130028 1209100004 1405012003 ///
		1509020007 1509020011 1509020014 1509030014 1509031006 1509050022 ///
		1509051007 1608020020 3308140003 3511040002 3511110002 3511170004 ///
		3602011012 5308011004 6201060021 6404010010 6404030005 6405020017 ///
		6405020005 6405040002 6405060004 6405060005 6406040032 6406042002 ///
		6406042003 6406043013 7306071010 7316011002 7316011001 7316011003 ///
		7316041009 7317051001 7317051007 7318040031 7404031001 7603040004 ///
		9101060020 9101080014 9102030020 9105170033 9103070005/9103070007 ///
		9105090016 {
	qui replace nm2005 = nm2004 if id2004 == `i'
	qui replace id2005 = id2004 if id2004 == `i'
}

local i 7603090017
qui replace nm2005 = nm2004 if id2005 == `i'
qui replace id2005 = id2004 if id2005 == `i'

forval y = 2005/2006 {
	replace id`y' = 1401040022 if id2007 == 1401040026
	replace nm`y' = "GERINGGING BARU" if id2007 == 1401040026
}

replace nm2005 = "DAME 1" if id2005 == 7103020014 & nm2008_1 == "DAME I"
replace nm2005 = "LIRUNG 1" if id2005 == 7104020005 & nm2008_1 == "LIRUNG I"
replace id2005 = id2006 if id2006 == 7103090011
replace nm2005 = "SOATALOARA II" if id2006 == 7103090011
replace nm2005 = nm2008_1 if id2008_1 == 7104030009
replace id2005 = id2008_1 if id2008_1 == 7104030009
replace nm2005 = "KAYULOE BARAT" if id2005 == 7304031002
replace nm2005 = "PANGDEN LANDORUNDUN" if id2005 == 7318090039
replace id2005 = 7318071006 if id2005 == 7318090039

foreach i of numlist 5303140017 5303140024 5306021013 5306021014 ///
		5311012001/5311012010 6102011001/6102011006 7601030003 7601030011 {
	forval y = 2005/2006 {
		foreach x in id nm {
			replace `x'`y' = `x'_se06 if id_se06 == `i'
		}
	}
}

replace nm2005 = "LUBUK TUNJUNG" ///
	if nm2005 == "SUKA KARYA" & id2005 == 1702021009
replace nm2005 = "PILAR" if id2005 == 1106060039
replace nm2005 = "MEUNASAH TEUNGOH" if id2005 == 1110040040
replace nm2005 = "TUNGEL" if id2005 == 1113040010
replace nm2005 = "PADANG PASIR" if id2005 == 1113040005
replace nm2005 = "TETINGGI" if id2005 == 1113041001
replace nm2005 = "SIOBON JULU" if id2005 == 1202050031
replace nm2005 = "BONDAKASE" if id2005 == 1202060023
replace nm2005 = "PARAN JULU" if id2005 == 1203050005
replace nm2005 = "SEUNEUBOK" if id2005 == 1101010015
replace nm2005 = "LALLA BAHAGIA" if id2005 == 1101040012
replace nm2005 = "PRK PATILUBAN" if id2005 == 1202060010
replace nm2005 = "GAJAH" if id2005 == 1208111009
replace nm2005 = "MERDEKA" if id2005 == 1211080037
replace nm2005 = "SUNGAI GOLANG" if id2005 == 1402030027
replace nm2005 = "SP DARUL IHSAN" if id2005 == 1473020009
replace nm2005 = "TANJUNG LANJUT" if id2005 == 1505060014
replace nm2005 = "TOLAN I/II" if id2005 == 1207060004
replace nm2005 = "KEM-KEM" if id2005 == 1211030002
replace nm2005 = "PERTUMBEKAN" if id2005 == 1211030010
replace nm2005 = "TOPAO" if id2005 == 7318052012
replace nm2005 = "KADO" if id2005 == 7318060018
replace nm2005 = "BATAN" if id2005 == 7318083006
replace nm2005 = "BUNTU LOBO" if id2005 == 7318090018
replace nm2005 = "TO LADA" if id2005 == 7322030014
replace nm2005 = "PAYA OMBUR" if id2005 == 1203041069
replace nm2005 = "NAGARI AIA DINGIN" if id2005 == 1303050001

* Fix typo
recode id2002 (1216010008 = 1210010008) if id2003 == 1216010008
recode id2002 (1309110001 = 1309110016) if id2003 == 1309110001

* Cases where merge fails because crosswalk has id and nm for 2003 but not 2002
foreach x in "nm" "id" {
	replace `x'2002 = `x'2003 ///
		if mi(`x'2002) & inrange(id2003,1214010011,1214080032) | ///
		inrange(id2003,1209010001,1209210007)
}

replace nm2002 = nm2003 if mi(nm2002)
replace id2002 = id2003 if mi(id2002)

* Cases where merge fails because crosswalk only goes back to 2005
foreach i of numlist 1301030008 1301030008 1301030009 1301020011 ///
		1301020013 1302101001 1302101003 1302101004 1302110009 {
	replace nm2002 = nm2005 if mi(nm2002) & id2005 == `i'
	replace id2002 = id2005 if mi(id2002) & id2005 == `i'
}

foreach i of numlist 1302100002 1302100001 1302010001 1302080003 {
	replace nm2002 = nm2008_1 if mi(nm2002) & id2005 == `i'
	replace id2002 = id2005 if mi(id2002) & id2005 == `i'
}

foreach c in 1209 1303 {
	replace nm2002 = nm2005 if mi(nm2002) & inrange(id2005,`c'000000,`c'999999)
	replace id2002 = id2005 if mi(id2002) & inrange(id2005,`c'000000,`c'999999)
}

* Province 13 - SUMATERA BARAT - crosswalk only goes back to 2005
forval y = 1998/2004 {
	replace nm`y' = subinstr(nm2005,"NAGARI ","",1) ///
		if mi(nm`y') & inrange(id2005,1300000000,1399999999)
	replace id`y' = id2005 if mi(id`y') & inrange(id2005,1300000000,1399999999)
}

* Fix Sumatera Barat district codes for pre-2005 splits
	forval y = 1998/2005 {
		tostring id`y', gen(temp_id`y')
	}

	replace temp_id1998 = subinstr(temp_id1998,"1301","1305",1) ///
		if substr(temp_id2005,1,4) == "1301"
	replace temp_id1998 = subinstr(temp_id1998,"1302","1301",1) ///
		if substr(temp_id2005,1,4) == "1302"
	replace temp_id1998 = subinstr(temp_id1998,"1303","1302",1) ///
		if substr(temp_id2005,1,4) == "1303"
	replace temp_id1998 = subinstr(temp_id1998,"1304","1303",1) ///
		if substr(temp_id2005,1,4) == "1304"
	replace temp_id1998 = subinstr(temp_id1998,"1305","1304",1) ///
		if substr(temp_id2005,1,4) == "1305"
	replace temp_id1998 = subinstr(temp_id1998,"1306","1305",1) ///
		if substr(temp_id2005,1,4) == "1306"
	replace temp_id1998 = subinstr(temp_id1998,"1307","1306",1) ///
		if substr(temp_id2005,1,4) == "1307"
	replace temp_id1998 = subinstr(temp_id1998,"1308","1307",1) ///
		if substr(temp_id2005,1,4) == "1308"
	replace temp_id1998 = subinstr(temp_id1998,"1309","1308",1) ///
		if substr(temp_id2005,1,4) == "1309"

	replace temp_id1998 = subinstr(temp_id1998,"1310","1302",1) ///
		if substr(temp_id2005,1,4) == "1310"
	forval y = 1999/2002 {
		replace temp_id`y' = subinstr(temp_id`y',"1310","1303",1) ///
			if substr(temp_id2005,1,4) == "1310"
	}

	replace temp_id1998 = subinstr(temp_id1998,"1311","1303",1) ///
		if substr(temp_id2005,1,4) == "1311"
	forval y = 1999/2002 {
		replace temp_id`y' = subinstr(temp_id`y',"1311","1304",1) ///
			if substr(temp_id2005,1,4) == "1311"
	}

	replace temp_id1998 = subinstr(temp_id1998,"1312","1308",1) ///
		if substr(temp_id2005,1,4) == "1312"
	forval y = 1999/2002 {
		replace temp_id`y' = subinstr(temp_id`y',"1312","1309",1) ///
			if substr(temp_id2005,1,4) == "1312"
	}

	replace temp_id1998 = subinstr(temp_id1998,"1377","1305",1) ///
		if substr(temp_id2005,1,4) == "1377"
	forval y = 1999/2001 {
		replace temp_id`y' = subinstr(temp_id`y',"1377","1306",1) ///
			if substr(temp_id2005,1,4) == "1377"
	}

	destring temp_id????, replace

	forval y = 1998/2002 {
		replace id`y' = temp_id`y' if inrange(id2005,1300000000,1399999999)
	}

	drop temp_id????

* Miscellaneous fixes for Sumatera Barat
forval y = 1998/2002 {
	replace nm`y' = "PASIR TALANG" if inrange(id2002,1302040004,1302040005)
	replace id`y' = 1303020052 if inrange(id2002,1302040004,1302040005)
	replace nm`y' = "NAGARI MALALO" if inrange(id2002,1305021001,1305021002)
	replace id`y' = 1305020060 if inrange(id2002,1305021001,1305021002)
	replace nm`y' = "BARUAH GUNUANG" if id2002 == 1305090002
	replace id`y' = 1305051005 if id2002 == 1305090002
	replace nm`y' = "NAGARI PARIT MALINTANG" if id2002 == 1306051005
	replace id`y' = 1306051016 if id2002 == 1306051005
	replace nm`y' = "NAGARI GUGUK" if id2002 == 1306052003
	replace id`y' = 1306052020 if id2002 == 1306052003
	replace nm`y' = "NAGARI SUNGAI SARIK" if id2002 == 1306060004
	replace id`y' = 1306060022 if id2002 == 1306060004
	replace nm`y' = "NAGARI GUNUNG PADANG ALA" if id2002 == 1306071003
	replace id`y' = 1306071033 if id2002 == 1306071003
	replace nm`y' = "LUBUK BASUNG" if id2002 == 1307020005
	replace id`y' = 1307020055 if id2002 == 1307020005
	replace id`y' = 1307060057 if id2002 == 1307062005
	replace nm`y' = "VIII KOTO TALAGO" if id2002 == 1308040005
	replace id`y' = 1308040015 if id2002 == 1308040005
	replace nm`y' = "BATANG TABA KAMPUNG JUA" ///
		if inrange(id2002,1371030028,1371030029)
	replace id`y' = 1371030024 if inrange(id2002,1371030028,1371030029)
	replace nm`y' = "SEBERANG PALINGGAM" if id2002 == 1371040011
}

* More fixes for Sumatera Barat
foreach v of varlist nm2008_1 nm2007* nm_se06 nm2006 nm2005 {
	cap replace `v' = nm2008_2 if id2008_2 == 1302010003 & nm2008_2 == "UPT SILAUT"
}
foreach v of varlist id2008_1 id2007* id_se06 id2006 id2005 {
	cap replace `v' = id2008_2 if id2008_2 == 1302010003 & nm2008_2 == "UPT SILAUT"
}

recode id2005 (1302010002 = 1302010004) ///
	if id2012_2 == 1302010016 & nm2012_2 == "SINDANG LUNANG"
replace nm2005 = "UPT SINDANG" ///
	if id2012_2 == 1302010016 & nm2012_2 == "SINDANG LUNANG"

* Fix other district codes
tostring id2002, gen(temp_id2002)
replace temp_id2002 = subinstr(temp_id2002,"8106","8103",1) ///
	if substr(temp_id2002,1,4) == "8106"
replace temp_id2002 = subinstr(temp_id2002,"9205","9409",1) ///
	if substr(temp_id2002,1,4) == "9205"
destring temp_id2002, replace
replace id2002 = temp_id2002
drop temp_id2002

* Fix typos that prevent merge with PODES 2000
foreach i of numlist 1210010008 {
	replace id2000 = id1999 if id1999 == `i'
	replace id2001 = id1999 if id1999 == `i'
}
foreach i of numlist 1208020001/1208020009 {
	qui replace id2000 = id2001 if id2000 == `i'
}
foreach i of numlist 1771020003 1771020014 {
	foreach x in id nm {
		replace `x'1999 = `x'1998 if id1998 == `i'
		replace `x'2000 = `x'1998 if id1998 == `i'
	}
}
foreach i of numlist 1803070017 1805010037 1806080008 {
	foreach x in id nm {
		replace `x'2000 = `x'1999 if id1999 == `i'
	}
}

recode id2000 (3204130008 = 3202130008) if nm2000 == "CIMERANG"
recode id2000 (3204130007 = 3202130007) if nm2000 == "CITAMIANG"
recode id2000 (3204130006 = 3202130006) if nm2000 == "PAGELARAN"
recode id2000 (3204130005 = 3202130005) if nm2000 == "PURABAYA"
recode id2000 (3204130004 = 3202130004) if nm2000 == "MARGALUYU"
recode id2000 (3204130003 = 3202130003) if nm2000 == "CICUKANG"
recode id2000 (3204130002 = 3202130002) if nm2000 == "NEGLASARI"

* Fix crosswalk randomly switched two villages
foreach x in id1999 id2000 id2001 id2002 id2003 id2004 id2005 id2006 id_se06 {
	qui replace `x' = id2007 if inlist(id2007,1276010006,1276010007)
}
qui replace nm_se06 = nm2007 if inlist(id2007,1276010006,1276010007)

* Cases where merge fails because crosswalk only goes back to 2007
foreach i of numlist 1202010005 1202010022 1202011007 1202010024 1202010021 ///
		1202060020 {
	foreach x in "nm" "id" {
		qui replace `x'2002 = `x'2007 if id2007 == `i'
		qui replace `x'2003 = `x'2007 if id2007 == `i'
		qui replace `x'2004 = `x'2007 if id2007 == `i'
		qui replace `x'2005 = `x'2007 if id2007 == `i'
		qui replace `x'2006 = `x'2007 if id2007 == `i'
	}
}

* Cases where PODES uses id2003 rather than id2002
foreach i of numlist 1102021001/1102021007 1102020019 1102030052 1102031020 ///
		1102032001/1102032006 1102040039 1102040026 6210020014 6210030011 ///
		7318020002 7318020005 7318020007 7318020029 7323080012 7401110001 ///
		3302210019 7323090004 7401080011 7407030008 7401060007 7401060013 ///
		7402030025 1106060051 1106060052 1106062010 1105131008 {
	replace nm2002 = nm2003 if id2003 == `i'
	replace id2002 = id2003 if id2003 == `i'
}
foreach i of numlist 1102033006 7205011004/7205011011 {
	replace id2002 = id2003 if id2003 == `i'
}
foreach i of numlist 7321040006 {
	replace id2002 = id2003 if id2002 == `i'
}

replace nm2002 = nm2003 if inrange(id2003,1102041001,1102045016)
replace id2002 = id2003 if inrange(id2003,1102041001,1102045016)
replace nm2002 = nm2003 if inrange(id2003,7318010008,7318011006)
replace id2002 = id2003 if inrange(id2003,7318010008,7318011006)
replace nm2002 = nm2003 if inrange(id2003,6307010001,6307090043)
replace id2002 = id2003 if inrange(id2003,6307010001,6307090043)

foreach c in 7318 {
	replace nm2002 = nm2003 if inrange(id2002,`c'000000,`c'999999)
	replace id2002 = id2003 if inrange(id2002,`c'000000,`c'999999)
}

foreach i of numlist 9406110006/9406110010 {
	replace nm2002 = nm2004 if id2002 == `i'
	replace nm2003 = nm2004 if id2002 == `i'
}

replace id2002 = id2003 if inrange(id2003,1277030001,1277030012) | ///
	inrange(id2002,6203190001,6203240026) | ///
	inrange(id2003,5301030001,5301030014)

* Split timing is wrong for two villages with similar names
forval y = 2000/2001 {
    replace nm`y' = nm2002 if inlist(id2002,1105130103,1105131008)
	replace id`y' = id2002 if inlist(id2002,1105130103,1105131008)
}

forval y = 2002/2004 {
	qui replace id`y' = id2005 ///
		if inlist(id2005,1204040011,1204040012) & regexm(nm2005,"MELA")
	qui replace nm`y' = nm2005 ///
		if inlist(id2005,1204040011,1204040012) & regexm(nm2005,"MELA")
}

* Other fixes
replace nm2005 = nm2004 if id2005 == 1204040012 & nm2005 == "ALOBAN"
replace id2005 = id2004 if id2005 == 1204040012 & nm2005 == "ALOBAN"

foreach i of numlist 1272020001 1272020002 1272030001 1272030004 {
	replace nm2005 = subinstr(nm2005,"TG.","TANJUNG",1) if id2005 == `i'
}
foreach i of numlist 1377010016 1377010017 1377020011/1377020017 {
	replace nm2005 = subinstr(nm2005,"KP.","KAMPUNG",1) if id2005 == `i'
}
foreach i of numlist 1213020016 1213020021 {
	replace nm2005 = subinstr(nm2005,"PERK.","",1)
}
foreach i of numlist 1208040009/1208040017 1212280001 {
	replace nm2005 = subinstr(nm2005,"SUNGAI ","SEI ",1)
}
foreach i of numlist 1109051003 1601081013 1104040003 1208111002 {
	replace nm2005 = nm2004 if id2005 == `i'
}

foreach i of numlist 1204041005 1211090001 1213030011 1213030012 1377010012 ///
		1377020021 1377030002 1377030005 1402060015 1405030028 1406060013 ///
		1409051005 1502040010 1502050013 1504010026/1504010029 1505020002 ///
		1212050007 7603030001 {
	replace nm2005 = nm2007 if id2005 == `i'
	replace nm2006 = nm2007 if id2005 == `i'
}

foreach i of numlist 1207020003 {
	replace nm2005 = nm2008_1 if id2005 == `i'
}

* Fix cases where PODES 2005 and crosswalk disagree about when codes change
foreach i of numlist 1702021001/1702021009 1702032001/1702032005 ///
		1702033001/1702033009 1702034001/1702034004 1702043001/1702043011 ///
		1702044001/1702044010 1702045001/1702045010 1702046001/1702046014 ///
		1702047001/1702047009 1103041006/1103041016 1107071020/1107071023 ///
		1109021001/1109021004 1117040002/1117040003 1117040006/1117040008 ///
		1117060002/1117060015 1104023002/1104023006 1602011001/1602011015 ///
		1602022001/1602022020 1602023001/1602023016 1602041001/1602041007 ///
		1602051001/1602051014 1602131001/1602131017 {
	qui replace id2005 = id2004 if id2005 == `i'
}

foreach i of numlist 1110010086 1509041001/1509041009 1509061001/1509061005 ///
		1603012010 1608020034 1277030004 1277030015 1771011001/1771011004 ///
		1771011006 1771010007 1771010008 1771020024/1771020027 1771030004 ///
		1771030012 1771040006 1771040007 1771021008 5306031003 5306031005 ///
		5306031006 {
	replace nm2005 = nm2004 if id2005 == `i'
	replace id2005 = id2004 if id2005 == `i'
}

foreach i of numlist 7318011005 7318030018 7318040038 7318050019 7318051006 ///
		7318060041 7318070016 7318082004 7318090017 7318090040 {
	replace nm2005 = nm2006 if id2005 == `i'
}

foreach i of numlist 1104022013 1214030037 1214030036 {
	qui replace id2005 = id2003 if id2003 == `i'
	qui replace id2004 = id2003 if id2003 == `i'
}

foreach i of numlist 7321053008 {
	foreach yr in 2004 2005 {
		qui replace nm`yr' = nm2003 if id2003 == `i'
		qui replace nm`yr' = subinstr(nm`yr',"UPT ","",1) if id2003 == `i'
	}
}

foreach i of numlist 1105080005/1105080012 1105130052/1105130064 1105130076 ///
		1105130077 1105130082 1203040058/1203040069 1203040081 ///
		1203041005/1203041029 1203041035/1203041037 1203042030/1203042034 ///
		1203042054/1203042078 1203050119 1203050129/1203050137 1203050129 ///
		1203140004 1203140016 1203160088/1203160090 1202010014 1202010016 ///
		1203030027 1203030032 1203030045 1203052003 1204011007/1204011014 ///
		1204020001 1204030019 1204031002/1204031009 1204040010 1204040011 ///
		1204050002 1204050005 1205061001/1205061009 1205061012 ///
		1206060013/1206060020 1207020004/1207020015 1207710001/1207710009 ///
		1207720001/1207720010 ///
		1208710001/1208710013 1208720001/1208720012 1209020001/1209020005 ///
		1209040001/1209040006 1209060001/1209060005 1209060013 1209060014 ///
		1209090005 1209090010 1209090011 1209090013 1209160017/1209160035 ///
		1209170001/1209170004 1209170013 1209170014 1209180001/1209180003 ///
		1209180014/1209180019 1209190015/1209190023 1210050003/1210050014 ///
		1210060017 1210100010 1210100015/1210100018 1213040002 1213040004 ///
		1213040008/1213040012 1213190002/1213190008 1218010031/1218010038 ///
		1276020006 1276020007 1276030002/1276030007 1276040004/1276040008 ///
		1401060002 1403010012/1403010024 1403060001/1403060010 ///
		1403080007/1403080011 1403090004 1403090005 1405024001/1405024006 ///
		1407020001 1407020002 1407021001/1407021005 1407040015 ///
		1471110001/1471110004 1508010001/1508010006 1603010016/1603010026 ///
		1603011010 1603011011 1603012012 1603020001/1603020004 ///
		1603020014/1603020024 1603050004/1603050015 1603060020 ///
		1603080003/1603080008 1603080021/1603080031 1603083001/1603083013 ///
		1201151008 1201151009 {
	qui replace id2005 = id2007 if id2005 == `i'
	qui replace id2006 = id2007 if id2006 == `i'
}

replace id2005 = 1210030012 if id2007 == 1210032012
replace id2006 = 1210030012 if id2007 == 1210032012
replace id2005 = 1210030013 if id2007 == 1210032013
replace id2006 = 1210030013 if id2007 == 1210032013

foreach i of numlist 1210032012 1210032013 1213040017 7604040007 {
	replace nm2005 = nm2007 if id2007 == `i'
	replace nm2006 = nm2007 if id2007 == `i'
}

foreach i of numlist 7604011005 7604040006 7604030009 1203041034 6372010006 ///
		6372010007 6372031001 6372032001 6372031004 6372032004 {
	foreach x in "nm" "id" {
		qui replace `x'2005 = `x'2007 if id2007 == `i'
		qui replace `x'2006 = `x'2007 if id2007 == `i'
	}
}

foreach i of numlist 1101010002 1104020046 1105130033 1105130117 1203040024 ///
		1403120005/1403120012 1403121006/1403121012 1403122006/1403122012 ///
		1403123009/1403123015 1404020031 1405012002 1405012003 1502020023 ///
		1502020026 1502040026 1508040023 1508041005 1508041007 1508041008 ///
		1202010003 1202010005 1209010001/1209010005 1209040007/1209040011 ///
		1209100002/1209100004 1209140007 1209200001/1209200008 1213080006 ///
		1213090001 1213090004 1213140006 1213170002 1213180005 1214030011 {
	foreach x in "nm" "id" {
		qui replace `x'2005 = `x'2007 if id2005 == `i'
		qui replace `x'2006 = `x'2007 if id2006 == `i'
	}
}

foreach i in 1702040062 1702040048 1102040012 1102045005 1103011014 1104010022 ///
			 1104050008 1213040013 {
	qui replace nm2005 = nm2004 if id2004 == `i'
}

* Issues with 2011 -> 2008 merge
foreach i of numlist 1214030037 {
	foreach x in id2006 id_se06 id2007 id2007_2 id2008_1 id2008_2 {
		qui replace `x' = id2005 if id2005 == `i'
	}
}

foreach i of numlist 5304010013 5304010015 5304011002 5304011003 5304011005 ///
		5304011006 5304040017 5304050016 5304080001 5304080003 5304080015 ///
		5304101011 5304101014 5305010009 5305020008 5305020017 5305020029 ///
		5305040001 5305040002 5305040003 5305040005 5305040016 5305040017 ///
		7102130005 {
	qui replace id2008_1 = id2008_2 if id2008_1 == `i'
}

foreach i of numlist 1104030017 1104030018 1104030057 1104032004 1104032005 ///
		1104041027 7403071003/7403071005 7403073001 7403073004 7403082005 ///
		7403073007 7403180024 1209210008 1409041003 6205060024 6205060025 ///
		7102130005 {
	qui replace nm2008_1 = nm2008_2 if id2008_1 == `i'
}

foreach i of numlist 1104031011 {
	qui replace id2008_1 = id2009_1 if id2008_1 == `i'
}

foreach i of numlist 7403141013 7403141020 6208040003/6208040015 6211010003 ///
		6211010004 6211030007 {
	qui replace nm2008_1 = nm2009_1 if id2008_1 == `i'
}

foreach i of numlist 6207011007 {
	qui replace nm2008_1 = nm2006 if id2008_1 == `i'
}

foreach i of numlist 7403141025 {
	qui replace nm2008_1 = nm2010_1 if id2008_1 == `i'
}

foreach v in nm2009_1 nm2009_2 nm2010_1 nm2010_2 {
    qui replace nm2008_1 = `v' if mi(nm2008_1)
}

foreach i of numlist 1409010018/1409010020 1405026001 1405032002 1405032005 ///
		1409040020 {
	qui replace id2008_1 = id2007 if id2008_1 == `i'
}

foreach i of numlist 1409010009 {
	qui replace nm2008_1 = nm2007 if id2008_1 == `i'
}

drop if id2008_1 == 9107170000

replace nm2008_1 = nm2011_1 if id2011_1 == 9408051008

foreach i of numlist 9107132005 9404090019 {
	qui replace nm2008_1 = nm2007 if id2008_1 == `i'
	qui replace id2008_1 = id2007 if id2008_1 == `i'
}

foreach i of numlist 9107051005 {
	qui replace nm2006 = nm2007 if id2005 == `i'
	qui replace nm2005 = nm2007 if id2005 == `i'
	qui replace id2006 = id2007 if id2005 == `i'
	qui replace id2005 = id2007 if id2005 == `i'
}

foreach i of numlist 7403073007 7403082012 7403180035 6311040013 6311040014 ///
		6311040002 6311041019 6106050009 5205060010 3213060010 6108170006 ///
		8272041004 {
	qui replace id2008_1 = id2008_2 if id2008_2 == `i'
}

foreach i of numlist 6311040013 6311040014 6311040002 6311041019 {
	qui replace nm2008_1 = nm2008_2 if id2008_2 == `i'
}

recode id2008_1 (7503010001 = 7503011001) (7503010002 = 7503011002) ///
				(7503010009 = 7503012004) (7503020004 = 7503021001) ///
				(7503020006 = 7503021003) (7503030003 = 7503033001) ///
				(7503030009 = 7503033003) (7503030018 = 7503033005) ///
				(7503030021 = 7503032004) (7503030022 = 7503032005) ///
				(7503050007 = 7503051001) (1203070083 = 1220090006) ///
				(1203100064 = 1203102007) (7205010037 = 7205013003) ///
				(7205040023 = 7205043003) (7205040028 = 7205043008) ///
				(7205050006 = 7205052001) (7205050008 = 7205053002) ///
				(7205050013 = 7205053006) (8272030014 = 8272031001) ///
				(8272030016 = 8272031003) (8272041005 = 8272041002) ///
				(8272051001 = 8272051002) (8272051002 = 8272051001) ///
				(7601030005 = 7601030012)

replace id2008_1 = id2011_1 if id2011_1 == 7103100026
replace nm2008_1 = "KALEKUBE II" if id2011_1 == 7103100026

* Other random fixes
forval y = 1998/2003 {
	recode id`y' (1209090010 = 1209090011) if nm2000 == "PANOMBEAN"
}

replace nm2011_1 = nm2013_1 if id2013_1 == 9106022009
replace id2011_1 = id2013_1 if id2013_1 == 9106022009

* Fix for 1996/1998 merge
foreach i of numlist 1210010008 {
	replace id2000 = id1999 if id1999 == `i'
	replace id2001 = id1999 if id1999 == `i'
}

forval y = 1998/2001 {
    replace id`y' = id2002 if id2002 == 1106020014
	replace nm`y' = nm2002 if id2002 == 1106020014
}

* ID 1996, NAME 1996
gen double id1996 = id1998
gen nm1996 = nm1998

order id1996 nm1996

* Sort by ID
sort id1996 id1998 id1999 id2000 id2002 id2005, stable

* Standardize names
qui do "`dodir'/standardize_nm2005"
qui do "`dodir'/standardize_nm2008_1"

* Drop duplicate
cap drop if id2013_1 == 1707053008 & mi(type)
foreach i in 1971031004 9171020015 {
	cap drop if id2013_1 == `i' & id2013_1[_n-1] == `i'
}

* Tidying
format %10.0f id?*
cap drop __00*
cap drop if desano == 0

sort id1996

tempfile cross_1998_2013
save `cross_1998_2013', replace

di "  Spine 1998-2013 built: " _N " rows"


* =============================================================================
* SECTION D: Extend with 2010-2015 crosswalk (adds id2014)
* Adapted from Cassidy clean_podes.do lines 12697-12748
* =============================================================================

di "SECTION D: Extending spine with 2010-2015 crosswalk..."

foreach n of numlist 11/19 21 31/36 51/53 61/65 71/76 81 82 91 94 {
	if `n' == 94 {
		local y = 1998
	}
	else {
		local y = 2010
	}
	tempfile cross2015_`n'
	qui import dbase ///
	"`RAW'/Crosswalks/village_crosswalk_2010_2015/`n'_`y'_podes14_2015.dbf", ///
		clear
	foreach v of varlist * {
		cap destring `v', replace
	}
	qui destring ID*, replace
	qui save `cross2015_`n''
}

use `cross2015_11', clear
foreach n of numlist 12/19 21 31/36 51/53 61/65 71/76 81 82 91 94 {
	qui append using `cross2015_`n''
}

foreach v of varlist * {
	local newname = strlower("`v'")
	ren `v' `newname'
}

gen double id2014 = idpodes14
replace id2014 = id2014_1 if mi(id2014)
replace id2014 = id2014_2 if mi(id2014)

* Tidying
bys id2014: keep if _n == 1
cap drop id2015_1 nm2015_1 provno kabno kecno desano ket

format %12.0f id*

* Drop non-village rows
tostring id2014, gen(idstr)
drop if substr(idstr,-3,.) == "000"
drop idstr

tempfile cross_2010_2015
save `cross_2010_2015', replace

di "  2010-2015 crosswalk loaded: " _N " rows"


* =============================================================================
* SECTION E: Extend spine with 2014-2021 crosswalks (adds id2018, id2021)
* NEW — uses data_histori, hirarki_desa files
* =============================================================================

di "SECTION E: Extending spine with 2014-2021 crosswalks..."

* --- E1: Load data_histori (2014_2 through 2019_2) ---
import excel "`RAW'/Crosswalks/village_crosswalk_2014_2021/data_histori_2014_2_hingga_2019_2.xlsx", ///
	clear firstrow

* All codes are strings in the Excel — destring to double for merge
foreach v of varlist DESA* {
	destring `v', gen(d_`v') force
}

* Create id2018 and nm2018 on this crosswalk
* PODES 2018 uses semester-2 coding (latest available at survey time)
gen double id_histori_2014 = d_DESA2014_2
gen double id2018 = d_DESA2018_2
replace id2018 = d_DESA2018_1 if mi(id2018)
gen nm2018 = NMDS2018_2
replace nm2018 = NMDS2018_1 if mi(nm2018)
replace nm2018 = strupper(nm2018)

* Also create id2019 for chaining to 2021
gen double id2019 = d_DESA2019_2
replace id2019 = d_DESA2019_1 if mi(id2019)

keep id_histori_2014 id2018 nm2018 id2019

* Dedup on id_histori_2014 (keep first — most have 1:1 mapping)
bys id_histori_2014: keep if _n == 1
drop if mi(id_histori_2014)

format %12.0f id*

tempfile histori_2014_2018
save `histori_2014_2018', replace

di "  data_histori loaded: " _N " rows (id2014 -> id2018)"

* --- E2: Chain hirarki_desa files for 2019 -> 2021 ---

* hirarki_desa_2019_2020: DESA2019_2 -> DESA2020_1
import dbase "`RAW'/Crosswalks/village_crosswalk_2014_2021/hirarki_desa_2019_2020.dbf", clear
foreach v of varlist * {
	local newname = strlower("`v'")
	ren `v' `newname'
}
foreach v of varlist desa* {
	cap destring `v', replace force
}
rename desa2019_2 id2019_link
rename desa2020_1 id2020_1
rename nmds2020_1 nm2020_1
keep id2019_link id2020_1 nm2020_1
bys id2019_link: keep if _n == 1
drop if mi(id2019_link)
tempfile hir_2019_2020
save `hir_2019_2020', replace

* hirarki_desa_2020: DESA2020_1 -> DESA2020_2
import dbase "`RAW'/Crosswalks/village_crosswalk_2014_2021/hirarki_desa_2020.dbf", clear
foreach v of varlist * {
	local newname = strlower("`v'")
	ren `v' `newname'
}
foreach v of varlist desa* {
	cap destring `v', replace force
}
rename desa2020_1 id2020_1_link
rename desa2020_2 id2020_2
keep id2020_1_link id2020_2
bys id2020_1_link: keep if _n == 1
drop if mi(id2020_1_link)
tempfile hir_2020
save `hir_2020', replace

* hirarki_desa_2021: DESA2020_2 -> DESA2021_1
import dbase "`RAW'/Crosswalks/village_crosswalk_2014_2021/hirarki_desa_2021.dbf", clear
foreach v of varlist * {
	local newname = strlower("`v'")
	ren `v' `newname'
}
foreach v of varlist desa* {
	cap destring `v', replace force
}
rename desa2020_2 id2020_2_link
rename desa2021_1 id2021
rename nmds2021_1 nm2021
replace nm2021 = strupper(nm2021)
keep id2020_2_link id2021 nm2021
bys id2020_2_link: keep if _n == 1
drop if mi(id2020_2_link)
tempfile hir_2021
save `hir_2021', replace

* --- E3: Chain: id2019 -> id2020_1 -> id2020_2 -> id2021 ---
use `histori_2014_2018', clear

* Step 1: id2019 -> id2020_1
rename id2019 id2019_link
merge m:1 id2019_link using `hir_2019_2020', keep(1 3) nogen

* Step 2: id2020_1 -> id2020_2
rename id2020_1 id2020_1_link
merge m:1 id2020_1_link using `hir_2020', keep(1 3) nogen

* Step 3: id2020_2 -> id2021
rename id2020_2 id2020_2_link
merge m:1 id2020_2_link using `hir_2021', keep(1 3) nogen

* Fallback: if chain failed, assume id2021 = id2019 (no pemekaran)
replace id2021 = id2019_link if mi(id2021)

format %12.0f id*

keep id_histori_2014 id2018 nm2018 id2021 nm2021

tempfile histori_2014_2021
save `histori_2014_2021', replace

di "  Chained 2014 -> 2018 -> 2021: " _N " rows"


* =============================================================================
* SECTION F: Extend spine with MFD 2024 (adds id2024)
* =============================================================================

di "SECTION F: Loading MFD 2024..."

import delimited "`RAW'/Crosswalks/village_crosswalk_2020_2024/mfd_2024_695f763292888.csv", ///
	clear varnames(1)

gen double id2024 = iddesa
gen nm2024 = strupper(nmdesa)

* Papua 2023 recode: map new province codes back to old codes
* (92xx -> 91xx, 95xx/96xx/97xx -> 94xx)
tostring id2024, gen(id2024_str) format(%010.0f)

* Papua Barat Daya (92xx) -> Papua Barat (91xx)
replace id2024_str = "9107" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9202"
replace id2024_str = "9106" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9203"
replace id2024_str = "9108" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9201"
replace id2024_str = "9109" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9205"
replace id2024_str = "9110" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9204"
replace id2024_str = "9171" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9271"

* Papua Selatan (95xx) -> Papua (94xx)
replace id2024_str = "9401" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9501"
replace id2024_str = "9413" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9502"
replace id2024_str = "9414" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9503"
replace id2024_str = "9415" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9504"

* Papua Tengah (96xx) -> Papua (94xx)
replace id2024_str = "9404" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9604"
replace id2024_str = "9411" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9608"
replace id2024_str = "9410" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9605"
replace id2024_str = "9412" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9601"
replace id2024_str = "9433" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9607"
replace id2024_str = "9434" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9602"
replace id2024_str = "9435" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9606"
replace id2024_str = "9436" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9603"

* Papua Pegunungan (97xx) -> Papua (94xx)
replace id2024_str = "9402" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9702"
replace id2024_str = "9417" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9708"
replace id2024_str = "9416" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9707"
replace id2024_str = "9418" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9704"
replace id2024_str = "9431" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9705"
replace id2024_str = "9432" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9706"
replace id2024_str = "9430" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9703"
replace id2024_str = "9429" + substr(id2024_str,5,.) if substr(id2024_str,1,4) == "9701"

* Apply recode back to numeric
destring id2024_str, gen(id2024_recoded) force
replace id2024 = id2024_recoded if !mi(id2024_recoded)
drop id2024_str id2024_recoded

* Drop non-village rows (kecamatan/kabupaten headers)
drop if kddesa == 0

* Keep unique by id2024
bys id2024: keep if _n == 1
keep id2024 nm2024

format %12.0f id2024

tempfile mfd_2024
save `mfd_2024', replace

di "  MFD 2024 loaded: " _N " villages (after Papua recode)"


* =============================================================================
* SECTION G: Assemble full spine (1998-2024)
* Merge extensions onto base 1998-2013 spine
* =============================================================================

di "SECTION G: Assembling full spine..."

use `cross_1998_2013', clear

* --- G1: Add id2014 from 2010-2015 crosswalk ---
merge m:1 id2013_1 using `cross_2010_2015', ///
	keepusing(id2014) update nogenerate

* Fill-forward id2014 where possible
replace id2014 = id2013_1 if mi(id2014)
format %12.0f id2014

count if !mi(id2014)
di "  id2014 available: " r(N) " of " _N " spine rows"

* --- G2: Add id2018, id2021 from histori chain ---
rename id2014 id2014_orig
gen double id_histori_2014 = id2014_orig
merge m:1 id_histori_2014 using `histori_2014_2021', ///
	keepusing(id2018 nm2018 id2021 nm2021) keep(1 3) nogen
rename id2014_orig id2014
drop id_histori_2014

* Fill-forward: if no 2018/2021, assume same code as 2014
replace id2018 = id2014 if mi(id2018)
replace id2021 = id2018 if mi(id2021)

count if !mi(id2018)
di "  id2018 available: " r(N) " of " _N " spine rows"
count if !mi(id2021)
di "  id2021 available: " r(N) " of " _N " spine rows"

* --- G3: Add id2024 from MFD ---
* Most villages: id2024 = id2021 (no pemekaran between 2021-2024)
gen double id2024 = id2021

* For villages that DID have pemekaran, the MFD 2024 has the new code
* But since we recoded Papua back, many will match via id2021

* Try to get nm2024 from MFD
merge m:1 id2024 using `mfd_2024', keepusing(nm2024) keep(1 3) nogen

count if !mi(id2024)
di "  id2024 available: " r(N) " of " _N " spine rows"

format %12.0f id*

* Save full spine for diagnostics
save "`TEMP'/spine_1998_2024.dta", replace

di "  Full spine saved: " _N " rows with id1996...id2024"


* =============================================================================
* SECTION H: Generate crosswalk from spine
* For each PODES wave, map wave-specific ID to id2003 (parent)
* Output: crosswalk_all_waves_to_2003.dta
* =============================================================================

di "SECTION H: Generating crosswalk from spine..."

use "`TEMP'/spine_1998_2024.dta", clear

* The spine has one row per village with ID columns for all years.
* id2003 = parent ID (2003 baseline boundary)
* For each wave, the crosswalk maps: id[wave] -> id2003

* Create string versions for crosswalk output
gen id_parent_2003 = string(id2003, "%010.0f")

* Generate per-wave crosswalk entries
local wave_ids "id2003 id2005 id2008_1 id2011_1 id2014 id2018 id2021 id2024"
local wave_yrs "2003   2005   2008     2011     2014   2018   2021   2024"

local nwaves : word count `wave_ids'

forval w = 1/`nwaves' {
	local idvar : word `w' of `wave_ids'
	local yr    : word `w' of `wave_yrs'

	preserve
		keep `idvar' id_parent_2003
		drop if mi(`idvar')

		gen id_raw_str = string(`idvar', "%010.0f")
		gen year_podes = `yr'

		* Drop non-village entries
		drop if strlen(id_raw_str) != 10
		drop if substr(id_raw_str, 5, 6) == "000000"
		drop if substr(id_raw_str, 8, 3) == "000"
		drop if mi(id_parent_2003)
		drop if id_parent_2003 == "."

		keep id_raw_str id_parent_2003 year_podes

		* Dedup: one entry per (id_raw_str, year_podes)
		bys id_raw_str year_podes: keep if _n == 1

		tempfile cw_`yr'
		save `cw_`yr''

		local n = _N
		di "  Wave `yr': `n' crosswalk entries from spine"
	restore
}

* Stack all waves
use `cw_2003', clear
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
	append using `cw_`yr''
}

* Final dedup
duplicates drop id_raw_str year_podes, force

la var id_raw_str     "Village ID (10-digit string, wave-specific boundary)"
la var id_parent_2003 "Parent village ID in PODES 2003 baseline"
la var year_podes     "PODES wave year"

sort year_podes id_raw_str
save "`TEMP'/crosswalk_all_waves_to_2003.dta", replace

di ""
di "============================================================"
di "CROSSWALK GENERATION COMPLETE"
di "============================================================"
tab year_podes
di ""
di "Output: `TEMP'/crosswalk_all_waves_to_2003.dta"
di "  Spine: `TEMP'/spine_1998_2024.dta"

timer off 1
timer list

log close _crosswalk
