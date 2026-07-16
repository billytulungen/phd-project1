********************************************************************************
* diag_nias_podes2005.do
* Cross-check Cassidy (2025): "PODES 2005 is missing all districts on Nias
* Island." Paper 1 anchor = nb2005 (Nias 2005). Check Nias coverage per wave.
* Output: 2. log/diag_nias_podes2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_nias_podes2005.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "  N total: " _N

* build a 10-digit BPS string key: prefer id_parent_2003 (str10)
capture confirm string variable id_parent_2003
if !_rc {
    gen str10 geokey = id_parent_2003
    di as text "  geokey source: id_parent_2003"
}
else {
    capture confirm numeric variable village_code
    if !_rc {
        tostring village_code, gen(geokey) format(%010.0f) force
        di as text "  geokey source: village_code (numeric->str)"
    }
    else {
        gen str10 geokey = string(village_code)
        di as text "  geokey source: village_code (string)"
    }
}
di as text "  sample geokey values:"
list geokey in 1/3, clean noobs
gen int geolen = length(geokey)
di as text "  geokey length distribution:"
tab geolen

gen str2 prov = substr(geokey,1,2)
gen str4 kab  = substr(geokey,1,4)

* Nias kabupaten (North Sumatra prov 12): 1204 Nias, 1214 Nias Selatan,
* + post-2008 pemekaran 1224/1225/1275
gen byte nias = inlist(kab,"1204","1214","1224","1225","1275")
label define ny 0 "non-Nias" 1 "Nias"
label values nias ny

di as text ""
di as text "==== (1) villages per wave (all) ===="
tab year_podes

di as text ""
di as text "==== (2) KEY CHECK: Nias villages present in EACH wave? ===="
tab year_podes nias, row

di as text ""
di as text "==== (3) North Sumatra prov-12 kab codes flagged Nias, wave 2005 ===="
tab kab if prov=="12" & nias==1 & year_podes==2005

di as text ""
di as text "==== (4) Nias-only: in_sample (KRB) by wave ===="
capture confirm variable in_sample
if !_rc {
    tab year_podes in_sample if nias==1, row
}

di as text ""
di as text "==== (5) Nias MMI exposure by wave (did the 2005 quake register?) ===="
capture confirm variable mmi_mean
if !_rc {
    tabstat mmi_mean if nias==1, by(year_podes) stat(mean max n) columns(stat)
}

di as text ""
di as text "==== DONE ===="
log close
