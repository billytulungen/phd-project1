********************************************************************************
* M1_dropin_2005_inputs.do
* FULL MIGRATION to native 2005 baseline: replace the canonical analysis inputs
* with native-2005 versions carrying the LEGACY key names (id_parent_2003 etc.),
* so the entire verified nb2005 battery + table/figure generators run UNCHANGED
* and emit native-2005 numbers. Originals are backed up to *_B2003BAK.
*
* "id_parent_2003" is henceforth a legacy variable name for the stable harmonized
* (2005) boundary; the paper text is relabeled to 2005 in M5.
*
* Backs up + overwrites:
*   4. cleandata/podes_mmi_native_b2005.dta
*   3. temp/exposure_windowed_nb2005.csv
*   3. temp/firstexp_windowed_nb2005.dta
*   3. temp/mech_fresh_nb2005.csv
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
log using "2. log/M1_dropin_2005_inputs.log", replace text

di as text "==== M1: build drop-in native-2005 inputs (legacy key names) ===="

* ── Step 0: backups done externally (Bash cp) to *_B2003BAK before this run ─────
foreach bak in "4. cleandata/podes_mmi_native_b2005_B2003BAK.dta" ///
               "3. temp/exposure_windowed_nb2005_B2003BAK.csv" ///
               "3. temp/firstexp_windowed_nb2005_B2003BAK.dta" ///
               "3. temp/mech_fresh_nb2005_B2003BAK.csv" {
    confirm file "`bak'"
}
di as text "  all 4 backups confirmed present"

* ── Step 1: drop-in analysis panel ─────────────────────────────────────────────
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
* rename 2005-suffixed keys to legacy 2003 names
rename id_parent_2005 id_parent_2003
rename prov_id_2005   prov_id_2003
rename region_id_2005 region_id_2003
rename kec_id_2005    kec_id_2003
rename desa_id_2005   desa_id_2003
* add vars the canonical panel carries that some do-files reference
capture confirm variable krb_medium_high
if _rc gen byte krb_medium_high = in_sample
* PGA robustness vars are not built at 2005; create as missing so the PGA do-file
* runs without a syntax error (its output is regenerated natively in M3).
foreach v in L1_pga_mean L1_pga_mmi_wald L1_D_pga_mmi6 ///
             L2_pga_mean L2_pga_mmi_wald L2_D_pga_mmi6 ///
             L3_pga_mean L3_pga_mmi_wald L3_D_pga_mmi6 ///
             L_pga_mean  L_pga_mmi_wald  L_D_pga_mmi6 {
    capture confirm variable `v'
    if _rc gen double `v' = .
}
label var id_parent_2003 "Stable harmonized (native 2005) village boundary [legacy name]"
compress
save "4. cleandata/podes_mmi_native_b2005.dta", replace
* Village count is COMPUTED, not asserted. This line used to print the literal
* 61828 regardless of the data; after the 2026-07-17 data-layer fix the panel holds
* 61,826 (two villages have genuinely missing pop at 2008) and the log still
* dutifully reported 61828. A hardcoded "verification" number is worse than none.
quietly levelsof village_code, local(_vc)
di as text "  drop-in panel saved: N=" _N "  villages=" `: word count `_vc''

* ── Step 2: drop-in windowed exposure CSV ──────────────────────────────────────
import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
rename id_parent_2005 id_parent_2003
export delimited "3. temp/exposure_windowed_nb2005.csv", replace
di as text "  drop-in exposure_windowed_nb2005.csv saved"

* ── Step 3: drop-in first-exposure cohort ──────────────────────────────────────
use "3. temp/firstexp_windowed_p2005.dta", clear
rename id_parent_2005 id_parent_2003
save "3. temp/firstexp_windowed_nb2005.dta", replace
di as text "  drop-in firstexp_windowed_nb2005.dta saved"

* ── Step 4: drop-in mechanism panel CSV ────────────────────────────────────────
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
rename id_parent_2005 id_parent_2003
export delimited "3. temp/mech_fresh_nb2005.csv", replace
di as text "  drop-in mech_fresh_nb2005.csv saved"

di as text "==== M1 DONE $S_DATE $S_TIME ===="
log close
