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
log using "2. log/06c_krb_join_nb2005.log", replace text

di _dup(70) "="
di "06c_krb_join_nb2005.do  START  $S_DATE  $S_TIME"
di "Spatial join: KRB raster x nb2005 native village polygons"
di _dup(70) "="

foreach dep in "3. temp/peta_desa_2005.gpkg" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

* PATH FIX 2026-08-06. Both the guard and the confirm below used to point at
* "3. temp/krb_flag_native_b2005.csv", but 04b_krb_spatial_join_native.py:207
* writes to "4. cleandata/krb_flag_native_b{yr}.csv" and never writes to 3. temp.
* No copy step exists anywhere in the live corpus. The guard therefore never
* matched, so this step re-ran the ~3-minute Python join on every pass and then
* died r(601) on the confirm, tagging A.6b FAILED in the master summary even
* though the join had in fact succeeded. Downstream was unaffected: 07b:30 and
* 12b:32 both read the 4. cleandata path that Python actually writes.
capture confirm file "4. cleandata/krb_flag_native_b2005.csv"
if _rc == 0 {
    di "  krb_flag_native_b2005.csv already exists — skipping."
}
else {
    di "  Running 04b_krb_spatial_join_native.py 2005 (~3 min)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04b_krb_spatial_join_native.py' '2005'"
    confirm file "4. cleandata/krb_flag_native_b2005.csv"
}

di ""
di "06c_krb_join_nb2005.do  DONE  $S_TIME"

log close
