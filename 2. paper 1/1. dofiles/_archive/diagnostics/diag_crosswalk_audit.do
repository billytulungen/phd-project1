********************************************************************************
* diag_crosswalk_audit.do
* Audit crosswalk chain_crosswalk_to_2003.csv vs raw PODES iddesa_gab per wave
* Checks panel integrity dan KRB coverage gap
* Output: 2. log/diag_crosswalk_audit.log
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/"
log using "2. log/diag_crosswalk_audit.log", replace text

di _dup(70) "="
di "CROSSWALK AUDIT: chain_crosswalk_to_2003.csv vs raw PODES"
di "Run: $S_DATE  $S_TIME"
di _dup(70) "="

* ── Load chain crosswalk ──────────────────────────────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)

foreach v in wave_id id_parent_2003 {
    replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v') < 10
}
destring year_podes, replace force

qui count
di "  chain_crosswalk_to_2003.csv: " r(N) " rows"
tab year_podes

tempfile cw_all
save `cw_all'

di ""
di _dup(70) "-"
di "PART 1: Per-wave match rate (crosswalk vs raw iddesa_gab)"
di _dup(70) "-"

local total_raw = 0
local total_xw  = 0
local total_unm = 0

local wave_labels 2003 2005 2008 2011 2014 2018 2021 2024
local podes_dirs  `""PODES 2003" "PODES 2005" "PODES 2008" "PODES 2011" "PODES 2014" "PODES 2018" "PODES 2021" "PODES 2024""'
local csv_names   `""podes2003_iddesa_gab" "podes2005_iddesa_gab" "podes2008_iddesa_gab" "podes2011_iddesa_gab" "podes2014_iddesa_gab" "podes2018_iddesa_gab" "podes2021_iddesa_gab" "podes2024_iddesa_gab""'

local i = 0
foreach yr of local wave_labels {
    local i = `i' + 1
    local dir : word `i' of `podes_dirs'
    local csv : word `i' of `csv_names'

    capture import delimited `"00. rawdata/PODES/`dir'/`csv'.csv"', ///
        clear varnames(1) stringcols(_all)
    if _rc {
        di "  MISSING: `csv'.csv — skipping wave `yr'"
        continue
    }

    cap rename iddesa_gab wave_id
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    bysort wave_id: keep if _n == 1
    qui count
    local n_raw = r(N)

    gen int year_podes = `yr'
    tempfile raw_`yr'
    save `raw_`yr''

    merge m:1 wave_id year_podes using `cw_all', keepusing(id_parent_2003 match_method) keep(1 3) nogen

    qui count if !mi(id_parent_2003)
    local n_xw = r(N)
    qui count if mi(id_parent_2003)
    local n_unm = r(N)
    local pct = string(`n_xw' / `n_raw' * 100, "%5.1f")

    di ""
    di "  Wave `yr':"
    di "    Raw villages   : `n_raw'"
    di "    Matched (xwalk): `n_xw'  (`pct'%)"
    di "    Unmatched      : `n_unm'"

    if `n_xw' > 0 {
        tab match_method if !mi(match_method)
    }

    if `n_unm' > 0 & `n_unm' <= 5000 {
        preserve
        keep if mi(id_parent_2003)
        gen kab = substr(wave_id, 1, 4)
        contract kab, freq(n_unm_kab)
        gsort -n_unm_kab
        di "    Top unmatched kab (up to 5):"
        list kab n_unm_kab in 1/5, noobs clean
        restore
    }

    local total_raw = `total_raw' + `n_raw'
    local total_xw  = `total_xw'  + `n_xw'
    local total_unm = `total_unm' + `n_unm'
}

di ""
di _dup(70) "="
local pct_tot = string(`total_xw' / `total_raw' * 100, "%5.1f")
di "OVERALL: `total_xw' / `total_raw' = `pct_tot'% matched"
di "OVERALL UNMATCHED: `total_unm'"
di _dup(70) "="


di ""
di _dup(70) "-"
di "PART 2: Panel file integrity"
di _dup(70) "-"

capture use "4. cleandata/podes_panel_harmonized.dta", clear
if _rc {
    di "  podes_panel_harmonized.dta NOT FOUND"
}
else {
    qui count
    di "  podes_panel_harmonized.dta: " r(N) " obs"
    cap confirm variable year_podes
    if !_rc {
        tab year_podes
    }
    cap confirm variable conflict_intergroup
    if !_rc {
        qui count if mi(conflict_intergroup)
        di "  Missing conflict_intergroup: " r(N)
    }
}

capture use "4. cleandata/podes_panel_unbalanced.dta", clear
if !_rc {
    qui count
    di "  podes_panel_unbalanced.dta: " r(N) " obs"
}


di ""
di _dup(70) "-"
di "PART 3: KRB coverage gap (villages without KRB record)"
di _dup(70) "-"

capture use "4. cleandata/podes_panel_harmonized.dta", clear
if !_rc {
    keep id_parent_2003
    bysort id_parent_2003: keep if _n == 1
    qui count
    local n_villages = r(N)
    di "  Unique villages in panel: " `n_villages'
    tempfile panel_villages
    save `panel_villages'

    import delimited "4. cleandata/krb_flag_b2003.csv", clear varnames(1) stringcols(_all)
    replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") ///
        if !mi(real(id_parent_2003)) & strlen(id_parent_2003) < 10
    destring krb_kelas_num krb_medium_high, replace force
    tempfile krb_flag
    save `krb_flag'

    use `panel_villages', clear
    merge m:1 id_parent_2003 using `krb_flag', nogen

    qui count if !mi(krb_medium_high)
    di "  With KRB record    : " r(N)
    qui count if mi(krb_medium_high)
    local n_no_krb = r(N)
    di "  WITHOUT KRB record : " `n_no_krb'
    local pct_nokrb = string(`n_no_krb' / `n_villages' * 100, "%5.1f")
    di "  Share no-KRB       : `pct_nokrb'%"
    qui count if krb_medium_high == 1
    di "  in_sample=1 (med/high): " r(N)
    qui count if krb_medium_high == 0
    di "  in_sample=0 (low)    : " r(N)

    if `n_no_krb' > 0 {
        di ""
        di "  Top provinces among no-KRB villages:"
        gen prov_id = substr(id_parent_2003, 1, 2)
        preserve
        keep if mi(krb_medium_high)
        contract prov_id, freq(n)
        gsort -n
        list prov_id n in 1/10, noobs clean
        restore
    }
}


di ""
di _dup(70) "-"
di "PART 4: podes_mmi_b2003.dta — final analysis dataset"
di _dup(70) "-"

capture use "4. cleandata/podes_mmi_b2003.dta", clear
if !_rc {
    qui count
    di "  Total obs     : " r(N)
    qui count if in_sample == 1
    di "  in_sample==1  : " r(N)
    qui count if in_sample == 0
    di "  in_sample==0  : " r(N)
    qui count if mi(in_sample)
    di "  in_sample miss: " r(N)
    cap confirm variable L1_mmi_mean
    if !_rc {
        qui count if mi(L1_mmi_mean) & in_sample == 1
        di "  L1_mmi_mean miss (in_sample==1): " r(N)
    }
    cap confirm variable L1_D_mmi6
    if !_rc {
        qui sum L1_D_mmi6 if in_sample == 1
        di "  L1_D_mmi6 mean (treated share, in_sample==1): " string(r(mean)*100, "%5.2f") "%"
    }
}
else {
    di "  podes_mmi_b2003.dta NOT FOUND"
}


di ""
di _dup(70) "="
di "AUDIT SELESAI: $S_DATE  $S_TIME"
di _dup(70) "="
log close
