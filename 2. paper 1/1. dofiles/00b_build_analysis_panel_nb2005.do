********************************************************************************
* 00b_build_analysis_panel_nb2005.do
* Bangun panel analisis siap-pakai dengan KONTROL BASELINE yang kebal bad control.
*
* LATAR (2026-07-28). $ctrl_base lama punya DUA cacat sekaligus:
*   (a) seluruhnya kovariat ter-lag, dan lag tidak ada di gelombang pertama, jadi
*       mensyaratkannya menghapus 53.544 obs (17,9% panel) dan menggelembungkan
*       estimasi dari -0.0112 ke -0.0186;
*   (b) empat dari tujuh kovariat itu DIGERAKKAN gempa (uji tahap-pertama:
*       n_schl_prm +0.115, rd_asph +0.032, police -0.013, any_hh_elec +0.005),
*       sehingga mengondisikan padanya menutup jalur rekonstruksi = bad control.
*
* SOLUSI: kontrol memakai nilai BASELINE dari PODES 2003 (dicacah Agustus 2002),
* yang pra-perlakuan menurut konstruksi. Kontaminasi tinggal 793 desa (8,7% dari
* 9.158 yang pernah terpapar) versus 4.681 (51,1%) bila baseline 2005 dipakai.
*
* Jembatan id: chain_crosswalk_to_2005.csv sudah memuat id_parent_2003 DAN
* id_parent_2005, jadi tidak perlu crosswalk mundur.
*
* CATATAN penyiaran: satu desa 2002 yang pecah menjadi beberapa induk 2005
* menyiarkan nilai baselinenya ke semua keturunan. Wajar (kondisi awal sama),
* tetapi harus ditulis di bagian Data.
*
* Input : 4. cleandata/podes_mmi_native_b2005.dta
*         4. cleandata/podes_panel_harmonized.dta   (punya gelombang 2002)
*         3. temp/chain_crosswalk_to_2005.csv
*         3. temp/firstexp_windowed_p2005.dta
*         3. temp/exposure_windowed_nb2005.csv
* Output: 4. cleandata/analysis_panel_nb2005.dta
********************************************************************************
version 19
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
* [2026-09-13] Nama log dipisah. 00c_build_fullnational_panel_nb2005.do menyetel
* $FULLSAMPLE=1 lalu memanggil berkas ini SESUDAH lintasan in-sample, dengan nama
* log yang sama, jadi log yang tersisa di disk selalu run NASIONAL (N=441,805).
* Lintasan in-sample (N=303,457) hanya ada di dalam log master, padahal gerbang
* Z.1d menyebut berkas ini "sumber sebenarnya" untuk beberapa tabel.
local _lgsuf = ""
if "$FULLSAMPLE" == "1" local _lgsuf "_fullnational"
log using "2. log/00b_build_analysis_panel_nb2005`_lgsuf'.log", replace text

di _dup(78) "="
di "00b: panel analisis + kontrol baseline   $S_DATE $S_TIME"
di _dup(78) "="

local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

* ── 1. jembatan 2003 <-> 2005 ────────────────────────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear stringcols(_all)
keep id_parent_2003 id_parent_2005
drop if mi(id_parent_2003) | mi(id_parent_2005)
duplicates drop
di "  pasangan (2003,2005): " _N
tempfile bridge
qui save `bridge'

* ── 2. nilai baseline 2002 pada anchor 2003 ──────────────────────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep if year_podes == 2002
keep id_parent_2003 `CTRL'
collapse (mean) `CTRL', by(id_parent_2003)
di "  induk 2003 dengan nilai 2002: " _N
tempfile c2002
qui save `c2002'

