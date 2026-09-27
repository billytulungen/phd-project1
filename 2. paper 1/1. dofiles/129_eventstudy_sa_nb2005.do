********************************************************************************
* 129_eventstudy_sa_nb2005.do   (baru, 2026-09-27)
* Studi peristiwa Sun-Abraham (eventstudyinteract) pada sampel naskah WD
* (desa never-exposed + kohort 2008-2024; always-treated dibuang), untuk
* dibandingkan dengan studi peristiwa desain stacked (log 104). Rujukan: gelombang
* sebelum paparan (-1). Lead -4 (dibin <= -4), -3, -2; lag 0, 1, 2 (dibin >= 2).
* FE desa + provinsi x gelombang; SE klaster kabupaten. Tanpa riwayat
* (estimator ini tidak mengkondisikan riwayat konflik). Tanpa bintang.
* Output: 2. log/129_eventstudy_sa_nb2005.log, 3. temp/es_sa.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/129_eventstudy_sa_nb2005.log", replace text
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
gen byte Lm4 = (rel <= -4) & !missing(rel)
gen byte Lm3 = (rel == -3)
gen byte Lm2 = (rel == -2)
gen byte Lp0 = (rel == 0)
gen byte Lp1 = (rel == 1)
gen byte Lp2 = (rel >= 2) & !missing(rel)

tempname P
postfile `P' str16 y int k double b se using "3. temp/es_sa.dta", replace
foreach y in conflict_gate conflict_any {
    eventstudyinteract `y' Lm4 Lm3 Lm2 Lp0 Lp1 Lp2, cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code provwave) vce(cluster kab_g)
    matrix b = e(b_iw)
    matrix V = e(V_iw)
    local j = 0
    foreach k in -4 -3 -2 0 1 2 {
        local ++j
        post `P' ("`y'") (`k') (b[1,`j']) (sqrt(V[`j',`j']))
        di as text "  RESULT sa `y' k=`k' = " %8.4f b[1,`j'] " (" %6.4f sqrt(V[`j',`j']) ")"
    }
    * uji Wald gabungan lead dari b_iw dan V_iw (eventstudyinteract tidak memakai test)
    matrix bp = b[1, 1..3]
    matrix Vp = V[1..3, 1..3]
    matrix W = bp * invsym(Vp) * bp'
    di as text "  RESULT sa `y' joint pre-trend chi2(3) = " %6.3f W[1,1] "  p = " %6.4f chi2tail(3, W[1,1])
}
postclose `P'
log close
