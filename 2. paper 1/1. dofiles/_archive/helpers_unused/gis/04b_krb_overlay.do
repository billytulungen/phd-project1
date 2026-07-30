********************************************************************************
* DEPRECATED / ORPHAN -- DO NOT RUN (flagged 2026-07-24 pipeline audit)
* Not called by any master; only reachable from the orphaned
* 05_merge_panel_mmi_krb.do, which itself has no caller.
* BUG: sets in_sample via krb_kelas_num >= 2, wrongly INCLUDING KRB "Rendah"
* (Low). The LIVE path uses kelas_num >= 3 (Medium/High only):
*   b2003 : 06_krb_join_b2003.do -> 06b_krb_convert_b2003.do (KRB_MIN_KELAS=3)
*   nb2005: gis/04b_krb_spatial_join_native.py (kelas_num in [3,4])
* Kept for history only; to revive, port the sample rule to kelas_num>=3.
********************************************************************************
di as error "DEPRECATED orphan (04b_krb_overlay.do) -- KRB>=2 bug; see header."
error 9999

********************************************************************************
* 04b_krb_overlay.do
* Tujuan : Spatial overlay KRB (Kawasan Rawan Bencana Gempa Bumi) →
*          peta desa 2003 → flag seismic hazard zone per desa
*
* KRB classes (PVMBG):
*   kelas_num 1 = Sangat Rendah  (< V MMI)
*   kelas_num 2 = Rendah         (V–VI MMI)
*   kelas_num 3 = Menengah       (VII–VIII MMI)
*   kelas_num 4 = Tinggi         (> VIII MMI)
*
* Sample restriction (per CLAUDE.md):
*   Estimasi hanya pada kelas_num >= 2 (Rendah + Menengah + Tinggi)
*   Menghindari desa yang sama sekali berada di zona aman
*
* Pipeline:
*   (1) Shell → Python: 04b_krb_spatial_join.py
*       → spatial join KRB polygon → peta desa 2003
*       → assign kelas dominan (mode area-weighted) per desa
*       → output: 4. cleandata/krb_desa_raw.csv
*   (2) Stata: load CSV → clean → buat dummy → label → save DTA
*
* Input:
*   3. temp/peta_desa_2003.gpkg
*   0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/00. INDONESIA_kelas.gpkg
*
* Output:
*   4. cleandata/krb_desa.dta   ← id_parent_2003 × krb_kelas_num × dummy flags
*
* Referensi: CLAUDE.md – Sample restriction; KRB Map PVMBG 2010
********************************************************************************

version 19
clear all
unicode encoding set utf-8
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"

capture log close
log using "2. log/04b_krb_overlay.log", replace text

local py_script "1. dofiles/gis/04b_krb_spatial_join.py"
local raw_csv   "4. cleandata/krb_desa_raw.csv"
local out_dta   "4. cleandata/krb_desa.dta"

di as text _newline(2) "{hline 70}"
di as text "04b_krb_overlay.do  START  $S_DATE  $S_TIME"
di as text "{hline 70}"


********************************************************************************
* STEP 1 — Jalankan Python spatial join
********************************************************************************
di _newline as text "--- STEP 1: Python KRB Spatial Join ---"

local force_rerun 0    // ganti ke 1 untuk paksa re-run Python

capture confirm file "`raw_csv'"
if _rc != 0 | `force_rerun' == 1 {
    di as text "  Menjalankan Python: `py_script'"
    shell python3 "`py_script'"
    capture confirm file "`raw_csv'"
    if _rc != 0 {
        di as error "ERROR: Python tidak menghasilkan `raw_csv'"
        exit 198
    }
    di as text "  Python selesai."
}
else {
    di as text "  Raw CSV sudah ada — skip Python"
}


********************************************************************************
* STEP 2 — Load raw CSV
********************************************************************************
di _newline as text "--- STEP 2: Load raw CSV ---"

/*
Kolom yang diharapkan dari Python output:
  id_parent_2003  : string 10-digit
  krb_kelas_num   : int 1-4 (kelas dominan berdasarkan area terbesar)
  krb_kelas       : string label kelas
  krb_area_frac   : float, fraksi area desa yang di-cover KRB
  no_krb_cover    : int 0/1, =1 jika desa tidak ter-cover KRB polygon
  prov_kode       : string 2-digit
  kab_kode        : string 4-digit
*/

import delimited "`raw_csv'", clear varnames(1) stringcols(1 3 6 7) ///
    encoding("utf-8")

