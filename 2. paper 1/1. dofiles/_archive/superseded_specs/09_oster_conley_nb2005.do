********************************************************************************
* 09_oster_conley_nb2005.do
* Oster (2019) coefficient stability + Conley (1999) spatial HAC SEs
* Baseline: nb2005, L_D_mmi6 on conflict_any
*
* OSTER: reports δ* (selection ratio) and β_oster at δ=1
*   - R²_max = 1.3 × R²_star (Oster 2019 recommendation)
*   - Also reports R²_max = 1 (conservative)
*
* CONLEY: FWL approach — partial out FE+controls via reghdfe, then acreg
*   - Cutoffs: 100km and 200km
*   - Coordinates: 3. temp/village_centroids_2003.csv (lon, lat)
*
* Output: 5. output/tables/tab_oster_conley_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_oster_conley_nb2005.log", replace text

di as text "========================================================"
di as text " Oster (2019) + Conley (1999) SEs — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Setup ─────────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

* Controls: no L_mblphn (drops wave 2005)
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* Restrict to common sample (non-missing controls + treatment + outcome)
* Oster requires same N for both regressions
mark samp_oster
markout samp_oster L_D_mmi6 conflict_any $ctrl_base
di as text "Common sample N for Oster: " _N " → " %9.0fc sum(samp_oster) " with all vars non-missing"
qui count if samp_oster == 1
di as text "Oster sample N: " r(N)

* ════════════════════════════════════════════════════════════════════════════════
* SECTION 1: OSTER (2019) COEFFICIENT STABILITY
* ════════════════════════════════════════════════════════════════════════════════
di as text ""
di as text "=== SECTION 1: OSTER (2019) ==="

* Step 1a: Uncontrolled (treatment + FE only) — on common sample
di as text ""
di as text "--- Step 1a: Uncontrolled regression (common sample) ---"
reghdfe conflict_any L_D_mmi6 if samp_oster, ///
    absorb(village_code year_podes) vce(cluster village_code)

local b_tilde   = _b[L_D_mmi6]
local se_tilde  = _se[L_D_mmi6]
local r2_tilde  = e(r2_within)
local N_tilde   = e(N)

di as text ""
di as text "  β_tilde  = " %8.5f `b_tilde' "  SE = " %8.5f `se_tilde'
di as text "  R²_within (uncontrolled) = " %8.6f `r2_tilde'
di as text "  N = " `N_tilde'

* Step 1b: Controlled (treatment + controls + FE) — same common sample
di as text ""
di as text "--- Step 1b: Controlled regression (common sample) ---"
reghdfe conflict_any L_D_mmi6 $ctrl_base if samp_oster, ///
    absorb(village_code year_podes) vce(cluster village_code)

local b_star    = _b[L_D_mmi6]
local se_star   = _se[L_D_mmi6]
local r2_star   = e(r2_within)
local N_star    = e(N)

di as text ""
di as text "  β_star   = " %8.5f `b_star' "  SE = " %8.5f `se_star'
di as text "  R²_within (controlled)   = " %8.6f `r2_star'
di as text "  N = " `N_star'

* Step 1c: Compute Oster δ
di as text ""
di as text "--- Step 1c: Oster δ computation ---"

* R²_max = 1.3 × R²_star (Oster recommendation)
local r2_max_oster = min(1.3 * `r2_star', 1)
di as text "  R²_max (1.3 × R²_star) = " %8.6f `r2_max_oster'

* Guard against division by near-zero (degenerate case)
local denom_oster = (`b_tilde' - `b_star') * (`r2_star' - `r2_tilde')
if abs(`denom_oster') < 1e-10 {
    di as error "WARNING: denominator near zero — coefficient barely moved"
    local delta_oster = .
    local b_oster     = .
}
else {
    local delta_oster = (`b_star' * (`r2_max_oster' - `r2_star')) / `denom_oster'
    local b_oster     = `b_star' - (`denom_oster') / (`r2_max_oster' - `r2_star')
}

* Conservative: R²_max = 1
local r2_max_1 = 1
local denom_1  = (`b_tilde' - `b_star') * (`r2_star' - `r2_tilde')
if abs(`denom_1') < 1e-10 {
    local delta_oster_1 = .
    local b_oster_1     = .
}
else {
    local delta_oster_1 = (`b_star' * (1 - `r2_star')) / `denom_1'
    local b_oster_1     = `b_star' - `denom_1' / (1 - `r2_star')
}

