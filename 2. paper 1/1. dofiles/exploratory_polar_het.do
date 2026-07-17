version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/exploratory_polar_het.log", replace text
di as text "==== EXPLORATORY: ethnic-polarization heterogeneity ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* polar files -> tempfiles keyed on kab (str4)
foreach v in 2000 2010 {
    preserve
    import delimited "3. temp/bazzi_polar_`v'.csv", clear stringcols(1)
    rename (frac polar polar_dist) (frac`v' polar`v' polardist`v')
    tempfile b`v'
    save `b`v''
    restore
}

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
merge m:1 kab using `b2000', keep(master match) nogenerate
merge m:1 kab using `b2010', keep(master match) nogenerate

foreach v in 2000 2010 {
    di as text " "
    di as text "======== Bazzi `v' polarization ========"
    * standardize polarization over estimation sample
    quietly summarize polar`v' if D_treat<., detail
    gen double polz`v' = (polar`v' - r(mean))/r(sd)
    count if !missing(polz`v')
    di as text "  villages with polarization: " r(N)
    * (1) TWFE interaction (paper's heterogeneity approach)
    reghdfe conflict_any c.D_treat##c.polz`v' $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    di as text "  RESULT `v' TWFE: D_treat main b=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] ///
        "  |  D_treat#polz b=" %8.4f _b[c.D_treat#c.polz`v'] " SE=" %7.4f _se[c.D_treat#c.polz`v'] " t=" %6.2f _b[c.D_treat#c.polz`v']/_se[c.D_treat#c.polz`v']
    * (2) split-sample CS by median polarization
    quietly summarize polar`v', detail
    gen byte hi`v' = polar`v' > r(p50) if !missing(polar`v')
    foreach h in 1 0 {
        preserve
        keep if hi`v' == `h'
        set seed 42
        capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
        if !_rc {
            csdid_estat simple
            matrix S=r(table)
            di as text "  RESULT `v' CS polar-`=cond(`h'==1,"HIGH","LOW ")': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] " N=" e(N)
        }
        restore
    }
}
di as text "==== DONE ===="
log close
