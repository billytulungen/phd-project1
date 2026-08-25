* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 12e_battery_p2005.do
* Full TWFE-based robustness battery on the NATIVE 2005-parent panel, using the
* native-2005 survey-windowed exposure (exposure_windowed_p2005.csv) and the
* native-2005 window-aligned cohort (firstexp_windowed_p2005.dta).
* Mirrors the paper's nb2005 specs; posts results to a comparison file.
*
* Output: 3. temp/p2005_battery_twfe.dta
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
log using "2. log/12e_battery_p2005.log", replace text

di as text "==== 2005-parent TWFE battery — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ── windowed exposure at 2005 ────────────────────────────────────────────────
import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
* key normalise
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile expo
save `expo'

* ── panel ────────────────────────────────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear   // [2026-07-28] kontrol baseline
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    capture replace `v' = 0 if missing(`v')
    if _rc gen byte `v' = 0
}
* native cohort
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

di as text ""
qui summ conflict_any
di as text "  base conflict_any = " %7.4f r(mean) "  N=" _N
qui count if year_podes==2005
di as text "  villages = " r(N)
qui count if d6_w1==1 & year_podes==2005
di as text "  villages exposed d6_w1 (2005 row): " r(N)

tempname pf
postfile `pf' str24 spec str14 outcome double b se n r2a using "3. temp/p2005_battery_twfe.dta", replace

* ══ 1. MAIN WINDOWED (paper headline cols) ═══════════════════════════════════
foreach pair in "mmi_w1 c1" "d6_w1 c2" "d5_w1 c4" "d7_w1 c5" {
    local v : word 1 of `pair'
    local tag : word 2 of `pair'
    qui reghdfe conflict_any `v' $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
    post `pf' ("main_`tag'_`v'") ("conflict_any") (_b[`v']) (_se[`v']) (e(N)) (e(r2_a))
    di as text "  MAIN `tag' `v': b=" %8.4f _b[`v'] " se=" %7.4f _se[`v'] " N=" e(N)
}
* distributed lag
qui reghdfe conflict_any d6_w1 d6_w2 d6_w3 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("main_c3_dl_w1") ("conflict_any") (_b[d6_w1]) (_se[d6_w1]) (e(N)) (e(r2_a))
di as text "  MAIN c3 DL: w1=" %7.4f _b[d6_w1] " w2=" %7.4f _b[d6_w2] " w3=" %7.4f _b[d6_w3]
* contemporaneous
qui reghdfe conflict_any d6_w0 d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("main_c6_w0") ("conflict_any") (_b[d6_w0]) (_se[d6_w0]) (e(N)) (e(r2_a))
di as text "  MAIN c6: w0=" %7.4f _b[d6_w0] " w1=" %7.4f _b[d6_w1]
* warga
qui reghdfe conflict_warga d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("main_d6w1_warga") ("conflict_warga") (_b[d6_w1]) (_se[d6_w1]) (e(N)) (e(r2_a))
di as text "  MAIN d6_w1 warga: b=" %8.4f _b[d6_w1] " se=" %7.4f _se[d6_w1]

* ══ 2. OSTER stability (d6_w1, conflict_any) ═════════════════════════════════
qui reghdfe conflict_any d6_w1, absorb(village_code wave_num) vce(cluster village_code)
local b_uncon = _b[d6_w1]
local r_uncon = e(r2)
post `pf' ("oster_uncontrolled") ("conflict_any") (_b[d6_w1]) (_se[d6_w1]) (e(N)) (e(r2))
qui reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_con = _b[d6_w1]
local r_con = e(r2)
di as text "  OSTER: b_uncon=" %7.4f `b_uncon' " (R2=" %5.3f `r_uncon' ")  b_con=" %7.4f `b_con' " (R2=" %5.3f `r_con' ")"
capture psacalc delta d6_w1, rmax(`=min(1, 1.3*`r_con')')
if !_rc {
    di as text "  OSTER delta (Rmax=1.3*R2): " %6.2f r(delta)
    post `pf' ("oster_delta") ("conflict_any") (r(delta)) (.) (.) (`r_con')
}
else di as text "  (psacalc unavailable rc=`_rc')"

* ══ 3. DOSE-RESPONSE (mutually exclusive MMI bands, window w1) ════════════════
gen byte band_V   = (mmi_w1 >= 5 & mmi_w1 < 6)
gen byte band_VI  = (mmi_w1 >= 6 & mmi_w1 < 7)
gen byte band_VII = (mmi_w1 >= 7)
qui reghdfe conflict_any band_V band_VI band_VII $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("dose_V")   ("conflict_any") (_b[band_V])   (_se[band_V])   (e(N)) (e(r2_a))
post `pf' ("dose_VI")  ("conflict_any") (_b[band_VI])  (_se[band_VI])  (e(N)) (e(r2_a))
post `pf' ("dose_VII") ("conflict_any") (_b[band_VII]) (_se[band_VII]) (e(N)) (e(r2_a))
di as text "  DOSE: V=" %7.4f _b[band_V] " VI=" %7.4f _b[band_VI] " VII=" %7.4f _b[band_VII]

* ══ 4. LOW-INTENSITY PLACEBO (5<=MMI<6 only, expect ~0) ══════════════════════
qui reghdfe conflict_any band_V $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("placebo_lowint") ("conflict_any") (_b[band_V]) (_se[band_V]) (e(N)) (e(r2_a))
di as text "  PLACEBO low-int (band_V): b=" %8.4f _b[band_V] " se=" %7.4f _se[band_V]

* ══ 5. DROP ACEH (prov 11) ═══════════════════════════════════════════════════
qui reghdfe conflict_any d6_w1 $ctrl_base if prov_id_2005 != 11, absorb(village_code wave_num) vce(cluster village_code)
post `pf' ("drop_aceh") ("conflict_any") (_b[d6_w1]) (_se[d6_w1]) (e(N)) (e(r2_a))
di as text "  DROP ACEH d6_w1: b=" %8.4f _b[d6_w1] " se=" %7.4f _se[d6_w1] " N=" e(N)

* ══ 6. ABSORBING D_treat (window-aligned, native cohort) ═════════════════════
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
    post `pf' ("dtreat_native") ("`y'") (_b[D_treat]) (_se[D_treat]) (e(N)) (e(r2_a))
    di as text "  D_treat native `y': b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat]
}

postclose `pf'
use "3. temp/p2005_battery_twfe.dta", clear
gen t = b/se
format b se t r2a %9.4f
di as text ""
di as text "==================== 2005 TWFE BATTERY ===================="
list spec outcome b se t n, sepby(spec) noobs
di as text ""
di as text "12e_battery_p2005.do DONE $S_DATE $S_TIME"
log close
