version 19
set more off
capture log close
log using "2. log/aux_describe_raw2003.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

* ── podes03.dta: list all variable names ────────────────────────────────────
di "=== podes03.dta — variable list ==="
use "00. rawdata/PODES/PODES 2003/podes03.dta", clear
di "N = " _N "  Variables: " c(k)
ds
* Show first 20 variables with types
describe, varlist
local vlist `r(varlist)'
local first20 ""
forval i = 1/20 {
    local v : word `i' of `vlist'
    if "`v'" != "" local first20 "`first20' `v'"
}
describe `first20'

* ── podes2003_iddesa_gab.dta ─────────────────────────────────────────────────
di ""
di "=== podes2003_iddesa_gab.dta ==="
use "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta", clear
di "N = " _N "  Variables: " c(k)
describe

* ── krb_desa_raw.csv ─────────────────────────────────────────────────────────
di ""
di "=== krb_desa_raw.csv ==="
import delimited "4. cleandata/krb_desa_raw.csv", clear varnames(1) stringcols(_all)
di "N = " _N
describe
list in 1/3

* ── crosswalk: year_podes == 2003 ────────────────────────────────────────────
di ""
di "=== chain_crosswalk_to_2003.csv (year_podes=2003 rows) ==="
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) stringcols(_all)
di "Total rows: " _N
keep if year_podes == "2003"
di "Rows for year_podes==2003: " _N
describe
list in 1/5

log close
