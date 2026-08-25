********************************************************************************
* zz_fable_cleanraw_diag4.do
* FABLE AUDIT part 4: Stage-2 reproduction check + p2005 outcome + drift details
********************************************************************************
version 19
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_fable_cleanraw_diag4.log", replace text

di "===== A. Reproduce balanced filter from unbalanced panel ====="
use "4. cleandata/podes_panel_unbalanced.dta", clear
count
* replicate Stage 2 quality filter
gen _key_miss = mi(pop) & year_podes <= 2011
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2003 year_podes: egen _nmiss_cell = sum(_key_miss)
bysort id_parent_2003: egen _maxmiss = max(_nmiss_cell)
gen _drop_quality = (_maxmiss > 0)
count if _drop_quality == 1 & n_waves == 8
di " ^ obs in 8-wave groups excluded by quality filter"
count if n_waves < 8
di " ^ obs excluded by n_waves < 8"
count if n_waves == 8 & _drop_quality == 0
di " ^ expected balanced panel obs (should equal 491,944)"
preserve
    keep if n_waves == 8 & _drop_quality == 0
    bysort id_parent_2003: keep if _n == 1
    count
    di " ^ expected balanced villages (should equal 61,493)"
restore

di "--- A2. why villages fail quality filter: pop vs conflict ---"
preserve
    keep if n_waves == 8 & _drop_quality == 1
    gen byte f_pop  = mi(pop) & year_podes <= 2011
    gen byte f_conf = mi(conflict_intergroup) & year_podes >= 2008
    count if f_pop
    count if f_conf
    bysort id_parent_2003: keep if _n == 1
    count
    di " ^ villages (8-wave) dropped by quality filter"
restore

di "===== B. p2005 harmonized: outcome variables ====="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
describe, short
ds conflict*
foreach v of varlist conflict* {
    di "== `v' =="
    tabstat `v', by(year_podes) stat(n mean) format(%12.4f)
}
di "--- B2. p2005 pop screen ---"
cap noi tabstat pop, by(year_podes) stat(n mean min) format(%14.2f)
cap noi count if pop == 0

di "===== C. unbalanced panel: fabricated-zero screen on sum vars ====="
use "4. cleandata/podes_panel_unbalanced.dta", clear
foreach v in pop n_hh n_puskesmas n_schl_prm n_schl_sec {
    qui count if `v' == 0 & year_podes <= 2011
    di "`v'==0 (waves<=2011): " r(N)
    qui count if mi(`v') & year_podes <= 2011
    di "`v' missing (waves<=2011): " r(N)
}
qui count if n_puskesmas == 0 & year_podes == 2008
di "n_puskesmas==0 in 2008 (should be ALL missing, structural): " r(N)
qui count if mi(n_puskesmas) & year_podes == 2008
di "n_puskesmas missing in 2008: " r(N)

di "===== D. dist_district_cap drift detail (2005 98/99 exclusion) ====="
use year_podes dist_district_cap using "3. temp/podes_full_preaggregate.dta", clear
gen byte d9899 = inlist(dist_district_cap, 98, 99) if !mi(dist_district_cap)
tab year_podes d9899, row
tabstat dist_district_cap, by(year_podes) stat(n p50 p90 p95 max)

di "===== E. mblphn_strng definition check across waves (2005 vs 2011+) ====="
use year_podes mblphn using "3. temp/podes_full_preaggregate.dta", clear
tabstat mblphn, by(year_podes) stat(n mean)

log close
