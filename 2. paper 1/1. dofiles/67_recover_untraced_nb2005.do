*===============================================================================
* 67_recover_untraced_nb2005.do
* Audit menemukan empat angka di teks utama yang tidak bisa ditelusuri ke log
* mana pun. Do-file ini menghitungnya, supaya paper melaporkan angka yang
* benar-benar ada, bukan warisan vintage lama atau string hardcoded.
*   (A) lantai mean-reversion: konflik baseline 2005 x tren gelombang
*   (B) theft dengan kovariat, sampel bersama
*   (C) konflik komunal pada subsampel plasebo yang sama, FE provinsi x gelombang
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/67_recover_untraced_nb2005.log", replace text
di _dup(70) "="
di "67_recover_untraced_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

*── panel dasar ───────────────────────────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen byte wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
drop if mi(wave_num)
preserve
    import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1) varnames(1)
    keep id_parent_2005 onset_wave
    keep if inrange(onset_wave, 2, 8)
    duplicates drop id_parent_2005, force
    tempfile E
    save `E'
restore
merge m:1 id_parent_2005 using `E', keep(master match) nogen
gen byte g_wave = cond(mi(onset_wave), 0, onset_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
egen long vid = group(id_parent_2005)
capture drop prov4
gen str2 prov4 = substr(id_parent_2005, 1, 2)
egen provg = group(prov4)
egen pw = group(provg wave_num)
tempfile BASE
save `BASE', replace

*== (A) lantai mean-reversion ================================================
di _n _dup(70) "="
di "  (A) LANTAI MEAN-REVERSION: konflik baseline 2005 x tren gelombang"
di _dup(70) "="
gen double _b05 = conflict_any if wave_num == 2
bysort vid: egen double base05 = max(_b05)
drop _b05
qui su base05
di as text "  desa dengan konflik baseline 2005: mean=" %6.4f r(mean) "  N=" r(N)
* setiap tingkat konflik baseline mengikuti tren gelombangnya sendiri
qui reghdfe conflict_any D_treat c.base05#i.wave_num, absorb(vid wave_num) vce(cluster vid)
di as text "  RESULT meanrev_floor: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
* varian dengan FE provinsi x gelombang
qui reghdfe conflict_any D_treat c.base05#i.wave_num, absorb(vid pw) vce(cluster vid)
di as text "  RESULT meanrev_floor_pw: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

*== (B) theft dengan kovariat, sampel bersama =================================
di _n _dup(70) "="
di "  (B) THEFT DENGAN KOVARIAT, SAMPEL BERSAMA"
di _dup(70) "="
use `BASE', clear
preserve
    import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    keep id_parent_2005 year_podes crime_theft
    tempfile CR
    save `CR'
restore
merge 1:1 id_parent_2005 year_podes using `CR', keep(master match) nogen
keep if !mi(crime_theft) & !mi(conflict_any) & !mi(conflict_warga)
qui count
di as text "  sampel bersama N = " r(N)
local XB "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
qui reghdfe crime_theft D_treat, absorb(vid wave_num) vce(cluster vid)
di as text "  RESULT theft_nocov: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
qui reghdfe crime_theft D_treat `XB', absorb(vid wave_num) vce(cluster vid)
di as text "  RESULT theft_withcov: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

*== (C) konflik komunal pada subsampel plasebo, FE provinsi x gelombang =======
di _n _dup(70) "="
di "  (C) KOMUNAL PADA SUBSAMPEL PLASEBO YANG SAMA"
di _dup(70) "="
use `BASE', clear
preserve
    import delimited "3. temp/placebo_admin_nb2005.csv", clear stringcols(1)
    capture confirm variable id_parent_2005
    if _rc capture rename id_parent_2003 id_parent_2005
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    keep id_parent_2005 year_podes kades_age
    duplicates drop id_parent_2005 year_podes, force
    tempfile KD
    save `KD'
restore
merge 1:1 id_parent_2005 year_podes using `KD', keep(master match) nogen
capture confirm variable kades_age
if !_rc {
    keep if !mi(kades_age)
    drop if g_wave == 2                    // samakan dengan 33_placebo_reporting
    qui count
    di as text "  subsampel plasebo N = " r(N)
    qui reghdfe conflict_any D_treat, absorb(vid wave_num) vce(cluster vid)
    di as text "  RESULT placebo_sub_waveFE: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
    qui reghdfe conflict_any D_treat, absorb(vid pw) vce(cluster vid)
    di as text "  RESULT placebo_sub_provwave: b=" %9.5f _b[D_treat] " (SE " %8.5f _se[D_treat] ") p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
}
else di as error "  (C) dilewati: kades_age tidak tersedia di sumber ini"

di _n _dup(70) "="
di "67_recover_untraced_nb2005.do  DONE  $S_DATE $S_TIME"
log close
