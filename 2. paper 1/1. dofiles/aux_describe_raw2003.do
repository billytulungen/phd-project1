version 19
set more off
capture log close
log using "2. log/aux_describe_raw2003.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

* ── podes03.dta: check ID variables ──────────────────────────────────────────
di "=== podes03.dta ==="
use "00. rawdata/PODES/PODES 2003/podes03.dta", clear
di "N = " _N
di "Variables: " c(k)

* Look for ID-like columns
ds *id* *kode* *desa* *kec* *kab* *prov*, has(type string numeric)
di "Candidate ID vars listed above"

* Describe just the first 15 variables
ds
local allvars `r(varlist)'
local first15 : word 1 to 15 of `allvars'
describe `first15'

* ── podes2003_iddesa_gab.dta ─────────────────────────────────────────────────
di ""
di "=== podes2003_iddesa_gab.dta ==="
use "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta", clear
di "N = " _N
di "Variables: " c(k)
describe

* ── krb_desa_raw.csv ─────────────────────────────────────────────────────────
di ""
di "=== krb_desa_raw.csv ==="
import delimited "4. cleandata/krb_desa_raw.csv", clear varnames(1) stringcols(_all)
di "N = " _N
describe
list in 1/3

* ── crosswalk: year_podes == 2003 rows ───────────────────────────────────────
di ""
di "=== chain_crosswalk_to_2003.csv (year_podes=2003 rows) ==="
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) stringcols(_all)
di "Total rows: " _N
keep if year_podes == "2003"
di "Rows for year_podes==2003: " _N
describe
list in 1/5

log close
