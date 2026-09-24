********************************************************************************
* 93_clogit_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit (temuan 5). Bagian 6.2 mengklaim conditional logit
* mereproduksi efek level, tetapi tidak ada do-file clogit yang hidup. Berkas
* ini mengestimasi fixed-effects logit (xtlogit, fe) untuk gate dan komposit,
* kohort always-treated dibuang, dengan (i) dummy gelombang dan (ii) dummy
* provinsi x gelombang, cluster desa.
* Output: 2. log/93_clogit_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/93_clogit_nb2005.log", replace text

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // sampel KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // kohort always-treated, sama dengan Persamaan (1)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_g = group(prov2)
egen provwave = group(prov_g wave_num)
xtset village_code wave_num

foreach y in conflict_gate conflict_any {
    di _n as text "==== `y' ===="
    quietly reghdfe `y' D_treat, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT `y' LPM_provwave = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
    quietly clogit `y' D_treat i.wave_num, group(village_code) vce(cluster village_code)
    di as text "  RESULT `y' FElogit_wave     = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) "  OR=" %6.3f exp(_b[D_treat]) "  N=" e(N) "  groups=" e(N_clust)
    quietly clogit `y' D_treat i.provwave, group(village_code) vce(cluster village_code)
    di as text "  RESULT `y' FElogit_provwave = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) "  OR=" %6.3f exp(_b[D_treat]) "  N=" e(N) "  groups=" e(N_clust)
}
log close
