********************************************************************************
* _check_crosswalk_compare.do
* Verifikasi isi dan cakupan dua crosswalk:
*   (A) chain_crosswalk_to_2003.csv  — output dari build_chain_crosswalk.do
*   (B) crosswalk_all_waves_to_2003.dta — output dari clean_podes_0024.do Step C
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_crosswalk_compare.log", replace text

di _dup(70) "="
di "CROSSWALK COMPARISON CHECK  $S_DATE  $S_TIME"
di _dup(70) "="

* ──────────────────────────────────────────────────────────────────────────────
* BAGIAN A: chain_crosswalk_to_2003.csv (build_chain_crosswalk.do)
* ──────────────────────────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "A. chain_crosswalk_to_2003.csv  (build_chain_crosswalk.do)"
di _dup(60) "-"

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "FILE NOT FOUND: 3. temp/chain_crosswalk_to_2003.csv"
}
else {
    import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
        clear varnames(1) stringcols(_all)
    destring year_podes, replace force

    di "Total rows: " _N
    di "Variables: " c(k)
    di ""

    di "-- Cakupan per wave (year_podes) --"
    table year_podes, stat(freq)

    di ""
    di "-- Match method distribution --"
    capture confirm variable match_method
    if _rc == 0 {
        table match_method, stat(freq)
        di ""
        di "-- Match method x wave --"
        table year_podes match_method, stat(freq)
    }
    else {
        di "  Kolom match_method tidak ada"
    }

    di ""
    di "-- Waves yang dicakup: --"
    levelsof year_podes, local(waves_A)
    di "  `waves_A'"

    tempfile xw_chain
    save `xw_chain'
}

* ──────────────────────────────────────────────────────────────────────────────
* BAGIAN B: crosswalk_all_waves_to_2003.dta (clean_podes_0024.do Step C)
* ──────────────────────────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "B. crosswalk_all_waves_to_2003.dta  (clean_podes_0024.do)"
di _dup(60) "-"

capture confirm file "3. temp/crosswalk_all_waves_to_2003.dta"
if _rc != 0 {
    di as error "FILE NOT FOUND: 3. temp/crosswalk_all_waves_to_2003.dta"
}
else {
    use "3. temp/crosswalk_all_waves_to_2003.dta", clear

    di "Total rows: " _N
    di "Variables: " c(k)
    ds
    di ""

    di "-- Cakupan per wave --"
    capture confirm variable year_podes
    if _rc == 0 {
        table year_podes, stat(freq)
    }
    else {
        di "  Tidak ada kolom year_podes, cek nama:"
        ds
    }

    di ""
    di "-- Match rate per wave --"
    capture confirm variable id_parent_2003
    if _rc == 0 {
        count if !mi(id_parent_2003)
        local total_matched = r(N)
        count
        local total_all = r(N)
        di "  TOTAL matched: `total_matched' / `total_all' (" %5.2f `total_matched'/`total_all'*100 "%)"
        di ""
        foreach yr in 2002 2003 2005 2008 2011 2014 2018 2021 2024 {
            quietly count if year_podes == `yr'
            if r(N) > 0 {
                local tot = r(N)
                quietly count if year_podes == `yr' & !mi(id_parent_2003)
                local mat = r(N)
                di "  `yr': " `mat' "/" `tot' " matched  (" %5.2f `mat'/`tot'*100 "%)"
            }
        }
    }
    else {
        di "  Kolom id_parent_2003 tidak ada"
        ds
    }
}

di _newline(1) _dup(70) "="
di "CHECK SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
