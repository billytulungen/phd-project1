********************************************************************************
* Diagnostic: Match rates across all PODES waves
* Reads existing crosswalk + panel files — does NOT re-run cleaning
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/"
log using "2. log/diag_match_rates.log", replace text

di ""
di "========================================================================"
di "PART 1: Crosswalk 2018-2024 → 2003 (from 3. temp/)"
di "========================================================================"

use "3. temp/crosswalk_2018_2024_to_2003.dta", clear
di "Variables in file:"
describe

di ""
di "--- Match rate by wave (2018/2021/2024 → 2003) ---"
foreach yr in 2018 2021 2024 {
    qui count if year_podes == `yr'
    local tot = r(N)
    qui count if year_podes == `yr' & !mi(id_parent_2003)
    local mat = r(N)
    local unm = `tot' - `mat'
    local pct = string(`mat'/`tot'*100, "%5.1f")
    di "  Wave `yr': `mat'/`tot' matched (`pct'%) — unmatched: `unm'"
}

di ""
di "--- Unmatched 2018: top 10 kabupaten ---"
preserve
keep if year_podes == 2018 & mi(id_parent_2003)
if _N > 0 {
    cap gen kab_str = substr(id2018_str, 1, 4)
    contract kab_str, freq(n)
    gsort -n
    list in 1/10, noobs
}
else di "  All 2018 matched."
restore

di ""
di "--- Unmatched 2021: top 10 kabupaten ---"
preserve
keep if year_podes == 2021 & mi(id_parent_2003)
if _N > 0 {
    cap gen kab_str = substr(id2021_str, 1, 4)
    contract kab_str, freq(n)
    gsort -n
    list in 1/10, noobs
}
else di "  All 2021 matched."
restore

di ""
di "--- Unmatched 2024: top 10 kabupaten ---"
preserve
keep if year_podes == 2024 & mi(id_parent_2003)
if _N > 0 {
    cap gen kab_str = substr(id2024_str, 1, 4)
    contract kab_str, freq(n)
    gsort -n
    list in 1/10, noobs
}
else di "  All 2024 matched."
restore

di ""
di "--- D2: Papua 2024 recode check ---"
preserve
keep if year_podes == 2024
count if substr(id2024_str, 1, 2) == "92"
di "  Papua Barat Daya (92xx) remaining: " r(N) " (expect 0)"
count if inlist(substr(id2024_str, 1, 2), "95", "96", "97")
di "  Papua Selatan/Tengah/Pegunungan (95-97xx) remaining: " r(N) " (expect 0)"
restore

di ""
di "========================================================================"
di "PART 2: Crosswalk all waves → 2003 (from 3. temp/)"
di "========================================================================"

capture use "3. temp/crosswalk_all_waves_to_2003.dta", clear
if _rc {
    di "  File not found: crosswalk_all_waves_to_2003.dta"
}
else {
    describe
    di ""
    di "--- Match rate by wave (all waves) ---"
    cap confirm variable year_podes
    if !_rc {
        qui levelsof year_podes, local(waves)
        foreach yr of local waves {
            qui count if year_podes == `yr'
            local tot = r(N)
            qui count if year_podes == `yr' & !mi(id_parent_2003)
            local mat = r(N)
            local unm = `tot' - `mat'
            local pct = string(`mat'/`tot'*100, "%5.1f")
            di "  Wave `yr': `mat'/`tot' matched (`pct'%) — unmatched: `unm'"
        }
    }
    else {
        di "  Variable year_podes not found — listing variables:"
        describe
    }
}

di ""
di "========================================================================"
di "PART 3: Crosswalk 2005-2014 → 2003 (from 3. temp/)"
di "========================================================================"

capture use "3. temp/crosswalk_2005_2014_to_2003.dta", clear
if _rc {
    di "  File not found: crosswalk_2005_2014_to_2003.dta"
}
else {
    describe
    cap confirm variable year_podes
    if !_rc {
        qui levelsof year_podes, local(waves)
        foreach yr of local waves {
            qui count if year_podes == `yr'
            local tot = r(N)
            * Try common parent ID variable names
            foreach v in id_parent_2003 id2003 parent_2003 id_2003 {
                cap confirm variable `v'
                if !_rc {
                    qui count if year_podes == `yr' & !mi(`v')
                    local mat = r(N)
                    local unm = `tot' - `mat'
                    local pct = string(`mat'/`tot'*100, "%5.1f")
                    di "  Wave `yr': `mat'/`tot' matched (`pct'%) — unmatched: `unm' [via `v']"
                    continue, break
                }
            }
        }
    }
    else {
        di "  Variables:"
        describe
    }
}

di ""
di "========================================================================"
di "PART 4: Panel file — N observations by wave"
di "========================================================================"

foreach f in "podes_panel_harmonized" "podes_panel_unbalanced" "podes_full_preaggregate" {
    capture use "4. cleandata/`f'.dta", clear
    if _rc {
        di "  `f'.dta: NOT FOUND"
        continue
    }
    di ""
    di "--- `f'.dta ---"
    qui count
    di "  Total obs: " r(N)
    * Find wave/year variable
    foreach v in year wave year_podes podes_year yr wave_year {
        cap confirm variable `v'
        if !_rc {
            di "  By `v':"
            tab `v'
            continue, break
        }
    }
}

di ""
di "========================================================================"
di "PART 5: D1 — Buton 2014 kode check"
di "========================================================================"

capture import delimited "00. rawdata/PODES/PODES 2014/podes2014_iddesa_gab.csv", ///
    clear varnames(1)
if _rc {
    di "  podes2014_iddesa_gab.csv not found"
}
else {
    gen id_str = string(iddesa_gab, "%010.0f")
    count if substr(id_str, 1, 4) == "7415"
    di "  Buton Selatan (7415xx) in PODES 2014: " r(N) " obs (if >0: new codes used)"
    count if substr(id_str, 1, 4) == "7414"
    di "  Buton Tengah  (7414xx) in PODES 2014: " r(N) " obs (if >0: new codes used)"
}

di ""
di "========================================================================"
di "DONE. Check log: 2. log/diag_match_rates.log"
di "========================================================================"

log close
