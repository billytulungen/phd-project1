********************************************************************************
* verif_B3_pretrend_nagari.do
* BLOK 1 / uji B3 (perbaikan): event study pre-trend, nagari vs non-nagari.
* verif_B_nagari.do gagal di bagian ini karena `ib(-1).rel` — Stata tidak
* menerima nilai negatif pada variabel faktor. Di sini rel digeser ke relx.
*
* Never-treated dipertahankan sebagai pembanding (semua dummy relx = 0).
* Output: log saja (2. log/verif_B3_pretrend_nagari.log)
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_B3_pretrend_nagari.log", replace text

di _dup(78) "="
di "VERIF B3: pre-trend nagari vs non-nagari   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
qui save `expo'
use "3. temp/firstexp_windowed_p2005.dta", clear
rename id_parent_2005 id_parent_2003
keep id_parent_2003 g_wave
tempfile fx
qui save `fx'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 2/8 {
    local yr : word `=`i'-1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' if year_podes == `yr'
}
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w1 d6_w1 {
    replace `v' = 0 if missing(`v')
}
merge m:1 id_parent_2003 using `fx', keep(master match) nogenerate
bysort id_parent_2003: egen byte nagari = max(type == 3)

* waktu relatif; never-treated tetap di sampel dengan seluruh dummy = 0
gen rel = wave_num - g_wave
gen relx = rel + 10          // geser agar non-negatif; rel=-1 -> relx=9 (basis)
replace relx = 0 if mi(g_wave)   // never-treated -> bin 0 (omitted-by-construction)

di _newline "  sebaran relx (9 = basis rel=-1, 0 = never-treated):"
tab relx, m

foreach grp in 0 1 {
    local lbl = cond(`grp'==0, "NON-NAGARI", "NAGARI")
    di _newline(2) _dup(70) "-"
    di "  [B3.`grp'] EVENT STUDY — `lbl'"
    di _dup(70) "-"
    qui count if nagari == `grp' & !mi(g_wave)
    di "     obs pernah-terpapar: " r(N)
    capture noisily reghdfe conflict_any ib9.relx $ctrl_base if nagari == `grp', ///
        absorb(village_code wave_num) vce(cluster village_code)
    if _rc {
        di as error "     GAGAL rc=" _rc
    }
    else {
        di _newline "     uji gabungan LEAD (relx 6,7,8 = rel -4,-3,-2):"
        capture noisily testparm i(6 7 8).relx
        di "     >>> p besar = pre-trend bersih"
    }
}

di _newline(2) "==== VERIF B3 SELESAI  $S_TIME ===="
log close
