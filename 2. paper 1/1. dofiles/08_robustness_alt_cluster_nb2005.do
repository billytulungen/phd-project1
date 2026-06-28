********************************************************************************
* 08_robustness_alt_cluster_nb2005.do
* Alternative clustering: kabupaten and province level
* Output: scalars to log — reported in-text robustness paragraph
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_alt_cluster_nb2005.log", replace text

di _dup(70) "="
di "08_robustness_alt_cluster_nb2005.do  START  $S_DATE  $S_TIME"
di "Alternative clustering: kabupaten + province -- nb2005 baseline"
di _dup(70) "="

global ctrl "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di "N in_sample: " _N

* ── Derive kabupaten and province IDs ─────────────────────────────────────────
* BPS village_code format: PPKKKCCCDDD (11 digits) or compressed numeric
* Kabupaten = first 4 meaningful digits; province = first 2
* Check the actual number of digits
di "Sample village_code values:"
list village_code in 1/3, clean noobs
di "Max village_code: " r(max) " (digits)"
summarize village_code, detail

* village_code is stored as long; extract kabupaten and province components
* BPS standard: 11-digit code PPKKKCCCVVV (province 2d, regency 2d, district 3d, village 3d)
* if village_code is 11-digit: kab = floor(village_code / 1e7), prov = floor(village_code / 1e9)
* Verify with known values
gen long kab_code  = floor(village_code / 1000000)   // 4-digit: PP KK
gen long prov_code = floor(village_code / 100000000)  // 2-digit: PP

di "Unique kabupaten: "
distinct kab_code
di "Unique provinces: "
distinct prov_code

* ── Step 1: Baseline — village-level clustering ───────────────────────────────
di ""
di "--- BASELINE: village-clustered SEs ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)

scalar beta_vil = _b[L1_D_mmi6]
scalar se_vil   = _se[L1_D_mmi6]
scalar N_vil    = e(N)
scalar t_vil    = beta_vil / se_vil

di "Village-clustered: beta=" beta_vil "  SE=" se_vil "  t=" t_vil "  N=" N_vil

* ── Step 2: Kabupaten-level clustering ────────────────────────────────────────
di ""
di "--- KABUPATEN-LEVEL CLUSTERING ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster kab_code)

scalar beta_kab = _b[L1_D_mmi6]
scalar se_kab   = _se[L1_D_mmi6]
scalar N_kab    = e(N)
scalar t_kab    = beta_kab / se_kab

di "Kabupaten-clustered: beta=" beta_kab "  SE=" se_kab "  t=" t_kab

* ── Step 3: Province-level clustering ────────────────────────────────────────
di ""
di "--- PROVINCE-LEVEL CLUSTERING ---"
reghdfe conflict_any L1_D_mmi6 $ctrl, ///
    absorb(village_code year_podes) vce(cluster prov_code)

scalar beta_prov = _b[L1_D_mmi6]
scalar se_prov   = _se[L1_D_mmi6]
scalar N_prov    = e(N)
scalar t_prov    = beta_prov / se_prov

di "Province-clustered: beta=" beta_prov "  SE=" se_prov "  t=" t_prov

* ── Summary ───────────────────────────────────────────────────────────────────
di ""
di _dup(65) "="
di "SUMMARY: ALTERNATIVE CLUSTERING RESULTS"
di _dup(65) "="
di "Spec                  | beta        | SE          | t-stat"
di _dup(65) "-"
di "Village-clustered     | " beta_vil "  | " se_vil "  | " t_vil
di "Kabupaten-clustered   | " beta_kab "  | " se_kab "  | " t_kab
di "Province-clustered    | " beta_prov "  | " se_prov "  | " t_prov
di _dup(65) "="
di "N (all specs): " N_vil

di ""
di "08_robustness_alt_cluster_nb2005.do  DONE  $S_TIME"
log close
