********************************************************************************
* 12b_merge_mmi_p2005.do
* Merge native-2005 MMI + KRB DIRECTLY onto the 2005-parent PODES panel.
*
* Unlike 04_mmi_merge_native.do (which rolls native-2005 exposure UP to
* id_parent_2003), here the panel unit IS id_parent_2005, so the MMI/KRB CSVs
* (already keyed id_parent_2005) merge directly, 1:1 on id_parent_2005 (KRB) and
* m:1 on id_parent_2005 x year (MMI lags). No aggregation / majority rule needed.
*
* Input:  4. cleandata/podes_panel_p2005_harmonized.dta   (from 12a)
*         3. temp/mmi_annual_raster_native_b2005.csv       (id_parent_2005 x year)
*         4. cleandata/krb_flag_native_b2005.csv           (id_parent_2005)
* Output: 4. cleandata/podes_mmi_p2005_b2005.dta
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
log using "2. log/12b_merge_mmi_p2005.log", replace text

di _dup(70) "="
di "12b_merge_mmi_p2005.do  START  $S_DATE  $S_TIME"
di "Direct native-2005 MMI + KRB merge onto id_parent_2005 panel"
di _dup(70) "="

local WINDOW_MIN = 2000
local WINDOW_MAX = 2024

* ── Step 1: KRB in_sample at id_parent_2005 (direct, no majority rule) ──────────
import delimited "4. cleandata/krb_flag_native_b2005.csv", clear ///
    stringcols(1) varnames(1)
destring krb_kelas_num krb_area_frac no_krb_cover in_sample, replace force
keep id_parent_2005 in_sample no_krb_cover
* normalise key
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename no_krb_cover min_no_krb
duplicates drop id_parent_2005, force
qui count
di "  Native KRB entries (id_parent_2005): " r(N)
tempfile krb2005
save `krb2005'

* ── Step 2: Native MMI annual panel at id_parent_2005 x year ────────────────────
import delimited "3. temp/mmi_annual_raster_native_b2005.csv", clear ///
    stringcols(1) varnames(1)
capture rename d_mmi5 D_mmi5
capture rename d_mmi6 D_mmi6
capture rename d_mmi7 D_mmi7
destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
duplicates drop id_parent_2005 year, force
qui count
di "  Native MMI rows (id_parent_2005 x year): " r(N)
tempfile mmi2005
save `mmi2005'

* ── Step 3: Load p2005 panel ────────────────────────────────────────────────────
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
di "  p2005 panel obs: " _N
* field_year already = year_podes; ensure present
capture confirm variable field_year
if _rc != 0 {
    gen int field_year = year_podes
}

* ── Step 4: Merge KRB in_sample (direct 1:1 on id_parent_2005) ───────────────────
merge m:1 id_parent_2005 using `krb2005', keep(1 3) keepusing(in_sample min_no_krb) gen(_mkrb)
qui count if _mkrb == 1
local n_krb_unmatched = r(N)
qui count if _mkrb == 1 & year_podes == 2005
di "  KRB unmatched obs: `n_krb_unmatched'  (village-waves with no native KRB record)"
* The KRB CSV carries exactly one row per polygon in peta_desa_2005, so failing to
* match it means the village has NO boundary geometry at all. Such a village can
* never appear in the MMI CSV either, so its exposure is not "no earthquake" but
* "unmeasurable" — and Step 5 below would otherwise zero-fill it into a silent
* never-treated control. Keep the distinction as a variable instead of losing it.
gen byte has_geometry = (_mkrb == 3)
label var has_geometry "=1 village has a peta_desa_2005 polygon (exposure is measurable)"
drop _mkrb
label var in_sample ///
    "=1 KRB Medium/High at native 2005 boundaries (PVMBG 2010; DIRECT id_parent_2005)"

