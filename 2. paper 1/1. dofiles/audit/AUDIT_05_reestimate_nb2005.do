********************************************************************************
* AUDIT_05_reestimate_nb2005.do
* Menyusun ulang spesifikasi preferensi dari nol, bukan memanggil do-file lama,
* supaya angka utama paper diuji ulang secara independen. Lalu dua uji ketahanan
* terhadap gempa yang tidak punya ShakeMap (lihat AUDIT_03).
* Output: 2. log/AUDIT_05_reestimate_nb2005.log
********************************************************************************
version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_05_reestimate_nb2005.log", replace text

global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

*-------------------------------------------------------------------------------
* Bangun sampel estimasi
*-------------------------------------------------------------------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
gen byte always = (g_wave == 2)
gen byte D_abs  = (wave_num >= g_wave & g_wave > 0)
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5) if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

di as text _newline _dup(80) "="
di as text "BAGIAN A. Menyusun ulang spesifikasi preferensi"
di as text _dup(80) "="
qui count if always == 0
di as text "  AUDIT A_N_estimation_frame = " r(N)
qui count if always == 1
di as text "  AUDIT A_N_always_treated = " r(N)

foreach y in conflict_any conflict_warga {
    qui su `y' if rel < 0 & !mi(rel)
    di as text "  AUDIT A_premean_`y' = " %9.6f r(mean)
    qui reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar $ctrl_bxw ///
        if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    local Nes = e(N)
    qui test lead4 lead3 lead2
    di as text "  AUDIT A_pretrend_`y'_F = " %7.3f r(F) "   p = " %6.4f r(p)
    qui reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar $ctrl_bxw ///
        if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  AUDIT A_es_`y'_lag0 = " %9.5f _b[lag0] "  (" %8.5f _se[lag0] ")"
    di as text "  AUDIT A_es_`y'_lag1 = " %9.5f _b[lag1] "  (" %8.5f _se[lag1] ")"
    di as text "  AUDIT A_es_`y'_N = `Nes'"
    qui reghdfe `y' D_abs $ctrl_bxw if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  AUDIT A_att_`y'_ctrl = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
    qui reghdfe `y' D_abs if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  AUDIT A_att_`y'_noctrl = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
}

*-------------------------------------------------------------------------------
* BAGIAN B. Klaim "sembilan dari sepuluh desa terpapar tanpa konflik sebelumnya"
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "="
di as text "BAGIAN B. Pangsa desa terpapar tanpa konflik sebelumnya"
di as text _dup(80) "="
preserve
    keep if g_wave > 0 & always == 0
    * konflik sebelum paparan pertama
    gen byte pre_conf = (conflict_any == 1) if rel < 0
    bysort village_code: egen byte ever_pre = max(pre_conf)
    bysort village_code: egen byte has_pre_obs = max(rel < 0)
    keep village_code ever_pre has_pre_obs
    duplicates drop
    qui count
    di as text "  AUDIT B_treated_villages = " r(N)
    qui count if has_pre_obs == 1
    local nobs = r(N)
    di as text "  AUDIT B_treated_with_pre_obs = `nobs'"
    qui count if has_pre_obs == 1 & ever_pre == 0
    di as text "  AUDIT B_no_prior_conflict = " r(N)
    di as text "  AUDIT B_share_no_prior = " %6.4f r(N)/`nobs'
restore

*-------------------------------------------------------------------------------
* BAGIAN C. Ketahanan terhadap gempa tanpa ShakeMap
*-------------------------------------------------------------------------------
di as text _newline _dup(80) "="
di as text "BAGIAN C. Gempa tanpa ShakeMap (364 desa yang mungkin salah kode)"
di as text _dup(80) "="
preserve
    tempfile MIS
    qui import delimited "3. temp/audit_possible_missed_villages.csv", clear stringcols(1)
    qui replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    qui duplicates drop
    qui save `MIS'
restore
merge m:1 id_parent_2005 using `MIS', keep(master match) gen(_mis)
gen byte possibly_missed = (_mis == 3)
qui su possibly_missed
di as text "  AUDIT C_flagged_obs = " r(sum)
preserve
    qui keep if possibly_missed == 1
    qui by village_code, sort: gen byte _f = _n == 1
    qui count if _f
    di as text "  AUDIT C_flagged_villages = " r(N)
restore

* C1: buang desa yang mungkin salah kode
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' D_abs $ctrl_bxw if always == 0 & possibly_missed == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  AUDIT C1_drop_`y' = " %9.5f _b[D_abs] "  (" %8.5f _se[D_abs] ")  N = " e(N)
}
* C2: perlakukan mereka sebagai terpapar sejak gelombang pertama pasca-gempa yang hilang
*     Pendekatan konservatif: anggap terpapar di SELURUH gelombang, sehingga mereka
*     keluar dari kelompok pembanding tak-pernah-terpapar sepenuhnya.
gen byte D_abs_alt = D_abs
replace D_abs_alt = 1 if possibly_missed == 1
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' D_abs_alt $ctrl_bxw if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  AUDIT C2_recode_`y' = " %9.5f _b[D_abs_alt] "  (" %8.5f _se[D_abs_alt] ")  N = " e(N)
}

di as text _newline _dup(80) "="
di as text "AUDIT 05 SELESAI"
di as text _dup(80) "="
log close
