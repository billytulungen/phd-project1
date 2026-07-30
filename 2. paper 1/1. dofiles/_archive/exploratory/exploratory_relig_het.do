version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/exploratory_relig_het.log", replace text
di as text "==== EXPLORATORY: RELIGIOUS-polarization heterogeneity (IPUMS 2000) ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

preserve
import delimited "3. temp/ipums_relig_kab.csv", clear stringcols(1)
tempfile rel
save `rel'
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
merge m:1 kab using `rel', keep(master match) nogenerate

* standardize religious polarization & fractionalization
foreach x in rel_polar rel_frac {
    quietly summarize `x' if D_treat<., detail
    gen double z_`x' = (`x' - r(mean))/r(sd)
}
count if !missing(z_rel_polar)
di as text "  villages with religious polarization: " r(N)

* (1) TWFE interaction
di as text " "
di as text "==== TWFE interaction: D_treat x religious polarization ===="
reghdfe conflict_any c.D_treat##c.z_rel_polar $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
di as text "  RESULT relpolar TWFE: main b=" %8.4f _b[D_treat] " | interaction b=" %8.4f _b[c.D_treat#c.z_rel_polar] " SE=" %7.4f _se[c.D_treat#c.z_rel_polar] " t=" %6.2f _b[c.D_treat#c.z_rel_polar]/_se[c.D_treat#c.z_rel_polar]

* (2) split-sample CS by median religious polarization
quietly summarize rel_polar, detail
gen byte hi = rel_polar > r(p50) if !missing(rel_polar)
foreach h in 1 0 {
    preserve
    keep if hi == `h'
    set seed 42
    capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        csdid_estat simple
        matrix S=r(table)
        di as text "  RESULT CS relpolar-`=cond(`h'==1,"HIGH","LOW ")': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] " N=" e(N)
    }
    restore
}
di as text "==== DONE ===="
log close
