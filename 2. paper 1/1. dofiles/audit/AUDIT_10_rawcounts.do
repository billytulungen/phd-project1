version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_10_rawcounts.log", replace text
di as text "  Jumlah desa PODES mentah per gelombang"
foreach spec in "2005|podes05.dta" "2008|podes08.dta" "2011|podes11.dta" "2014|podes14.dta" "2018|podes18.dta" {
    local y = substr("`spec'", 1, 4)
    local f = substr("`spec'", 6, .)
    capture use "00. rawdata/PODES/PODES `y'/`f'", clear
    if _rc == 0 di as text "    AUDIT raw_`y' = " _N
    else di as error "    gagal buka: PODES `y'/`f'"
}
* 2021 dan 2024 tersebar di beberapa berkas; pakai berkas gabungan bila ada
capture use "00. rawdata/PODES/PODES 2021/podes2021_iddesa_gab.dta", clear
if _rc == 0 di as text "    AUDIT raw_2021 = " _N
local fl : dir "00. rawdata/PODES/PODES 2024" files "podes2024_desa_*.dta"
local tot = 0
foreach x of local fl {
    capture use "00. rawdata/PODES/PODES 2024/`x'", clear
    if _rc == 0 {
        local tot = `tot' + _N
        di as text "      `x' : " _N
    }
}
di as text "    AUDIT raw_2024 = `tot'"
log close