* Validasi kolom wajib
foreach v in id_parent_2003 krb_kelas_num {
    capture confirm variable `v'
    if _rc != 0 {
        di as error "ERROR: kolom '`v'' tidak ditemukan"
        exit 198
    }
}

* Normalise ID
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") ///
    if !missing(real(id_parent_2003))

count
di as text "  Rows loaded: " r(N)


********************************************************************************
* STEP 3 — Bersihkan dan label variabel KRB
********************************************************************************
di _newline as text "--- STEP 3: Bersihkan & label ---"

* kelas_num harus 1-4 atau missing
assert inlist(krb_kelas_num, 1, 2, 3, 4) | missing(krb_kelas_num)

* Isi 0 untuk desa tidak ter-cover (berada di luar semua polygon KRB)
* → interpretasi: kelas sangat rendah, tapi bedakan dari kelas_num=1
capture confirm variable no_krb_cover
if _rc != 0 gen byte no_krb_cover = missing(krb_kelas_num)
replace krb_kelas_num = 0 if no_krb_cover == 1

label var krb_kelas_num "KRB kelas: 0=tidak tercover, 1=sangat rendah, 2=rendah, 3=menengah, 4=tinggi"
label var no_krb_cover  "=1 jika desa di luar polygon KRB (tidak ter-cover peta PVMBG)"

capture confirm variable krb_area_frac
if _rc == 0 label var krb_area_frac "Fraksi area desa yang ter-cover KRB polygon"

* Label value
label define krb_lbl 0 "Tidak tercover" 1 "Sangat Rendah" ///
                     2 "Rendah" 3 "Menengah" 4 "Tinggi"
label values krb_kelas_num krb_lbl


********************************************************************************
* STEP 4 — Buat dummy flags
********************************************************************************
di _newline as text "--- STEP 4: Dummy flags ---"

* D_krb_rendah    = kelas >= 2 (Rendah + Menengah + Tinggi)
* D_krb_medium    = kelas >= 3 (Menengah + Tinggi)
* D_krb_tinggi    = kelas == 4 (Tinggi saja)
* in_sample       = D_krb_rendah (sample restriction per CLAUDE.md)

gen byte D_krb_rendah = (krb_kelas_num >= 2) if !missing(krb_kelas_num)
gen byte D_krb_medium = (krb_kelas_num >= 3) if !missing(krb_kelas_num)
gen byte D_krb_tinggi = (krb_kelas_num == 4) if !missing(krb_kelas_num)

* Sample restriction utama
gen byte in_sample_krb = D_krb_rendah
replace  in_sample_krb = 0 if no_krb_cover == 1

label var D_krb_rendah  "=1 jika KRB Rendah/Menengah/Tinggi (kelas>=2)"
label var D_krb_medium  "=1 jika KRB Menengah atau Tinggi (kelas>=3)"
label var D_krb_tinggi  "=1 jika KRB Tinggi (kelas=4)"
label var in_sample_krb "=1 jika masuk sample estimasi (KRB kelas>=2, per CLAUDE.md)"


********************************************************************************
* STEP 5 — Diagnostik
********************************************************************************
di _newline as text "--- STEP 5: Diagnostik ---"

tab krb_kelas_num, missing
di _newline
tab D_krb_medium, missing
di as text _newline "  Distribusi sample restriction:"
tab in_sample_krb, missing

* Cross-tab per provinsi
di _newline as text "  KRB per provinsi (sample):"
gen str2 prov = substr(id_parent_2003, 1, 2)
table prov, statistic(sum in_sample_krb) statistic(count id_parent_2003)
drop prov

count if in_sample_krb == 1
di as text "  Total desa in sample (KRB >= Rendah): " r(N) " / " _N


********************************************************************************
* STEP 6 — Save
********************************************************************************
di _newline as text "--- STEP 6: Save ---"

compress
order id_parent_2003 krb_kelas_num krb_kelas D_krb_rendah D_krb_medium ///
      D_krb_tinggi in_sample_krb no_krb_cover

capture confirm variable krb_area_frac
if _rc == 0 order id_parent_2003 krb_kelas_num krb_kelas krb_area_frac ///
              D_krb_rendah D_krb_medium D_krb_tinggi in_sample_krb no_krb_cover

sort id_parent_2003
save "`out_dta'", replace

di as text "  Saved: `out_dta'"
di as text "  Obs  : " _N
di as text "  Vars : " c(k)

di _newline as text "{hline 70}"
di as text "04b_krb_overlay.do  DONE  $S_DATE  $S_TIME"
di as text "{hline 70}"

log close
