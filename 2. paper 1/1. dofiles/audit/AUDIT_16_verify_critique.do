********************************************************************************
* AUDIT_16_verify_critique.do
* Memeriksa tiga keberatan terhadap uji cakupan ShakeMap:
*  (1) daftar 364 desa disaring memakai bendera paparan yang salah
*      (L_D_mmi6 kalender) alih-alih paparan pertama berjendela (g_wave)
*  (2) baris "kodekan terpapar di semua gelombang" mati oleh FE desa,
*      sehingga identik dengan baris "buang", bukan uji terpisah
*  (3) ATT onset +0,0070 belum pernah diverifikasi ulang
* Output: 2. log/AUDIT_16_verify_critique.log
********************************************************************************
version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_16_verify_critique.log", replace text

di as text _dup(78) "="
di as text "KEBERATAN 1: bendera penyaring yang salah"
di as text _dup(78) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
bysort village_code: egen byte ever6_cal = max(L_D_mmi6)

preserve
    tempfile MIS
    qui import delimited "3. temp/audit_possible_missed_villages.csv", clear stringcols(1)
    qui replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    qui duplicates drop
    qui save `MIS'
restore
merge m:1 id_parent_2005 using `MIS', keep(master match) gen(_mis)
gen byte flagged = (_mis == 3)

* satu baris per desa
preserve
    keep village_code g_wave ever6_cal flagged
    duplicates drop
    qui count if flagged == 1
    di as text "  AUDIT crit1_flagged_villages = " r(N)
    qui count if flagged == 1 & g_wave == 0
    di as text "  AUDIT crit1_flag_never_exposed = " r(N)
    qui count if flagged == 1 & g_wave == 2
    di as text "  AUDIT crit1_flag_always_treated = " r(N)
    qui count if flagged == 1 & g_wave >= 3
    di as text "  AUDIT crit1_flag_identified_cohort = " r(N)
    di as text "  Sebaran kohort desa bertanda:"
    qui tab g_wave if flagged == 1, matcell(_C) matrow(_R)
    forvalues i = 1/`=rowsof(_R)' {
        di as text "    AUDIT crit1_flag_gwave_" _R[`i',1] " = " _C[`i',1]
    }
    * apakah dua bendera itu memang beda
    qui count if ever6_cal == 1
    di as text "  AUDIT crit1_evertreated_calendar = " r(N)
    qui count if g_wave > 0
    di as text "  AUDIT crit1_everexposed_windowed = " r(N)
restore

di as text _newline _dup(78) "="
di as text "KEBERATAN 2: apakah C2 mati oleh FE desa"
di as text _dup(78) "="
gen byte always = (g_wave == 2)
gen byte D_abs = (wave_num >= g_wave & g_wave > 0)
gen byte D_abs_alt = D_abs
replace D_abs_alt = 1 if flagged == 1
* variasi dalam-desa dari D_abs_alt untuk desa bertanda
preserve
    keep if flagged == 1 & always == 0
    bysort village_code: egen double _sd = sd(D_abs_alt)
    qui su _sd
    di as text "  AUDIT crit2_within_sd_max = " %9.7f r(max) "   (0 = tak ada variasi, jadi terserap FE)"
    qui su _sd if _sd > 0 & !mi(_sd)
    di as text "  AUDIT crit2_villages_with_variation = " r(N)
restore

di as text _newline _dup(78) "="
di as text "KEBERATAN 1 lanjutan: penyaringan ulang memakai g_wave"
di as text _dup(78) "="
* penyaringan yang benar: desa bertanda yang BELUM PERNAH terpapar menurut jendela
gen byte flag_clean = (flagged == 1 & g_wave == 0)
preserve
    keep village_code flag_clean
    duplicates drop
    qui count if flag_clean == 1
    di as text "  AUDIT crit1_correct_count = " r(N)
    di as text "  AUDIT crit1_correct_share = " %6.4f r(N)/43351
restore

log close
