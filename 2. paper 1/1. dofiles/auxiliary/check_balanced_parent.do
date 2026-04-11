version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)

* Hitung berapa wave unik per id_parent_2003
bysort id_parent_2003 year_podes: keep if _n == 1   // 1 obs per parent×wave
bysort id_parent_2003: gen n_waves = _N
bysort id_parent_2003: keep if _n == 1              // 1 obs per parent

di "Total id_parent_2003 unik: " _N

di _newline "Distribusi jumlah wave per id_parent_2003:"
tab n_waves

count if n_waves == 8
di _newline "id_parent_2003 yang ada di SEMUA 8 wave: " r(N)
