version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_chk_cluster_dropalways.log", replace text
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
gen str4 kab4 = substr(id_parent_2003,1,4)
egen kab = group(kab4)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2

foreach y in conflict_any conflict_gate {
    di as result _n "---- `y', prov x wave FE, always-treated DROPPED ----"
    quietly reghdfe `y' D_treat if g_wave != 2, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT `y' village-clustered  b=" %9.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %7.5f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" %9.0f e(N)
    quietly reghdfe `y' D_treat if g_wave != 2, absorb(village_code provwave) vce(cluster kab)
    di as text "  RESULT `y' kabupaten-clustered b=" %9.6f _b[D_treat] " se=" %9.6f _se[D_treat] ///
        " p=" %7.5f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " clusters=" e(N_clust)
}
log close
