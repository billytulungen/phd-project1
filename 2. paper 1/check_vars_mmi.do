version 19
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_vars_mmi.log", replace text

use "4. cleandata/podes_mmi_b2003.dta", clear

di "=== VARIABLE LIST: podes_mmi_b2003.dta ==="
describe

di ""
di "--- Check L1_mmi_mean ---"
capture confirm variable L1_mmi_mean
if _rc == 0 {
    di "L1_mmi_mean EXISTS"
    sum L1_mmi_mean if in_sample == 1
    count if mi(L1_mmi_mean) & in_sample == 1
    di "Missing L1_mmi_mean (in_sample): " r(N)
}
else {
    di "L1_mmi_mean MISSING"
}

di ""
di "--- Check L1_D_mmi6 ---"
capture confirm variable L1_D_mmi6
if _rc == 0 {
    di "L1_D_mmi6 EXISTS"
    tab year_podes L1_D_mmi6 if in_sample == 1, missing
}
else {
    di "L1_D_mmi6 MISSING"
}

di ""
di "--- mmi_annual_raster_only.csv present? ---"
capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
if _rc == 0  di "mmi_annual_raster_only.csv: EXISTS"
else         di "mmi_annual_raster_only.csv: MISSING — MMI lags will be all ."

log close
