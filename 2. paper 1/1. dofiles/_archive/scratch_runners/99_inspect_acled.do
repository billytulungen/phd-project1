********************************************************************************
* 99_inspect_acled.do
* Quick inspection of ACLED and centroid files
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/99_inspect_acled.log", replace text

* ── ACLED crosswalked ───────────────────────────────────────────────────────
di "=== _acled_crosswalked.dta ==="
use "3. temp/_acled_crosswalked.dta", clear
di "Obs: " _N "  Vars: " c(k)
ds
di ""
sum year
tab year
list in 1/3, noobs

di ""
di "=== _acled_spatjoined.dta ==="
use "3. temp/_acled_spatjoined.dta", clear
di "Obs: " _N "  Vars: " c(k)
ds
list in 1/3, noobs

* ── Centroids ───────────────────────────────────────────────────────────────
di ""
di "=== village_centroids_2003.csv ==="
import delimited "3. temp/village_centroids_2003.csv", clear varnames(1)
di "Obs: " _N "  Vars: " c(k)
ds
sum lat lon
list in 1/5, noobs
* Check range (Indonesia: lat -11 to 6, lon 95 to 141)
count if lat < -11 | lat > 6
count if lon < 95 | lon > 142

di ""
di "=== village_centroids_2008.csv ==="
import delimited "3. temp/village_centroids_2008.csv", clear varnames(1)
di "Obs: " _N "  Vars: " c(k)
ds
list in 1/3, noobs

* ── region_id structure ─────────────────────────────────────────────────────
di ""
di "=== region_id in panel — is it kabupaten? ==="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1 & year_podes == 2005
list village_code prov_id region_id kec_id in 1/5, noobs
di "Unique region_id count in nb2005 in_sample:"
distinct region_id
* The number of unique values: Indonesia has ~514 kab/kota, ~7000 kec
di "N unique region_id: " `: di `:label region_id 1' '  "   "

* Try: region_id should be around 300-600 for kabupaten
codebook region_id if in_sample == 1

* ── Package check ───────────────────────────────────────────────────────────
di ""
di "=== Package status ==="
capture which bacondecomp
if _rc == 0 di "bacondecomp: INSTALLED"
else di "bacondecomp: NOT INSTALLED"

capture which honestdid
if _rc == 0 di "honestdid: INSTALLED"
else di "honestdid: NOT INSTALLED"

capture which acreg
if _rc == 0 di "acreg: INSTALLED"
else di "acreg: NOT INSTALLED"

capture which distinct
if _rc == 0 di "distinct: INSTALLED"
else di "distinct: NOT INSTALLED"

log close
