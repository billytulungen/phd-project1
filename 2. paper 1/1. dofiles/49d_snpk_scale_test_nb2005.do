version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/49d_snpk_scale_test.log", replace text

* Apakah hasil SNPK di apendiks bertahan ketika efek diukur secara proporsional,
* bukan dalam poin persen? Ekspansi pelaporan yang proporsional akan menciptakan
* DiD level yang negatif palsu ketika basis kelompok terpapar lebih rendah.

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
drop if !missing(g_year) & g_year < 2005
gen byte D_treat = (year >= g_use & g_use > 0)
gen byte ever = (g_use > 0)

di _n "===================================================================="
di    "  1. BASIS PRA-EKSPANSI (2005-2009) PER KELOMPOK, PER OUTCOME"
di    "===================================================================="
foreach y in d_konflik d_identitas d_mainhakim {
    quietly summarize `y' if ever==0 & year<=2009
    local c0 = r(mean)
    quietly summarize `y' if ever==1 & year<=2009
    local t0 = r(mean)
    quietly summarize `y' if ever==0 & year>=2010
    local c1 = r(mean)
    quietly summarize `y' if ever==1 & year>=2010
    local t1 = r(mean)
    di as text _n "  `y'"
    di as text "    tidak terpapar : " %6.4f `c0' " -> " %6.4f `c1' "   rasio " %5.2f `c1'/`c0'
    di as text "    terpapar       : " %6.4f `t0' " -> " %6.4f `t1' "   rasio " %5.2f `t1'/`t0'
    di as text "    rasio basis pra (kontrol/terpapar) : " %5.2f `c0'/`t0'
    di as text "    DiD level implisit                 : " %7.4f (`t1'-`t0')-(`c1'-`c0')
}

di _n "===================================================================="
di    "  2. SPESIFIKASI PAPER (LEVEL, LPM) vs PROPORSIONAL (POISSON)"
di    "===================================================================="
foreach pair in "d_konflik n_konflik_total" "d_identitas n_identitas" "d_mainhakim n_mainhakim" {
    local yb : word 1 of `pair'
    local yc : word 2 of `pair'
    di as text _n "  ---- `yb' / `yc' ----"
    di as text "  (a) LPM level, spesifikasi apendiks:"
    reghdfe `yb' D_treat, absorb(kab2003 year) vce(cluster kab2003)
    di as text "  (b) Poisson proporsional, jumlah insiden:"
    capture noisily ppmlhdfe `yc' D_treat, absorb(kab2003 year) cluster(kab2003)
}
log close
