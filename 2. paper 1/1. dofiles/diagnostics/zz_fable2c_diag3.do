********************************************************************************
* zz_fable2c_diag3.do
* Fable-2c audit: Conley FWL residual export on the CURRENT primary spec
* (baseline-x-wave controls, post-2026-07-28). Mirrors 08_conley_fwl_export
* exactly but writes to the audit scratchpad, leaving production files alone.
* Output: scratchpad conley_fwl_fable2c.csv + conley_params_fable2c.csv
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
log using "2. log/zz_fable2c_diag3.log", replace text

local SCRATCH "/private/tmp/claude-501/-Users-billytulungen-PhD-Project/16f31ab8-81c8-42d8-be26-5e7136dfd5f9/scratchpad"

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

import delimited "3. temp/village_centroids_2003.csv", clear varnames(1) stringcols(1)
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

reghdfe D_treat $ctrl_base, absorb(village_code wave_num) resid(_Dtil)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code) resid(_eany)
local b_any = _b[D_treat]
local se_any_cl = _se[D_treat]
di "  beta_any = " %8.5f `b_any' "  clustered SE = " %8.5f `se_any_cl' "  N=" e(N)
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code) resid(_ewarga)
local b_warga = _b[D_treat]
local se_warga_cl = _se[D_treat]
di "  beta_warga = " %8.5f `b_warga' "  clustered SE = " %8.5f `se_warga_cl'

keep if !missing(_Dtil) & !missing(_eany) & !missing(_ewarga)
egen double _bread = total(_Dtil^2)
local bread = _bread[1]
di "  bread = " %14.4f `bread' "   N exported = " _N

gen double g_any   = _Dtil*_eany
gen double g_warga = _Dtil*_ewarga
keep village_code wave_num lat lon _Dtil g_any g_warga
rename _Dtil Dtil
export delimited using "`SCRATCH'/conley_fwl_fable2c.csv", replace

clear
set obs 1
gen double bread   = `bread'
gen double b_any   = `b_any'
gen double b_warga = `b_warga'
gen double se_any_cl   = `se_any_cl'
gen double se_warga_cl = `se_warga_cl'
export delimited using "`SCRATCH'/conley_params_fable2c.csv", replace
di "DONE"
log close
