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
log using "2. log/07b_merge_nb2005.log", replace text

di _dup(70) "="
di "07b_merge_nb2005.do  START  $S_DATE  $S_TIME"
di "Merge MMI/KRB into PODES panel — nb2005 native boundaries"
di _dup(70) "="

* Fable audit note (2026-07-21): this step is Tier A (raw -> clean) and is
* guarded below to skip if the output already exists. In current practice
* the output is regenerated anyway by master step [B0.0] (M1_dropin_2005_inputs.do,
* which runs by default since run_prep=1), which overwrites
* podes_mmi_native_b2005.dta with a drop-in copy of the canonical
* id_parent_2005 panel (podes_mmi_p2005_b2005.dta), not with this step's own
* 04_mmi_merge_native.do output. Verified 2026-07-21: 04_mmi_merge_native.do
* reproduces N=436,198 (its own, older aggregation-to-id_parent_2003 method);
* M1_dropin_2005_inputs.do reproduces the live N=432,782. If this step ever
* becomes load-bearing again (e.g. run_tierA=1 on a machine with no prior
* output), confirm which N the paper should use before trusting it silently.
* [Re-verified 2026-07-25] A full from-raw re-run confirmed this: the live chain
* clean_podes_0024 -> 12a_collapse -> 12b_merge -> M1_dropin reproduces the live
* N=432,782 BYTE-IDENTICAL; this step's 04_mmi_merge_native path (now carrying a
* warning banner) reproduces the stale N=436,198.

foreach dep in "3. temp/mmi_annual_raster_native_b2005.csv" ///
               "4. cleandata/krb_flag_native_b2005.csv"      ///
               "4. cleandata/podes_panel_b2005_harmonized.dta" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc == 0 {
    di "  podes_mmi_native_b2005.dta already exists — skipping."
}
else {
    di "  Running 04_mmi_merge_native.do nb2005..."
    do "1. dofiles/auxiliary/04_mmi_merge_native.do" "nb2005"
    confirm file "4. cleandata/podes_mmi_native_b2005.dta"
}

di ""
di "07b_merge_nb2005.do  DONE  $S_TIME"

* capture: nested 04_mmi_merge_native.do manages its own (unnamed) log and
* closes this one, so a plain `log close` here would raise r(606).
capture log close
