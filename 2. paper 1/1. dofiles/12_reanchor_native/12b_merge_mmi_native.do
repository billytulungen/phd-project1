********************************************************************************
* 12b_merge_mmi_native.do
* Year-generic: merge native MMI + KRB directly onto the anchor-year PODES panel.
*
* Usage: do "1. dofiles/12_reanchor_native/12b_merge_mmi_native.do" 2008
*
* Because the panel unit IS id_parent_<ANCHOR>, the MMI and KRB CSVs (already
* keyed on that id) merge directly: 1:1 on the id for KRB, m:1 on id x year for
* the MMI lags. No roll-up to id_parent_2003 and no majority rule.
*
* Input:  4. cleandata/podes_panel_p<ANCHOR>_harmonized.dta   (from 12a)
*         3. temp/mmi_annual_raster_native_b<ANCHOR>.csv
*         4. cleandata/krb_flag_native_b<ANCHOR>.csv
* Output: 4. cleandata/podes_mmi_p<ANCHOR>_b<ANCHOR>.dta
********************************************************************************
version 19
clear all                        // must precede `unicode encoding set`: with data
unicode encoding set "utf-8"     // still in memory that command fails with r(4)
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
args ANCHOR
if !inlist("`ANCHOR'", "2003", "2005", "2008", "2011") {
    di as error "12b_merge_mmi_native.do requires an anchor year (2003/2005/2008/2011)"
    exit 198
}

log using "2. log/12b_merge_mmi_p`ANCHOR'.log", replace text

local KEY "id_parent_`ANCHOR'"
* Wave labels follow the pre-aggregate: the first wave is 2003, its FIELD year
* is 2002. The zero-fill floor below is set from the field year, not the label.
local FIRSTWAVE = `ANCHOR'
local FIRSTFIELD = cond(`ANCHOR' == 2003, 2002, `ANCHOR')

di _dup(74) "="
di "12b_merge_mmi_native.do  ANCHOR = `ANCHOR'  START  $S_DATE  $S_TIME"
di "Direct native MMI + KRB merge onto the `KEY' panel"
di _dup(74) "="

* Zero-fill window. Lags reach three years before the first wave, so the floor
* moves with the anchor instead of sitting at a hardcoded 2000: for the 2003
* anchor the first wave is 2002 and its L3 lookup year is 1999.
local WINDOW_MIN = `FIRSTFIELD' - 3
local WINDOW_MAX = 2024
di "  zero-fill window: `WINDOW_MIN'-`WINDOW_MAX'"

* ── Step 1: KRB in_sample at the anchor id (direct, no majority rule) ──────────
import delimited "4. cleandata/krb_flag_native_b`ANCHOR'.csv", clear ///
    stringcols(1) varnames(1)
destring krb_kelas_num krb_area_frac no_krb_cover in_sample, replace force
keep `KEY' in_sample no_krb_cover
replace `KEY' = string(real(`KEY'), "%010.0f") if !mi(real(`KEY'))
rename no_krb_cover min_no_krb
duplicates drop `KEY', force
qui count
di "  Native KRB entries (`KEY'): " r(N)
tempfile krbA
save `krbA'

* ── Step 2: native MMI annual panel at anchor id x year ────────────────────────
import delimited "3. temp/mmi_annual_raster_native_b`ANCHOR'.csv", clear ///
    stringcols(1) varnames(1)
capture rename d_mmi5 D_mmi5
capture rename d_mmi6 D_mmi6
capture rename d_mmi7 D_mmi7
destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
replace `KEY' = string(real(`KEY'), "%010.0f") if !mi(real(`KEY'))
duplicates drop `KEY' year, force
qui count
di "  Native MMI rows (`KEY' x year): " r(N)
tempfile mmiA
save `mmiA'

* ── Step 3: load the anchor panel ──────────────────────────────────────────────
use "4. cleandata/podes_panel_p`ANCHOR'_harmonized.dta", clear
di "  p`ANCHOR' panel obs: " _N
capture confirm variable field_year
if _rc != 0 {
    gen int field_year = year_podes
}

* ── Step 4: merge KRB in_sample (direct on the anchor id) ──────────────────────
merge m:1 `KEY' using `krbA', keep(1 3) keepusing(in_sample min_no_krb) gen(_mkrb)
qui count if _mkrb == 1
di "  KRB unmatched obs: " r(N) "  (village-waves with no native KRB record)"
* The KRB CSV carries exactly one row per polygon in the anchor map, so failing to
* match it means the village has NO boundary geometry at all. Such a village can
* never appear in the MMI CSV either, so its exposure is not "no earthquake" but
* "unmeasurable" — and Step 5 would otherwise zero-fill it into a silent
* never-treated control. Keep the distinction as a variable instead of losing it.
gen byte has_geometry = (_mkrb == 3)
label var has_geometry "=1 village has an anchor-year polygon (exposure is measurable)"
drop _mkrb
label var in_sample ///
    "=1 KRB Medium/High at native `ANCHOR' boundaries (PVMBG 2010; DIRECT `KEY')"

