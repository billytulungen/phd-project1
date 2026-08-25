* ⚠️ [2026-08-15] HASIL DI LOG/TABEL SAAT INI SUDAH BASI — BELUM DIJALANKAN ULANG.
* D_exposure_interval diperbaiki hari ini (12b_merge_mmi_p2005.do): batas bawah
* tahun-kalender membuang bulan-bulan pasca-pencacahan gelombang sebelumnya.
* Wave 2021 naik 132 -> 884 sel, dan 731 dari 731 desa in-sample yang diguncang
* Palu + Lombok pada MMI>=VI kini tertandai (sebelumnya 2). Estimasi episodik/dCdH
* mana pun yang dihasilkan sebelum tanggal ini TERATENUASI ke nol dan tidak boleh
* dikutip. Jalankan ulang sebelum memakai angkanya.
* Lihat quality_reports/session_logs/2026-08-15_fix-exposure-interval.md
*
* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_robustness_dcdh_dinterval_nb2005.do
* Construct D_interval and run dCdH (did_multiplegt_dyn) for nb2005 baseline
*
* D_interval = 1 if any event with MMI>=VI in [enum(t-1)+1mo, enum(t)-13mo]
*   (inter-PODES interval, 1 month after prev survey to 13 months before next)
*   Non-absorbing: can switch 0→1→0 across waves
*   Source: mmi_event_raw.csv (event-level ShakeMap, id_parent_2003 units)
*
* PODES intervals (all surveys enumerated in May):
*   Wave 2008: June 2005 – April 2007
*   Wave 2011: June 2008 – April 2010
*   Wave 2014: June 2011 – April 2013
*   Wave 2018: June 2014 – April 2017  (4-year gap)
*   Wave 2021: June 2018 – April 2020
*   Wave 2024: June 2021 – April 2023
*   Wave 2005: D_interval = 0 (no prior wave in nb2005)
*
* Output: 2. log/08_robustness_dcdh_dinterval_nb2005.log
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
log using "2. log/08_robustness_dcdh_dinterval_nb2005.log", replace text

di as text "========================================================"
di as text " D_interval construction + dCdH — nb2005 baseline"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Step 1: Load event-level MMI data ────────────────────────────────────────
di as text "Loading mmi_event_raw.csv..."
import delimited "4. cleandata/mmi_event_raw.csv", clear stringcols(1) varnames(1)
di as text "  Rows loaded: " _N

* ── Step 2: Keep MMI >= VI events only ───────────────────────────────────────
keep if mmi_mean_event >= 6
di as text "  Rows with MMI>=VI: " _N

* ── Step 3: Parse event date ─────────────────────────────────────────────────
gen event_date_num = date(event_date, "YMD")
format event_date_num %td
count if missing(event_date_num)
di as text "  Missing event dates: " r(N)

* ── Step 4: Construct D_interval per wave ────────────────────────────────────
* Wave 2005: no prior wave → set D_interval = 0 separately in panel

* Wave 2008: June 2005 – April 2007
gen D_int_2008 = (event_date_num >= mdy(6,1,2005) & event_date_num <= mdy(4,30,2007) & !missing(event_date_num))

* Wave 2011: June 2008 – April 2010
gen D_int_2011 = (event_date_num >= mdy(6,1,2008) & event_date_num <= mdy(4,30,2010) & !missing(event_date_num))

* Wave 2014: June 2011 – April 2013
gen D_int_2014 = (event_date_num >= mdy(6,1,2011) & event_date_num <= mdy(4,30,2013) & !missing(event_date_num))

* Wave 2018: June 2014 – April 2017  [4-year gap]
gen D_int_2018 = (event_date_num >= mdy(6,1,2014) & event_date_num <= mdy(4,30,2017) & !missing(event_date_num))

* Wave 2021: June 2018 – April 2020
gen D_int_2021 = (event_date_num >= mdy(6,1,2018) & event_date_num <= mdy(4,30,2020) & !missing(event_date_num))

* Wave 2024: June 2021 – April 2023
gen D_int_2024 = (event_date_num >= mdy(6,1,2021) & event_date_num <= mdy(4,30,2023) & !missing(event_date_num))

* Check: how many events per wave?
di as text "Events per wave interval (MMI>=VI):"
foreach wave in 2008 2011 2014 2018 2021 2024 {
    count if D_int_`wave' == 1
    di as text "  Wave `wave': " r(N) " events"
}

* ── Step 5: Collapse to village × wave level ─────────────────────────────────
* Max: 1 if any event in interval for that village
collapse (max) D_int_*, by(id_parent_2003)
di as text "Villages in event file (after collapse): " _N

