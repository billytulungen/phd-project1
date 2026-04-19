set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/"
log using "2. log/diag2.log", replace text

* Crosswalk 2018-2024
use "3. temp/crosswalk_2018_2024_to_2003.dta", clear
di "=== crosswalk_2018_2024_to_2003.dta: N=" _N " ==="
describe, short
foreach yr in 2018 2021 2024 {
    qui count if year_podes == `yr'
    local tot = r(N)
    qui count if year_podes == `yr' & !mi(id_parent_2003)
    local mat = r(N)
    local unm = `tot' - `mat'
    di "Wave `yr': `mat'/`tot' matched (" string(`mat'/`tot'*100,"%5.1f") "%) — unmatched: `unm'"
}

* D2 Papua recode
preserve
keep if year_podes == 2024
count if substr(id2024_str,1,2)=="92"
di "  Papua Barat Daya (92xx) remaining: " r(N) " (expect 0)"
count if inlist(substr(id2024_str,1,2),"95","96","97")
di "  Papua 95-97xx remaining: " r(N) " (expect 0)"
restore

* Ghost parents file check
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    capture import excel "2. log/ghost_parents_wave`yr'.xlsx", firstrow clear
    if _rc == 0 {
        di "ghost_parents_wave`yr'.xlsx: N=" _N
    }
    else {
        di "ghost_parents_wave`yr'.xlsx: not found or error"
    }
}

* Crosswalk all waves
capture use "3. temp/crosswalk_all_waves_to_2003.dta", clear
if _rc {
    di "crosswalk_all_waves_to_2003.dta: not found"
}
else {
    di "=== crosswalk_all_waves_to_2003.dta: N=" _N " ==="
    describe, short
    cap levelsof year_podes, local(waves)
    foreach yr of local waves {
        qui count if year_podes == `yr'
        local tot = r(N)
        qui count if year_podes == `yr' & !mi(id_parent_2003)
        local mat = r(N)
        di "Wave `yr': `mat'/`tot' (" string(`mat'/`tot'*100,"%5.1f") "%)"
    }
}

* D1: Buton 2014
capture import delimited "00. rawdata/PODES/PODES 2014/podes2014_iddesa_gab.csv", clear varnames(1)
if _rc == 0 {
    gen id_str = string(iddesa_gab, "%010.0f")
    count if substr(id_str,1,4) == "7415"
    di "Buton Selatan (7415xx) in PODES 2014: " r(N)
    count if substr(id_str,1,4) == "7414"
    di "Buton Tengah  (7414xx) in PODES 2014: " r(N)
}

log close