* ── Step 5: reconstruct native MMI lags L1/L2/L3 ───────────────────────────────
foreach lag in 1 2 3 {
    gen int _lyr = field_year - `lag'
    rename _lyr year
    merge m:1 `KEY' year using `mmiA', ///
        keep(1 3) keepusing(mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi) gen(_ml`lag')
    rename mmi_mean          L`lag'_mmi_mean
    rename D_mmi5            L`lag'_D_mmi5
    rename D_mmi6            L`lag'_D_mmi6
    rename D_mmi7            L`lag'_D_mmi7
    rename n_events_with_mmi L`lag'_n_events

    * Provenance: did this village-wave actually carry a ShakeMap record for the
    * lag year, or is its exposure an imputed zero? Roughly a third of rows are
    * zero-filled, and nothing else in the panel distinguishes the two.
    gen byte L`lag'_has_mmi_record = (_ml`lag' == 3)
    label var L`lag'_has_mmi_record ///
        "=1 a ShakeMap record exists for (village, field_year-`lag'); 0 = zero-filled"

    * In coverage but no earthquake that year -> MMI = 0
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

* ── Step 6: interval exposure (windowed) ───────────────────────────────────────
* Window bounds come from FIELD years, not wave labels. With labels, the 2005
* wave's interval would be (2003, 2004] and would miss every calendar-2003 event,
* even though those fall between the August-2002 enumeration and May 2005.
* FIXED 2026-08-15, mirroring 12_reanchor2005/12b_merge_mmi_p2005.do. The
* calendar-year lower bound `_eq_year > _prev_fy` discards the months between the
* previous wave's enumeration and 31 December, which genuinely belong to the
* interval. On the 2005 anchor that cost wave 2021 85.7% of its true exposure,
* including Palu and Lombok. The interval is now built from the May-aligned
* 12-month bins produced by 06_build_exposure_windowed_native.py (w0..w3, each
* (E-k-1, E-k] on the wave's own enumeration date), taking the union of w1..w_k.
* w0 is the conflict recall year and stays excluded, preserving the intent of the
* upper bound. The defective build is retained as *_calyear for audit.
bysort `KEY' (year_podes): gen int _prev_fy = field_year[_n-1]

* ---- 6a. LEGACY calendar-year interval — DEFECTIVE, kept for audit only ------
preserve
    keep `KEY' year_podes field_year _prev_fy
    keep if !missing(_prev_fy)
    rename field_year _wave_year
    expand 7
    bysort `KEY' _wave_year: gen int _offset = _n
    gen int _eq_year = _wave_year - _offset
    keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
    rename _eq_year year
    merge m:1 `KEY' year using `mmiA', ///
        keep(1 3) keepusing(D_mmi6 D_mmi7) nogen
    replace D_mmi6 = 0 if missing(D_mmi6)
    replace D_mmi7 = 0 if missing(D_mmi7)
    drop _wave_year
    collapse (max) D_exposure_interval_calyear  = D_mmi6 ///
                   D_exposure_interval7_calyear = D_mmi7, ///
        by(`KEY' year_podes)
    tempfile intervalCal
    save `intervalCal'
restore
merge m:1 `KEY' year_podes using `intervalCal', keep(1 3) nogen
drop _prev_fy

* ---- 6b. PRIMARY: May-aligned interval, union of w1..w_k ---------------------
* The gap to the previous wave is read from the data rather than hard-coded,
* because the first gap differs by anchor (the 2003 wave is enumerated in Aug
* 2002, not May). k = round(gap) - 1 bins, capped at the 3 lag bins available.
preserve
    import delimited "3. temp/exposure_windowed_p`ANCHOR'.csv", ///
        clear varnames(1) stringcols(1)
    capture confirm variable `KEY'
    if _rc rename id_parent_2003 `KEY'
    destring year_podes mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3, ///
        replace force
    tempfile winA
    save `winA'
restore
preserve
    keep `KEY' year_podes field_year
    bysort `KEY' (year_podes): gen int _gap = field_year - field_year[_n-1]
    merge 1:1 `KEY' year_podes using `winA', keep(1 3) nogen
    * bins to union: gap of 3 years -> w1,w2 ; gap of 4 -> w1,w2,w3
    gen byte D_exposure_interval = .
    replace  D_exposure_interval = max(d6_w1, d6_w2)             if _gap <= 3
    replace  D_exposure_interval = max(d6_w1, d6_w2, d6_w3)      if _gap >= 4
    * MMI>=VII from the continuous bins. The comparison MUST be guarded against
    * missing: this merge keeps master-only rows (villages absent from the
    * windowed file), whose mmi_w* are missing, and in Stata `. >= 7` is TRUE.
    * Without the guard those villages are flagged MMI>=VII while their MMI>=VI
    * flag is 0 -- 31,723 such cells on the 2011 anchor before this was caught.
    gen double _mx7 = max(mmi_w1, mmi_w2)
    replace    _mx7 = max(mmi_w1, mmi_w2, mmi_w3) if _gap >= 4
    gen byte D_exposure_interval7 = (_mx7 >= 7) if !missing(_mx7)
    drop _mx7
    gen byte   n_exposed_years = cond(_gap >= 4, d6_w1 + d6_w2 + d6_w3, ///
                                                 d6_w1 + d6_w2)
    gen byte   window_length   = cond(_gap >= 4, 3, 2)
    gen double D_exposure_rate = n_exposed_years / window_length
    * companion including w0 (overlaps the recall year; not for causal specs)
    gen byte D_exposure_interval_full = .
    replace  D_exposure_interval_full = max(d6_w0, d6_w1, d6_w2)        if _gap <= 3
    replace  D_exposure_interval_full = max(d6_w0, d6_w1, d6_w2, d6_w3) if _gap >= 4
    * first panel wave has no preceding interval: undefined, not zero
    foreach v in D_exposure_interval D_exposure_interval7 n_exposed_years ///
                 window_length D_exposure_rate D_exposure_interval_full {
        replace `v' = . if missing(_gap)
    }
    keep `KEY' year_podes D_exposure_interval D_exposure_interval7 ///
         n_exposed_years window_length D_exposure_rate D_exposure_interval_full
    tempfile intervalA
    save `intervalA'
restore
merge m:1 `KEY' year_podes using `intervalA', keep(1 3) nogen
bysort `KEY' (year_podes): gen byte _isfirst = (_n == 1)
foreach v of varlist D_exposure_interval D_exposure_interval7 ///
                     n_exposed_years D_exposure_rate D_exposure_interval_full ///
                     D_exposure_interval_calyear D_exposure_interval7_calyear {
    replace `v' = 0 if missing(`v') & _isfirst == 0
}
drop _isfirst

label var D_exposure_interval          "Def1 FIXED: any MMI>=VI in (prev enum, this enum], excl. recall year (union w1..wk)"
label var D_exposure_interval7         "Def1 FIXED: any MMI>=VII in same interval"
label var D_exposure_interval_full     "Companion: interval INCLUDING w0 (overlaps recall year; not for causal specs)"
label var D_exposure_interval_calyear  "DEFECTIVE calendar-year build: drops the previous wave's post-enumeration months; audit only"
label var D_exposure_interval7_calyear "DEFECTIVE calendar-year build (MMI>=VII); audit only"

* ── Step 7: primary aliases ────────────────────────────────────────────────────
gen double L_mmi_mean = L1_mmi_mean
gen byte   L_D_mmi6   = L1_D_mmi6
label var L1_mmi_mean "MMI lag 1 (native `ANCHOR' bdry): max in (field_year-1)"
label var L1_D_mmi6   "Dummy lag 1 (native `ANCHOR' bdry): =1 if MMI>=VI in (field_year-1)"
label var L_mmi_mean  "Primary: max MMI in (field_year-1) at native `ANCHOR' bdry [=L1]"
label var L_D_mmi6    "Primary dummy: =1 if MMI>=VI in (field_year-1) at native `ANCHOR' bdry [=L1]"

* ── Step 8: coverage checks ────────────────────────────────────────────────────
di ""
di "=== COVERAGE CHECKS (native `ANCHOR' exposure on the `ANCHOR'-parent panel) ==="
qui count
local N = r(N)
qui count if mi(in_sample)
di "  in_sample missing: " r(N) " / `N' (" %5.2f 100*r(N)/`N' "%)"
qui count if in_sample == 1
di "  in_sample==1: " r(N)
qui count if in_sample == 0
di "  in_sample==0: " r(N)
preserve
    keep if year_podes == `FIRSTWAVE'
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

* ── Step 9: save ───────────────────────────────────────────────────────────────
assert anchor_year == `ANCHOR'
compress
save "4. cleandata/podes_mmi_p`ANCHOR'_b`ANCHOR'.dta", replace
di ""
di "Saved: 4. cleandata/podes_mmi_p`ANCHOR'_b`ANCHOR'.dta  (N=" _N "  k=" c(k) ")"
di "12b_merge_mmi_native.do  ANCHOR = `ANCHOR'  DONE  $S_TIME"
log close
