version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/49b_snpk_padang_rawmeans.log", replace text
import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
drop if !missing(g_year) & g_year < 2005
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
gen byte cohort09 = (g_use == 2009)
gen byte nevertr  = (g_use == 0)
keep if cohort09 | nevertr
gen byte post = year >= 2009

di "==== rata-rata mentah d_identitas per kelompok dan periode ===="
table cohort09 post, statistic(mean d_identitas) statistic(frequency) nformat(%9.4f)
di _n "==== per tahun, untuk melihat tren cakupan ===="
table year cohort09, statistic(mean d_identitas) nformat(%9.4f)
di _n "==== dan untuk d_konflik ===="
table year cohort09, statistic(mean d_konflik) nformat(%9.4f)
log close
