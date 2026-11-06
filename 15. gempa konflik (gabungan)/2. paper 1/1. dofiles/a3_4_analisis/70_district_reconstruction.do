********************************************************************************
* 70_district_reconstruction.do   (2026-10-06)
* Reconstruction and aid channels at the district-year level (20_district_panel_a3.py).
* Unit: 2005 district (children of later splits summed; 20_district_panel_a3.py). Treatment: sh_any = population share
* of the district (PODES 2005 weights) in units with an MMI >= VI event in year t (repeat shocks included); robustness
* with mmi_pop, the population-weighted mean of the units' highest MMI in t. Distributed lags: leads t+2, t+1
* (placebo) and lags t, t-1, t-2, t-3. District FE + island x year FE; SE clustered by district. Coefficients read
* as the change in the outcome when the whole district is shaken (sh_any) or per MMI point (mmi_pop).
* Outcomes: INDO-DAPOER (Sakernas, 2007-2020): ln construction employment, construction share of employment,
*   unemployment rate, underemployment rate; ln construction and total GRDP (2000-2013 old base; 2010-2020 SNA 2008).
*   SIKD realised (2004-2015): ln capital expenditure, ln housing-and-settlement expenditure, ln public-order
*   expenditure, ln(1 + grant revenue). DJPK realised (2011-2025, when downloaded): ln(1 + unforeseen expenditure),
*   ln(1 + social assistance), ln(1 + grant revenue), ln capital expenditure.
* Output: 2. log/70_district_reconstruction.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/70_district_reconstruction.log", replace text
set linesize 255

use "4. cleandata/district_year_a3.dta", clear
destring prov2, replace
gen byte island = .
replace island = 1 if inrange(prov2, 11, 21)
replace island = 2 if inrange(prov2, 31, 36)
replace island = 3 if inrange(prov2, 51, 53)
replace island = 4 if inrange(prov2, 61, 65)
replace island = 5 if inrange(prov2, 71, 76)
replace island = 6 if inrange(prov2, 81, 82)
replace island = 7 if inrange(prov2, 91, 97)
assert !missing(island)
egen iy = group(island year)
rename kab05 did
xtset did year
* annual district panel: consecutive years, so time-series operators are valid here
foreach x in sh_any mmi_pop {
    gen double `x'_f2 = F2.`x'
    gen double `x'_f1 = F1.`x'
    gen double `x'_0 = `x'
    gen double `x'_l1 = L1.`x'
    gen double `x'_l2 = L2.`x'
    gen double `x'_l3 = L3.`x'
}
gen double ln_emp_con = ln(emp_con)
gen double con_share = emp_con / emp
gen double unemp_rate = unemp / lf
gen double under_rate = underemp / lf
gen double ln_grdp_con_old = ln(grdp_con_old)
gen double ln_grdp_con = ln(grdp_con)
gen double ln_grdp_old = ln(grdp_old)
gen double ln_grdp = ln(grdp)
gen double ln_sikd_cap = ln(sikd_exp_cap)
gen double ln_sikd_hous = ln(sikd_exp_hous)
gen double ln_sikd_publ = ln(sikd_exp_publ)
gen double ln_sikd_grant = ln(1 + sikd_rev_grant)
local DJ ""
foreach v in djpk_btt djpk_bansos djpk_hibah_out djpk_rev_grant djpk_dana_darurat djpk_exp_cap {
    capture confirm variable `v'
    if !_rc {
        gen double ln_`v' = ln(1 + `v')
        local DJ "`DJ' ln_`v'"
    }
}
foreach x in sh_any mmi_pop {
    foreach y in ln_emp_con con_share unemp_rate under_rate ln_grdp_con_old ln_grdp_con ln_grdp_old ln_grdp ln_sikd_cap ln_sikd_hous ln_sikd_publ ln_sikd_grant `DJ' {
        qui su `y'
        local mu = r(mean)
        qui reghdfe `y' `x'_f2 `x'_f1 `x'_0 `x'_l1 `x'_l2 `x'_l3, absorb(did iy) vce(cluster did)
        qui test `x'_f2 `x'_f1
        local lp = r(p)
        di as text "  RESULT `x' `y' (mean " %9.4f `mu' "): t+2 " %8.4f _b[`x'_f2] " (" %7.4f _se[`x'_f2] ") t+1 " %8.4f _b[`x'_f1] " (" %7.4f _se[`x'_f1] ///
            ") | t " %8.4f _b[`x'_0] " (" %7.4f _se[`x'_0] ") t-1 " %8.4f _b[`x'_l1] " (" %7.4f _se[`x'_l1] ") t-2 " %8.4f _b[`x'_l2] " (" %7.4f _se[`x'_l2] ///
            ") t-3 " %8.4f _b[`x'_l3] " (" %7.4f _se[`x'_l3] ") | leads p " %6.4f `lp' " | N " e(N) " districts " e(N_clust)
    }
}
di as text "  RESULT done"
log close
