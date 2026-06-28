********************************************************************************
* 09_mechanism_het_nb2005.do
* Mechanism heterogeneity: interaction regressions
* Channels: monitoring (police), contact disruption (road), state capacity (distance)
* Output: 5. output/tables/tab_mechanism_het_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_mechanism_het_nb2005.log", replace text

di _dup(70) "="
di "09_mechanism_het_nb2005.do  START  $S_DATE  $S_TIME"
di "Mechanism heterogeneity -- nb2005 baseline"
di _dup(70) "="

global ctrl "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di "N in_sample: " _N

* ── Baseline mean ─────────────────────────────────────────────────────────────
summarize conflict_any if in_sample == 1
scalar baseline_mean = r(mean)
di "Baseline conflict mean: " baseline_mean

* ── Standardize moderators ────────────────────────────────────────────────────
* Use z-score so interaction coefficient is "1 SD change in moderator" effect on β
foreach v in L_police L_rd_asph L_dist_district_cap {
    quietly summarize `v'
    gen z_`v' = (`v' - r(mean)) / r(sd)
    di "Standardized `v': mean=" r(mean) " sd=" r(sd)
}

* ── Drop the control versions that overlap with interacted moderators ──────────
* We keep L_police, L_rd_asph, L_dist_district_cap in $ctrl, but reghdfe will
* include them as main effects and the interaction term separately
* The moderator's main effect is already in $ctrl → just add the interaction term

* ── Column 1: Police presence × MMI (monitoring channel) ─────────────────────
di ""
di "--- COL 1: L1_D_mmi6 × z_L_police (monitoring/coordination) ---"
reghdfe conflict_any c.L1_D_mmi6##c.z_L_police $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo het1

di "N col1: " e(N)
di "β(MMI6):     " _b[L1_D_mmi6]   " SE=" _se[L1_D_mmi6]
di "β(interact): " _b[c.L1_D_mmi6#c.z_L_police] " SE=" _se[c.L1_D_mmi6#c.z_L_police]

* ── Column 2: Road access × MMI (contact disruption channel) ─────────────────
di ""
di "--- COL 2: L1_D_mmi6 × z_L_rd_asph (contact disruption) ---"
reghdfe conflict_any c.L1_D_mmi6##c.z_L_rd_asph $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo het2

di "N col2: " e(N)
di "β(MMI6):     " _b[L1_D_mmi6]   " SE=" _se[L1_D_mmi6]
di "β(interact): " _b[c.L1_D_mmi6#c.z_L_rd_asph] " SE=" _se[c.L1_D_mmi6#c.z_L_rd_asph]

* ── Column 3: Distance to capital × MMI (state capacity channel) ─────────────
di ""
di "--- COL 3: L1_D_mmi6 × z_L_dist_district_cap (state capacity / reach) ---"
reghdfe conflict_any c.L1_D_mmi6##c.z_L_dist_district_cap $ctrl, ///
    absorb(village_code year_podes) vce(cluster village_code)
eststo het3

di "N col3: " e(N)
di "β(MMI6):     " _b[L1_D_mmi6]   " SE=" _se[L1_D_mmi6]
di "β(interact): " _b[c.L1_D_mmi6#c.z_L_dist_district_cap] " SE=" _se[c.L1_D_mmi6#c.z_L_dist_district_cap]

* ── esttab to LaTeX ───────────────────────────────────────────────────────────
di ""
di "--- EXPORTING TABLE ---"

label variable L1_D_mmi6                              "MMI $\geq$ VI (lag 1)"
label variable c.L1_D_mmi6#c.z_L_police               "MMI $\geq$ VI $\times$ Police (std.)"
label variable c.L1_D_mmi6#c.z_L_rd_asph              "MMI $\geq$ VI $\times$ Road access (std.)"
label variable c.L1_D_mmi6#c.z_L_dist_district_cap    "MMI $\geq$ VI $\times$ Dist. district capital (std.)"

esttab het1 het2 het3 ///
    using "5. output/tables/tab_mechanism_het_nb2005.tex", ///
    replace booktabs label ///
    keep(L1_D_mmi6 c.L1_D_mmi6#c.z_L_police c.L1_D_mmi6#c.z_L_rd_asph c.L1_D_mmi6#c.z_L_dist_district_cap) ///
    order(L1_D_mmi6 c.L1_D_mmi6#c.z_L_police c.L1_D_mmi6#c.z_L_rd_asph c.L1_D_mmi6#c.z_L_dist_district_cap) ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
    mtitles("Monitoring" "Contact disruption" "State capacity") ///
    nonotes addnotes( ///
        "Notes: Standard errors clustered at village level in parentheses." ///
        "All specifications include village and year fixed effects and full controls." ///
        "Controls include lagged population, households, electricity, roads, internet," ///
        "police, health facilities, schools, mobile phone coverage, and distance to capital." ///
        "Interaction moderators standardized to mean zero and unit standard deviation." ///
        "Baseline conflict incidence (conflict\_any): 2.6\%." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

di "Table saved to: 5. output/tables/tab_mechanism_het_nb2005.tex"

* ── Copy to paper/tables ──────────────────────────────────────────────────────
shell cp "5. output/tables/tab_mechanism_het_nb2005.tex" "6. paper/tables/tab_mechanism_het_nb2005.tex"
di "Copied to: 6. paper/tables/tab_mechanism_het_nb2005.tex"

di ""
di "09_mechanism_het_nb2005.do  DONE  $S_TIME"
log close
