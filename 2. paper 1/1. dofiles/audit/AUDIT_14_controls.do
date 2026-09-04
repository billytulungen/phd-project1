********************************************************************************
* AUDIT_14_controls.do
* Mengaudit konstruksi variabel kontrol: apakah benar-benar baseline (pra-perlakuan),
* seberapa lengkap cakupannya, dan apakah baseline yang "tercemar" (desa yang sudah
* terpapar sebelum pencacahan Agustus 2002) menggerakkan hasil.
* Output: 2. log/AUDIT_14_controls.log
********************************************************************************
version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_14_controls.log", replace text

global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

di as text _dup(78) "="
di as text "AUDIT 14 - VARIABEL KONTROL"
di as text _dup(78) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}

*-- 1. Apakah b0_* benar-benar tetap sepanjang waktu (baseline, bukan time-varying)
di as text _newline "1. Apakah baseline benar-benar tidak berubah antar gelombang"
foreach v of varlist b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap {
    qui by village_code, sort: egen double _sd = sd(`v')
    qui su _sd
    di as text "    AUDIT ctrl_within_sd_`v' = " %9.7f r(max)
    qui drop _sd
}

*-- 2. Cakupan: berapa yang hilang
di as text _newline "2. Cakupan baseline (in_sample, N = 303.457)"
foreach v of varlist b0_* {
    qui count if missing(`v')
    di as text "    AUDIT ctrl_miss_`v' = " r(N)
}

*-- 3. Baseline tercemar
di as text _newline "3. Baseline tercemar (paparan pertama sebelum Agustus 2002)"
qui su b0_contaminated
di as text "    AUDIT ctrl_contaminated_share = " %7.5f r(mean)
preserve
    qui by village_code, sort: gen byte _f = _n == 1
    qui count if _f & b0_contaminated == 1
    di as text "    AUDIT ctrl_contaminated_villages = " r(N)
restore

*-- 4. Apakah membuang baseline tercemar menggerakkan hasil
di as text _newline "4. Estimasi ulang tanpa desa berbaseline tercemar"
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
gen byte always = (g_wave == 2)
gen byte D_abs = (wave_num >= g_wave & g_wave > 0)
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' D_abs $ctrl_bxw if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "    AUDIT ctrl_base_`y' = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
    qui reghdfe `y' D_abs $ctrl_bxw if always == 0 & b0_contaminated == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "    AUDIT ctrl_clean_`y' = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
    qui reghdfe `y' D_abs if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "    AUDIT ctrl_none_`y' = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
}

*-- 5. Berapa observasi yang hilang karena kontrol hilang
di as text _newline "5. Kehilangan observasi akibat kontrol hilang"
qui count if always == 0
di as text "    AUDIT ctrl_frame_N = " r(N)
egen byte _anymiss = rowmiss($ctrl_bxw)
qui count if always == 0 & _anymiss > 0
di as text "    AUDIT ctrl_dropped_by_missing = " r(N)

log close
