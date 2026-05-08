********************************************************************************
* 99_acreg_test.do  — Quick acreg syntax test
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/99_acreg_test.log", replace text

which acreg

* Load small sample
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
keep if year_podes == 2005 | year_podes == 2008

* Merge centroids
import delimited "3. temp/village_centroids_2003.csv", ///
    clear varnames(1) stringcols(1)
rename id_parent_2003 id_parent_2003
keep id_parent_2003 lat lon
tempfile cents
save `cents'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
keep if year_podes == 2005 | year_podes == 2008
merge m:1 id_parent_2003 using `cents', keepusing(lat lon) nogen keep(master match)
drop if missing(lat)

di "N: " _N

* Test 1: pfe1 pfe2 syntax
di "Test 1: pfe1/pfe2..."
capture noisily acreg conflict_any L_D_mmi6 L_pop, ///
    lat(lat) lon(lon) dist(100) pfe1(village_code) pfe2(year_podes)
di "rc=" _rc

* Test 2: id t syntax
di "Test 2: id/t..."
capture noisily acreg conflict_any L_D_mmi6 L_pop, ///
    lat(lat) lon(lon) dist(100) id(village_code) t(year_podes)
di "rc=" _rc

* Test 3: no FE options
di "Test 3: no FE options..."
capture noisily acreg conflict_any L_D_mmi6 L_pop, ///
    lat(lat) lon(lon) dist(100)
di "rc=" _rc

* Test 4: get help
acreg, help

log close
