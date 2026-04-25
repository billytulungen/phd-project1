version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_income_vars.log", replace text

di "=== PODES 2021 part 1: variable labels for r3xx ==="
use "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta", clear
describe r301 r302 r303a r303b r303c r305a r305b r306a r306b r306c r306d

di ""
di "=== PODES 2021 part 2: check for income source ==="
use "00. rawdata/PODES/PODES 2021/podes21_desa_2.dta", clear
ds r4* r5* r6*
di "Part 2 N = " _N

di ""
di "=== PODES 2024 part 1: variable labels ==="
use "00. rawdata/PODES/PODES 2024/podes2024_desa_01.dta", clear
ds r3* r4*
di "2024 p1 N = " _N

di ""
di "=== PODES 2024 part 2: check ==="
use "00. rawdata/PODES/PODES 2024/podes2024_desa_02.dta", clear
ds r4* r5* r6* r7*

log close