* ── Step 5: Reconstruct native MMI lags L1/L2/L3 (direct at 2005) ────────────────
foreach lag in 1 2 3 {
    gen int _lyr = field_year - `lag'
    rename _lyr year
    merge m:1 id_parent_2005 year using `mmi2005', ///
        keep(1 3) keepusing(mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi) gen(_ml`lag')
    rename mmi_mean          L`lag'_mmi_mean
    rename D_mmi5            L`lag'_D_mmi5
    rename D_mmi6            L`lag'_D_mmi6
    rename D_mmi7            L`lag'_D_mmi7
    rename n_events_with_mmi L`lag'_n_events

    * Provenance: did this village-wave actually carry a ShakeMap record for the
    * lag year, or is its exposure an imputed zero? Roughly half of all rows are
    * zero-filled, and until now nothing in the panel distinguished the two, so no
    * robustness check could condition on measured-vs-imputed exposure.
    gen byte L`lag'_has_mmi_record = (_ml`lag' == 3)
    label var L`lag'_has_mmi_record ///
        "=1 a ShakeMap record exists for (village, field_year-`lag'); 0 = zero-filled"

    * In coverage but no earthquake that year → MMI = 0
    foreach v in L`lag'_mmi_mean L`lag'_D_mmi5 L`lag'_D_mmi6 L`lag'_D_mmi7 L`lag'_n_events {
        replace `v' = 0 if mi(`v') & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
    }
    drop year _ml`lag'
}

* A zero-filled row is only honest when the village HAS geometry (a real polygon
* that no ShakeMap footprint reached). A zero-filled row for a village with no
* polygon is a fabricated zero. Those villages also have in_sample missing, so
* they never enter the estimation sample; assert that rather than trust it.
qui count if has_geometry == 0 & in_sample == 1
di "  fabricated zeros inside the estimation sample (must be 0): " r(N)
assert !(has_geometry == 0 & in_sample == 1)

* ── Step 6: Interval exposure ──────────────────────────────────────────────────
*
* FIXED 2026-08-15. The interval used to be built with CALENDAR-YEAR arithmetic
* on a survey enumerated in MAY:
*
*     keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
*
* The lower bound discards the whole calendar year of the previous wave, and with
* it the seven months between that wave's May enumeration and 31 December, which
* genuinely belong to the interval. Measured cost (zz_verify_exposure_interval.do,
* 2026-08-12): 1,431 of 6,619 truly-exposed village-wave cells never flagged, zero
* in the other direction -- pure false negative, so every episodic estimate was
* attenuated toward zero. Wave 7 (2021) lost 85.7%: its interval
* (May 2018, May 2021] contains Palu (2018-09-28) and Lombok (2018-08-05), and
* 688 of the 731 in-sample villages those two shook at MMI>=VI were dropped.
*
* The UPPER bound was deliberate -- it keeps the earthquake window from
* overlapping the conflict recall year -- so the fix preserves that intent by
* building from the May-aligned 12-month bins the project already produces
* (12_reanchor2005/06_build_exposure_windowed_p2005.py, w0..w3, each
* (E-k-1, E-k] on the wave's own 1 May enumeration date) and taking the union of
* w1..w_k. w0 IS the recall year and stays excluded.
*
* The old variable is retained as *_calyear so the difference stays auditable.

bysort id_parent_2005 (year_podes): gen int _prev_fy = year_podes[_n-1]

* ---- 6a. LEGACY calendar-year interval — DEFECTIVE, kept for audit only ------
preserve
    keep id_parent_2005 year_podes _prev_fy
    keep if !missing(_prev_fy)
    rename year_podes _wave_year
    expand 7
    bysort id_parent_2005 _wave_year: gen int _offset = _n
    gen int _eq_year = _wave_year - _offset
    keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
    rename _eq_year year
    merge m:1 id_parent_2005 year using `mmi2005', ///
        keep(1 3) keepusing(D_mmi6 D_mmi7) nogen
    replace D_mmi6 = 0 if missing(D_mmi6)
    replace D_mmi7 = 0 if missing(D_mmi7)
    rename _wave_year year_podes
    collapse (max) D_exposure_interval_calyear  = D_mmi6 ///
                   D_exposure_interval7_calyear = D_mmi7, ///
        by(id_parent_2005 year_podes)
    tempfile interval_cal
    save `interval_cal'
restore
merge m:1 id_parent_2005 year_podes using `interval_cal', keep(1 3) nogen
foreach v of varlist D_exposure_interval_calyear D_exposure_interval7_calyear {
    replace `v' = 0 if missing(`v') & year_podes > 2005
}
drop _prev_fy

* ---- 6b. PRIMARY: May-aligned interval, union of w1..w_k ---------------------
* k = inter-wave gap in years - 1. Every gap is 3 years except 2014->2018 (4).
preserve
    * Read the p2005 file, NOT exposure_windowed_nb2005.csv. The nb2005 copy is
    * byte-equivalent (verified 2026-08-15: same 71,755 villages, 439,763 rows,
    * 100% key overlap; only the key COLUMN NAME differs) but it is written by
    * M1_dropin_2005_inputs.do, which is master step B0.0 -- i.e. AFTER this file
    * (A.10). Reading it here would consume a previous run's artifact. The p2005
    * file comes straight from 06_build_exposure_windowed_p2005.py (now A.9b) and
    * already carries id_parent_2005, so no rename is needed.
    import delimited "3. temp/exposure_windowed_p2005.csv", ///
        clear varnames(1) stringcols(1)
    destring year_podes mmi_w1 mmi_w2 mmi_w3 ///
             d6_w0 d6_w1 d6_w2 d6_w3, replace force

    gen byte D_exposure_interval = .
    replace  D_exposure_interval = max(d6_w1, d6_w2) ///
        if inlist(year_podes, 2008, 2011, 2014, 2021, 2024)
    replace  D_exposure_interval = max(d6_w1, d6_w2, d6_w3) ///
        if year_podes == 2018

    * MMI>=VII from the continuous bins: the file carries d7_w1 only
    gen byte D_exposure_interval7 = .
    replace  D_exposure_interval7 = (max(mmi_w1, mmi_w2) >= 7) ///
        if inlist(year_podes, 2008, 2011, 2014, 2021, 2024)
    replace  D_exposure_interval7 = (max(mmi_w1, mmi_w2, mmi_w3) >= 7) ///
        if year_podes == 2018

    * intensity: exposed w-bins out of the bins in the interval
    gen byte   n_exposed_years = .
    replace    n_exposed_years = d6_w1 + d6_w2 ///
        if inlist(year_podes, 2008, 2011, 2014, 2021, 2024)
    replace    n_exposed_years = d6_w1 + d6_w2 + d6_w3 if year_podes == 2018
    gen byte   window_length   = cond(year_podes == 2018, 3, 2)
    gen double D_exposure_rate = n_exposed_years / window_length

    * COMPANION including w0. This OVERLAPS the conflict recall year, so it is
    * NOT for causal specifications -- it exists so the cost of excluding w0
    * (mainly wave 3, whose Sept 2007 Bengkulu shocks sit in w0) is visible
    * rather than hidden.
    gen byte D_exposure_interval_full = .
    replace  D_exposure_interval_full = max(d6_w0, d6_w1, d6_w2) ///
        if inlist(year_podes, 2008, 2011, 2014, 2021, 2024)
    replace  D_exposure_interval_full = max(d6_w0, d6_w1, d6_w2, d6_w3) ///
        if year_podes == 2018

    * wave 2005 is the first panel wave: no preceding interval exists, so these
    * are UNDEFINED, not zero
    foreach v in D_exposure_interval D_exposure_interval7 n_exposed_years ///
                 window_length D_exposure_rate D_exposure_interval_full {
        replace `v' = . if year_podes == 2005
    }

    keep id_parent_2005 year_podes D_exposure_interval D_exposure_interval7 ///
         n_exposed_years window_length D_exposure_rate D_exposure_interval_full
    tempfile interval2005
    save `interval2005'
restore
merge m:1 id_parent_2005 year_podes using `interval2005', keep(1 3) nogen
* a village with no windowed record simply had no exposure; wave 2005 stays missing
foreach v of varlist D_exposure_interval D_exposure_interval7 ///
                     n_exposed_years D_exposure_rate D_exposure_interval_full {
    replace `v' = 0 if missing(`v') & year_podes > 2005
}
replace window_length = cond(year_podes == 2018, 3, 2) ///
    if missing(window_length) & year_podes > 2005

