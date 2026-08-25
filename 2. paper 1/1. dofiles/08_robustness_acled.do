version 19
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
log using "2. log/08_robustness_acled.log", replace text

* ==============================================================================
* 08_robustness_acled.do
* Purpose : ACLED alternative conflict outcome — robustness check
*
* Baselines (share same ACLED data; differ in KRB in_sample definition):
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta
*
* Temporal coverage: ACLED 2015–2025; overlaps PODES 2018, 2021, 2024 only.
* Annual panel: one obs per id_parent_2003 × year (2015–2025).
* MMI treatment: annual (lagged 1/2/3 years via xtset) — same source as main [5].
*
* Output (per baseline):
*   5. output/tables/tab_acled_robustness_{tag}.tex
*   2. log/08_robustness_acled.log
* ==============================================================================

di as text _dup(60) "="
di as text "08_robustness_acled.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output/tables"

* ── Baseline definitions ──────────────────────────────────────────────────────
local b_tags  "nb2005 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"   // override from 00_master.do
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003, 8 waves"

* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

global ctrl_acled "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"


* ==============================================================================
* STEP 1: Load ACLED village-year panel
* ==============================================================================

di as text _newline "--- STEP 1: Load ACLED data ---"

import delimited "3. temp/acled_village_year.csv", clear stringcols(1) case(lower)
capture rename id2013 id2014_str
capture rename id2014 id2014_str
destring year, replace force
keep id2014_str year n_events n_riots n_violence n_battles ///
     conflict_acled conflict_riots conflict_violence
gen str10 id_raw_str = id2014_str
save "3. temp/_acled_spatjoined.dta", replace

di as text "ACLED loaded: " _N " obs"


* ==============================================================================
* STEP 2: Crosswalk 2014 codes → id_parent_2003
* ==============================================================================

di as text _newline "--- STEP 2: Crosswalk → id_parent_2003 ---"

use "3. temp/crosswalk_all_waves_to_2003.dta", clear
keep if year_podes == 2014
keep id_raw_str id_parent_2003
duplicates drop id_raw_str, force

merge 1:m id_raw_str using "3. temp/_acled_spatjoined.dta", keep(3) nogen

di as text "After crosswalk: " _N " obs"

collapse (max) conflict_acled conflict_riots conflict_violence ///
         (sum) n_events n_riots n_violence n_battles, by(id_parent_2003 year)

di as text "After aggregation: " _N " id_parent_2003 × year obs"
save "3. temp/_acled_crosswalked.dta", replace