di as text ""
di as text "  === OSTER RESULTS ==="
di as text ""
di as text "  β_tilde  (no controls): " %8.5f `b_tilde'
di as text "  β_star   (controlled):  " %8.5f `b_star'
di as text "  R²_tilde (no controls): " %8.6f `r2_tilde'
di as text "  R²_star  (controlled):  " %8.6f `r2_star'
di as text ""
di as text "  With R²_max = 1.3 × R²_star = " %8.6f `r2_max_oster' ":"
di as text "    δ*          = " %8.3f `delta_oster'
di as text "    β_oster (δ=1) = " %8.5f `b_oster'
di as text ""
di as text "  With R²_max = 1 (conservative):"
di as text "    δ*          = " %8.3f `delta_oster_1'
di as text "    β_oster (δ=1) = " %8.5f `b_oster_1'
di as text ""
if `delta_oster' > 1 {
    di as text "  RESULT: δ* > 1 → coefficient ROBUST under R²_max=1.3R²_star"
}
else {
    di as text "  RESULT: δ* = " %5.3f `delta_oster' " < 1 → coefficient not robust; report honestly"
}

* ════════════════════════════════════════════════════════════════════════════════
* SECTION 2: CONLEY SPATIAL SEs (acreg with pfe1/pfe2)
* ════════════════════════════════════════════════════════════════════════════════
di as text ""
di as text "=== SECTION 2: CONLEY SPATIAL SEs ==="
di as text "(acreg: latitude/longitude + pfe1/pfe2 absorb TWFE internally)"

* Step 2a: Merge centroids
di as text ""
di as text "--- Merging village centroids ---"

preserve
import delimited "3. temp/village_centroids_2003.csv", clear varnames(1)
di as text "Centroid CSV rows: " _N
tostring id_parent_2003, replace format("%010.0f")
rename lon centroid_lon
rename lat centroid_lat
tempfile centroids
save `centroids'
restore

merge m:1 id_parent_2003 using `centroids', keepusing(centroid_lon centroid_lat) keep(1 3)
count if _merge == 1
local n_no_coord = r(N)
count if _merge == 3
local n_matched  = r(N)
drop _merge

di as text "Matched:     " `n_matched'
di as text "No centroid: " `n_no_coord' " (" %4.1f (`n_no_coord' / _N * 100) "%)"
if `n_no_coord' / _N > 0.05 {
    di as error "WARNING: >5% unmatched — check centroid CSV"
}

* Step 2b: FWL — partial out FE + controls via reghdfe, then acreg on residuals
* (avoids need for hdfe package that acreg pfe1/pfe2 requires)
di as text ""
di as text "--- FWL: partial out FE + controls ---"

reghdfe conflict_any $ctrl_base, absorb(village_code year_podes) resid
gen double resid_y = _reghdfe_resid

reghdfe L_D_mmi6 $ctrl_base, absorb(village_code year_podes) resid
gen double resid_D = _reghdfe_resid

* Verify FWL coefficient = reghdfe controlled coefficient
qui reg resid_y resid_D
local b_fwl = _b[resid_D]
di as text "FWL check: β_FWL=" %8.5f `b_fwl' " (should = β_star=" %8.5f `b_star' ")"
if abs(`b_fwl' - `b_star') > 0.0001 {
    di as error "WARNING: FWL β diverges — check controls are identical"
}

* Drop obs missing coordinates or residuals (acreg cannot handle any missing lat/lon)
drop if missing(centroid_lat) | missing(centroid_lon) | missing(resid_y) | missing(resid_D)
di as text "N for Conley regressions: " _N

* Step 2c: Conley SEs via acreg on FWL residuals (no pfe needed — already partialled)
di as text ""
di as text "--- acreg: Conley 100km ---"
acreg resid_y resid_D, ///
    latitude(centroid_lat) longitude(centroid_lon) dist(100) spatial

local conley_b_100  = _b[resid_D]
local conley_se_100 = _se[resid_D]
local N_conley_100  = e(N)
local z100          = `conley_b_100' / `conley_se_100'

di as text ""
di as text "  β (Conley 100km) = " %8.5f `conley_b_100' "  SE = " %8.5f `conley_se_100'
di as text "  z = " %6.3f `z100' "  N = " `N_conley_100'

di as text ""
di as text "--- acreg: Conley 200km ---"
acreg resid_y resid_D, ///
    latitude(centroid_lat) longitude(centroid_lon) dist(200) spatial

local conley_b_200  = _b[resid_D]
local conley_se_200 = _se[resid_D]
local N_conley_200  = e(N)
local z200          = `conley_b_200' / `conley_se_200'

di as text ""
di as text "  β (Conley 200km) = " %8.5f `conley_b_200' "  SE = " %8.5f `conley_se_200'
di as text "  z = " %6.3f `z200' "  N = " `N_conley_200'

* ════════════════════════════════════════════════════════════════════════════════
* SECTION 3: EXPORT LaTeX TABLE
* ════════════════════════════════════════════════════════════════════════════════
di as text ""
di as text "=== SECTION 3: Export LaTeX table ==="

* Helper macro: significance stars from z-stat
capture program drop stars_from_z
program define stars_from_z, rclass
    args z
    local az = abs(`z')
    if `az' >= 2.576 local stars "***"
    else if `az' >= 1.960 local stars "**"
    else if `az' >= 1.645 local stars "*"
    else local stars ""
    return local stars "`stars'"
end

* Compute stars for each column
local z_main  = `b_star'   / `se_star'
local z_100   = `conley_b_100' / `conley_se_100'
local z_200   = `conley_b_200' / `conley_se_200'

stars_from_z `z_main'
local stars_main "`r(stars)'"
stars_from_z `z_100'
local stars_100 "`r(stars)'"
stars_from_z `z_200'
local stars_200 "`r(stars)'"

* Format numbers
local b1f    = strtrim("`: di %8.4f `b_star''")
local se1f   = strtrim("`: di %8.4f `se_star''")
local b2f    = strtrim("`: di %8.4f `conley_b_100''")
local se2f   = strtrim("`: di %8.4f `conley_se_100''")
local b3f    = strtrim("`: di %8.4f `conley_b_200''")
local se3f   = strtrim("`: di %8.4f `conley_se_200''")
local N1f    = strtrim("`: di %9.0fc `N_star''")
local N2f    = strtrim("`: di %9.0fc `N_conley_100''")
local N3f    = strtrim("`: di %9.0fc `N_conley_200''")

* Oster formatted
local delta_f  = strtrim("`: di %6.3f `delta_oster''")
local bost_f   = strtrim("`: di %8.4f `b_oster''")
local delta1_f = strtrim("`: di %6.3f `delta_oster_1''")
local bost1_f  = strtrim("`: di %8.4f `b_oster_1''")

* Uncontrolled formatted
local btil_f   = strtrim("`: di %8.4f `b_tilde''")
local set_f    = strtrim("`: di %8.4f `se_tilde''")
local z_til    = `b_tilde' / `se_tilde'
stars_from_z `z_til'
local stars_til "`r(stars)'"

file open fh using "5. output/tables/tab_oster_conley_nb2005.tex", write replace
file write fh "% tab_oster_conley_nb2005.tex" _n
file write fh "% Oster (2019) + Conley (1999) robustness — nb2005" _n
file write fh "% Generated: $S_DATE $S_TIME" _n
file write fh "% β_star=" `b_star' " SE=" `se_star' " δ*=" `delta_oster' " Conley100_SE=" `conley_se_100' " Conley200_SE=" `conley_se_200' _n
file write fh "\begin{table}[htbp]" _n
file write fh "\centering" _n
file write fh "\caption{Coefficient Stability and Spatial Standard Errors}" _n
file write fh "\label{tab:oster_conley}" _n
file write fh "\footnotesize" _n
file write fh "\begin{tabular}{lccc}" _n
file write fh "\toprule" _n
file write fh " & (1) & (2) & (3) \\" _n
file write fh " & Clustered SE & Conley 100 km & Conley 200 km \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{4}{l}{\textit{Panel A: Coefficient and SE comparison}} \\" _n
file write fh "[2pt]" _n
file write fh "MMI $\geq$ VI (lagged) & $`b1f'`stars_main'$ & $`b2f'`stars_100'$ & $`b3f'`stars_200'$ \\" _n
file write fh " & $(`se1f')$ & $(`se2f')$ & $(`se3f')$ \\[4pt]" _n
file write fh "Observations & `N1f' & `N2f' & `N3f' \\" _n
file write fh "Village FE & \checkmark & \checkmark & \checkmark \\" _n
file write fh "Year FE & \checkmark & \checkmark & \checkmark \\" _n
file write fh "Controls & \checkmark & \checkmark & \checkmark \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{4}{l}{\textit{Panel B: Oster (2019) coefficient stability}} \\" _n
file write fh "[2pt]" _n
file write fh "$\hat{\beta}$ without controls ($ \tilde{\beta}$) & \multicolumn{3}{c}{$`btil_f'`stars_til'$ ($`set_f'$)} \\" _n
file write fh "$\hat{\beta}$ with controls ($\hat{\beta}^*$) & \multicolumn{3}{c}{$`b1f'`stars_main'$ ($`se1f'$)} \\" _n
file write fh "$\delta^*$ ($R^2_{\max} = 1.3\tilde{R}^2$) & \multicolumn{3}{c}{`delta_f'} \\" _n
file write fh "$\hat{\beta}(\delta{=}1)$ & \multicolumn{3}{c}{$`bost_f'$} \\" _n
file write fh "$\delta^*$ ($R^2_{\max} = 1$, conservative) & \multicolumn{3}{c}{`delta1_f'} \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{4}{p{0.92\textwidth}}{\textit{Notes:}" _n
file write fh "Outcome: binary any communal conflict (\texttt{conflict\_any}); nb2005 baseline" _n
file write fh "(37{,}248 villages $\times$ 7 PODES waves). Treatment: lagged dummy MMI\,$\geq$\,VI." _n
file write fh "Panel A: (1) baseline \texttt{reghdfe} with village-clustered SE;" _n
file write fh "(2)--(3) Conley (1999) spatial HAC SE using Frisch-Waugh-Lovell residuals" _n
file write fh "after absorbing village and year FE; cutoff distances 100\,km and 200\,km." _n
file write fh "Panel B: Oster (2019) coefficient stability test." _n
file write fh "$\tilde{\beta}$ = coefficient with FE only (no controls);" _n
file write fh "$\hat{\beta}^*$ = controlled estimate." _n
file write fh "$\delta^*$ = implied ratio of selection on unobservables to observables" _n
file write fh "needed to reduce true effect to zero;" _n
file write fh "$\delta^*>1$ indicates result is robust." _n
file write fh "$\hat{\beta}(\delta{=}1)$ = implied coefficient if selection on" _n
file write fh "unobservables equals selection on observables." _n
file write fh "$R^2_{\max}=1.3\hat{R}^2$ follows Oster (2019) recommendation." _n
file write fh "* $p<0.1$, ** $p<0.05$, *** $p<0.01$ (from $z$-statistic).} \\" _n
file write fh "\end{tabular}" _n
file write fh "\end{table}" _n
file close fh

di as text "Exported: 5. output/tables/tab_oster_conley_nb2005.tex"

* ════════════════════════════════════════════════════════════════════════════════
* FINAL SUMMARY
* ════════════════════════════════════════════════════════════════════════════════
di as text ""
di as text "========================================================"
di as text " FINAL SUMMARY"
di as text "========================================================"
di as text ""
di as text " OSTER (2019):"
di as text "   β_tilde (no controls):     " %8.4f `b_tilde'
di as text "   β_star  (controlled):      " %8.4f `b_star'
di as text "   δ* (R²_max=1.3×R²_star):  " %8.3f `delta_oster'
di as text "   β_oster at δ=1:            " %8.4f `b_oster'
di as text "   δ* (R²_max=1, consv.):     " %8.3f `delta_oster_1'
di as text ""
di as text " CONLEY SEs:"
di as text "   Clustered  SE (baseline):  " %8.4f `se_star'
di as text "   Conley 100km SE:           " %8.4f `conley_se_100'
di as text "   Conley 200km SE:           " %8.4f `conley_se_200'
di as text ""
di as text " Table: 5. output/tables/tab_oster_conley_nb2005.tex"
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
