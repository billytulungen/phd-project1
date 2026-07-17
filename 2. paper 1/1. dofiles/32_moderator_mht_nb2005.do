********************************************************************************
* 32_moderator_mht_nb2005.do
* Referee 9D: multiple-testing correction on the HETEROGENEITY (moderator) family.
* The paper interacts the absorbing windowed first-exposure treatment with five
* pre-treatment moderators, across two do-files (police/road/distance in
* 09_mechanism_het; ethnic/religious polarization in 09_mech_polarization_het).
* Here we estimate all five on ONE common specification and apply a
* Benjamini--Hochberg FDR correction to the five interaction p-values, so the
* emphasis on the monitoring and religious-polarization interactions is not a
* multiple-testing artifact. Common spec = the paper's heterogeneity design:
*   reghdfe conflict_any c.D_treat##c.z_MOD $ctrl_base,
*     absorb(village_code year_podes) vce(cluster kabid)
* Kabupaten clustering is the conservative common choice (polarization varies at
* kabupaten level; earthquakes are spatially clustered).
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta,
*         3. temp/polarization_kab.csv
* Output: 2. log/32_moderator_mht_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/32_moderator_mht_nb2005.log", replace text

di as text "==== Moderator-family MHT correction — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

preserve
import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
tempfile pol
save `pol'
restore

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes==2005
replace wave_num = 3 if year_podes==2008
replace wave_num = 4 if year_podes==2011
replace wave_num = 5 if year_podes==2014
replace wave_num = 6 if year_podes==2018
replace wave_num = 7 if year_podes==2021
replace wave_num = 8 if year_podes==2024
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen kab = substr(id_parent_2003,1,4)
merge m:1 kab using `pol', keep(master match) nogenerate
egen kabid = group(kab)

* standardize the five moderators (mean 0, unit SD) over the estimation sample
foreach v in L_police L_rd_asph L_dist_district_cap eth_polar00 rel_polar00 {
    quietly summarize `v' if D_treat < .
    gen double z_`v' = (`v' - r(mean))/r(sd)
}

* moderator family, in paper order: police, road, distance, ethnic pol, religious pol
local mods "L_police L_rd_asph L_dist_district_cap eth_polar00 rel_polar00"
local labs "Police Road Distance EthnicPolar ReligiousPolar"

di as text ""
di as text "==== (1) common-spec interaction p-values (kabupaten-clustered) ===="
local j = 0
foreach m of local mods {
    local ++j
    local lab : word `j' of `labs'
    reghdfe conflict_any c.D_treat##c.z_`m' $ctrl_base, ///
        absorb(village_code year_podes) vce(cluster kabid)
    scalar b`j' = _b[c.D_treat#c.z_`m']
    scalar se`j' = _se[c.D_treat#c.z_`m']
    scalar p`j' = 2*ttail(e(N_clust)-1, abs(b`j'/se`j'))
    di as text "   MOD `lab': interaction b=" %8.4f b`j' " SE=" %7.4f se`j' ///
        " p=" %7.4f p`j' " Nclust=" e(N_clust)
}

di as text ""
di as text "==== (2) Benjamini--Hochberg FDR q-values over the 5 moderators ===="
preserve
clear
set obs 5
gen str16 nm = ""
gen double p = .
forval j = 1/5 {
    local lab : word `j' of `labs'
    replace nm = "`lab'" in `j'
    replace p = scalar(p`j') in `j'
}
sort p
gen rank = _n
gen double bh = p*5/rank
gen double qval = bh
replace qval = 1 if qval > 1
forval i = 4(-1)1 {
    replace qval = qval[`i'+1] if qval[`i'] > qval[`i'+1] in `i'
}
list nm p rank qval, noobs sepby(rank)
restore

di as text "32_moderator_mht_nb2005.do DONE $S_DATE $S_TIME"
log close