* ── Step 6: Reshape to long (village × wave) ─────────────────────────────────
reshape long D_int_, i(id_parent_2003) j(year_podes)
rename D_int_ D_interval
replace D_interval = 0 if missing(D_interval)
label var D_interval "=1 if any event MMI>=VI in inter-PODES interval (non-absorbing)"

* Add wave 2005: D_interval = 0 for all villages (first wave, no prior interval)
* These are already not in the data from reshape, so expand manually
preserve
    keep if year_podes == 2008  // one representative wave for structure
    replace year_podes = 2005
    replace D_interval = 0
    tempfile wave2005
    save `wave2005'
restore
append using `wave2005'

sort id_parent_2003 year_podes
di as text "D_interval distribution:"
tab year_podes D_interval, missing

* ── Step 7: Save temp D_interval file ────────────────────────────────────────
save "3. temp/D_interval_nb2005_temp.dta", replace
di as text "Saved: 3. temp/D_interval_nb2005_temp.dta"

* ── Step 8: Load main nb2005 panel ──────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

* ── Step 9: Merge D_interval ─────────────────────────────────────────────────
merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta"
count if _merge == 1   // panel only — should be low (villages not in event file)
count if _merge == 2   // event only — should be 0
count if _merge == 3   // matched
di as text "  _merge==1 (panel only): " r(N)
drop if _merge == 2
drop _merge

* Villages not in event file → D_interval = 0 (never had any MMI>=VI event)
replace D_interval = 0 if missing(D_interval)
label var D_interval "=1 if any event MMI>=VI in inter-PODES interval (non-absorbing)"

di as text "D_interval distribution (in-sample panel):"
tab year_podes D_interval, missing

di as text "Ever-exposed villages (D_interval==1 at any wave):"
bysort village_code: egen _ever_dint = max(D_interval)
count if _ever_dint == 1 & year_podes == 2005
drop _ever_dint

* ── Step 10: Panel setup and wave_num ───────────────────────────────────────
xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n
label var wave_num "Survey wave ordinal (1=earliest)"

* ── Step 11: Controls ────────────────────────────────────────────────────────
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ── Step 12: TWFE benchmark with D_interval ──────────────────────────────────
di as text ""
di as text "TWFE benchmark (D_interval):"
reghdfe conflict_any D_interval $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)
di as text "TWFE D_interval: b=" %7.4f _b[D_interval] "  SE=" %7.4f _se[D_interval] "  N=" e(N)

* ── Step 13: dCdH main (no controls) ────────────────────────────────────────
* NOTE: controls omitted because L_* controls are all missing at wave 2005
* (first nb2005 wave has no prior wave for lagging). D_interval = 0 for all
* villages at wave 2005 by construction, so Effect_1 requires wave 2005 as the
* baseline. Missing controls at baseline make the first-step regression
* infeasible → rc=693 when controls are included. TWFE with controls (-0.013***)
* provides the controls-adjusted estimate; dCdH without controls provides the
* heterogeneity-robust ATT for switchers. Both are reported in the paper.
di as text ""
di as text "dCdH nb2005 D_interval (main spec, no controls — see note above):"
capture did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
    effects(3) placebo(2)                                                    ///
    cluster(village_code)                                                    ///
    graph_off
if !_rc {
    mat dcdh_b = e(b)
    mat dcdh_V = e(V)
    di as text "  Effect_1 = " %8.4f dcdh_b[1,1] "  SE = " %8.4f sqrt(dcdh_V[1,1])
    di as text "  Effect_2 = " %8.4f dcdh_b[1,2] "  SE = " %8.4f sqrt(dcdh_V[2,2])
    di as text "  Effect_3 = " %8.4f dcdh_b[1,3] "  SE = " %8.4f sqrt(dcdh_V[3,3])
    di as text "  Placebo_1 = " %8.4f dcdh_b[1,4] "  SE = " %8.4f sqrt(dcdh_V[4,4])
    di as text "  Placebo_2 = " %8.4f dcdh_b[1,5] "  SE = " %8.4f sqrt(dcdh_V[5,5])
    capture di as text "  N_switchers_effect_1 = " e(N_switchers_effect_1)
    capture di as text "  Placebo joint p-value = " %6.4f e(p_jointplacebo)
    capture di as text "  Effects joint p-value = " %6.4f e(p_jointeffects)
    ereturn list
}
else di as text "  dCdH FAILED (rc=" _rc ")"

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
