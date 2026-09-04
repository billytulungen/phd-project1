version 19
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_12_descriptive_vars.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di as text "  Rata-rata kandidat variabel paparan (N = " _N ")"
foreach v in L_D_mmi6 L1_D_mmi6 D_exposure_interval D_exposure_interval7 D_exposure_interval_calyear D_exposure_rate D_exposure_interval_full {
    capture confirm variable `v'
    if !_rc {
        qui su `v'
        di as text "    AUDIT desc_`v' = " %8.5f r(mean) "   sd = " %8.5f r(sd) "   N = " r(N) "  maks = " r(max)
    }
}
foreach v in L_mmi_mean L1_mmi_mean {
    capture confirm variable `v'
    if !_rc {
        qui su `v'
        di as text "    AUDIT desc_`v' = " %8.5f r(mean) "   sd = " %8.5f r(sd) "   maks = " %8.4f r(max)
    }
}
* varian berbobot jendela yang mungkin dipakai tabel deskriptif
capture confirm variable b0_D_treat
if !_rc {
    qui su b0_D_treat
    di as text "    AUDIT desc_b0_D_treat = " %8.5f r(mean)
}
qui ds b0_*
di as text "  b0_*: `r(varlist)'"
foreach v of varlist b0_* {
    qui su `v'
    di as text "    AUDIT desc_`v' = " %8.5f r(mean) "  sd = " %8.5f r(sd) "  maks = " %8.4f r(max)
}
log close
