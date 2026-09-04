********************************************************************************
* AUDIT_09_crosswalk.do
* Menghitung ulang tingkat kecocokan crosswalk per gelombang dan memeriksa
* apakah kolaps pemekaran berperilaku seperti yang dinyatakan paper.
* Output: 2. log/AUDIT_09_crosswalk.log
********************************************************************************
version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_09_crosswalk.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "  AUDIT xw_N = " _N

capture confirm variable match_method
if !_rc {
    di as text _newline "  Metode pencocokan (seluruh panel):"
    qui levelsof match_method, local(mm)
    foreach m of local mm {
        qui count if match_method == "`m'"
        di as text "    AUDIT xw_method_`m' = " r(N)
    }
}
else di as text "  match_method tidak ada di panel ini"

capture confirm variable n_raw_villages
if !_rc {
    di as text _newline "  Kolaps pemekaran (desa mentah per sel induk-gelombang):"
    forvalues i = 1/7 {
        local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
        qui su n_raw_villages if year_podes == `yr'
        di as text "    AUDIT xw_rawvill_`yr'_mean = " %6.3f r(mean) "  maks = " r(max) "  jumlah = " %9.0f r(sum)
    }
}
capture confirm variable had_pemekaran
if !_rc {
    forvalues i = 1/7 {
        local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
        qui su had_pemekaran if year_podes == `yr'
        di as text "    AUDIT xw_pemekaran_`yr' = " %6.4f r(mean)
    }
}

* apakah desa induk konsisten ada di tiap gelombang
di as text _newline "  Keseimbangan panel induk:"
qui bysort village_code: gen byte _nw = _N
qui su _nw
di as text "    AUDIT xw_waves_min = " r(min) "  maks = " r(max)

log close