label var D_exposure_interval          "Def1 FIXED: any MMI>=VI in (prev enum, this enum], excl. recall year (union w1..wk)"
label var D_exposure_interval7         "Def1 FIXED: any MMI>=VII in same interval"
label var D_exposure_interval_full     "Companion: interval INCLUDING w0 (overlaps recall year; not for causal specs)"
label var D_exposure_interval_calyear  "DEFECTIVE calendar-year build: drops May-Dec of the previous wave; audit only"
label var D_exposure_interval7_calyear "DEFECTIVE calendar-year build (MMI>=VII); audit only"

* ── Step 7: Primary aliases ─────────────────────────────────────────────────────
gen double L_mmi_mean = L1_mmi_mean
gen byte   L_D_mmi6   = L1_D_mmi6
label var L1_mmi_mean "MMI lag 1 (native 2005 bdry): max in (field_year-1)"
label var L1_D_mmi6   "Dummy lag 1 (native 2005 bdry): =1 if MMI>=VI in (field_year-1)"
label var L_mmi_mean  "Primary: max MMI in (field_year-1) at native 2005 bdry [=L1]"
label var L_D_mmi6    "Primary dummy: =1 if MMI>=VI in (field_year-1) at native 2005 bdry [=L1]"

* ── Step 8: Coverage checks (plan requirement) ──────────────────────────────────
di ""
di "=== COVERAGE CHECKS (native 2005 exposure on 2005-parent panel) ==="
qui count
local N = r(N)
qui count if mi(in_sample)
di "  in_sample missing: " r(N) " / `N' (" %5.2f 100*r(N)/`N' "%)"
qui count if in_sample == 1
di "  in_sample==1: " r(N)
qui count if in_sample == 0
di "  in_sample==0: " r(N)
* villages (not obs) with missing exposure
preserve
    keep if year_podes == 2005
    qui count
    local nv = r(N)
    qui count if mi(in_sample)
    di "  villages with missing KRB in_sample: " r(N) " / `nv' (" %5.2f 100*r(N)/`nv' "%)"
    qui count if mi(L1_mmi_mean)
    di "  villages with missing L1 MMI (should be ~0): " r(N)
