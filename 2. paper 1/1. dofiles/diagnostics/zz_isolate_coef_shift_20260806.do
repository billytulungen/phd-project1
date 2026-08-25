********************************************************************************
* zz_isolate_coef_shift_20260806.do
* Separate "the panel changed" from "the specification changed" in the primary
* coefficient.
*
* B1.1 on the rebuilt panel gives D_treat = -0.01717 (0.00317), N=292,712, while
* the 2026-07-28 resolution recorded -0.01150 (0.00251), N=299,201 for what is
* described as the same specification. At least two things moved in between: the
* panel grew (441,805 rows, in_sample 303,457) and today's rebuild shifted one
* crosswalk parent plus representative labels in 5.4% of rows.
*
* Runs the IDENTICAL construction and command on both vintages of
* analysis_panel_nb2005.dta:
*   NEW = 4. cleandata/analysis_panel_nb2005.dta            (2026-08-06 13:40)
*   OLD = 4. cleandata/_baseline_20260806/analysis_panel_nb2005_preB0.dta
*         (2026-08-04 21:07, archived before B0.0b overwrote it)
* Exposure and first-exposure inputs are held FIXED at today's versions on both
* sides, so the only thing that varies is the analysis panel itself.
*
* NOTE: D_treat is not stored in the panel. It is built at run time by merging
* g_wave from firstexp_windowed_nb2005.dta -- an earlier version of this file
* regressed on it directly and died r(111). The construction below mirrors
* 06_analysis_main_windowed_nb2005.do lines 36-80 exactly.
*
* Output: none beyond the log -- diagnostic, not a table producer.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_isolate_coef_shift_20260806.log", replace text

di as text _dup(78) "="
di as text "Isolate the primary-coefficient shift  $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'

capture program drop _runspec
program define _runspec
    args tag file expo
    di as text _newline _dup(78) "-"
    di as text "[`tag'] `file'"
    di as text _dup(78) "-"
    capture confirm file "`file'"
    if _rc {
        di as error "  MISSING: `file'"
        exit
    }
    use "`file'", clear
    keep if in_sample == 1
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2005
    replace wave_num = 3 if year_podes == 2008
    replace wave_num = 4 if year_podes == 2011
    replace wave_num = 5 if year_podes == 2014
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024
    merge m:1 id_parent_2003 year_podes using "`expo'", keep(master match) nogenerate
    foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
        replace `v' = 0 if missing(`v')
    }
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

    quietly count
    di as text "  in_sample rows: " r(N)
    quietly summarize conflict_any
    di as text "  mean conflict_any: " %9.7f r(mean)
    quietly count if D_treat == 1
    di as text "  D_treat==1 rows: " r(N)

    quietly reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  [`tag'] m0  b=" %10.7f _b[D_treat] "  se=" %10.7f _se[D_treat] "  N=" e(N)

    quietly reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  [`tag'] m0c b=" %10.7f _b[D_treat] "  se=" %10.7f _se[D_treat] "  N=" e(N)
end

_runspec "NEW" "4. cleandata/analysis_panel_nb2005.dta" "`expo'"
_runspec "OLD" "4. cleandata/_baseline_20260806/analysis_panel_nb2005_preB0.dta" "`expo'"

di as text _newline(2) _dup(78) "="
di as text "Compare the two [NEW]/[OLD] m0c lines. Near-identical => the rebuild is"
di as text "not what moved the coefficient, and the 2026-07-28 record must refer to"
di as text "a different command or a different panel vintage again."
di as text _dup(78) "="
log close
