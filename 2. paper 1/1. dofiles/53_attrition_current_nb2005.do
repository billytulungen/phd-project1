version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/53_attrition_current_nb2005.log", replace text
di _dup(78) "="
di "53_attrition_current_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

* in_sample + g_wave dari panel seimbang yang dipakai paper
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
rename id_parent_2005 id_parent_2003
bysort id_parent_2003: keep if _n == 1
keep id_parent_2003
tempfile insamp
save `insamp'

use "3. temp/firstexp_windowed_p2005.dta", clear
rename id_parent_2005 id_parent_2003
keep id_parent_2003 g_wave
tempfile fe
save `fe'

* panel TAK SEIMBANG
use "4. cleandata/podes_panel_b2005_unbalanced.dta", clear
merge m:1 id_parent_2003 using `insamp', keep(match) nogenerate
merge m:1 id_parent_2003 using `fe',     keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if missing(wave_num)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
gen byte ever    = (g_wave >= 2)
egen vid = group(id_parent_2003)

bysort vid: gen byte nw = _N
gen byte balanced = (nw == 7)

di _n _dup(78) "-"
di "1. SELEKTIVITAS ATRISI (sampel in_sample sekarang)"
di _dup(78) "-"
quietly levelsof vid
di as text "  desa di panel tak seimbang : " r(r)
preserve
    bysort vid: keep if _n == 1
    quietly summarize ever if balanced == 1
    local s_keep = r(mean)
    local n_keep = r(N)
    quietly summarize ever if balanced == 0
    local s_drop = r(mean)
    local n_drop = r(N)
    di as text "  desa lengkap 7 gelombang   : `n_keep'   pernah terpapar " %6.4f `s_keep'
    di as text "  desa tidak lengkap         : `n_drop'   pernah terpapar " %6.4f `s_drop'
    quietly ttest ever, by(balanced)
    di as text "  selisih " %6.4f `s_drop'-`s_keep' "   t=" %6.2f r(t) "   p=" %6.4f r(p)
restore

di _n _dup(78) "-"
di "2. ESTIMASI: PANEL TAK SEIMBANG vs SEIMBANG, outcome sekarang"
di _dup(78) "-"
foreach y in conflict_any conflict_warga {
    quietly reghdfe `y' D_treat, absorb(vid wave_num) vce(cluster vid)
    di as text "  `y' TAK SEIMBANG : b=" %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")  N=" e(N)
    quietly reghdfe `y' D_treat if balanced == 1, absorb(vid wave_num) vce(cluster vid)
    di as text "  `y' SEIMBANG     : b=" %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")  N=" e(N)
}

di _n _dup(78) "-"
di "3. REGRESI KELUAR: apakah perlakuan memprediksi hilangnya desa di gelombang berikutnya?"
di _dup(78) "-"
xtset vid wave_num
gen byte seen_next = .
bysort vid (wave_num): replace seen_next = (wave_num[_n+1] != .) if _n < _N
quietly reghdfe seen_next D_treat, absorb(vid wave_num) vce(cluster vid)
di as text "  P(teramati gelombang berikut) on D_treat: b=" %8.5f _b[D_treat] ///
   " (" %7.5f _se[D_treat] ")  p=" %6.4f (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat])))
log close
