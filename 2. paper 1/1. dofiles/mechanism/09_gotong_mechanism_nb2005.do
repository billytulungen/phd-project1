********************************************************************************
* 09_gotong_mechanism_nb2005.do   (baru, 2026-08-24)
* Uji langsung saluran KAPASITAS: apakah gempa menurunkan gotong royong?
* Item hanya tersedia dan sebanding di Podes 2018, 2021, 2024 (skala 1-3 identik).
* Kohort yang bisa diidentifikasi dalam jendela: g_wave 7 (2021) dan 8 (2024).
* Kohort terpapar <=2018 diperlakukan always-treated dan dibuang.
* Luaran konflik dijalankan pada sampel yang sama sebagai kalibrasi daya uji.
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/09_gotong_mechanism_nb2005.log", replace text

import delimited "3. temp/gotong_panel.csv", clear stringcols(1)
tempfile g
save `g'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
keep if inlist(year_podes, 2018, 2021, 2024)
gen wave_num = .
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge 1:1 id_parent_2003 year_podes using `g', keep(master match) nogenerate
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)

* dlm jendela ini, terpapar <=2018 = always-treated
drop if inlist(g_wave, 2, 3, 4, 5, 6)
gen byte D = (wave_num >= g_wave & g_wave > 0)

di as text "==== komposisi sampel ===="
tab g_wave
qui su D
di as text "  share terlakukan: " %5.3f r(mean)
foreach v in gotong_pub_high gotong_pub_any gotong_mus_high gotong_mus_any {
    qui su `v'
    di as text "  `v': mean=" %5.3f r(mean) "  N=" %9.0f r(N)
}

tempname pf
postfile `pf' str20 outcome str8 fe double b se p n using "3. temp/gotong_did.dta", replace
foreach y in gotong_pub_high gotong_pub_any gotong_mus_high gotong_mus_any conflict_any {
    foreach fe in wave provwave {
        local abs = cond("`fe'"=="wave","village_code wave_num","village_code prov#wave_num")
        qui reghdfe `y' D, absorb(`abs') vce(cluster village_code)
        di as text "  `y' | `fe': b=" %8.5f _b[D] " se=" %7.5f _se[D] ///
            " p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
        post `pf' ("`y'") ("`fe'") (_b[D]) (_se[D]) ///
            (2*ttail(e(df_r),abs(_b[D]/_se[D]))) (e(N))
    }
}
postclose `pf'

*-------------------------------------------------------------------------------
* DITAMBAHKAN 2026-09-13. Catatan tabel gotong memuat dua angka yang tidak pernah
* dihitung di mana pun: rata-rata pra-paparan konflik (diketik 0.026) dan uji lead
* tunggal (diketik +0.030, p=0.38). Keduanya tidak ada di log mana pun, jadi tidak
* bisa ditelusuri. Sekarang dihitung dan dicatat supaya pembangun tabel membacanya.
* Catatan kedua: kolom tabel berjudul "Pre-exposure mean" tetapi nilai yang dipakai
* selama ini adalah rerata SELURUH sampel terbatas, bukan rerata pada baris yang
* belum terpapar. Di sini rerata pra-paparan yang sebenarnya (D==0) yang dicetak.
*-------------------------------------------------------------------------------
di _n as text "==== rerata pra-paparan (D==0) pada sampel terbatas yang sama ===="
foreach v in gotong_pub_high gotong_pub_any gotong_mus_high gotong_mus_any conflict_any {
    qui su `v' if D == 0
    di as text "  RESULT premean `v': mean=" %7.4f r(mean) "  N=" %9.0f r(N)
}

* Lead tunggal yang diizinkan oleh tiga gelombang: rel == -1, yaitu gelombang 6
* untuk kohort g_wave 7 dan gelombang 7 untuk kohort g_wave 8.
gen byte lead1 = (wave_num == g_wave - 1 & g_wave > 0)
qui count if lead1
di as text "  baris lead1: " r(N)
di _n as text "==== uji lead tunggal (pra-tren) ===="
foreach y in gotong_pub_high gotong_pub_any gotong_mus_high gotong_mus_any conflict_any {
    qui reghdfe `y' D lead1, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  RESULT lead1 `y': b=" %8.4f _b[lead1] " se=" %7.4f _se[lead1] ///
        " p=" %6.4f 2*ttail(e(df_r),abs(_b[lead1]/_se[lead1])) " N=" %9.0f e(N)
}

*-------------------------------------------------------------------------------
* DITAMBAHKAN 2026-09-08. Catatan tabel gotong mengutip estimasi Callaway-Sant'Anna
* pada item keterlibatan tinggi, tetapi rutin ini hanya pernah menghitung TWFE,
* sehingga angka itu tidak berasal dari pipeline mana pun dan tidak bisa ditelusuri
* siapa pun. Ditemukan oleh coverage/verify_manuscript.py. Sekarang dihitung dan
* dicatat di sini supaya catatan tabelnya membacanya, bukan mengetiknya.
*-------------------------------------------------------------------------------
di _n as text "==== CS(2021) pada item keterlibatan tinggi ===="
foreach y in gotong_pub_high gotong_mus_high {
    capture noisily quietly csdid `y', ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet long2
    if !_rc {
        quietly csdid_estat simple
        matrix T = r(table)
        di as text "  RESULT csdid `y': b=" %8.4f T[1,1] "  SE=" %7.4f T[2,1] ///
            "  p=" %6.4f T[4,1]
    }
    else di as error "  csdid `y' gagal, rc=" _rc
}

use "3. temp/gotong_did.dta", clear
list, noobs sepby(outcome)
export delimited using "3. temp/gotong_did.csv", replace
log close
