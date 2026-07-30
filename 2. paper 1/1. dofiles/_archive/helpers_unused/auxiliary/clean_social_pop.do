********************************************************************************
* Fix Obvious Typos for pop
********************************************************************************

replace pop = 499691 ///
	if region_type == "Kab." & region == "Bintan" & year == 2000 & pop == 999691
// pretty obvious typo, but note that this includes all children from 1999 split
// whereas GDP has been backcasted. Both 2000 pop & 2001 pop are wrong.
// Solution: backcast to 2000-1 using popshares in 2003 & constant growth rate?


********************************************************************************
* Fixing Incorrect Population Values in 2000 due to 1999 Splits
	* Usually when there is a 1999 split, in 2000 GDP, rev_dau, etc are reported
	* separately for parent and child, but pop is not.
	* Solution: impute/backcast 2000 pop using child/parent pop ratio in 2001
	* and assumption of equal pop growth in child & parent
********************************************************************************

** General Format **

	/*
		Child split from parent in 1999, but 2000 pop is missing for child
		and equals child+parent pop for parent. 
		Use aggpop_2000 and ratio = (child_pop)/(child_pop + parent_pop)
		to impute 2000 pop separately for child and parent.
		Child  pop in 2000 = ratio*aggpop_2000
		Parent pop in 2000 = (1 - ratio)*aggpop_2000
	*/
	/*
		Kabupaten unless otherwise noted.
	*/	
	
* Aceh Singkil split from Aceh Selatan

local child =  "Aceh Singkil"
local parent = "Aceh Selatan"
local aggpop_2000 = 419595
local chdpop_2001 = 121678
local parpop_2001 = 302961
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Simeulue split from Aceh Barat

local child =  "Simeulue"
local parent = "Aceh Barat"
local aggpop_2000 = 430161
local chdpop_2001 = 57635
local parpop_2001 = 377931
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000		
	
* Bireuen split from Aceh Utara

local child =  "Bireuen"
local parent = "Aceh Utara"
local aggpop_2000 = 923792
local chdpop_2001 = 343495
local parpop_2001 = 588729
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Mandailing Natal split from Tapanuli Selatan

local child =  "Mandailing Natal"
local parent = "Tapanuli Selatan"
local aggpop_2000 = 1094213
local chdpop_2001 = 361051
local parpop_2001 = 746852
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Toba Samosir split from Tapanuli Utara

local child =  "Toba Samosir"
local parent = "Tapanuli Utara"
local aggpop_2000 = 711836
local chdpop_2001 = 284220
local parpop_2001 = 405590
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kepulauan Mentawai split from Padang Pariaman

local child =  "Kepulauan Mentawai"
local parent = "Padang Pariaman"
local aggpop_2000 = 499942
local chdpop_2001 = 61750
local parpop_2001 = 435579
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kuantan Singingi split from Indragiri Hulu

local child =  "Kuantan Singingi"
local parent = "Indragiri Hulu"
local aggpop_2000 = 464038
local chdpop_2001 = 221664
local parpop_2001 = 251867
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Karimun split from Bintan

local child =  "Karimun"
local parent = "Bintan"
local aggpop_2000 = 499691
local chdpop_2001 = 167539
local parpop_2001 = 327826
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
** 2 children: Pelalawan & Rokan Hulu split from Kampar

local child1 = "Pelalawan"
local child2 = "Rokan Hulu"
local parent = "Kampar"
local aggpop_2000  = 865792
local chd1pop_2001 = 159795
local chd2pop_2001 = 274839
local parpop_2001  = 466204
local ratio1 = `chd1pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')
local ratio2 = `chd2pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')

