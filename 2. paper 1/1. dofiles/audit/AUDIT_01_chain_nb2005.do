********************************************************************************
* AUDIT_01_chain_nb2005.do
* Audit rantai data: PODES mentah -> panel harmonisasi -> panel MMI -> panel analisis.
* Tidak mengestimasi apa pun. Hanya menghitung ulang jumlah, tingkat kecocokan
* penggabungan, dan cakupan variabel, supaya setiap angka struktural di paper
* bisa ditelusuri ke berkas datanya.
* Output: 2. log/AUDIT_01_chain_nb2005.log
********************************************************************************
version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_01_chain_nb2005.log", replace text

di as text _dup(80) "="
di as text "AUDIT 01 - RANTAI DATA"
di as text _dup(80) "="

*-------------------------------------------------------------------------------
* 1. Panel harmonisasi PODES (keluaran Tier A.1-A.3)
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "1. podes_panel_b2005_harmonized.dta"
di as text _dup(80) "-"
use "4. cleandata/podes_panel_b2005_harmonized.dta", clear
di as text "  AUDIT harmonized_N = " _N
qui levelsof year_podes, local(yrs)
di as text "  AUDIT harmonized_waves = `yrs'"
foreach y of local yrs {
    qui count if year_podes == `y'
    di as text "  AUDIT harmonized_N_`y' = " r(N)
}
qui: capture confirm variable id_parent_2005
if _rc == 0 {
    qui egen byte _tagv = tag(id_parent_2005)
    qui count if _tagv
    di as text "  AUDIT harmonized_villages = " r(N)
    qui drop _tagv
}

*-------------------------------------------------------------------------------
* 2. Panel MMI native (keluaran A.7)
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "2. podes_mmi_native_b2005.dta"
di as text _dup(80) "-"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "  AUDIT native_N = " _N
qui count if in_sample == 1
di as text "  AUDIT native_N_insample = " r(N)
qui count if missing(in_sample)
di as text "  AUDIT native_N_insample_miss = " r(N)
qui egen byte _tagv = tag(village_code)
qui count if _tagv
di as text "  AUDIT native_villages = " r(N)
qui drop _tagv

* cakupan MMI: berapa desa-gelombang punya catatan guncangan terukur
capture confirm variable mmi_mean
if _rc == 0 {
    qui count if !missing(mmi_mean)
    di as text "  AUDIT native_mmi_nonmiss = " r(N)
    qui su mmi_mean if in_sample == 1, detail
    di as text "  AUDIT native_mmi_mean = " r(mean)
    di as text "  AUDIT native_mmi_p99 = " r(p99)
    di as text "  AUDIT native_mmi_max = " r(max)
}

*-------------------------------------------------------------------------------
* 3. Panel p2005 (keluaran A.10) -- jangkar id_parent_2005
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "3. podes_mmi_p2005_b2005.dta"
di as text _dup(80) "-"
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
di as text "  AUDIT p2005_N = " _N
qui count if in_sample == 1
di as text "  AUDIT p2005_N_insample = " r(N)

*-------------------------------------------------------------------------------
* 4. Panel analisis (keluaran B0.0b) -- yang dipakai semua regresi
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "4. analysis_panel_nb2005.dta"
di as text _dup(80) "-"
use "4. cleandata/analysis_panel_nb2005.dta", clear
di as text "  AUDIT panel_N = " _N
qui count if in_sample == 1
di as text "  AUDIT panel_N_insample = " r(N)
qui egen byte _tagv = tag(village_code) if in_sample == 1
qui count if _tagv == 1
di as text "  AUDIT panel_villages_insample = " r(N)
qui drop _tagv
qui levelsof year_podes, local(yrs)
di as text "  AUDIT panel_waves = `yrs'"
foreach y of local yrs {
    qui count if year_podes == `y' & in_sample == 1
    di as text "  AUDIT panel_N_`y' = " r(N)
}

* keseimbangan panel
preserve
    qui keep if in_sample == 1
    qui bysort village_code: gen byte _nw = _N
    qui su _nw
    di as text "  AUDIT panel_waves_per_village_min = " r(min)
    di as text "  AUDIT panel_waves_per_village_max = " r(max)
    qui count if _nw != 7
    di as text "  AUDIT panel_villages_unbalanced_obs = " r(N)
restore

*-------------------------------------------------------------------------------
* 5. Variabel hasil
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "5. Variabel hasil (in_sample == 1)"
di as text _dup(80) "-"
foreach v in conflict_any conflict_warga conflict_intergroup conflict_suku conflict_desa {
    capture confirm variable `v'
    if _rc == 0 {
        qui count if !missing(`v') & in_sample == 1
        local nn = r(N)
        qui su `v' if in_sample == 1
        di as text "  AUDIT outcome_`v'_N = `nn'   mean = " %9.6f r(mean)
        forvalues i = 1/7 {
            local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
            qui su `v' if in_sample == 1 & year_podes == `yr'
            di as text "    AUDIT outcome_`v'_`yr' = " %9.6f r(mean) "  (N=" r(N) ")"
        }
    }
    else di as error "  TIDAK ADA: `v'"
}

*-------------------------------------------------------------------------------
* 6. Variabel perlakuan
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "6. Variabel perlakuan (in_sample == 1)"
di as text _dup(80) "-"
foreach v in D_treat L_D_mmi6 L_mmi_mean b0_D_treat {
    capture confirm variable `v'
    if _rc == 0 {
        qui su `v' if in_sample == 1
        di as text "  AUDIT treat_`v'_N = " r(N) "  mean = " %9.6f r(mean)
    }
}

*-------------------------------------------------------------------------------
* 7. Paparan pertama (firstexp) -- kohort
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "-"
di as text "7. 3. temp/firstexp_windowed_nb2005.dta"
di as text _dup(80) "-"
capture use "3. temp/firstexp_windowed_nb2005.dta", clear
if _rc == 0 {
    di as text "  AUDIT firstexp_N = " _N
    qui tab g_wave, matcell(_C) matrow(_R)
    forvalues i = 1/`=rowsof(_R)' {
        di as text "  AUDIT firstexp_gwave_" _R[`i',1] " = " _C[`i',1]
    }
}
else di as error "  TIDAK ADA berkas firstexp"

di as text _newline _dup(80) "="
di as text "AUDIT 01 SELESAI"
di as text _dup(80) "="
log close
