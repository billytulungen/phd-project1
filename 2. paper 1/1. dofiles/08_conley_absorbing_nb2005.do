********************************************************************************
* 08_conley_absorbing_nb2005.do
* Conley (1999) spatial HAC standard errors for the absorbing window-aligned
* first-exposure LPM (nb2005), via acreg (Colella et al.). Two-way FE partialled
* out with pfe1/pfe2; spatial kernel with 100km distance cutoff, all-wave time lag.
* conflict_any first (feasibility). Village centroids from village_centroids_2003.csv.
* Output: 2. log/08_conley_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_conley_absorbing_nb2005.log", replace text

di as text "==== Conley spatial HAC (acreg) - absorbing first exposure ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* centroids -> temp
import delimited "3. temp/village_centroids_2003.csv", clear varnames(1) stringcols(1)
destring lon lat, replace force
tempfile cent
save `cent'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

merge m:1 id_parent_2003 using `cent', keep(master match) nogenerate
di as text "Obs with centroid:"
count if !missing(lat) & !missing(lon)
di as text "Obs missing centroid (dropped for acreg):"
count if missing(lat) | missing(lon)
drop if missing(lat) | missing(lon)

* reference: reghdfe clustered SE (benchmark)
di as text " "
di as text "==== Benchmark: reghdfe clustered SE (conflict_any) ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  clustered SE = " %7.4f _se[D_treat]

* Conley spatial HAC, 100km cutoff, all-wave time lag
di as text " "
di as text "==== acreg spatial HAC (conflict_any), dist=100km lag=7 ===="
acreg conflict_any D_treat $ctrl_base, ///
    id(village_code) time(wave_num) spatial ///
    latitude(lat) longitude(lon) dist(100) lag(7) ///
    pfe1(village_code) pfe2(wave_num)
di as text "  D_treat = " %8.4f _b[D_treat] "  Conley SE = " %7.4f _se[D_treat]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