forval c = 1/2 {
	replace pop = `aggpop_2000'*`ratio`c''	///
		if region_type == "Kab." & region == "`child`c''" & year == 2000
}
	
replace pop = `aggpop_2000'*(1 - `ratio1' - `ratio2') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
** 3 children: Siak, Rokan Hilir, and Kota Dumai split from Bengkalis

local child1 = "Siak"
local child2 = "Rokan Hilir"
local child3 = "Dumai"
local parent = "Bengkalis"
local aggpop_2000  = 1284514
local chd1pop_2001 = 253041
local chd2pop_2001 = 365561
local chd3pop_2001 = 178184
local parpop_2001  = 531577
local ratio1 = ///
`chd1pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')
local ratio2 = ///
`chd2pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')
local ratio3 = ///
`chd3pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')

forval c = 1/2 {
	replace pop = `aggpop_2000'*`ratio`c''	///
		if region_type == "Kab." & region == "`child`c''" & year == 2000
}

replace pop = `aggpop_2000'*`ratio3'	///
		if region_type == "Kota" & region == "`child3'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio1' - `ratio2' - `ratio3') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000		
	
* Sarolangun split from Merangin

local child =  "Sarolangun"
local parent = "Merangin"
local aggpop_2000 = 432300
local chdpop_2001 = 182878
local parpop_2001 = 260037
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Muaro Jambi split from Batanghari

local child =  "Muaro Jambi"
local parent = "Batanghari"
local aggpop_2000 = 424629
local chdpop_2001 = 245981
local parpop_2001 = 195730
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Tanjung Jabung Timur split from Tanjung Jabung Barat

local child =  "Tanjung Jabung Timur"
local parent = "Tanjung Jabung Barat"
local aggpop_2000 = 398286
local chdpop_2001 = 194661
local parpop_2001 = 212091
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Tebo split from Bungo

local child =  "Tebo"
local parent = "Bungo"
local aggpop_2000 = 439404
local chdpop_2001 = 225101
local parpop_2001 = 224059
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000

** 2 children: Lampung Timur & Kota Metro split from Lampung Tengah

local child1 = "Lampung Timur"
local child2 = "Metro"
local parent = "Lampung Tengah"
local aggpop_2000  = 2034061
local chd1pop_2001 = 871800
local chd2pop_2001 = 119771
local parpop_2001  = 1058055
local ratio1 = `chd1pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')
local ratio2 = `chd2pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio1'	///
	if region_type == "Kab." & region == "`child1'" & year == 2000

replace pop = `aggpop_2000'*`ratio2'	///
	if region_type == "Kota" & region == "`child2'" & year == 2000	
	
replace pop = `aggpop_2000'*(1 - `ratio1' - `ratio2') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Way Kanan split from Lampung Utara

local child =  "Way Kanan"
local parent = "Lampung Utara"
local aggpop_2000 = 888545
local chdpop_2001 = 358164
local parpop_2001 = 534848
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kota Depok split from Bogor

local child =  "Depok"
local parent = "Bogor"
local aggpop_2000 = 4652229
local chdpop_2001 = 1186684
local parpop_2001 = 3630400
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kota Cilegon split from Serang

local child =  "Cilegon"
local parent = "Serang"
local aggpop_2000 = 1927337
local chdpop_2001 = 298081
local parpop_2001 = 1660941
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Lembata split from Flores Timur

local child =  "Lembata"
local parent = "Flores Timur"
local aggpop_2000 = 271900
local chdpop_2001 = 85743
local parpop_2001 = 186707
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Bengkayang split from Sambas
/*
local child =  "Bengkayang"
local parent = "Sambas"
local aggpop_2000 = 787215
local chdpop_2001 = 178375
local parpop_2001 = 615890
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
*/

* Bengkayang split from Sambas
	* Instead of imputing 2000 pop from 2001 ratio, using 2000 census:
	* folder: "District Splits Firms Indonesia\Raw_Data\BPS\Population"
	* document: "Kalimantan Barat Census Pop by District.xls"
	* document: "KOTA SINGKAWANG DALAM ANGKA 2003.pdf"
	* page: 41
	* First document reports pop for Bengkayang including Singkawang, so 
	* need to subtract Singkawang population from this.
	
replace pop = 333089 - 151622 ///
	if region_type == "Kab." & region == "Bengkayang" & year == 2000

replace pop = 454126 ///
	if region_type == "Kab." & region == "Sambas" & year == 2000
	
* Kota Singkawang in 2000
	* Part of Bengkayang in 1999-2000 and Sambas pre-1999
	* Use 2000 census:
	* folder: "District Splits Firms Indonesia\Raw_Data\BPS\Population"
	* document: "KOTA SINGKAWANG DALAM ANGKA 2003.pdf"
	* page: 41
	
replace pop = 151622 ///
	if region_type == "Kota" & region == "Singkawang" & year == 2000
		
* Kota Singkawang and Kab. Sambas in 2001
	* INDO-DAPOER treats Singkawang as if it is part of Sambas in 1999-2000,
	* when in fact it is part of Bengkayang.
	* Use relative 2000 census populations of Sambas and Singkawang to impute
	* 2001 pop for both
	
local child =  "Singkawang"
local parent = "Sambas"
local aggpop_2001 = 615890
local chdpop_2000 = 151622
local parpop_2000 = 454126
local ratio = `chdpop_2000'/(`chdpop_2000' + `parpop_2000')

