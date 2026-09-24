********************************************************************************
* 92_reversion_floor_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit (temuan 14). Lampiran C menyatakan bahwa membiarkan desa
* dengan konflik baseline 2005 berbeda mengikuti tren gelombangnya sendiri
* menyisakan efek -0.0131 (0.0028), dan -0.0140 (0.0035) dengan FE provinsi x
* gelombang. Angka itu tidak ada di log mana pun. Berkas ini mengestimasi desain
* yang dideskripsikan: FE desa + (konflik 2005 x gelombang), dengan dan tanpa
* FE provinsi x gelombang, kohort always-treated dibuang, tanpa kontrol lain.
* Output: 2. log/92_reversion_floor_nb2005.log
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/92_reversion_floor_nb2005.log", replace text

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_g = group(prov2)
egen provwave = group(prov_g wave_num)

foreach y in conflict_any conflict_gate {
    gen _c05 = `y' if wave_num == 2
    bysort id_parent_2005: egen c05_`y' = max(_c05)
    drop _c05
    di _n as text "==== `y' ===="
    quietly reghdfe `y' D_treat, absorb(village_code provwave) vce(cluster village_code)
    di as text "  RESULT `y' base_provwave  = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
    quietly reghdfe `y' D_treat if !missing(c05_`y'), absorb(village_code i.wave_num#i.c05_`y') vce(cluster village_code)
    di as text "  RESULT `y' c05xwave       = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) "  N=" e(N)
    quietly reghdfe `y' D_treat if !missing(c05_`y'), absorb(village_code provwave i.wave_num#i.c05_`y') vce(cluster village_code)
    di as text "  RESULT `y' c05xwave+prov  = " %9.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) "  N=" e(N)
}
log close
