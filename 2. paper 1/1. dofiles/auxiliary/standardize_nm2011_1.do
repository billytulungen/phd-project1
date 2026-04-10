
foreach d in "W O D A" "" "" "" "" "" "" "" "" "" "" "" "" "" {
	replace nm2011_1 = subinstr(nm2011_1," ","",.) if nm2011_1 == "`d'"
}

replace nm2011_1 = "" if nm2011_1 == ""
replace nm2011_1 = "" if nm2011_1 == ""
replace nm2011_1 = "" if nm2011_1 == ""
replace nm2011_1 = "" if nm2011_1 == ""




	

