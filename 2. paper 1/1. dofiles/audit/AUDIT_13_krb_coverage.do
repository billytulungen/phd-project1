version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_13_krb_coverage.log", replace text
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep village_code in_sample
duplicates drop
qui count
di as text "  AUDIT krb_villages_total = " r(N)
qui count if in_sample == 1
di as text "  AUDIT krb_in = " r(N)
qui count if in_sample == 0
di as text "  AUDIT krb_out = " r(N)
qui count if missing(in_sample)
di as text "  AUDIT krb_norecord = " r(N)
log close
