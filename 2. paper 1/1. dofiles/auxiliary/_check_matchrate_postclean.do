********************************************************************************
* _check_matchrate_postclean.do
* Cek match rate aktual setelah clean_podes_0024.do:
*   (1) Distribusi match_method di crosswalk_all_waves_to_2003.dta
*   (2) Match rate per wave dari matchrate_stage1.csv
*   (3) Nasib yang unmatched di podes_panel_harmonized.dta
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_matchrate_postclean.log", replace text

di _dup(70) "="
di "MATCH RATE POST-CLEAN CHECK  $S_DATE  $S_TIME"
di _dup(70) "="

* ──────────────────────────────────────────────────────────────────────────────
* 1. Match method distribution di crosswalk_all_waves_to_2003.dta
* ──────────────────────────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "1. match_method distribution — crosswalk_all_waves_to_2003.dta"
di _dup(60) "-"

use "3. temp/crosswalk_all_waves_to_2003.dta", clear
di "Total rows: " _N

capture confirm variable match_method
if _rc == 0 {
    di ""
    di "-- Overall match_method --"
    table match_method, stat(freq)
    di ""
    di "-- match_method x wave --"
    table year_podes match_method, stat(freq)
}
else {
    di "  match_method tidak ada — hanya: "
    ds
}

* ──────────────────────────────────────────────────────────────────────────────
* 2. matchrate_stage1.csv — match rate PODES raw ID vs crosswalk
* ──────────────────────────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "2. matchrate_stage1.csv (raw PODES ID vs crosswalk)"
di _dup(60) "-"

capture confirm file "5. output/tables/matchrate_stage1.csv"
if _rc == 0 {
    import delimited "5. output/tables/matchrate_stage1.csv", clear varnames(1)
    list
}
else {
    di as error "matchrate_stage1.csv tidak ditemukan"
}

* ──────────────────────────────────────────────────────────────────────────────
* 3. podes_panel_harmonized.dta — cek id_parent_2003 missing vs non-missing
* ──────────────────────────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "3. podes_panel_harmonized.dta — id_parent_2003 coverage"
di _dup(60) "-"

capture confirm file "4. cleandata/podes_panel_harmonized.dta"
if _rc != 0 {
    di as error "FILE NOT FOUND: podes_panel_harmonized.dta"
}
else {
    use "4. cleandata/podes_panel_harmonized.dta", clear
    di "Total obs: " _N

    capture confirm variable id_parent_2003
    if _rc == 0 {
        count if !mi(id_parent_2003)
        local matched = r(N)
        count if mi(id_parent_2003)
        local unmatched = r(N)
        di "  id_parent_2003 non-missing: `matched'"
        di "  id_parent_2003 missing:     `unmatched'"
        di "  Match rate: " %5.2f `matched'/(_N)*100 "%"
        di ""

        di "-- Per wave --"
        foreach yr in 2002 2003 2005 2008 2011 2014 2018 2021 2024 {
            quietly count if year_podes == `yr'
            if r(N) > 0 {
                local tot = r(N)
                quietly count if year_podes == `yr' & !mi(id_parent_2003)
                local mat = r(N)
                quietly count if year_podes == `yr' & mi(id_parent_2003)
                local unmat = r(N)
                di "  `yr': " `mat' "/" `tot' " matched (" %5.2f `mat'/`tot'*100 "%)  — unmatched: `unmat'"
            }
        }
    }
    else {
        di "  Kolom id_parent_2003 tidak ada"
        ds
    }
}

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
