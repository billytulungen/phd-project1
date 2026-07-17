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

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di "N in_sample: " _N

* ── Derive kabupaten and province IDs from id_parent_2003 (BPS 10-digit string)
* BPS format: PPKKCCCVVV (2-digit province, 2-digit kab, 3-digit kecamatan, 3-digit desa)
* id_parent_2003 is str10: e.g. "1101010001"
* province = substr(id_parent_2003, 1, 2)
* kabupaten = substr(id_parent_2003, 1, 4)
di "Sample id_parent_2003 values:"
list id_parent_2003 in 1/3, clean noobs

gen str2 prov_code_str = substr(id_parent_2003, 1, 2)
gen str4 kab_code_str  = substr(id_parent_2003, 1, 4)
destring prov_code_str, gen(prov_code) force
destring kab_code_str,  gen(kab_code) force

di "Unique kabupaten codes: "
levelsof kab_code, clean
quietly tabulate kab_code
di "N unique kabupaten: " r(r)
quietly tabulate prov_code
di "N unique provinces: " r(r)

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
