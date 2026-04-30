********************************************************************************
* conley_se_nb2008.do
* Conley spatial HAC SEs — TWFE robustness check, nb2008 baseline
* Method: residualize outcome + regressors on village+year FEs, then acreg
* Output: logged to 2. log/conley_se_nb2008.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/conley_se_nb2008.log", replace text

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2008.dta", clear
keep if in_sample == 1

* Drop obs with missing controls
local controls L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap
foreach v of local controls {
    drop if missing(`v')
}
drop if missing(conflict_any) | missing(L_D_mmi6)

di "N obs after drop: " _N

* ── Merge coordinates ─────────────────────────────────────────────────────────
preserve
import delimited "3. temp/village_centroids_2008.csv", clear varnames(1) stringcols(1)
rename id_parent_2008 id_parent_2008_str
tostring id_parent_2008_str, gen(id_parent_2008_key) force
tempfile coords
save `coords'
restore

gen id_parent_2008_key = id_parent_2008
merge m:1 id_parent_2008_key using `coords', keep(1 3) nogen

count if missing(lon) | missing(lat)
di "Obs missing coordinates: " r(N)
drop if missing(lon) | missing(lat)
di "N obs with coordinates: " _N

* ── Baseline TWFE (cluster SE at village level) ───────────────────────────────
di _newline "=== TWFE: Cluster SE (village_code) ==="
reghdfe conflict_any L_D_mmi6 `controls', ///
    absorb(village_code year_podes) vce(cluster village_code)
di "  L_D_mmi6 coef = " _b[L_D_mmi6] "  SE = " _se[L_D_mmi6]

* ── Conley SE: Residualize all variables on FEs ──────────────────────────────
di _newline "=== Residualizing on village + year FEs ==="
local varlist conflict_any L_D_mmi6 `controls'
foreach v of local varlist {
    qui reghdfe `v', absorb(village_code year_podes) residuals(`v'_dm)
}

* ── Conley SE at cutoff = 250 km ─────────────────────────────────────────────
di _newline "=== Conley SE: cutoff = 250 km ==="
acreg conflict_any_dm L_D_mmi6_dm L_pop_dm L_rd_asph_dm ///
    L_any_hh_elec_dm L_n_schl_prm_dm L_dist_district_cap_dm, ///
    latitude(lat) longitude(lon) dist(250) lag(0) nocons
di "  L_D_mmi6 coef = " _b[L_D_mmi6_dm] "  SE_Conley250 = " _se[L_D_mmi6_dm]

* ── Conley SE at cutoff = 500 km ─────────────────────────────────────────────
di _newline "=== Conley SE: cutoff = 500 km ==="
acreg conflict_any_dm L_D_mmi6_dm L_pop_dm L_rd_asph_dm ///
    L_any_hh_elec_dm L_n_schl_prm_dm L_dist_district_cap_dm, ///
    latitude(lat) longitude(lon) dist(500) lag(0) nocons
di "  L_D_mmi6 coef = " _b[L_D_mmi6_dm] "  SE_Conley500 = " _se[L_D_mmi6_dm]

* ── Summary comparison ────────────────────────────────────────────────────────
di _newline "=== Summary: SE comparison for L_D_mmi6 ==="
di "  Cluster (village):  SE from reghdfe above"
di "  Conley 250km:       SE from acreg above"
di "  Conley 500km:       SE from acreg above"

log close
