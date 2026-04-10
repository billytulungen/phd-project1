********************************************************************************
* Fixing Incorrect DAU Values in 2000 due to 1999 Splits
	* When there is a 1999 split, rev_dau in 2000 is sometimes reported for 
	* 1999 parent as the aggregate (child+parent) value.
	* Solution: impute/backcast 2000 rev_dau using child/parent ratio in 2001
	* and assumption of equal rev growth in child & parent
********************************************************************************

** General Format **

	/*
		Child split from parent in 1999, but 2000 rev_dau is missing for child
		and equals child+parent rev_dau for parent. 
		Use aggdau_2000 and ratio = (child_dau)/(child_dau + parent_dau)
		to impute 2000 rev_dau separately for child and parent.
		Child  rev_dau in 2000 = ratio*aggdau_2000
		Parent rev_dau in 2000 = (1 - ratio)*aggdau_2000
	*/
	/*
		Kabupaten unless otherwise noted.
	*/	

* Kepulauan Mentawai split from Padang Pariaman

local child =  "Kepulauan Mentawai"
local parent = "Padang Pariaman"
local aggdau_2000 = 49783
local chddau_2001 = 63918
local pardau_2001 = 132286
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	

* Natuna (& Karimun) split from Bintan

local child =  "Natuna"
local parent = "Bintan"
local aggdau_2000 = 42341
local chddau_2001 = 146801
local pardau_2001 = 123251
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000

* Sarolangun split from Merangin

local child =  "Sarolangun"
local parent = "Merangin"
local aggdau_2000 = 41534
local chddau_2001 = 96699
local pardau_2001 = 88723
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Tanjung Jabung Timur split from Tanjung Jabung Barat

local child =  "Tanjung Jabung Timur"
local parent = "Tanjung Jabung Barat"
local aggdau_2000 = 34306
local chddau_2001 = 56344
local pardau_2001 = 23232
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	

*** SPECIAL CASE
* Tulang Bawang (& Way Kanan) split from Lampung Utara
	* Special case: rev_dau simply missing for TB, not reallocated to Way Kanan
	* (rev_dau nonmissing for TB in 1999, district created in 1997)

local child =  "Tulang Bawang"
local parent = "Lampung Utara"
local pardau_2000 = 57146
local chddau_1999 = 31767
local pardau_1999 = 66256
local prop = `chddau_1999'/`pardau_1999'

replace rev_dau = `pardau_2000'*`prop'	///
	if region_type == "Kab." & region == "`child'" & year == 2000

** 2 children: Malinau & Nunukan split from Bulungan

local child1 = "Malinau"
local child2 = "Nunukan"
local parent = "Bulungan"
local aggdau_2000  = 17013
local chd1dau_2001 = 76900
local chd2dau_2001 = 80920
local pardau_2001  = 170190
local ratio1 = `chd1dau_2001'/(`chd1dau_2001' + `chd2dau_2001' + `pardau_2001')
local ratio2 = `chd2dau_2001'/(`chd1dau_2001' + `chd2dau_2001' + `pardau_2001')

forval c = 1/2 {
	replace rev_dau = `aggdau_2000'*`ratio`c''	///
		if region_type == "Kab." & region == "`child`c''" & year == 2000
}
	
replace rev_dau = `aggdau_2000'*(1 - `ratio1' - `ratio2') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000		

* Buol split from Toli-Toli

local child =  "Buol"
local parent = "Toli-Toli"
local aggdau_2000 = 20437
local chddau_2001 = 54140
local pardau_2001 = 103400
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Luwu Utara split from Luwu

local child =  "Luwu Utara"
local parent = "Luwu"
local aggdau_2000 = 41615
local chddau_2001 = 103397
local pardau_2001 = 143282
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Boalemo split from Gorontalo 

local child =  "Boalemo"
local parent = "Gorontalo"
local aggdau_2000 = 57917
local chddau_2001 = 85356
local pardau_2001 = 155996
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Maluku Tenggara Barat split from Maluku Tenggara

local child =  "Maluku Tenggara Barat"
local parent = "Maluku Tenggara"
local aggdau_2000 = 26538
local chddau_2001 = 67380
local pardau_2001 = 109591
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Buru split from Maluku Tengah

local child =  "Buru"
local parent = "Maluku Tengah"
local aggdau_2000 = 20453
local chddau_2001 = 93830
local pardau_2001 = 222410
local ratio = `chddau_2001'/(`chddau_2001' + `pardau_2001')

replace rev_dau = `aggdau_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace rev_dau = `aggdau_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	

********************************************************************************
* Round rev_dau to nearest integer so it does not look weird in summary stats
********************************************************************************

replace rev_dau = round(rev_dau)


