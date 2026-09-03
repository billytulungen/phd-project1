version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/56_signal_interaction_nb2005.log", replace text
di _dup(78) "="
di "56_signal_interaction_nb2005.do  START  $S_DATE $S_TIME"
di "Rute INTERAKSI untuk sinyal seluler: moderator pra-perlakuan (2005),"
di "bukan DiD terpisah pada sinyal sebagai outcome. Tidak butuh pre-trend"
di "pada moderator karena ia ditetapkan sebelum paparan."
di _dup(78) "="

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3

* moderator: sinyal seluler pada baseline 2005, ditetapkan sebelum semua paparan
gen _s05 = mblphn if wave_num == 2
bysort id_parent_2005: egen sig05 = max(_s05)
drop if missing(sig05)
capture drop prov_id
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen prov_id2 = group(prov4)
egen pw = group(prov_id2 wave_num)

quietly summarize sig05 if wave_num == 2
di as text _n "  desa dengan sinyal di 2005 : " %5.3f r(mean) "  (N=" r(N) ")"

foreach y in conflict_any conflict_warga {
    di _n _dup(70) "-"
    di "OUTCOME: `y'"
    di _dup(70) "-"
    di as text "  (a) wave FE"
    reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 wave_num) vce(cluster id_parent_2005)
    di as text "  (b) province x wave FE"
    reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pw) vce(cluster id_parent_2005)
    di as text "  (c) efek pada tiap kelompok, wave FE"
    quietly reghdfe `y' i.sig05##c.D_treat, absorb(id_parent_2005 wave_num) vce(cluster id_parent_2005)
    quietly margins, dydx(D_treat) at(sig05=(0 1))
    matrix M = r(table)
    di as text "     tanpa sinyal 2005 : " %8.4f M[1,1] " (" %6.4f M[2,1] ")"
    di as text "     dengan sinyal 2005: " %8.4f M[1,2] " (" %6.4f M[2,2] ")"
}
log close
