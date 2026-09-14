********************************************************************************
* 87_eventstudy_uniform_bands_nb2005.do
*
* PITA KEYAKINAN SERENTAK UNTUK EVENT STUDY. [2026-09-14]
*
* Baker, Callaway, Cunningham, Goodman-Bacon dan Sant'Anna (2025), "Difference-in-
* Differences Designs: A Practitioner's Guide", Bagian 5.1.3, menegaskan satu hal
* yang belum ditangani paper ini: interval titik-demi-titik TIDAK sah untuk
* menyimpulkan sesuatu tentang SELURUH lintasan event study. Membandingkan banyak
* koefisien sekaligus berarti menguji banyak hipotesis, dan nilai kritis normal
* biasa tidak memperhitungkannya. Inferensi yang benar atas seluruh kurva menuntut
* nilai kritis yang "digelembungkan", yaitu pita serentak sup-t, dan paket
* Callaway-Sant'Anna menghitungnya lewat multiplier bootstrap.
*
* Ini penting justru karena cara paper ini membaca event study-nya. Naskah
* menyandarkan sebagian argumen pra-tren pada pernyataan bahwa lead-lead-nya tidak
* menolak, dan pernyataan tentang SEKUMPULAN lead persis jenis klaim yang menuntut
* pita serentak, bukan pita titik-demi-titik. Kalau pita serentak jauh lebih lebar,
* itu harus dikatakan, bukan disembunyikan.
*
* Berkas ini menghitung kedua versi pada spesifikasi CS(2021) primer, yaitu
* spesifikasi yang sama dengan 08_analysis_csdid_nb2005.do termasuk long2, lalu
* melaporkan keduanya berdampingan.
*
* Output: 2. log/87_eventstudy_uniform_bands_nb2005.log
*         5. output/tables/tab_uniform_bands_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/87_eventstudy_uniform_bands_nb2005.log", replace text
di _dup(78) "="
di "87_eventstudy_uniform_bands_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
qui count if missing(wave_num)
di as text "  baris tanpa wave_num = " r(N) "  (harus 0)"
assert r(N) == 0

*-------------------------------------------------------------------------------
* (A) Pita titik-demi-titik, persis seperti yang dipakai figur sekarang
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. PITA TITIK-DEMI-TITIK (analitik)"
di _dup(78) "="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
if _rc {
    di as error "  csdid gagal rc=" _rc
    log close
    exit _rc
}
capture noisily csdid_estat event, window(-3 3)
if _rc {
    di as error "  csdid_estat event gagal rc=" _rc
    log close
    exit _rc
}
matrix PW = r(table)
local cn : colnames r(b)
di as text "  kolom: `cn'"
matrix list PW

*-------------------------------------------------------------------------------
* (B) Pita SERENTAK lewat multiplier bootstrap
*     wboot adalah opsi csdid yang menghasilkan nilai kritis sup-t.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. PITA SERENTAK (multiplier bootstrap, nilai kritis sup-t)"
di _dup(78) "="
* [2026-09-14] Rutenya BUKAN `csdid_estat event, wboot`. Percobaan pertama memakai
* itu dan berjalan tanpa error, tetapi pitanya keluar IDENTIK dengan pita analitik,
* dan lognya menjelaskan sebabnya: "If you want aggregations based on WB, use option
* saverif() ad csdid_stats". Opsi wboot diterima lalu diabaikan diam-diam pada
* tahap agregasi, jadi hasilnya tampak seperti pita serentak padahal bukan. Rute
* yang benar adalah menyimpan influence function lewat saverif() lalu meminta
* agregasinya dari csdid_stats, yang menghitung nilai kritis sup-t.
* [2026-09-14] saverif() menerima NAME, bukan string path. Di csdid.ado baris 367
* opsinya dideklarasikan `[saverif(name) replace]`, dan nama Stata tidak boleh
* memuat garis miring atau titik. Dua percobaan gagal rc=198 karena itu: yang
* pertama memakai "3. temp/_rif_uband", yang kedua memakai path absolut di tmpdir.
* Yang benar adalah nama polos, dan berkasnya mendarat di direktori kerja. Dibuang
* lagi sesudah dipakai supaya tidak mengotori akar proyek.
capture erase "csdid_rif_uband.dta"
set seed 42
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2 ///
    saverif(csdid_rif_uband) replace
if _rc {
    di as error "  csdid saverif gagal rc=" _rc
    log close
    exit _rc
}
capture noisily csdid_stats event, window(-3 3) wboot(reps(999) rseed(42))
if _rc {
    di as error "  csdid_stats event wboot gagal rc=" _rc
    log close
    exit _rc
}
matrix SB = r(table)
matrix list SB

*-------------------------------------------------------------------------------
* Perbandingan lebar. Yang ingin diketahui pembaca: seberapa jauh kesimpulan
* berubah ketika inferensinya dibuat sah untuk seluruh lintasan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. PERBANDINGAN LEBAR PITA"
di _dup(78) "="
* [2026-09-14] PENJAGA. Kalau seluruh pita serentak keluar identik dengan pita
* analitik, itu bukan temuan melainkan tanda opsi bootstrap-nya diabaikan diam-diam,
* persis yang terjadi pada percobaan pertama. Nilai kritis sup-t selalu lebih besar
* daripada nilai kritis titik-demi-titik ketika ada lebih dari satu koefisien, jadi
* pita yang sama persis mustahil dan harus menggagalkan langkah ini.
local nsame = 0
local K = colsof(PW)
forvalues j = 1/`K' {
    if reldif(PW[5,`j'], SB[5,`j']) < 1e-10 & reldif(PW[6,`j'], SB[6,`j']) < 1e-10 ///
        local ++nsame
}
di as text "  pita identik pada `nsame' dari `K' koefisien"
if `nsame' == `K' {
    di as error "  Seluruh pita identik: bootstrap tidak berlaku. Hentikan."
    log close
    exit 459
}

forvalues j = 1/`K' {
    local nm : word `j' of `cn'
    local b  = PW[1,`j']
    local lo1 = PW[5,`j']
    local hi1 = PW[6,`j']
    local lo2 = SB[5,`j']
    local hi2 = SB[6,`j']
    local w1 = `hi1' - `lo1'
    local w2 = `hi2' - `lo2'
    di as text "  RESULT `nm': b=" %8.5f `b' ///
        "  titik [" %8.5f `lo1' "," %8.5f `hi1' "]" ///
        "  serentak [" %8.5f `lo2' "," %8.5f `hi2' "]" ///
        "  rasio lebar=" %5.2f `w2'/`w1'
}

capture erase "csdid_rif_uband.dta"

di _n _dup(78) "="
di "87_eventstudy_uniform_bands_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
