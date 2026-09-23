version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_chk_always_sample.log", replace text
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
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
egen provwave = group(prov wave_num)
gen byte always = (g_wave == 2)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2

di as text "  RESULT always-treated villages = " 
quietly count if always == 1
di as text "    village-waves always==1 : " r(N)
quietly summarize D_treat if always == 1
di as text "    D_treat among always==1 : min=" r(min) " max=" r(max) " mean=" r(mean)

foreach y in conflict_gate conflict_any conflict_warga {
    di as result _n "---- `y' ----"
    quietly reghdfe `y' D_treat, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT `y' FULL     b=" %9.6f _b[D_treat] " se=" %9.6f _se[D_treat] " N=" %9.0f e(N) " clusters=" e(N_clust)
    quietly reghdfe `y' D_treat if always == 0, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT `y' DROPALW  b=" %9.6f _b[D_treat] " se=" %9.6f _se[D_treat] " N=" %9.0f e(N) " clusters=" e(N_clust)
}
log close