* ==============================================================================
* BASELINE LOOP: Steps 3–7
* ==============================================================================

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    * ── STEP 3: Build annual panel from this baseline's KRB sample ────────────

    * Save 2014-wave controls
    use "`bfile'", clear
    keep if year_podes == 2014 & in_sample == 1
    keep id_parent_2003 village_code prov_id_2003 region_id_2003 kec_id_2003 ///
         pop L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap
    capture duplicates drop id_parent_2003, force
    save "3. temp/_podes_2014_ctrl_`tag'.dta", replace

    * KRB village roster (id_parent_2003 level, in_sample==1)
    use "`bfile'", clear
    keep if in_sample == 1
    keep id_parent_2003 village_code prov_id_2003 region_id_2003 kec_id_2003
    duplicates drop id_parent_2003, force

    merge 1:1 id_parent_2003 using "3. temp/_podes_2014_ctrl_`tag'.dta", ///
        keepusing(pop L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap) ///
        keep(1 3) nogen

    * Expand to annual 2015-2025
    gen byte _year_stub = 1
    expand 11
    bysort id_parent_2003: gen year = 2014 + _n
    drop _year_stub

    di as text "  Annual base panel: " _N " obs (" _N/11 " villages × 11 years)"

    * ── STEP 4: Merge ACLED outcome ───────────────────────────────────────────
    merge 1:1 id_parent_2003 year using "3. temp/_acled_crosswalked.dta", ///
        keep(1 3) keepusing(conflict_acled conflict_riots conflict_violence n_events)

    replace conflict_acled    = 0 if _merge == 1
    replace conflict_riots    = 0 if _merge == 1
    replace conflict_violence = 0 if _merge == 1
    replace n_events          = 0 if _merge == 1
    drop _merge

    di as text "  After ACLED merge: " _N " obs"

    * ── STEP 5: Merge annual MMI treatment ────────────────────────────────────
    * Use the id_parent_2003 annual MMI (same rasters across all baselines;
    * in_sample differs but treatment source is the same annual MMI file)
    capture confirm file "3. temp/_mmi_annual_temp.dta"
    if _rc == 0 {
        merge m:1 id_parent_2003 year using "3. temp/_mmi_annual_temp.dta", ///
            keep(1 3) keepusing(mmi_mean D_mmi6) nogen
    }
    else {
        di as text "  WARNING: _mmi_annual_temp.dta not found — MMI vars will be missing."
        di as text "  Run 04_mmi_merge.do first to generate this temp file."
        gen mmi_mean = .
        gen byte D_mmi6 = .
    }

    * Annual lags via xtset (ACLED panel is evenly spaced annually, so L. is valid here)
    * NOTE: W2_D = l2.D_mmi6 (2-calendar-year lag) differs from PODES treatment L3_D_mmi6
    *   (3-PODES-wave lag ≈ 6–9 calendar years). ACLED uses calendar lags; PODES uses
    *   survey-wave lags. The 2-year calendar lag mirrors natural disaster recovery windows.
    xtset village_code year

    gen byte W1_D  = l1.D_mmi6
    gen      W1_mmi = l1.mmi_mean
    gen byte W2_D  = l2.D_mmi6        // MAIN ACLED treatment: 2-year calendar lag
    gen      W2_mmi = l2.mmi_mean
    gen byte W3_D  = l3.D_mmi6
    gen      W3_mmi = l3.mmi_mean
    label var W1_D   "MMI>=VI in year t-1"
    label var W2_D   "MMI>=VI in year t-2 (main treatment; 2-yr calendar lag)"
    label var W3_D   "MMI>=VI in year t-3"
    label var W2_mmi "Mean MMI in year t-2"

    di as text "  Descriptive:"
    sum conflict_acled conflict_riots W1_D W2_D W3_D mmi_mean

    * ── STEP 6: TWFE regressions ──────────────────────────────────────────────
    di as text _newline "  TWFE regressions:"

    reghdfe conflict_acled W2_D, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled1_`tag'
    di as text "  (1) W2_D only: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D] "  N=" e(N)

    reghdfe conflict_acled W2_D $ctrl_acled, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled2_`tag'
    di as text "  (2) +controls: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D] "  N=" e(N)

    reghdfe conflict_acled W1_D W2_D W3_D $ctrl_acled, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled3_`tag'
    di as text "  (3) Distributed lag: W1=" %7.4f _b[W1_D] ///
               "  W2=" %7.4f _b[W2_D] "  W3=" %7.4f _b[W3_D]

    reghdfe conflict_riots W2_D $ctrl_acled, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled4_`tag'
    di as text "  (4) Riots only: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D]

    reghdfe conflict_violence W2_D $ctrl_acled, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled5_`tag'
    di as text "  (5) Violence only: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D]

    reghdfe conflict_acled W2_mmi $ctrl_acled, ///
        absorb(village_code year) vce(cluster village_code)
    est store m_acled6_`tag'
    di as text "  (6) Continuous MMI: b=" %7.4f _b[W2_mmi] "  SE=" %7.4f _se[W2_mmi]

    * ── STEP 7: Export table ──────────────────────────────────────────────────
    #delimit ;
    esttab m_acled1_`tag' m_acled2_`tag' m_acled3_`tag' ///
           m_acled4_`tag' m_acled5_`tag' m_acled6_`tag'
        using "5. output/tables/tab_acled_robustness_`tag'.tex", replace
        booktabs label
        b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)
        mtitles("Any" "Any+Ctrl" "Distr. Lag" "Riots" "Violence" "Cont. MMI")
        stats(N r2_within, fmt(%9.0fc %9.3f) labels("Observations" "Within R$^2$"))
        nonotes
        addnotes(
            "SE clustered at village. Village FE + year FE."
            "Sample: KRB Medium/High zones, 2015--2025. Baseline: `label_`tag''."
            "Treatment: max annual MMI $\geq$ VI, lagged 2 years (W2\_D)."
            "Controls: PODES 2014 wave (pop, road, electricity, schools, distance)."
            "* p$<$0.1, ** p$<$0.05, *** p$<$0.01") ;
    #delimit cr
    di as text "  Exported: tab_acled_robustness_`tag'.tex"

    * Macro dump
    est restore m_acled2_`tag'
    di as text "  ACLED_b`tag': b_W2=" string(_b[W2_D], "%6.4f") ///
               "  se=" string(_se[W2_D], "%6.4f") ///
               "  N=" string(e(N), "%9.0fc")

} // end baseline loop


di as text _newline _dup(60) "="
di as text "08_robustness_acled.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs: tab_acled_robustness_{nb2005,nb2011,b2003}.tex"

log close
