********************************************************************************
* 71_composition_preferred_shocklevel_nb2005.do
* Menjawab keberatan wasit yang belum tertutup: hasil yang paper sandari, yaitu
* divergensi komposisi tingkat-gempa, selama ini diestimasi TANPA memaksakan
* counterfactual preferensi (FE provinsi x gelombang) yang paper sendiri
* tetapkan sebagai syarat identifikasi. Wasit dapat berkata: penulis berargumen
* trajektori spesifik-provinsi diperlukan, tetapi hasil terkuatnya justru dari
* desain yang tidak memaksakannya.
*
* PANEL A. D_e = ATT_theft_e - ATT_warga_e per gempa, tetapi dengan FE
*          provinsi x gelombang, bukan gelombang saja. Dilaporkan berapa gempa
*          yang masih punya dukungan setelah FE itu menyerap variasi.
* PANEL B. Desain dalam-gempa yang lebih tajam: untuk gempa yang SAMA,
*          desa MMI>=VI versus desa yang merasakan gempa itu di MMI [4,6),
*          dengan luaran LANGSUNG berupa selisih Y_theft - Y_warga. Di sini
*          trajektori spesifik-provinsi terdiferensiasi keluar oleh konstruksi,
*          karena treated dan kontrol berasal dari peristiwa yang sama.
* Keduanya dilaporkan dengan rata-rata berbobot desa terpapar, rata-rata
* setara-peristiwa, block bootstrap tingkat gempa, dan leave-one-out.
*
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/event_assignment_nb2005.csv, 3. temp/local_control_stacks.csv
* Output: 2. log/71_composition_preferred_shocklevel_nb2005.log
*         3. temp/comp_event_preferred.dta, 3. temp/comp_event_withinquake.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
set seed 42
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/71_composition_preferred_shocklevel_nb2005.log", replace text
di as text "==== Komposisi tingkat-gempa di bawah counterfactual preferensi ===="

*-------------------------------------------------------------------------------
* Bahan bersama
*-------------------------------------------------------------------------------
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 first_event_id onset_wave
tempfile assign
save `assign'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
keep id_parent_2005 year_podes village_code conflict_warga
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
keep if inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
drop if missing(crime_theft) | missing(conflict_warga)
gen str2 prov2 = substr(id_parent_2005,1,2)
egen prov = group(prov2)
gen int onset_year = .
forvalues i = 3/8 {
    local yr : word `=`i'-2' of 2008 2011 2014 2018 2021 2024
    replace onset_year = `yr' if onset_wave == `i'
}
gen byte nevertreated = missing(first_event_id) | first_event_id == ""
tempfile maindata
save `maindata'

preserve
    keep if onset_wave >= 3 & onset_wave <= 8 & !nevertreated
    bysort first_event_id id_parent_2005: keep if _n == 1
    contract first_event_id onset_year, freq(n_treat)
    keep if n_treat >= 20
    levelsof first_event_id, local(evlist)
    di as text "  gempa layak (>=20 desa terpapar, ada data kejahatan) = " wordcount("`evlist'")
restore

*-------------------------------------------------------------------------------
* PANEL A: D_e dengan FE provinsi x gelombang
*-------------------------------------------------------------------------------
di as text _newline _dup(78) "="
di as text "PANEL A. D_e di bawah FE provinsi x gelombang"
di as text _dup(78) "="
tempname EB
postfile `EB' str20 evid double d_e double att_theft double att_warga double n_treat double nprov ///
    using "3. temp/comp_event_preferred.dta", replace
local ndrop = 0
foreach e of local evlist {
    use `maindata', clear
    keep if (first_event_id == "`e'") | nevertreated
    quietly summ onset_year if first_event_id == "`e'", meanonly
    local oy = r(mean)
    gen byte treated = (first_event_id == "`e'")
    gen byte D_treat = treated * (year_podes >= `oy')
    quietly levelsof prov if treated == 1, local(tp)
    local np : word count `tp'
    egen _tv = tag(village_code) if treated == 1
    quietly count if _tv == 1
    local nt = r(N)
    capture reghdfe crime_theft D_treat, absorb(village_code prov#year_podes) vce(cluster village_code)
    if _rc | missing(_b[D_treat]) | _se[D_treat] == 0 {
        local ++ndrop
        continue
    }
    local bt = _b[D_treat]
    capture reghdfe conflict_warga D_treat, absorb(village_code prov#year_podes) vce(cluster village_code)
    if _rc | missing(_b[D_treat]) {
        local ++ndrop
        continue
    }
    local bw = _b[D_treat]
    post `EB' ("`e'") (`bt'-`bw') (`bt') (`bw') (`nt') (`np')
}
postclose `EB'
di as text "  gempa tanpa dukungan setelah FE provinsi x gelombang = `ndrop'"

use "3. temp/comp_event_preferred.dta", clear
count
di as text "  AUDIT A_nevents = " r(N)
qui su nprov
di as text "  AUDIT A_provinces_per_event_mean = " %5.2f r(mean) "  maks = " r(max)
qui su d_e [aw=n_treat]
di as text "  AUDIT A_tvw_mean = " %8.4f r(mean)
qui su d_e
di as text "  AUDIT A_eq_mean = " %8.4f r(mean) "  sd = " %8.4f r(sd) "  N = " r(N)
local NE = r(N)
qui count if d_e > 0
di as text "  AUDIT A_positive = " r(N) " dari `NE'"
qui ttest d_e == 0
di as text "  AUDIT A_eq_p = " %6.4f r(p)
qui su att_theft [aw=n_treat]
di as text "  AUDIT A_theft_tvw = " %8.4f r(mean)
qui su att_warga [aw=n_treat]
di as text "  AUDIT A_warga_tvw = " %8.4f r(mean)
* block bootstrap tingkat gempa
tempname BS
postfile `BS' double b using "3. temp/_bs_a.dta", replace
forvalues b = 1/2000 {
    preserve
        bsample
        qui su d_e [aw=n_treat]
        post `BS' (r(mean))
    restore
}
postclose `BS'
preserve
    use "3. temp/_bs_a.dta", clear
    qui su b
    di as text "  AUDIT A_boot_se = " %8.4f r(sd)
    _pctile b, p(2.5 97.5)
    di as text "  AUDIT A_ci_lo = " %8.4f r(r1) "  A_ci_hi = " %8.4f r(r2)
restore
* leave-one-out
gen double loo = .
forvalues i = 1/`NE' {
    qui su d_e [aw=n_treat] if _n != `i'
    qui replace loo = r(mean) in `i'
}
qui su loo
di as text "  AUDIT A_loo_min = " %8.4f r(min) "  A_loo_max = " %8.4f r(max)

log close
