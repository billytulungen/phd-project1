version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/56b_signal_horserace_nb2005.log", replace text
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


* ===== HORSE RACE: apakah sinyal cuma proksi keterpencilan? =====
foreach v in rd_asph police dist_district_cap {
    gen _b`v' = `v' if wave_num == 2
    bysort id_parent_2005: egen b_`v' = max(_b`v')
}
quietly summarize b_dist_district_cap
replace b_dist_district_cap = (b_dist_district_cap - r(mean))/r(sd)
gen byte b_road = (b_rd_asph > 0) if !missing(b_rd_asph)
gen byte b_pol  = (b_police  > 0) if !missing(b_police)

foreach y in conflict_any conflict_warga {
    di _n "----- HORSE RACE, outcome: `y'  (province x wave FE) -----"
    quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pw) vce(cluster id_parent_2005)
    di as text "  sinyal saja      : " %8.4f _b[c.D_treat#c.sig05] " (" %6.4f _se[c.D_treat#c.sig05] ")"
    quietly reghdfe `y' c.D_treat##c.sig05 c.D_treat##c.b_road c.D_treat##c.b_pol c.D_treat##c.b_dist_district_cap, absorb(id_parent_2005 pw) vce(cluster id_parent_2005)
    di as text "  + jalan/pos/jarak: " %8.4f _b[c.D_treat#c.sig05] " (" %6.4f _se[c.D_treat#c.sig05] ")"
    di as text "    interaksi jalan : " %8.4f _b[c.D_treat#c.b_road] " (" %6.4f _se[c.D_treat#c.b_road] ")"
    di as text "    interaksi jarak : " %8.4f _b[c.D_treat#c.b_dist_district_cap] " (" %6.4f _se[c.D_treat#c.b_dist_district_cap] ")"
}
log close
