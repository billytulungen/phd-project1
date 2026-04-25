version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_income_vars.log", replace text

* Check what income var is in 2018 (we know it's extracted)
di "=== PODES 2018 income source variable ==="
use "00. rawdata/PODES/PODES 2018/podes18.dta", clear
di "2018 dataset variables r3xx:"
ds r3*

* What's in 2021 part 2 and 3?
di ""
di "=== PODES 2021 part 2 vars ==="
use "00. rawdata/PODES/PODES 2021/podes21_desa_2.dta", clear
ds

di ""
di "=== PODES 2021 part 3 vars ==="
use "00. rawdata/PODES/PODES 2021/podes21_desa_3.dta", clear
ds

di ""
di "=== PODES 2024 part 2 vars ==="
use "00. rawdata/PODES/PODES 2024/podes2024_desa_02.dta", clear
ds

log close
