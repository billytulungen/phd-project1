version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_income_vars.log", replace text

di "=== PODES 2024 Part 3 and 4 vars (r4xx-r6xx) ==="
use "00. rawdata/PODES/PODES 2024/podes2024_desa_03.dta", clear
di "Part 3:"
ds
di "N = " _N

use "00. rawdata/PODES/PODES 2024/podes2024_desa_04.dta", clear
di "Part 4:"
ds
di "N = " _N

di ""
di "=== Check r403a in 2021 Part 4 ==="
use "00. rawdata/PODES/PODES 2021/podes21_desa_4.dta", clear
ds r4*
di "2021 Part 4 N = " _N
tab r403a if !mi(r403a)

log close
