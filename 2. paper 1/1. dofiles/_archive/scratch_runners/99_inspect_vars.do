********************************************************************************
* 99_inspect_vars.do
* Variable inspection for robustness planning
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/99_inspect_vars.log", replace text

di as text "=== nb2005 VARIABLE STRUCTURE ==="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
di "Obs: " _N "  Vars: " c(k)

* Key vars existence checks
foreach v in L_D_mmi5 L_D_mmi6 L_D_mmi7 L1_D_mmi5 L1_D_mmi6 L1_D_mmi7 ///
             L_mmi_mean L1_mmi_mean L_D_pga_mmi6 L_pga_mean ///
             L1_D_pga_mmi6 L1_pga_mean ///
             in_sample krb_medium_high min_no_krb ///
             conflict_any conflict_intergroup ///
             village_code prov_id region_id kec_id desa_id ///
             prov_id_2003 region_id_2003 kec_id_2003 desa_id_2003 {
    capture confirm variable `v'
    if _rc == 0 di as text "  EXISTS: `v'"
    else di as text "  MISSING: `v'"
}

di ""
di "=== ID structure examples ==="
list village_code prov_id region_id kec_id desa_id in 1/3, noobs

di ""
di "=== Checking: can we derive kabupaten from village_code? ==="
di "village_code type: " "`:type village_code'"
tostring village_code, gen(vc_str) format(%12.0f)
gen kab_code = substr(vc_str, 1, 4)
tab kab_code if in_sample == 1, missing
drop vc_str kab_code

di ""
di "=== MMI/PGA summary (in_sample) ==="
sum L_D_mmi5 L_D_mmi6 L_D_mmi7 L_D_pga_mmi6 if in_sample == 1

di ""
di "=== Conflict outcomes ==="
sum conflict_any conflict_intergroup conflict_warga if in_sample == 1

di ""
di "=== in_sample and krb flags ==="
sum in_sample krb_medium_high min_no_krb, detail

di ""
di "=== region_id: is it kabupaten? ==="
di "Unique region_id values: " `: word count `=r(N)''
codebook region_id

di ""
di "=== Package check ==="
capture which bacondecomp
if _rc == 0 di "bacondecomp: INSTALLED"
else di "bacondecomp: NOT INSTALLED"
capture which honestdid
if _rc == 0 di "honestdid: INSTALLED"
else di "honestdid: NOT INSTALLED"
capture which acreg
if _rc == 0 di "acreg: INSTALLED"
else di "acreg: NOT INSTALLED"
capture which did_multiplegt_dyn
if _rc == 0 di "did_multiplegt_dyn: INSTALLED"
else di "did_multiplegt_dyn: NOT INSTALLED"

di ""
di "=== Check for centroid/coordinate data ==="
ls "../0. dataset/gis/gempa bumi/", w
ls "3. temp/", w

di ""
di "=== b2003: check for ACLED and coords ==="
use "4. cleandata/podes_mmi_b2003.dta", clear
foreach v in acled_conflict acled_any lat_vil lon_vil latitude longitude ///
             centroid_lat centroid_lon {
    capture confirm variable `v'
    if _rc == 0 di "  EXISTS: `v'"
    else di "  MISSING: `v'"
}
ds *acled*

log close
