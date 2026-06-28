********************************************************************************
* 08_robustness_conley_nb2005.do
* Conley (1999) spatial HAC standard errors, 100km cutoff
* Method: Frisch-Waugh-Lovell residualization + acreg
* Output: scalars to log; reported in-text
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_conley_nb2005.log", replace text

di _dup(70) "="
di "08_robustness_conley_nb2005.do  START  $S_DATE  $S_TIME"
di "Conley spatial HAC SEs -- nb2005 baseline, 100km cutoff"
di _dup(70) "="

which acreg

* ── Controls ──────────────────────────────────────────────────────────────────
global ctrl "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di "N in_sample (before centroid merge): " _N

* ── Merge centroids ───────────────────────────────────────────────────────────
preserve
import delimited "3. temp/village_centroids_2003.csv", ///
    clear varnames(1) stringcols(1)
keep id_parent_2003 lat lon
tempfile cents
save `cents'
restore

merge m:1 id_parent_2003 using `cents', keepusing(lat lon) keep(master match) nogen
di "N after centroid merge (matched + master): " _N
di "N with lat/lon (not missing): "
count if !missing(lat)
drop if missing(lat)
di "N used for Conley SEs: " _N

* ── Step 1: Main reghdfe (village-clustered, reference) ──────────────────────
di ""
di "--- REFERENCE: reghdfe with village-clustered SEs ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)

scalar beta_ref = _b[L1_D_mmi6]
scalar se_ref   = _se[L1_D_mmi6]
scalar N_ref    = e(N)

di "Reference: beta = " beta_ref "  SE = " se_ref "  N = " N_ref

* ── Step 2: Residualize outcome (FWL approach) ────────────────────────────────
* Partial out FE and controls from outcome → residuals = within-village variation
di ""
di "--- RESIDUALIZING: outcome and treatment on FE + controls ---"
reghdfe conflict_any $ctrl, absorb(village_code year_podes) residuals(e_y)
di "Outcome residuals: " _N " obs"

* Residualize treatment (FWL: project out FE + controls from treatment)
reghdfe L1_D_mmi6 $ctrl, absorb(village_code year_podes) residuals(e_x)
di "Treatment residuals: " _N " obs"

* ── Step 3: acreg with spatial window (correct syntax: latitude/longitude/spatial) ──
di ""
di "--- CONLEY HAC: acreg 100km cutoff (FWL residuals) ---"
capture noisily acreg e_y e_x, spatial latitude(lat) longitude(lon) dist(100)
di "acreg FWL rc = " _rc

if _rc == 0 {
    scalar beta_conley = _b[e_x]
    scalar se_conley   = _se[e_x]
    di ""
    di _dup(60) "-"
    di "CONLEY (1999) RESULTS (FWL approach):"
    di "  beta (Conley 100km)     = " beta_conley
    di "  SE (Conley 100km)       = " se_conley
    di "  beta (village-clustered)= " beta_ref
    di "  SE (village-clustered)  = " se_ref
    di "  SE ratio (Conley/clust) = " se_conley / se_ref
    di _dup(60) "-"
}
else {
    di "FWL approach failed (rc=" _rc ") -- trying pfe1/pfe2 syntax"
    capture noisily acreg conflict_any L1_D_mmi6 $ctrl, ///
        spatial latitude(lat) longitude(lon) dist(100) ///
        pfe1(village_code) pfe2(year_podes)
    di "acreg pfe rc = " _rc
    if _rc == 0 {
        scalar beta_conley = _b[L1_D_mmi6]
        scalar se_conley   = _se[L1_D_mmi6]
        di _dup(60) "-"
        di "CONLEY (1999) RESULTS (pfe approach):"
        di "  beta (Conley 100km)     = " beta_conley
        di "  SE (Conley 100km)       = " se_conley
        di "  beta (village-clustered)= " beta_ref
        di "  SE (village-clustered)  = " se_ref
        di _dup(60) "-"
    }
    else {
        di "Both acreg approaches failed. Check acreg installation."
    }
}

di ""
di "08_robustness_conley_nb2005.do  DONE  $S_TIME"
log close
