version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/49c_snpk_pooled_check.log", replace text
import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
drop if !missing(g_year) & g_year < 2005
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
gen byte ever = (g_use > 0)
di "==== d_identitas per tahun, pernah terpapar vs tidak (SEMUA kohort) ===="
table year ever, statistic(mean d_identitas) nformat(%9.4f)
di _n "==== jumlah kabupaten per kelompok ===="
preserve
    bysort kab2003: keep if _n==1
    tab ever
restore
di _n "==== apakah kelompok terpapar punya variasi sama sekali? ===="
quietly summarize d_identitas if ever==1
di as text "  terpapar : mean " %6.4f r(mean) "  sd " %6.4f r(sd) "  N " r(N)
quietly summarize d_identitas if ever==0
di as text "  tidak    : mean " %6.4f r(mean) "  sd " %6.4f r(sd) "  N " r(N)
log close