restore

di ""
di "  Boundary geometry and exposure provenance:"
qui count if has_geometry == 0
di "    village-waves with NO polygon (exposure unmeasurable): " r(N)
qui count if L1_has_mmi_record == 1
di "    L1 exposure from a real ShakeMap record: " r(N) " / `N' (" %5.2f 100*r(N)/`N' "%)"
qui count if L1_has_mmi_record == 0
di "    L1 exposure zero-filled (no footprint that year): " r(N)
qui count if L1_has_mmi_record == 1 & in_sample == 1
local nrec = r(N)
qui count if in_sample == 1
di "    within in_sample==1: " `nrec' " / " r(N) " (" %5.2f 100*`nrec'/r(N) "%) from a record"

di ""
di "  L1_D_mmi6 treated share (in_sample==1):"
qui count if L1_D_mmi6 == 1 & in_sample == 1
local nt = r(N)
qui count if in_sample == 1 & !mi(L1_D_mmi6)
local ni = r(N)
di "  treated=" `nt' " / in_sample=" `ni' " (" %5.2f 100*`nt'/`ni' "%)"

di ""
di "  D_exposure_interval (windowed) share (in_sample==1):"
qui count if D_exposure_interval == 1 & in_sample == 1
di "  windowed-exposed village-waves: " r(N)

* ── Step 8b: interval fix audit — FIXED vs the defective calendar-year build ────
* Printed here so the production log itself carries the evidence. Expected from
* the 2026-08-12 verification: wave 2021 rises 126 -> ~878, wave 2008 FALLS
* 1,149 -> ~499 (its Sept 2007 Bengkulu shocks sit in w0, the recall year, and
* the old rule wrongly included them), and no wave except 2008 loses cells.
di ""
di as text "  ==== D_exposure_interval: FIXED vs calendar-year (all rows) ===="
di as text "  wave    calyear=1     FIXED=1     new-only    lost"
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    qui count if year_podes == `w' & D_exposure_interval_calyear == 1
    local o = r(N)
    qui count if year_podes == `w' & D_exposure_interval == 1
    local n = r(N)
    qui count if year_podes == `w' & D_exposure_interval == 1 & ///
                 D_exposure_interval_calyear == 0
    local gain = r(N)
    qui count if year_podes == `w' & D_exposure_interval == 0 & ///
                 D_exposure_interval_calyear == 1
    local lost = r(N)
    di as text "  `w'" _col(12) %8.0f `o' _col(24) %8.0f `n' ///
       _col(38) %8.0f `gain' _col(50) %8.0f `lost'
}
qui count if missing(D_exposure_interval) & year_podes == 2005
di as text "  wave 2005 left missing (not zero), as required: " r(N)
bysort id_parent_2005: egen byte _ever_cal = max(D_exposure_interval_calyear)
bysort id_parent_2005: egen byte _ever_fix = max(D_exposure_interval)
qui count if _ever_cal == 1 & year_podes == 2005
local ec = r(N)
qui count if _ever_fix == 1 & year_podes == 2005
di as text "  ever-interval-exposed villages: calyear=" `ec' "  FIXED=" r(N)
drop _ever_cal _ever_fix

* ── Step 9: Save ────────────────────────────────────────────────────────────────
compress
save "4. cleandata/podes_mmi_p2005_b2005.dta", replace
di ""
di "Saved: 4. cleandata/podes_mmi_p2005_b2005.dta  (N=" _N "  k=" c(k) ")"
di "12b_merge_mmi_p2005.do  DONE  $S_TIME"
log close
