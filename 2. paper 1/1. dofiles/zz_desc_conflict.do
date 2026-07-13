version 19
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"
capture log close
log using "2. log/zz_desc_conflict.log", replace text
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample==1
ds *conflict*
ds *warga* *desa* *suku*
di as text "==== warga/desa/suku availability + mean by wave ===="
foreach v in conflict_any conflict_warga conflict_desa conflict_suku {
    capture confirm variable `v'
    if !_rc {
        di as text "--- `v' ---"
        tabstat `v', by(year_podes) stat(mean n) format(%9.4f)
    }
    else di as text "--- `v' NOT PRESENT ---"
}
log close
