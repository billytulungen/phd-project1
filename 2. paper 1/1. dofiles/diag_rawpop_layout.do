********************************************************************************
* diag_rawpop_layout.do
* METADATA-ONLY check (variable names + labels via lookfor/ds; NO value export)
* to confirm whether a POPULATION variable exists in the raw PODES 2014/2018/
* 2021/2024 files. If it exists, the all-zero cleaned pop/n_hh is a mapping bug,
* not absent data. Output: 2. log/diag_rawpop_layout.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_rawpop_layout.log", replace text
local PDS "00. rawdata/PODES"

* --- 2014 (single file) ---
di as text "==================== PODES 2014 (podes14.dta) ===================="
use "`PDS'/PODES 2014/podes14.dta", clear
lookfor penduduk
lookfor keluarga

* --- 2018 (single file) ---
di as text "==================== PODES 2018 (podes18.dta) ===================="
use "`PDS'/PODES 2018/podes18.dta", clear
lookfor penduduk
lookfor keluarga

* --- 2021 (split desa_1..4): scan each for penduduk ---
forvalues i = 1/4 {
    di as text "==================== PODES 2021 split `i' ===================="
    capture use "`PDS'/PODES 2021/podes21_desa_`i'.dta", clear
    if _rc {
        di as error "   could not open split `i'"
    }
    else {
        lookfor penduduk
        lookfor keluarga
    }
}

* --- 2024 (split desa_01..0N): scan each for penduduk ---
forvalues i = 1/4 {
    local f = "`PDS'/PODES 2024/podes2024_desa_0`i'.dta"
    capture confirm file "`f'"
    if !_rc {
        di as text "==================== PODES 2024 split 0`i' ===================="
        use "`f'", clear
        lookfor penduduk
        lookfor keluarga
    }
}

di as text "==== DONE ===="
log close
