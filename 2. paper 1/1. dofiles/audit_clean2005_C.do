********************************************************************************
* audit_clean2005_C.do
* AUDIT (read-only) Part C:
*   C1  raw availability of the summed covariates (data-layer honesty)
*   C2  MMI/KRB merge integrity on the analysis file
*   C3  drop-in equality: podes_mmi_native_b2005 == podes_mmi_p2005_b2005 (renamed)
*   C4  PEMEKARAN CONTAMINATION TEST -- does the (max)-collapse artifact move
*       the headline estimate?
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_clean2005_C.log", replace text

di _dup(78) "="
di "AUDIT C   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* C1. Raw (unlagged) availability of the (sum)-collapsed covariates
********************************************************************************
di _newline as text "=== C1. summed covariates: is missingness honest? ==="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
foreach v in pop n_hh n_puskesmas n_schl_prm n_schl_sec {
    di _newline "  --- `v' ---"
    table year_podes, stat(count `v') stat(mean `v') stat(min `v') nototals
    qui count if `v' == 0 & !mi(`v')
    di "    exact zeros: " r(N)
}

********************************************************************************
* C2. MMI + KRB integrity on the analysis file
********************************************************************************
di _newline as text "=== C2. analysis file: MMI/KRB integrity ==="
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
qui count
di "  obs: " r(N)
di _newline "  in_sample distribution (obs):"
tab in_sample, missing
di _newline "  in_sample by wave (should be time-invariant per village):"
bysort village_code: egen byte _sd_is = sd(in_sample)
qui count if _sd_is > 0 & !mi(_sd_is)
di "    obs where in_sample varies within village (must be 0): " r(N)
drop _sd_is

di _newline "  L1/L2/L3 MMI: missing counts (fill window is 2000-2024)"
foreach v in L1_mmi_mean L2_mmi_mean L3_mmi_mean L_mmi_mean L_D_mmi6 {
    qui count if mi(`v')
    di "    `v' missing: " r(N)
}
di _newline "  L_mmi_mean distribution by wave (in_sample==1):"
table year_podes if in_sample == 1, stat(mean L_mmi_mean) stat(max L_mmi_mean) ///
    stat(mean L_D_mmi6) stat(count L_mmi_mean) nototals
di _newline "  share of L_mmi_mean that is exactly 0 (the missing->0 fill), in_sample==1:"
qui count if in_sample == 1
local ni = r(N)
qui count if in_sample == 1 & L_mmi_mean == 0
di "    " r(N) " / `ni' (" %5.2f 100*r(N)/`ni' "%)"

di _newline "  sanity: MMI values outside the physical MMI range (1-10)?"
qui count if !mi(L_mmi_mean) & (L_mmi_mean < 0 | L_mmi_mean > 10)
di "    out-of-range: " r(N)
qui count if !mi(L_mmi_mean) & L_mmi_mean > 0 & L_mmi_mean < 1
di "    in (0,1) i.e. implausibly small non-zero: " r(N)

di _newline "  treated village-waves (L_D_mmi6==1) by wave, in_sample==1:"
table year_podes if in_sample == 1, stat(sum L_D_mmi6) stat(count L_D_mmi6) nototals

********************************************************************************
* C3. Drop-in equality with the file the analysis battery actually reads
********************************************************************************
di _newline as text "=== C3. podes_mmi_native_b2005 vs podes_mmi_p2005_b2005 ==="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
qui count
di "  native_b2005 obs: " r(N)
qui ds
di "  native_b2005 vars: " c(k)
keep village_code year_podes id_parent_2003 conflict_intergroup L_mmi_mean L_D_mmi6 in_sample
rename id_parent_2003 n_id_parent_2005
foreach v in conflict_intergroup L_mmi_mean L_D_mmi6 in_sample {
    rename `v' n_`v'
}
tempfile nat
save `nat'
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep village_code year_podes id_parent_2005 conflict_intergroup L_mmi_mean L_D_mmi6 in_sample
merge 1:1 village_code year_podes using `nat', gen(_mdi)
tab _mdi
foreach v in id_parent_2005 conflict_intergroup L_mmi_mean L_D_mmi6 in_sample {
    qui count if `v' != n_`v' & !(mi(`v') & mi(n_`v'))
    di "  mismatches in `v': " r(N)
}

********************************************************************************
* C4. PEMEKARAN CONTAMINATION TEST
********************************************************************************
di _newline as text "=== C4. does the (max)-collapse artifact bias the headline? ==="
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

di _newline "  C4.0 baseline mean of n_raw_villages, in_sample==1:"
summ n_raw_villages if in_sample == 1, detail

di _newline "  C4.1 FIRST STAGE: does exposure predict the number of collapsed children?"
reghdfe n_raw_villages L_D_mmi6 $ctrl_base if in_sample == 1, ///
    absorb(village_code year_podes) vce(cluster village_code)
di _newline "  C4.1b same, continuous exposure:"
reghdfe n_raw_villages L_mmi_mean $ctrl_base if in_sample == 1, ///
    absorb(village_code year_podes) vce(cluster village_code)

di _newline "  C4.2 HEADLINE as currently specified (no pemekaran control):"
reghdfe conflict_intergroup L_D_mmi6 $ctrl_base if in_sample == 1, ///
    absorb(village_code year_podes) vce(cluster village_code)
estimates store m_base

di _newline "  C4.3 HEADLINE + n_raw_villages as a control:"
reghdfe conflict_intergroup L_D_mmi6 $ctrl_base n_raw_villages if in_sample == 1, ///
    absorb(village_code year_podes) vce(cluster village_code)
estimates store m_nrv

di _newline "  C4.4 HEADLINE on NEVER-PEMEKARAN villages only (artifact absent):"
bysort village_code: egen byte ever_pem = max(had_pemekaran)
qui count if ever_pem == 0 & in_sample == 1
di "    obs in never-pemekaran x in_sample subsample: " r(N)
reghdfe conflict_intergroup L_D_mmi6 $ctrl_base if in_sample == 1 & ever_pem == 0, ///
    absorb(village_code year_podes) vce(cluster village_code)
estimates store m_nopem

di _newline "  C4.5 comparison:"
estimates table m_base m_nrv m_nopem, keep(L_D_mmi6 n_raw_villages) b se stats(N)

di _newline "==== AUDIT C DONE $S_TIME ===="
log close
