********************************************************************************
* 12_cohort_paths_nb2005.do   (baru, 2026-08-24)
* Checklist DiD butir 3: evolusi rata-rata luaran mentah menurut kohort perlakuan,
* sebelum spesifikasi apa pun dipaksakan. Tanpa kontrol, tanpa FE.
* Output: 5. output/figures/fig_cohort_paths_nb2005.pdf
*         3. temp/cohort_paths_nb2005.csv
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/12_cohort_paths_nb2005.log", replace text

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

di as text "==== ukuran kohort (desa) ===="
preserve
    keep if wave_num == 2
    tab g_wave
restore

collapse (mean) conflict_any conflict_warga (count) n = conflict_any, by(g_wave year_podes)
export delimited using "3. temp/cohort_paths_nb2005.csv", replace
list, noobs sepby(g_wave)

* label kohort menurut tahun gelombang pertama terpapar
gen str12 lab = ""
replace lab = "Never"       if g_wave == 0
replace lab = "2005 (always)" if g_wave == 2
replace lab = "2008"        if g_wave == 3
replace lab = "2011"        if g_wave == 4
replace lab = "2014"        if g_wave == 5
replace lab = "2018"        if g_wave == 6
replace lab = "2021"        if g_wave == 7
replace lab = "2024"        if g_wave == 8

twoway ///
 (connected conflict_any year_podes if g_wave==0, lcolor(gs8) mcolor(gs8) lwidth(medthick) msymbol(O)) ///
 (connected conflict_any year_podes if g_wave==2, lcolor(gs12) mcolor(gs12) lpattern(shortdash) msymbol(Oh)) ///
 (connected conflict_any year_podes if g_wave==3, lcolor(navy) mcolor(navy) msymbol(S)) ///
 (connected conflict_any year_podes if g_wave==4, lcolor(cranberry) mcolor(cranberry) msymbol(T)) ///
 (connected conflict_any year_podes if g_wave==6, lcolor(forest_green) mcolor(forest_green) msymbol(D)) ///
 (connected conflict_any year_podes if g_wave==7, lcolor(orange) mcolor(orange) msymbol(X)) ///
 (connected conflict_any year_podes if g_wave==8, lcolor(purple) mcolor(purple) msymbol(+)) ///
 , xlabel(2005 2008 2011 2014 2018 2021 2024, labsize(small)) ///
   ylabel(0(.02).14, labsize(small) angle(0) format(%4.2f)) ///
   xtitle("PODES wave", size(small)) ///
   ytitle("Share reporting communal conflict", size(small)) ///
   legend(order(1 "Never treated" 2 "Always treated" 3 "First exposed 2008" ///
                4 "2011" 5 "2018" 6 "2021" 7 "2024") ///
          rows(2) size(vsmall) pos(6) region(lstyle(none))) ///
   graphregion(color(white)) plotregion(color(white)) ///
   xsize(7.5) ysize(4.2)
graph export "5. output/figures/fig_cohort_paths_nb2005.pdf", replace
graph export "/tmp/fig_cohort_paths.png", replace width(1500)
log close
