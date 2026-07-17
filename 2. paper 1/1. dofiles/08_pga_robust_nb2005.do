********************************************************************************
* 08_pga_robust_nb2005.do
* Measurement robustness: re-estimate using PGA-derived MMI (Wald et al. 1999)
* instead of ShakeMap MMI. Independent ground-motion measure -> confirms the
* result is not an artifact of ShakeMap MMI construction.
* Wald (1999): I_MM = 3.66*log10(PGA_gal) - 1.66,  PGA_gal = PGA_pctg * 9.80665.
*   (pga_mean is uniformly %g after the 2026-07-14 unit fix in
*    04a_pga_spatial_join.py, which corrected the log-raster ln(g) path; the CSV's
*    own pga_mmi_wald column is now also correct. We recompute here for clarity.)
* First exposure to PGA-MMI>=VI (calendar-year binning; PGA is annual, not event-
* windowed -> timing coarser than MMI, disclose). Absorbing D_treat, both outcomes.
* Output: 2. log/08_pga_robust_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_pga_robust_nb2005.log", replace text

di as text "==== PGA-derived MMI robustness (Wald 1999) - nb2005 ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ---- build PGA-MMI first exposure ----
import delimited "4. cleandata/pga_annual_raster_only.csv", clear varnames(1) stringcols(1)
destring year pga_mean, replace force
gen double pga_mmi = 3.66*log10(pga_mean*981) - 1.66 if pga_mean > 0
gen byte D_pga6 = (pga_mmi >= 6) & !missing(pga_mmi)
di as text "  village-years with PGA-MMI>=VI: "
count if D_pga6 == 1
* sanity: PGA-MMI distribution
summarize pga_mmi, detail
keep if D_pga6 == 1
collapse (min) g_year_pga = year, by(id_parent_2003)
quietly count
di as text "  villages ever PGA-MMI>=VI: " r(N)
tempfile pga
save `pga'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `pga', keep(master match) nogenerate
replace g_year_pga = 0 if missing(g_year_pga)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

* calendar bins (PGA annual) -> g_wave
gen g_wave = 0
replace g_wave = 1 if g_year_pga > 0    & g_year_pga <= 2002
replace g_wave = 2 if g_year_pga > 2002 & g_year_pga <= 2005
replace g_wave = 3 if g_year_pga > 2005 & g_year_pga <= 2008
replace g_wave = 4 if g_year_pga > 2008 & g_year_pga <= 2011
replace g_wave = 5 if g_year_pga > 2011 & g_year_pga <= 2014
replace g_wave = 6 if g_year_pga > 2014 & g_year_pga <= 2018
replace g_wave = 7 if g_year_pga > 2018 & g_year_pga <= 2021
replace g_wave = 8 if g_year_pga > 2021 & g_year_pga <= 2024
drop if inlist(g_wave,1,2)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
count if g_wave > 2 & wave_num == 2
di as text "  estimable ever-treated (PGA-MMI>=VI): " r(N)

di as text " "
di as text "==== PGA-MMI>=VI absorbing TWFE ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [any]   D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [warga] D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== PGA-MMI>=VI csdid conflict_any ===="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
di as text " Compare to ShakeMap MMI>=VI: any TWFE -0.027, csdid ATT -0.029"
log close
