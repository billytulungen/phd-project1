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
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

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

* ── Step 1: Panel reference (village-clustered SEs) ──────────────────────────
di ""
di "--- REFERENCE: panel reghdfe, village-clustered SEs ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)

scalar beta_ref = _b[L1_D_mmi6]
scalar se_ref   = _se[L1_D_mmi6]
scalar N_ref    = e(N)
di "Reference: beta = " beta_ref "  SE = " se_ref "  N = " N_ref

* ── Step 2: Cross-sectional Conley check (2018 wave) ─────────────────────────
* Full panel Conley SEs are computationally prohibitive (260k obs × spatial matrix).
* Standard approach: cross-sectional Conley check in one representative wave.
* We use 2018 (PODES wave 6, large post-treatment coverage, good centroid match).
di ""
di "--- CROSS-SECTION 2018: Conley spatial HAC check ---"

preserve
keep if year_podes == 2018
drop if missing(lat)
di "N in 2018 cross-section with centroids: " _N

* Cross-sectional OLS with Conley SEs (province FE absorbs time-invariant province effects)
* Since this is a single wave, use province FE instead of village FE (no within-variation)
capture drop prov_id
gen prov_id = floor(village_code / 1000000)   // 2-digit province from village_code

capture noisily acreg conflict_any L1_D_mmi6 $ctrl i.prov_id, ///
    spatial latitude(lat) longitude(lon) dist(100)
di "acreg 2018 rc = " _rc

if _rc == 0 {
    scalar beta_conley = _b[L1_D_mmi6]
    scalar se_conley   = _se[L1_D_mmi6]
    scalar N_conley    = e(N)
    di ""
    di _dup(60) "-"
    di "CONLEY (1999) SPATIAL HAC (2018 cross-section, 100km):"
    di "  beta (Conley 100km)            = " beta_conley
    di "  SE   (Conley 100km)            = " se_conley
    di "  N                              = " N_conley
    di "  Reference SE (panel clustered) = " se_ref
    di "  SE ratio (Conley/panel-clust)  = " se_conley / se_ref
    di _dup(60) "-"
}
else {
    di "acreg 2018 failed rc = " _rc
    di "Attempting without province FE..."
    capture noisily acreg conflict_any L1_D_mmi6 $ctrl, ///
        spatial latitude(lat) longitude(lon) dist(100)
    di "acreg simple rc = " _rc
    if _rc == 0 {
        scalar beta_conley = _b[L1_D_mmi6]
        scalar se_conley   = _se[L1_D_mmi6]
        di "Conley beta = " beta_conley "  SE = " se_conley
    }
}
restore

di ""
di "08_robustness_conley_nb2005.do  DONE  $S_TIME"
log close
