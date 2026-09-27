********************************************************************************
* 132_pretrends_power_wd_nb2005.do   (baru, 2026-09-27)
* Daya uji pre-trend (Roth 2022, paket pretrends) pada studi peristiwa
* Sun-Abraham naskah WD (sampel dan FE seperti 129; klaster kabupaten). Lead
* dibin <= -3 dan -2 supaya jarak pra-periode rata (asumsi tren linear pretrends,
* sama dengan 34 naskah lama); lag 0, 1, 2, >= 3.
* Keluaran: kemiringan tren linear yang dideteksi uji dengan daya 50 persen, dan
* rerata koefisien pada gelombang paparan dan sesudahnya bila tren sebesar itu
* ada dan uji pre-trend lolos.
* Output: 2. log/132_pretrends_power_wd_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/132_pretrends_power_wd_nb2005.log", replace text
which eventstudyinteract

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)

gen cohort = g_wave if g_wave >= 3
gen byte never_treat = (g_wave == 0)
gen rel = wave_num - g_wave if g_wave >= 3
gen byte Tm3 = (rel <= -3) & !missing(rel)
gen byte Tm2 = (rel == -2)
gen byte Tp0 = (rel == 0)
gen byte Tp1 = (rel == 1)
gen byte Tp2 = (rel == 2)
gen byte Tp3 = (rel >= 3) & !missing(rel)
foreach y in conflict_gate conflict_any {
    quietly eventstudyinteract `y' Tm3 Tm2 Tp0 Tp1 Tp2 Tp3, cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code provwave) vce(cluster kab_g)
    matrix b_iw = e(b_iw)
    matrix V_iw = e(V_iw)
    di as text "  RESULT es `y': Tm3 " %7.4f b_iw[1,1] " Tm2 " %7.4f b_iw[1,2] " Tp0 " %7.4f b_iw[1,3] " Tp1 " %7.4f b_iw[1,4]
    capture noisily pretrends, power(0.50) numpre(2) b(b_iw) v(V_iw)
    if _rc {
        di as text "  RESULT pretrends `y' GAGAL rc=" _rc
        continue
    }
    local slope50 = r(slope)
    di as text "  RESULT pretrends `y' slope50 = " %9.5f `slope50'
    capture noisily pretrends, slope(`slope50') numpre(2) b(b_iw) v(V_iw)
    if !_rc {
        capture matrix R = r(results)
        if !_rc {
            matrix list R
            di as text "  RESULT pretrends `y' meanAfterPretest t0 = " %9.5f R[4,6] "  t1 = " %9.5f R[5,6] "  observed t0 = " %9.5f R[4,2]
        }
    }
}
log close
