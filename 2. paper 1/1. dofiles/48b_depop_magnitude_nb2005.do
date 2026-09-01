version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/48b_depop_magnitude_nb2005.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
keep if !missing(pop) & !missing(n_hh) & pop > 0 & n_hh > 0

di "==== basis pada sampel 2005-2011 ===="
quietly summarize conflict_any if D_treat == 0
local base = r(mean)
di as text "  conflict_any, pra-paparan = " %6.4f `base'
quietly summarize conflict_any if D_treat == 0 & g_wave >= 2
di as text "  idem, desa yang pernah terpapar = " %6.4f r(mean)
quietly reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local bc = _b[D_treat]
di as text "  efek konflik = " %8.4f `bc' ///
    "  yaitu " %6.1f 100*`bc'/`base' " persen dari basis"
di as text ""
di as text "  populasi turun 1,21 persen; konflik turun " %5.1f abs(100*`bc'/`base') " persen."
di as text "  elastisitas konflik-populasi yang dibutuhkan agar depopulasi"
di as text "  menjelaskan seluruh penurunan = " %6.1f abs((100*`bc'/`base')/1.21)
log close
