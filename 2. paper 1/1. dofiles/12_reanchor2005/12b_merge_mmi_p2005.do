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
cd "/Users/billytulungen/PhD Project/2. paper 1"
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

* ── Step 6: Interval exposure (windowed, native 2005) ───────────────────────────
bysort id_parent_2005 (year_podes): gen int _prev_fy = year_podes[_n-1]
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
    collapse (max)   D_exposure_interval  = D_mmi6 ///
                     D_exposure_interval7 = D_mmi7 ///
             (sum)   n_exposed_years      = D_mmi6 ///
             (count) window_length        = year, ///
        by(id_parent_2005 year_podes)
    gen double D_exposure_rate = n_exposed_years / window_length
    tempfile interval2005
    save `interval2005'
restore
merge m:1 id_parent_2005 year_podes using `interval2005', keep(1 3) nogen
foreach v of varlist D_exposure_interval D_exposure_interval7 ///
                     n_exposed_years window_length D_exposure_rate {
    replace `v' = 0 if missing(`v')
}
drop _prev_fy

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

* ── Step 9: Save ────────────────────────────────────────────────────────────────
compress
save "4. cleandata/podes_mmi_p2005_b2005.dta", replace
di ""
di "Saved: 4. cleandata/podes_mmi_p2005_b2005.dta  (N=" _N "  k=" c(k) ")"
di "12b_merge_mmi_p2005.do  DONE  $S_TIME"
log close