* ── 3. siarkan ke induk 2005 ─────────────────────────────────────────────────
use `bridge', clear
merge m:1 id_parent_2003 using `c2002', keep(master match) nogenerate
collapse (mean) `CTRL', by(id_parent_2005)
foreach v of local CTRL {
    rename `v' b0_`v'
    label var b0_`v' "Baseline `v' (PODES 2003, dicacah Agustus 2002)"
}
di "  induk 2005 menerima baseline: " _N
tempfile base
qui save `base'

* ── 4. panel utama ───────────────────────────────────────────────────────────
* CATATAN: di podes_mmi_native_b2005.dta, variabel bernama id_parent_2003
* SEBENARNYA id_parent_2005 (di-rename oleh M1_dropin:37-46).
use "4. cleandata/podes_mmi_native_b2005.dta", clear
if "$FULLSAMPLE" != "1" keep if in_sample == 1
rename id_parent_2003 id_parent_2005
gen wave_num = .
forvalues i = 2/8 {
    local yr : word `=`i'-1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' if year_podes == `yr'
}
label var wave_num "Indeks gelombang PODES (2=2005 ... 8=2024)"

* exposure berjendela
preserve
    import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
    rename id_parent_2003 id_parent_2005
    tempfile expo
    qui save `expo'
restore
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    replace `v' = 0 if missing(`v')
}

