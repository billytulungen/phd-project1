********************************************************************************
* 09_mechanism_het_nb2005.do
* Mechanism heterogeneity: interaction of the ABSORBING treatment (windowed
* first exposure, D_treat) with pre-treatment moderators, matching the paper's
* headline design (absorbing TWFE LPM, village + wave FE, cluster village).
* Channels: monitoring (police), contact disruption (road), state capacity (distance).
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
di "Mechanism heterogeneity (absorbing D_treat) -- nb2005 baseline"
di _dup(70) "="

* Baseline control set (matches headline absorbing spec; no L_mblphn)
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

* ── Absorbing windowed first-exposure treatment (same as headline) ─────────────
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2                       // drop 2008 pilot cohort (as in headline)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* ── Baseline mean ─────────────────────────────────────────────────────────────
summarize conflict_any
scalar baseline_mean = r(mean)
di "Baseline conflict mean: " baseline_mean "   N: " _N

* ── Standardize moderators (mean zero, unit SD) ────────────────────────────────
foreach v in L_police L_rd_asph L_dist_district_cap {
    quietly summarize `v'
    gen z_`v' = (`v' - r(mean)) / r(sd)
    di "Standardized `v': mean=" r(mean) " sd=" r(sd)
}

* ── Column 1: Police presence x D_treat (monitoring channel) ──────────────────
di ""
di "--- COL 1: D_treat x z_L_police (monitoring/coordination) ---"
reghdfe conflict_any c.D_treat##c.z_L_police $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het1
di "N col1: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_police] " SE=" _se[c.D_treat#c.z_L_police] ///
   " t=" _b[c.D_treat#c.z_L_police]/_se[c.D_treat#c.z_L_police]

* ── Column 2: Road access x D_treat (contact disruption channel) ──────────────
di ""
di "--- COL 2: D_treat x z_L_rd_asph (contact disruption) ---"
reghdfe conflict_any c.D_treat##c.z_L_rd_asph $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het2
di "N col2: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_rd_asph] " SE=" _se[c.D_treat#c.z_L_rd_asph] ///
   " t=" _b[c.D_treat#c.z_L_rd_asph]/_se[c.D_treat#c.z_L_rd_asph]

* ── Column 3: Distance to capital x D_treat (state capacity channel) ──────────
di ""
di "--- COL 3: D_treat x z_L_dist_district_cap (state capacity / reach) ---"
reghdfe conflict_any c.D_treat##c.z_L_dist_district_cap $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het3
di "N col3: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_dist_district_cap] " SE=" _se[c.D_treat#c.z_L_dist_district_cap] ///
   " t=" _b[c.D_treat#c.z_L_dist_district_cap]/_se[c.D_treat#c.z_L_dist_district_cap]

* ── esttab to LaTeX ───────────────────────────────────────────────────────────
di ""
di "--- EXPORTING TABLE ---"
esttab het1 het2 het3 ///
    using "5. output/tables/tab_mechanism_het_nb2005.tex", ///
    replace booktabs ///
    keep(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_L_rd_asph c.D_treat#c.z_L_dist_district_cap) ///
    order(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_L_rd_asph c.D_treat#c.z_L_dist_district_cap) ///
    coeflabels( ///
        D_treat                             "\$D_{\text{treat}}\$" ///
        "c.D_treat#c.z_L_police"            "\$D_{\text{treat}}\$ \$\times\$ Police (std.)" ///
        "c.D_treat#c.z_L_rd_asph"           "\$D_{\text{treat}}\$ \$\times\$ Road access (std.)" ///
        "c.D_treat#c.z_L_dist_district_cap" "\$D_{\text{treat}}\$ \$\times\$ Dist. to capital (std.)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
    mtitles("Monitoring" "Contact disruption" "State capacity") ///
    nonotes addnotes( ///
        "Standard errors clustered at village level in parentheses." ///
        "Absorbing windowed first-exposure treatment; village and wave fixed effects" ///
        "and the lagged-control set in all specifications. Moderators standardized" ///
        "(mean zero, unit standard deviation). Baseline conflict incidence: 2.6\%." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

di "Table saved to: 5. output/tables/tab_mechanism_het_nb2005.tex"
di ""
di "09_mechanism_het_nb2005.do  DONE  $S_TIME"
log close
