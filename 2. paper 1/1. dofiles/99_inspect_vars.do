********************************************************************************
* 99_inspect_vars.do
* Quick variable inspection for robustness planning
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/99_inspect_vars.log", replace text

* Check nb2005
di as text "=== nb2005 variables ==="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
describe, short
di as text "Variable list:"
ds
di as text ""
di as text "MMI-related variables:"
ds *mmi* *pga* *D_mmi* *L_D* *L_mmi* *kab* *dist* *lat* *lon* *coord* *x_* *y_*
di as text ""
di as text "KRB/volcanic variables:"
ds *krb* *kelas* *volcanic* *gunung* *rawan* *in_sample*
di as text ""

* Check MMI threshold variables
capture confirm variable L_D_mmi5
if _rc == 0 di as text "L_D_mmi5 EXISTS"
else di as text "L_D_mmi5 NOT FOUND"
capture confirm variable L_D_mmi7
if _rc == 0 di as text "L_D_mmi7 EXISTS"
else di as text "L_D_mmi7 NOT FOUND"
capture confirm variable L_D_mmi6
if _rc == 0 di as text "L_D_mmi6 EXISTS"
else di as text "L_D_mmi6 NOT FOUND"
capture confirm variable L_mmi_mean
if _rc == 0 di as text "L_mmi_mean EXISTS"
else di as text "L_mmi_mean NOT FOUND"

* Check geo coords
capture confirm variable latitude
if _rc == 0 di as text "latitude EXISTS"
else di as text "latitude NOT FOUND"
capture confirm variable longitude
if _rc == 0 di as text "longitude NOT FOUND"

* Check kabupaten
capture confirm variable kab_code
if _rc == 0 di as text "kab_code EXISTS"
else di as text "kab_code NOT FOUND"
capture confirm variable kabupaten
if _rc == 0 di as text "kabupaten EXISTS"
else di as text "kabupaten NOT FOUND"

* Check volcanic in_sample
summarize in_sample kelas_num, detail

* Check PGA variable
capture confirm variable L_pga_mean
if _rc == 0 di as text "L_pga_mean EXISTS"
else di as text "L_pga_mean NOT FOUND"

* Check ACLED
capture confirm variable acled_conflict
if _rc == 0 di as text "acled_conflict EXISTS"
else di as text "acled_conflict NOT FOUND"

* See all variable names
di as text "=== FULL VARIABLE LIST ==="
ds, has(type numeric)
di as text "--- string vars ---"
ds, has(type string)

di as text ""
di as text "=== Sample sizes ==="
count
count if in_sample == 1
tab year_podes if in_sample == 1

log close