* kohort paparan pertama
preserve
    use "3. temp/firstexp_windowed_p2005.dta", clear
    keep id_parent_2005 g_wave first_event
    tempfile fx
    qui save `fx'
restore
merge m:1 id_parent_2005 using `fx', keep(master match) nogenerate
replace g_wave = 0 if mi(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
label var D_treat "Terpapar MMI>=VI (absorbing, window-aligned)"

* baseline
merge m:1 id_parent_2005 using `base', keep(master match) gen(_mb)
di _newline "  merge baseline:"
tab _mb
drop _mb

* penanda kontaminasi baseline: terpapar sebelum pencacahan Agustus 2002
gen byte b0_contaminated = (!mi(first_event) & first_event < mdy(8,1,2002))
label var b0_contaminated "Baseline 2002 pasca-paparan (paparan pertama < Agu 2002)"
qui count if b0_contaminated == 1
di "  baris dengan baseline tercemar: " r(N)

* penanda unit nagari
bysort id_parent_2005: egen byte nagari = max(type == 3)
label var nagari "Unit nagari (Sumatera Barat, kuesioner r1101)"

* ── 5. kontrol baseline x gelombang, sebagai variabel biasa ──────────────────
* Variabel biasa (bukan sintaks faktor) supaya bisa dipakai csdid maupun reghdfe
* tanpa penyesuaian, dan supaya globalnya cukup satu daftar nama.
global ctrl_b0  ""
global ctrl_bxw ""
foreach v of local CTRL {

    global ctrl_b0 "$ctrl_b0 b0_`v'"
    forvalues w = 3/8 {
        gen double bxw_`v'_`w' = b0_`v' * (wave_num == `w')
        label var bxw_`v'_`w' "Baseline `v' x gelombang `w'"
        global ctrl_bxw "$ctrl_bxw bxw_`v'_`w'"
    }
}

* [2026-09-13] Blok pengungkapan di bawah DIPINDAH ke luar `foreach v of local
* CTRL`. Sebelumnya ia berada di antara baris `foreach` dan badan loopnya,
* sehingga berjalan tujuh kali, satu kali per kovariat, dan mencetak hitungan
* yang sama berulang. Ia juga merujuk b0_rd_asph, yang belum tentu sudah
* dibuat pada iterasi pertama.
*-------------------------------------------------------------------------------
* PENGUNGKAPAN KEHILANGAN SAMPEL. Ditambahkan 2026-09-11.
*
* Nilai baseline diambil dari podes_panel_harmonized.dta, yang hanya memuat desa
* yang lolos keseimbangan 8 gelombang. Desa yang tidak lolos karena itu tidak
* punya b0_*, dan setiap reghdfe berkontrol MEMBUANG barisnya tanpa satu pun
* hitungan tercetak: selisih N antara spesifikasi tanpa kontrol dan berkontrol
* selama ini tidak pernah dijelaskan asalnya. Blok ini membuatnya terlihat.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "KEHILANGAN SAMPEL AKIBAT KOVARIAT BASELINE"
di _dup(78) "="
qui count
local n_all = r(N)
qui count if missing(b0_rd_asph)
local n_mis = r(N)
di as text "  baris tanpa b0_* : " `n_mis' " dari " `n_all' ///
    " (" %5.2f 100*`n_mis'/`n_all' " persen)"
preserve
    qui keep if missing(b0_rd_asph)
    qui levelsof id_parent_2005, local(LOSTV)
    di as text "  desa terdampak   : " wordcount(`"`LOSTV'"')
restore
capture confirm variable g_wave
if _rc == 0 {
    di as text "  sebaran menurut kohort:"
    tab g_wave if missing(b0_rd_asph)
}
* Kovariat biner di-collapse dengan (mean) ke induk 2005, jadi sebagian desa
* membawa pecahan, bukan 0/1. Itu sah sebagai kontrol berinteraksi-gelombang,
* tetapi TIDAK boleh disajikan sebagai pangsa desa di tabel deskriptif.
qui count if !inlist(b0_rd_asph, 0, 1, .)
di as text "  b0_rd_asph pecahan (bukan 0/1/.) = " r(N)

di _newline "  \$ctrl_b0  (level baseline, untuk csdid): $ctrl_b0"
di "  \$ctrl_bxw (baseline x gelombang, untuk reghdfe): " wordcount("$ctrl_bxw") " variabel"

* ── 6. verifikasi ────────────────────────────────────────────────────────────
di _newline(2) _dup(78) "="
di "VERIFIKASI"
di _dup(78) "="
di "  N = " _N
qui count if !mi(b0_rd_asph)
di "  baris dengan baseline terisi: " r(N) "  (" %5.1f 100*r(N)/_N "%)"
di _newline "  estimasi utama pada panel ini:"
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di _newline "  pembanding terverifikasi 2026-07-28:"
di "    baseline(2005) x gelombang = -0.01043 (0.00261)"
di "    tanpa kontrol              = -0.01120 (0.00251)"
di "    ctrl_base lama (cacat)     = -0.01857 (0.00326)"

* ── 6b. buang variabel bentukan agar tidak bertabrakan di hilir ──────────────
* Do-file hilir membangun sendiri wave_num, g_wave, D_treat, dan me-merge
* exposure. Kalau panel ikut membawanya, `gen` gagal r(110) dan `merge` bentrok.
* Nilai bxw_* sudah terlanjur dihitung memakai wave_num, jadi aman dibuang di
* sini: yang tersisa hanyalah TAMBAHAN yang tidak dimiliki panel lama.
drop wave_num g_wave D_treat first_event
drop mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1
di _newline "  variabel bentukan dibuang; panel = panel lama + b0_* + bxw_* + nagari"

* prov_id_2005: dipakai 12e (uji drop-Aceh) dan hanya dibuat oleh 12a, yang tidak
* dipanggil di jalur ini. Aman ditambahkan; tidak ada do-file hilir yang membuatnya
* sendiri, jadi tidak akan bertabrakan r(110).
gen int prov_id_2005 = real(substr(id_parent_2005, 1, 2))
label var prov_id_2005 "Kode provinsi (2 digit pertama id_parent_2005)"

* ── 7. kompatibilitas drop-in ────────────────────────────────────────────────
* Do-file hilir merge pada id_parent_2003 (yang di panel lama SEBENARNYA berisi
* id_parent_2005 setelah rename M1). Simpan kedua nama dengan isi identik supaya
* panel ini bisa menggantikan podes_mmi_native_b2005.dta tanpa menyunting merge.
gen str10 id_parent_2003 = id_parent_2005
label var id_parent_2003 "Alias id_parent_2005 (kompatibilitas hilir; isi identik)"
qui count if id_parent_2003 != id_parent_2005
assert r(N) == 0
di _newline "  alias id_parent_2003 dibuat (identik dengan id_parent_2005)"

compress
* Output dipisah: mode FULLSAMPLE tidak boleh menimpa panel analisis in-sample.
if "$FULLSAMPLE" == "1" {
    save "4. cleandata/analysis_panel_fullnational_nb2005.dta", replace
    di as text "  [FULLSAMPLE] disimpan ke analysis_panel_fullnational_nb2005.dta"
}
else save "4. cleandata/analysis_panel_nb2005.dta", replace
di _newline "  disimpan: 4. cleandata/analysis_panel_nb2005.dta"

di _newline(2) "==== 00b SELESAI  $S_TIME ===="
log close
