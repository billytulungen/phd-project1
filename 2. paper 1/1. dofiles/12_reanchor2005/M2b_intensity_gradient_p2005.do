* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* M2b_intensity_gradient_p2005.do
* Absorbing first-exposure intensity gradient at native 2005: MMI>=V/VI/VII.
* Builds a window-aligned first-exposure cohort at each threshold from the native
* event file, then TWFE D_treat (and CS at VII) on conflict_any.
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
log using "2. log/M2b_intensity_gradient_p2005.log", replace text
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
* [2026-07-28 fix] $ctrl_base holds LEVEL baseline covariates for csdid.
* Those are time-invariant, so inside reghdfe with absorb(village_code ...)
* they are collinear with the village FE and are SILENTLY DROPPED -- a
* "Controls: Yes" table row would then be false. reghdfe must use the
* baseline x wave interactions instead.
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"


di as text "==== Intensity gradient (native 2005 absorbing first exposure) ===="

* ── Build first-exposure cohort at each threshold from native event file ───────
foreach thr in 5 6 7 {
    import delimited "3. temp/mmi_event_native_b2005.csv", clear varnames(1) stringcols(1)
    destring mmi_mean_event, replace force
    keep if mmi_mean_event >= `thr'
    gen ev = date(event_date, "YMD")
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    collapse (min) first_event = ev, by(id_parent_2005)
    gen g`thr' = .
    replace g`thr' = 2 if first_event <= mdy(5,1,2005)
    replace g`thr' = 3 if missing(g`thr') & first_event <= mdy(5,1,2008)
    replace g`thr' = 4 if missing(g`thr') & first_event <= mdy(5,1,2011)
    replace g`thr' = 5 if missing(g`thr') & first_event <= mdy(5,1,2014)
    replace g`thr' = 6 if missing(g`thr') & first_event <= mdy(5,1,2018)
    replace g`thr' = 7 if missing(g`thr') & first_event <= mdy(5,1,2021)
    replace g`thr' = 8 if missing(g`thr') & first_event <= mdy(5,1,2024)
    keep id_parent_2005 g`thr'
    tempfile coh`thr'
    save `coh`thr''
}

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
* NOTE: id_parent_2003 is the legacy name for the 2005 boundary; the threshold
* cohorts are keyed on id_parent_2005 = same codes. Rebuild that key for merge.
* [2026-07-28] analysis_panel_nb2005.dta sudah memuat id_parent_2005;
* gen telanjang gagal r(110). Buat hanya bila belum ada.
capture confirm variable id_parent_2005
if _rc gen id_parent_2005 = id_parent_2003
gen wave_num = .
replace wave_num = 2 if year_podes==2005
replace wave_num = 3 if year_podes==2008
replace wave_num = 4 if year_podes==2011
replace wave_num = 5 if year_podes==2014
replace wave_num = 6 if year_podes==2018
replace wave_num = 7 if year_podes==2021
replace wave_num = 8 if year_podes==2024
foreach thr in 5 6 7 {
    merge m:1 id_parent_2005 using `coh`thr'', keepusing(g`thr') keep(master match) nogen
    replace g`thr' = 0 if missing(g`thr')
    gen byte D`thr' = (wave_num >= g`thr' & g`thr' > 0)
}

di as text ""
di as text "==== TWFE absorbing D_treat by threshold (conflict_any, with controls) ===="
foreach thr in 5 6 7 {
    qui reghdfe conflict_any D`thr' $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
    qui count if g`thr' > 2 & year_podes==2005
    di as text "  MMI>=`thr': b=" %8.4f _b[D`thr'] "  SE=" %7.4f _se[D`thr'] "  t=" %6.2f _b[D`thr']/_se[D`thr'] "  treated=" r(N)
}

di as text ""
di as text "==== CS(2021) at MMI>=VII (divergence note) ===="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g7) method(dripw) notyet
if !_rc {
    qui csdid_estat simple
    mat T = r(table)
    di as text "  CS ATT MMI>=VII: b=" %8.4f T[1,1] "  SE=" %7.4f T[2,1]
}
di as text "==== M2b DONE $S_DATE $S_TIME ===="
log close