replace pop = `aggpop_2001'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2001
	
replace pop = `aggpop_2001'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2001		
	
* Landak split from Pontianak

local child =  "Landak"
local parent = "Pontianak"
local aggpop_2000 = 913572
local chdpop_2001 = 284422
local parpop_2001 = 644698
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kota Banjarbaru split from Banjar

local child =  "Banjarbaru"
local parent = "Banjar"
local aggpop_2000 = 535917
local chdpop_2001 = 122742
local parpop_2001 = 417024
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
** 3 children: Kutai Barat, Kutai Timur, & Kota Bontang split from Kutai Kartanegara

local child1 = "Kutai Barat"
local child2 = "Kutai Timur"
local child3 = "Bontang"
local parent = "Kutai Kartanegara"
local aggpop_2000  = 812744
local chd1pop_2001 = 139903
local chd2pop_2001 = 153729
local chd3pop_2001 = 105263
local parpop_2001  = 444000
local ratio1 = ///
`chd1pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')
local ratio2 = ///
`chd2pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')
local ratio3 = ///
`chd3pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `chd3pop_2001' + `parpop_2001')

forval c = 1/2 {
	replace pop = `aggpop_2000'*`ratio`c''	///
		if region_type == "Kab." & region == "`child`c''" & year == 2000
}

replace pop = `aggpop_2000'*`ratio3'	///
		if region_type == "Kota" & region == "`child3'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio1' - `ratio2' - `ratio3') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
** 2 children: Malinau & Nunukan split from Bulungan

local child1 = "Malinau"
local child2 = "Nunukan"
local parent = "Bulungan"
local aggpop_2000  = 214503
local chd1pop_2001 = 38121
local chd2pop_2001 = 97988
local parpop_2001  = 85657
local ratio1 = `chd1pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')
local ratio2 = `chd2pop_2001'/(`chd1pop_2001' + `chd2pop_2001' + `parpop_2001')

forval c = 1/2 {
	replace pop = `aggpop_2000'*`ratio`c''	///
		if region_type == "Kab." & region == "`child`c''" & year == 2000
}
	
replace pop = `aggpop_2000'*(1 - `ratio1' - `ratio2') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000		
	
* Banggai Kepulauan split from Banggai

local child =  "Banggai Kepulauan"
local parent = "Banggai"
local aggpop_2000 = 410223
local chdpop_2001 = 142242
local parpop_2001 = 274906
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Morowali split from Poso

local child =  "Morowali"
local parent = "Poso"
local aggpop_2000 = 390375
local chdpop_2001 = 160648
local parpop_2001 = 234231
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Buol split from Toli-Toli

local child =  "Buol"
local parent = "Toli-Toli"
local aggpop_2000 = 270974
local chdpop_2001 = 99049
local parpop_2001 = 177300
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Luwu Utara split from Luwu

local child =  "Luwu Utara"
local parent = "Luwu"
local aggpop_2000 = 758517
local chdpop_2001 = 437672
local parpop_2001 = 405611
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Boalemo split from Gorontalo 

local child =  "Boalemo"
local parent = "Gorontalo"
local aggpop_2000 = 705312
local chdpop_2001 = 192848
local parpop_2001 = 521318
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Maluku Tenggara Barat split from Maluku Tenggara

local child =  "Maluku Tenggara Barat"
local parent = "Maluku Tenggara"
local aggpop_2000 = 342740
local chdpop_2001 = 151200
local parpop_2001 = 196070
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Buru split from Maluku Tengah

local child =  "Buru"
local parent = "Maluku Tengah"
local aggpop_2000 = 651120
local chdpop_2001 = 125570
local parpop_2001 = 531550
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kota Ternate split from Halmahera Barat

local child =  "Ternate"
local parent = "Halmahera Barat"
local aggpop_2000 = 669362
local chdpop_2001 = 166314
local parpop_2001 = 468985
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Mimika split from Fakfak

local child =  "Mimika"
local parent = "Fakfak"
local aggpop_2000 = 169603
local chdpop_2001 = 99656
local parpop_2001 = 82192
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kab." & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	
	
* Kota Sorong split from Sorong

local child =  "Sorong"
local parent = "Sorong"
local aggpop_2000 = 296199
local chdpop_2001 = 151848
local parpop_2001 = 143145
local ratio = `chdpop_2001'/(`chdpop_2001' + `parpop_2001')

replace pop = `aggpop_2000'*`ratio'	///
	if region_type == "Kota" & region == "`child'" & year == 2000
	
replace pop = `aggpop_2000'*(1 - `ratio') ///
	if region_type == "Kab." & region == "`parent'" & year == 2000	

********************************************************************************
* Other Incorrect Population Values
********************************************************************************
	
/*	
* Incorrect pop in 2000 b/c it includes child districts from 1999 splits
	* Not "incorrect" if we want to aggregate to 1998 or earlier borders
	
foreach k in Bulungan Bengkalis	Batanghari Sorong Fakfak Bungo ///
			 "Lampung Tengah" "Lampung Utara" "Tanjung Jabung Barat" ///
			 Luwu Kampar "Indragiri Hulu" "Kutai Kartanegara" "Tapanuli Utara" ///
			 "Maluku Tenggara" Paniai Poso Merangin "Aceh Utara" {
	
	replace pop = . ///
		if region_type == "Kab." & region == "`k'" & year == 2000	
		
}
*/

* Kab. Malaka split from Kab. Belu in 2013, but Kab. Belu pop in 2011-13
	* clearly corresponds to parent area only 
	* No pop data on Malaka in 2014, so cannot impute using ratio
	
replace pop = . ///
	if region_type == "Kab." & region == "Belu" & inrange(year,2011,2013)

* Kab. Pohuwato split from Kab. Boalemo in 2003, but Kab. Boalemo pop in 2002-3
	* clearly corresponds to parent area only
	* Impute using pop ratio in 2004:
		* name_2014		year	pop
		* Kab. Boalemo	2004	106097
		* Kab. Pohuwato	2004	105804
		* ratio = (child pop)/(parent pop)
		
gen ratio = 105804/106097
replace pop = (1 + ratio)*pop ///
	if region_type == "Kab." & region == "Boalemo" & inrange(year,2002,2003)		
drop ratio

* Kab. Natuna missing pop in 2000, but apparently not due to backcasting issue
	* (log) linearly interpolate using values in 2001 and 2003
	/*
	name_2014	year	pop
	Kab. Natuna	2001	78279
	Kab. Natuna	2002	78610
	Kab. Natuna	2003	79210
	*/
	
gen beta = (1/2)*log(79210/78279)
replace pop = 78279*exp(beta*(year - 2001)) ///
	if region_type == "Kab." & region == "Natuna" & year == 2000	
drop beta

* Kota Batam missing pop in 2000, but not due to backcasting issue
	* (log) linearly interpolate using values in 2001 and 2003
	/*
	name_2014	year	pop
	Kota Batam	2001	491853
	Kota Batam	2002	551054
	Kota Batam	2003	598425
	*/
	
gen beta = (1/2)*log(598425/491853)
replace pop = 491853*exp(beta*(year - 2001)) ///
	if region_type == "Kota" & region == "Batam" & year == 2000	
drop beta		

* Kab. Puncak Jaya missing pop in 2000, but apparently not due to backcasting issue
	* (log) linearly interpolate using values in 2001 and 2003
	/*
	name_2014	year	pop
	Kab. Puncak Jaya	2001	88739
	Kab. Puncak Jaya	2002	99232
	Kab. Puncak Jaya	2003	110965
	*/
	
gen beta = (1/2)*log(110965/88739)
replace pop = 88739*exp(beta*(year - 2001)) ///
	if region_type == "Kab." & region == "Puncak Jaya" & year == 2000	
drop beta	

* Kab. Tojo Una-Una split from Kab. Poso in 2003, but Kab. Boalemo pop in 2003
	* clearly corresponds to parent area only
	* Impute using pop ratio in 2004:
	/* 
	name_2014			year	pop
	Kab. Poso			2002	238588
	Kab. Tojo Una-Una	2002	
	Kab. Poso			2003	149121
	Kab. Tojo Una-Una	2003	
	Kab. Poso			2004	127871
	Kab. Tojo Una-Una	2004	147708
	*/
	* (log) linearly interpolate using values in 2002 and 2004
	
gen beta = (1/2)*log((127871 + 147708)/238588)
replace pop = 238588*exp(beta*(year - 2002)) ///
	if region_type == "Kab." & region == "Poso" & year == 2003	
drop beta	

* Kab. Gunung Mas and Kab. Pulang Pisau split from Kab. Kapuas in 2002
	* nonmissing pop for all three in 2003, but children are clearly double 
	* counted in Kapuas 2003 pop value and apparently triple counted in 2000-2. 
	* INDO-DAPOER data:
		/*
		name_2014			year	pop
		Kab. Kapuas			1999	551100
		Kab. Pulang Pisau	1999	
		Kab. Gunung Mas		1999	
		Kab. Kapuas			2000	724520
		Kab. Pulang Pisau	2000	
		Kab. Gunung Mas		2000	
		Kab. Kapuas			2001	733440
		Kab. Pulang Pisau	2001	
		Kab. Gunung Mas		2001	
		Kab. Kapuas			2002	742360
		Kab. Pulang Pisau	2002	
		Kab. Gunung Mas		2002	
		Kab. Kapuas			2003	557180
		Kab. Pulang Pisau	2003	113070
		Kab. Gunung Mas		2003	81020
		Kab. Kapuas			2004	328833
		Kab. Pulang Pisau	2004	115033
		Kab. Gunung Mas		2004	84093
		*/

	* 2003 - eliminate double counting -> pop = 363090
	replace pop = pop - 113070 - 81020 ///
		if region_type == "Kab." & region == "Kapuas" & year == 2003
		
	* 2000-2 agg pop: (log) linearly interpolate using values in 1999 (551100)
		* and 2003 (557180)
		* Y_t = Y_1999 * e^(beta*(t - 1999)), where beta is est. ann. growth rate
		* beta = (1/4)*log(Y_2003/Y_1999)
	gen beta = (1/4)*log(557180/551100)
	replace pop = 551100*exp(beta*(year - 1999)) ///
		if region_type == "Kab." & region == "Kapuas" & inrange(year,2000,2002)
	drop beta
	
* Kab. Luwu Timur split from Kab. Luwu Utara in 2003, but Kab. Luwu Utara pop in
	* 2003 clearly corresponds to parent area only
	* Impute using pop ratio in 2004:
	/*
	name_2014		year	pop
	Kab. Luwu Utara	2004	279498
	Kab. Luwu Timur	2004	200421
	*/
		* ratio = (child pop)/(parent pop)
		
gen ratio = 200421/279498
replace pop = (1 + ratio)*pop ///
	if region_type == "Kab." & region == "Luwu Utara" & inrange(year,2001,2003)
drop ratio		
	
* Kab. Intan Jaya and Kab. Deiyai split from Kab. Paniai in 2008, but 
	* Kab. Paniai pop in 2001-9 clearly corresponds to parent area only
	* Impute using pop ratio in 2010:
		/*
		name_2014		year	pop
		
		Kab. Paniai		2001	102308
		Kab. Intan Jaya	2001	
		Kab. Deiyai		2001	
		...
		Kab. Paniai		2010	153432
		Kab. Intan Jaya	2010	40490
		Kab. Deiyai		2010	62119
		*/
		* ratio = (child pop)/(parent pop)
		
gen ratio = (40490 + 62119)/153432
replace pop = (1 + ratio)*pop ///
	if region_type == "Kab." & region == "Paniai" & inrange(year,2001,2009)		
drop ratio	

********************************************************************************
* Round pop to nearest integer so it does not look weird in summary stats
********************************************************************************

replace pop = round(pop)


