* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 09_mech_polarization_het_nb2005.do
* MECHANISM HETEROGENEITY by pre-treatment group polarization.
* Communal violence is fought between groups, so the earthquake's
* contact/mobilization-disruption channel should bite harder where groups are
* more polarized. We interact the absorbing first-exposure treatment with
* kabupaten-level ETHNIC (Bazzi, Esteban-Ray) and RELIGIOUS (IPUMS 2000,
* Reynal-Querol) polarization, both standardized, and also split the sample at
* the median. Moderators from gis/09_build_polarization.py ->
* 3. temp/polarization_kab.csv, merged on kabupaten (first 4 digits of
* id_parent_2003). Ethnic 2000 is strictly pre-treatment for every cohort;
* 2010 reported as a robustness.
* (Brace-free.) Output: 2. log/09_mech_polarization_het_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_mech_polarization_het_nb2005.log", replace text

di as text "==== Polarization heterogeneity (ethnic + religious) ===="
di as text " Date: $S_DATE $S_TIME"
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

preserve
import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
tempfile pol
save `pol'
restore

use "4. cleandata/analysis_panel_nb2005.dta", clear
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
egen kabid = group(kab)   // moderator varies at kabupaten level: cluster here

* standardize each moderator over the estimation sample
foreach x in eth_polar00 eth_polar10 rel_polar00 {
    quietly summarize `x' if D_treat<., detail
    gen double z_`x' = (`x' - r(mean))/r(sd)
}
di as text ""
foreach x in eth_polar00 rel_polar00 {
    quietly count if !missing(`x')
    di as text "  villages with `x': " r(N)
}

* ============ (A) TWFE interaction (matches paper's heterogeneity approach) ============
* Moderator varies at kabupaten level, so KABUPATEN-clustered SEs are the
* primary inference; village-clustered SEs reported for comparison.
di as text " "
di as text "==== TWFE interactions: D_treat x polarization ===="
foreach x in eth_polar00 eth_polar10 rel_polar00 {
    foreach cl in kabid village_code {
        reghdfe conflict_any c.D_treat##c.z_`x' $ctrl_base, absorb(village_code year_podes) vce(cluster `cl')
        di as text "  RESULT `x' [cluster `cl']: main b=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] ///
            " | interaction b=" %8.4f _b[c.D_treat#c.z_`x'] " SE=" %7.4f _se[c.D_treat#c.z_`x'] ///
            " t=" %6.2f _b[c.D_treat#c.z_`x']/_se[c.D_treat#c.z_`x'] " p=" %6.4f (2*ttail(e(N_clust)-1, abs(_b[c.D_treat#c.z_`x']/_se[c.D_treat#c.z_`x']))) " Nclust=" e(N_clust)
    }
}

* ============ (B) split-sample CS(2021) by median polarization ============
di as text " "
di as text "==== split-sample CS(2021) by median polarization ===="
foreach x in eth_polar00 rel_polar00 {
    quietly summarize `x', detail
    local med = r(p50)
    capture drop hi
    gen byte hi = `x' > `med' if !missing(`x')
    foreach h in 1 0 {
        preserve
        keep if hi == `h'
        set seed 42
        capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
        if !_rc {
            csdid_estat simple
            matrix S=r(table)
            di as text "  RESULT `x' CS-`=cond(`h'==1,"HIGH","LOW ")': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] " N=" e(N)
        }
        restore
    }
}
di as text " "
di as text "==== DONE ===="
log close
