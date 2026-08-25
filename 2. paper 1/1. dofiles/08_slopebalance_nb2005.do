********************************************************************************
* 08_slopebalance_nb2005.do
* ROBUSTNESS (referee, conditional-PT concern): treated villages grew faster
* before exposure. Level-conditioning (the primary spec) cannot remove a
* differential SLOPE. Since ebalance/cem are unavailable, we instead add the
* pre-treatment GROWTH slopes (Delta ln pop and Delta ln households, 2005->2008,
* time-invariant per village) as explicit covariates to the primary CS(2021)
* spec and check the ATT survives.
*   (1) main  = $ctrl_base (reference)
*   (2) slope = $ctrl_base + g_lnpop + g_lnhh
* Outcomes: conflict_any, conflict_warga.
* (Brace-free.) Output: 2. log/08_slopebalance_nb2005.log
********************************************************************************
* DIPULIHKAN 2026-08-24: ctrl utk csdid diubah dari interaksi bxw_* ke baseline
* level b0_* (perbaikan bad-control 28 Jul 2026), dan opsi long2 ditambahkan agar
* sebanding dengan spesifikasi CS utama.
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* ######################### SUPERSEDED 2026-07-27 #############################
* DO NOT RUN THIS COPY. The live version is
*   replication_package/code/08_slopebalance_nb2005.do  (master step B4.17)
* This file was an orphan: it is the sole producer of tab_slopebalance_nb2005.csv,
* which main.tex cites, yet it sat outside the shipped replication package. The
* package copy adds the $root fallback and the long2 event-study convention.
* Kept only so the pre-2026-07-27 log remains traceable to the code that wrote it.
* #############################################################################
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_slopebalance_nb2005.log", replace text

di as text "==== Pre-treatment slope-balancing robustness ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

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

* ---- pre-treatment growth slopes (2005 -> 2008), time-invariant per village ----
gen double ln_pop = ln(pop)
gen double ln_hh  = ln(n_hh)
gen double _p05 = ln_pop if year_podes == 2005
gen double _p08 = ln_pop if year_podes == 2008
gen double _h05 = ln_hh  if year_podes == 2005
gen double _h08 = ln_hh  if year_podes == 2008
bysort village_code: egen double lp05 = max(_p05)
bysort village_code: egen double lp08 = max(_p08)
bysort village_code: egen double lh05 = max(_h05)
bysort village_code: egen double lh08 = max(_h08)
gen double g_lnpop = lp08 - lp05
gen double g_lnhh  = lh08 - lh05
drop _p05 _p08 _h05 _h08 lp05 lp08 lh05 lh08
label var g_lnpop "Pre-treatment ln(pop) growth 2005-2008"
label var g_lnhh  "Pre-treatment ln(hh) growth 2005-2008"
global ctrl_lvl   "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
global ctrl_main  "$ctrl_lvl"
global ctrl_slope "$ctrl_lvl g_lnpop g_lnhh"

di as text ""
di as text "  Growth-slope coverage:"
count if !missing(g_lnpop) & wave_num == 2
di as text "  villages with 2005-2008 growth: " r(N)
summarize g_lnpop g_lnhh if wave_num == 2, detail
* compare mean growth by ever-treated status (the confound)
di as text "  mean g_lnpop by ever-treated (g_wave>2):"
gen byte ever = (g_wave > 2)
tabstat g_lnpop g_lnhh if wave_num == 2, by(ever) stat(mean sd n)

drop if g_wave == 2

tempname pf
postfile `pf' str14 outcome str8 spec double att se p pre pre_p n ///
    using "3. temp/slopebalance_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach s in main slope {
        local cset "$ctrl_lvl"
        if "`s'" == "slope" local cset "$ctrl_lvl g_lnpop g_lnhh"
        di as text " "
        di as text "==== `y' | `s'  (controls: `cset') ===="
        set seed 42
        capture noisily csdid `y' `cset', ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
        if _rc {
            di as error "  csdid `y' `s' FAILED rc=" _rc
            continue
        }
        local N = e(N)
        csdid_estat simple
        matrix S = r(table)
        csdid_estat event
        matrix E = r(table)
        di as text "  RESULT `y' `s': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] ///
            "  Pre_avg=" %8.4f E[1,1] " p=" %6.4f E[4,1] "  N=" `N'
        post `pf' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (S[4,1]) (E[1,1]) (E[4,1]) (`N')
    }
}
postclose `pf'

use "3. temp/slopebalance_nb2005.dta", clear
list, sepby(outcome) noobs
export delimited using "5. output/tables/tab_slopebalance_nb2005.csv", replace

di as text " "
di as text "==== DONE ===="
log close
