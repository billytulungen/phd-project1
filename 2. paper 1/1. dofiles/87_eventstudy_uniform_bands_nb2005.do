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
* BB dan VV ditangkap DI SINI, tepat sesudah csdid_estat, supaya bagian B tidak
* bergantung pada r() masih utuh sesudah perintah lain berjalan.
matrix BB = r(bb)
matrix VV = r(vv)
local cn : colnames r(b)
di as text "  kolom: `cn'"
matrix list PW

*-------------------------------------------------------------------------------
* (B) Pita SERENTAK: nilai kritis sup-t dari matriks kovarians event study
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. PITA SERENTAK (nilai kritis sup-t lewat simulasi)"
di _dup(78) "="
* [2026-09-14] RUTE DIUBAH. Empat percobaan memakai mesin RIF csdid gagal:
*   - `csdid_estat event, wboot` berjalan tetapi MENGABAIKAN opsinya, sehingga
*     pitanya keluar identik dengan pita analitik dan tampak seperti hasil;
*   - `saverif("3. temp/...")` dan versi path absolut gagal rc=198, karena opsi itu
*     dideklarasikan `name` di csdid.ado:367 dan nama Stata tidak boleh memuat
*     garis miring atau titik;
*   - dengan nama polos saverif() berjalan lalu prosesnya mati tanpa jejak, yang
*     wajar: ia menyimpan satu RIF per sel (g,t) atas 225 ribu observasi.
*
* Panduan Baker et al. (2025) Bagian 5.1.3 menyebut dua cara menghitung nilai
* kritis sup-t, multiplier bootstrap DAN prosedur simulasi Montiel Olea dan
* Plagborg-Moller (2018) atas matriks kovarians event study yang sudah diestimasi.
* Yang kedua memakai persis matriks yang `csdid_estat event` kembalikan, jadi tidak
* ada yang perlu disimpan ulang. Itu yang dipakai di sini.
*
* Prosedurnya: tarik banyak vektor dari N(0, V-hat), hitung maks |t| pada tiap
* tarikan, lalu ambil persentil ke-95 dari maksimum itu. Nilai itulah pengali pita
* serentak, dan menurut konstruksi ia tidak pernah lebih kecil daripada 1.96.
local K = colsof(BB)
di as text "  koefisien dalam lintasan = `K'"

local senames ""
forvalues j = 1/`K' {
    local se`j' = sqrt(VV[`j',`j'])
    local senames "`senames' d`j'"
}

preserve
    clear
    set seed 20260914
    local NDRAW 200000
    quietly set obs `NDRAW'
    matrix MU = J(1, `K', 0)
    quietly drawnorm `senames', means(MU) cov(VV) double
    quietly gen double _maxt = 0
    forvalues j = 1/`K' {
        quietly replace _maxt = max(_maxt, abs(d`j')/`se`j'')
    }
    quietly _pctile _maxt, p(95)
    local csupt = r(r1)
    quietly summarize _maxt, detail
    di as text "  nilai kritis sup-t (95, `NDRAW' tarikan) = " %6.3f `csupt'
    di as text "  pembanding titik-demi-titik               =  1.960"
restore
if `csupt' < 1.959 {
    di as error "  Nilai kritis sup-t di bawah 1.96: mustahil. Hentikan."
    log close
    exit 459
}

matrix SB = J(6, `K', .)
forvalues j = 1/`K' {
    matrix SB[1,`j'] = BB[1,`j']
    matrix SB[2,`j'] = `se`j''
    matrix SB[5,`j'] = BB[1,`j'] - `csupt'*`se`j''
    matrix SB[6,`j'] = BB[1,`j'] + `csupt'*`se`j''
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
* [2026-09-14] Kedua pita dihitung dari matriks YANG SAMA, yaitu BB dan VV.
* Percobaan sebelumnya membandingkan SB terhadap r(table), dan itu salah pasang:
* r(table) memuat sembilan kolom karena menyertakan Pre_avg dan Post_avg,
* sedangkan r(bb) hanya memuat tujuh koefisien waktu-peristiwa. Loopnya lalu
* melewati batas SB dan seluruh pita "serentak" tercetak kosong.
local cbb : colnames BB
di as text "  koefisien: `cbb'"
di as text "  pengali titik-demi-titik = 1.960   pengali serentak = " %5.3f `csupt'
di as text ""
forvalues j = 1/`K' {
    local nm : word `j' of `cbb'
    local b  = BB[1,`j']
    local se = sqrt(VV[`j',`j'])
    local lo1 = `b' - 1.96*`se'
    local hi1 = `b' + 1.96*`se'
    local lo2 = `b' - `csupt'*`se'
    local hi2 = `b' + `csupt'*`se'
    local sig1 = cond(`lo1' > 0 | `hi1' < 0, "ya ", "tdk")
    local sig2 = cond(`lo2' > 0 | `hi2' < 0, "ya ", "tdk")
    di as text "  RESULT `nm': b=" %8.5f `b' "  titik [" %8.5f `lo1' "," %8.5f `hi1' "] `sig1'" ///
        "   serentak [" %8.5f `lo2' "," %8.5f `hi2' "] `sig2'"
}

* Ringkasan yang ingin dibaca wasit: berapa koefisien yang berubah kesimpulannya.
local nflip = 0
forvalues j = 1/`K' {
    local b  = BB[1,`j']
    local se = sqrt(VV[`j',`j'])
    local s1 = (abs(`b'/`se') > 1.96)
    local s2 = (abs(`b'/`se') > `csupt')
    if `s1' == 1 & `s2' == 0 local ++nflip
}
di as text _n "  RESULT supt_critical = " %6.3f `csupt'
di as text "  RESULT width_ratio = " %5.3f `csupt'/1.96
di as text "  RESULT koefisien yang kehilangan signifikansi di bawah pita serentak = `nflip' dari `K'"

di _n _dup(78) "="
di "87_eventstudy_uniform_bands_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
