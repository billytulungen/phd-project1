********************************************************************************
* diag_podes_vars.do
* Verify PODES panel variable availability: conflict subtypes, controls, treatment
* Output: 2. log/diag_podes_vars.log
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_podes_vars.log", replace text

* Controls check needs in_sample — use podes_mmi_b2003.dta
use "4. cleandata/podes_mmi_b2003.dta", clear

di _dup(70) "="
di "PODES panel variable check — $S_DATE  $S_TIME"
di _dup(70) "="

qui count
di "Total obs: " r(N)

* conflict_intergroup by wave
di ""
di "--- conflict_intergroup missing by year_podes ---"
bysort year_podes: gen _miss_ci = mi(conflict_intergroup)
table year_podes _miss_ci

* Conflict subtypes
di ""
di "--- Conflict subtypes ---"
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku conflict_any {
    cap confirm variable `v'
    if !_rc {
        qui count if mi(`v')
        di "  `v': exists  missing=" r(N)
    }
    else di "  `v': NOT FOUND"
}

* Controls
di ""
di "--- Controls (lagged) in podes_panel_harmonized.dta ---"
foreach v in L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police ///
             L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap {
    cap confirm variable `v'
    if !_rc {
        qui count if mi(`v') & in_sample == 1
        di "  `v': exists  miss(in_sample==1)=" r(N)
    }
    else di "  `v': NOT FOUND"
}

* Treatment variables
di ""
di "--- Treatment variables ---"
foreach v in L_mmi_mean L_D_mmi6 L1_mmi_mean L2_mmi_mean L3_mmi_mean L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 {
    cap confirm variable `v'
    if !_rc {
        qui count if mi(`v') & in_sample == 1
        di "  `v': exists  miss(in_sample==1)=" r(N)
    }
    else di "  `v': NOT FOUND"
}

di ""
di "--- in_sample ---"
tab in_sample, missing

di _dup(70) "="
di "DONE $S_DATE  $S_TIME"
log close
