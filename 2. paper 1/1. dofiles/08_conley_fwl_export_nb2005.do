* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_conley_fwl_export_nb2005.do
* Step 1 of scalable Conley (1999) SEs: Frisch-Waugh-Lovell residualization.
* Partial village + year FE and lagged controls out of D_treat and both outcomes,
* export residuals + centroids for the Python KD-tree Conley variance
* (08_conley_kdtree.py). Absorbing window-aligned first exposure (nb2005).
* Output: 3. temp/conley_fwl_nb2005.csv  +  benchmark SEs to log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_conley_fwl_export_nb2005.log", replace text

di as text "==== Conley FWL export - absorbing first exposure (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* centroids
* [2026-08-03 FIX] Was village_centroids_2003.csv, which is keyed on GENUINE 2003
* boundary ids. The panel's `id_parent_2003` is only a LEGACY NAME: M1_dropin
* renames id_parent_2005 to id_parent_2003 so the pre-existing battery runs
* unchanged. Merging the 2003-keyed centroids onto 2005 ids therefore compared
* two different universes and silently dropped 43,981 of 273,273 rows (16.1%),
* which moved the Conley benchmark to -0.0177 against a primary of -0.0125.
* The p2005 centroids are the matching universe; the key is renamed to the same
* legacy name so the merge below is unchanged.
import delimited "3. temp/village_centroids_p2005.csv", clear varnames(1) stringcols(1)
rename id_parent_2005 id_parent_2003
destring lon lat, replace force
tempfile cent
save `cent'

use "4. cleandata/analysis_panel_nb2005.dta", clear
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
drop if missing(lat) | missing(lon)

* ---- FWL residuals (partial FE + controls) ----
reghdfe D_treat $ctrl_base, absorb(village_code wave_num) resid(_Dtil)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code) resid(_eany)
local b_any = _b[D_treat]
local se_any_cl = _se[D_treat]
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code) resid(_ewarga)
local b_warga = _b[D_treat]
local se_warga_cl = _se[D_treat]

keep if !missing(_Dtil) & !missing(_eany) & !missing(_ewarga)

* bread = sum(Dtil^2)
quietly summarize _Dtil
* use egen total for exact sum
egen double _bread = total(_Dtil^2)
local bread = _bread[1]
di as text " "
di as text "  beta_any   = " %8.4f `b_any'   "   clustered SE = " %7.4f `se_any_cl'
di as text "  beta_warga = " %8.4f `b_warga' "   clustered SE = " %7.4f `se_warga_cl'
di as text "  bread (sum Dtil^2) = " %14.4f `bread'
di as text "  N obs exported = " _N

* moment g = Dtil*e per obs (village-collapse done in Python)
gen double g_any   = _Dtil*_eany
gen double g_warga = _Dtil*_ewarga

keep village_code wave_num lat lon _Dtil g_any g_warga
rename _Dtil Dtil
export delimited using "3. temp/conley_fwl_nb2005.csv", replace
di as text "  Saved: 3. temp/conley_fwl_nb2005.csv"

* pass scalars to a tiny params file for Python
clear
set obs 1
gen double bread   = `bread'
gen double b_any   = `b_any'
gen double b_warga = `b_warga'
gen double se_any_cl   = `se_any_cl'
gen double se_warga_cl = `se_warga_cl'
export delimited using "3. temp/conley_params_nb2005.csv", replace

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
