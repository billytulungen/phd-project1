********************************************************************************
* diag_matchrate_raw.do
* Match-rate crosswalk dihitung LANGSUNG dari raw PODES iddesa_gab.dta (per wave)
* di-merge ke chain_crosswalk_to_2003.csv. Raw TIDAK diubah / disimpan.
* Output: 3. temp/match_rate_raw_stata.csv  (wave, n_raw, n_matched, n_unmatched, rate)
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_matchrate_raw.log", replace text

* -- 1. Load crosswalk sekali, simpan per-wave tempfiles ------------------------
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
    varnames(1) stringcols(_all)
* Normalisasi wave_id 10-digit
replace wave_id = string(real(wave_id), "%010.0f") ///
    if !mi(real(wave_id)) & strlen(wave_id) < 10
keep wave_id id_parent_2003 year_podes
tempfile xw
save `xw'

* -- 2. Loop tiap wave: raw iddesa_gab.dta -> merge crosswalk ------------------
* Path file iddesa_gab per wave (raw, read-only)
local f2003 "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta"
local f2005 "00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.dta"
local f2008 "00. rawdata/PODES/PODES 2008/podes2008_iddesa_gab.dta"
local f2011 "00. rawdata/PODES/PODES 2011/podes2011_iddesa_gab.dta"
local f2014 "00. rawdata/PODES/PODES 2014/podes2014_iddesa_gab.dta"
local f2018 "00. rawdata/PODES/PODES 2018/podes2018_iddesa_gab.dta"
local f2021 "00. rawdata/PODES/PODES 2021/podes2021_iddesa_gab.dta"
local f2024 "00. rawdata/PODES/PODES 2024/podes2024_iddesa_gab.dta"

* Siapkan postfile untuk kumpulkan hasil
tempname P
postfile `P' int wave long n_raw long n_matched long n_unmatched double rate ///
    using "3. temp/match_rate_raw_stata.dta", replace

foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {

    use "`f`yr''", clear

    * Bangun wave_id 10-digit dari iddesa_gab (string atau numeric) — di memory saja
    capture confirm string variable iddesa_gab
    if _rc {
        tostring iddesa_gab, replace force
    }
    replace iddesa_gab = strtrim(iddesa_gab)
    replace iddesa_gab = string(real(iddesa_gab), "%010.0f") ///
        if !mi(real(iddesa_gab)) & strlen(iddesa_gab) < 10
    rename iddesa_gab wave_id

    * Filter desa-level valid (10-digit, suffix desa != 000)
    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    * Dedup ID desa mentah (satu baris per desa)
    bysort wave_id: keep if _n == 1
    keep wave_id
    qui count
    local n_raw = r(N)

    * Merge ke crosswalk subset wave ini
    gen str4 year_podes = "`yr'"
    merge 1:1 wave_id year_podes using `xw', keep(1 3) keepusing(id_parent_2003)

    qui count if _merge == 3
    local n_match = r(N)
    qui count if _merge == 1
    local n_unm = r(N)
    local rate = `n_match'/`n_raw'*100

    di as txt "Wave `yr': raw=`n_raw'  matched=`n_match'  unmatched=`n_unm'  rate=" ///
        as res %6.2f `rate' "%"

    post `P' (`yr') (`n_raw') (`n_match') (`n_unm') (`rate')
}

postclose `P'

* -- 3. Tabel ringkas + export CSV --------------------------------------------
use "3. temp/match_rate_raw_stata.dta", clear
egen long tot_raw   = total(n_raw)
egen long tot_match = total(n_matched)
gen double overall  = tot_match/tot_raw*100

di _n "================ MATCH RATE (RAW PODES via Stata) ================"
list wave n_raw n_matched n_unmatched rate, noobs sepby(wave) ///
    abbreviate(12)
di "  OVERALL: " tot_match[1] " / " tot_raw[1] " = " %6.2f overall[1] "%"

export delimited wave n_raw n_matched n_unmatched rate ///
    using "3. temp/match_rate_raw_stata.csv", replace

log close
