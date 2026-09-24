********************************************************************************
* 11_descriptive_nb2005.do   (dipulihkan dari _archive 2026-08-24)
* Statistik deskriptif pada panel analisis yang BENAR-BENAR dipakai
* (analysis_panel_nb2005), dengan kontrol BASELINE PODES 2003 -- bukan kontrol
* ter-lag seperti versi Juli 2026 yang mendahului perbaikan bad-control 28 Juli.
* Output: 3. temp/descriptive_nb2005.csv
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/11_descriptive_nb2005.log", replace text

import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w1 d6_w1 {
    capture replace `v' = 0 if missing(`v')
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

label var conflict_any   "Any communal conflict (composite)"
label var conflict_warga "Communal conflict, definition-stable (warga)"
label var D_treat        "Post first exposure, MMI>=VI (absorbing)"
label var mmi_w1         "MMI intensity (mean-then-max, window t-1)"
label var d6_w1          "Strong shaking, MMI>=VI (window t-1)"

tempname pf
postfile `pf' str48 var str8 panel double mean sd min max n ///
    using "3. temp/descriptive_nb2005.dta", replace
foreach v in conflict_any conflict_warga {
    qui su `v'
    post `pf' ("`: var label `v''") ("A") (r(mean)) (r(sd)) (r(min)) (r(max)) (r(N))
}
foreach v in D_treat d6_w1 mmi_w1 {
    qui su `v'
    post `pf' ("`: var label `v''") ("B") (r(mean)) (r(sd)) (r(min)) (r(max)) (r(N))
}
foreach v in b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail ///
             b0_n_schl_prm b0_dist_district_cap {
    qui su `v'
    post `pf' ("`v'") ("C") (r(mean)) (r(sd)) (r(min)) (r(max)) (r(N))
}
postclose `pf'
use "3. temp/descriptive_nb2005.dta", clear
list, noobs
export delimited using "3. temp/descriptive_nb2005.csv", replace
log close
