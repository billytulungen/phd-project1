********************************************************************************
* zz_verify_headline_numbers.do
* Do the paper's headline numbers still hold on the panel that exists TODAY?
*
* WHY THIS IS NEEDED. All 25 tables that main.tex \inputs were built 8-12 August.
* analysis_panel_nb2005.dta was rebuilt on 15 August 17:09 by the
* D_exposure_interval fix (master A.10 -> B0.0 -> B0.0b). Every table therefore
* predates the data it claims to describe. Per this project's own documented trap,
* a table's timestamp is not evidence its contents are current, so each headline
* number is re-estimated here against the recorded anchor rather than assumed.
*
* Anchors on trial (from the 2026-08-09 Tier-B run, recorded in CLAUDE.md §8):
*   m0  TWFE no controls        -0.0186348 (0.0031610)  N=303,457
*   m0c TWFE baseline x wave    -0.0202359 (0.0032841)  N=292,712
*   base conflict_any = 0.026
*   abstract claims ~1.1pp against a 4.8% pre-exposure mean
*
* Output: 5. output/tables/tab_verify_headline.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_verify_headline_numbers.log", replace text

di as text "==== Verifikasi angka headline — $S_DATE $S_TIME ===="

use "4. cleandata/analysis_panel_nb2005.dta", clear
di as text "  panel: N=" _N
keep if in_sample == 1
di as text "  in_sample: N=" _N

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen byte always  = (g_wave == 2)

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

tempname pf
postfile `pf' str24 spec double b se n target_b target_n using "3. temp/_verify.dta", replace

di as text _newline _dup(78) "="
di as text "1. JANGKAR TWFE"
di as text _dup(78) "="

qui reghdfe conflict_any D_treat, absorb(village_code year_podes) vce(cluster village_code)
post `pf' ("m0") (_b[D_treat]) (_se[D_treat]) (e(N)) (-.0186348) (303457)
di as text "  m0  : b=" %10.7f _b[D_treat] " se=" %9.7f _se[D_treat] " N=" %9.0fc e(N)
di as text "        target -0.0186348 (0.0031610) N=303,457"
di as text "        SELISIH b=" %10.7f (_b[D_treat]-(-.0186348)) "  N=" %9.0fc (e(N)-303457)

qui reghdfe conflict_any D_treat $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
post `pf' ("m0c") (_b[D_treat]) (_se[D_treat]) (e(N)) (-.0202359) (292712)
di as text "  m0c : b=" %10.7f _b[D_treat] " se=" %9.7f _se[D_treat] " N=" %9.0fc e(N)
di as text "        target -0.0202359 (0.0032841) N=292,712"
di as text "        SELISIH b=" %10.7f (_b[D_treat]-(-.0202359)) "  N=" %9.0fc (e(N)-292712)

di as text _newline _dup(78) "="
di as text "2. BASIS OUTCOME (abstrak mengklaim 4,8% rerata pra-paparan)"
di as text _dup(78) "="
qui summ conflict_any
di as text "  mean conflict_any (semua in_sample)     = " %7.5f r(mean)
qui summ conflict_any if D_treat == 0
di as text "  mean conflict_any (belum terpapar)      = " %7.5f r(mean)
qui summ conflict_any if g_wave > 0 & wave_num < g_wave
di as text "  mean conflict_any (PRA-paparan, treated)= " %7.5f r(mean) "   <- pembanding abstrak"
qui summ conflict_any if g_wave == 0
di as text "  mean conflict_any (tidak pernah)        = " %7.5f r(mean)
foreach y in conflict_gate conflict_desa conflict_warga {
    qui summ `y' if g_wave > 0 & wave_num < g_wave
    di as text "  mean `y' (pra-paparan)  = " %7.5f r(mean)
}

di as text _newline _dup(78) "="
di as text "3. SPESIFIKASI UTAMA YANG DIREKOMENDASIKAN (buang selalu-terpapar + prov x wave)"
di as text _dup(78) "="
foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
    qui reghdfe `y' D_treat if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    qui summ `y' if g_wave > 0 & wave_num < g_wave
    local bm = r(mean)
    qui reghdfe `y' D_treat if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    post `pf' ("rec_`y'") (_b[D_treat]) (_se[D_treat]) (e(N)) (.) (.)
    di as text "  " %-16s "`y'" " b=" %10.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) ///
        "  N=" %9.0fc e(N) "  %basis-pra=" %6.1f 100*_b[D_treat]/`bm'
}

di as text _newline _dup(78) "="
di as text "4. STRUKTUR PANEL"
di as text _dup(78) "="
qui count if wave_num == 2
di as text "  desa in_sample        : " r(N)
qui duplicates report village_code wave_num
di as text "  N total in_sample     : " _N
qui count if wave_num == 2 & g_wave > 0
di as text "  pernah terpapar       : " r(N)
qui count if wave_num == 2 & always
di as text "  selalu-terpapar (2005): " r(N)

postclose `pf'
use "3. temp/_verify.dta", clear
gen double diff_b = b - target_b
gen double diff_n = n - target_n
format b se target_b diff_b %11.7f
list, noobs
export delimited using "5. output/tables/tab_verify_headline.csv", replace

log close
