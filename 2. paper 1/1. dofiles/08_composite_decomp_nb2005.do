********************************************************************************
* 08_composite_decomp_nb2005.do
* Referee M2: decompose the composite conflict_any = union(warga, desa, suku)
* into the definition-consistent subtype (warga, all waves) and the post-2008-only
* subtypes (desa = inter-village, suku = ethnic), to show the headline decline is
* not mechanically driven by the later-added subtypes. Absorbing TWFE. Log only.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_composite_decomp_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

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

di as text "=== subtype availability (nonmissing count by wave) ==="
foreach y in conflict_any conflict_warga conflict_desa conflict_suku {
    capture confirm variable `y'
    if _rc==0 {
        quietly count if !missing(`y')
        di as text "  `y' nonmissing = " r(N)
    }
    else di as text "  `y' NOT PRESENT"
}

di as text _newline "=== absorbing TWFE D_treat by subtype (base mean in brackets) ==="
foreach y in conflict_any conflict_warga conflict_desa conflict_suku {
    capture confirm variable `y'
    if _rc==0 {
        quietly summarize `y'
        local bm = r(mean)
        quietly reghdfe `y' D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
        di as text "  `y': b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  base=" %6.4f `bm' "  N=" %9.0fc e(N)
    }
}

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
