********************************************************************************
* verif_F_podes2003_lagdonor.do
* UJI GAGASAN CASSIDY: pakai PODES 2003 (dicacah Agustus 2002) sebagai DONOR LAG
* untuk gelombang 2005, sehingga kovariat ter-lag tidak lagi hilang di gelombang
* pertama -- tanpa imputasi dan tanpa membuang 17,9% panel.
*
* Cassidy (2025, EJ) menambahkan gelombang PODES 1993/1996 khusus untuk menguji
* tren pra-perlakuan, dan meng-anchor ulang ke batas terawal sampel yang dipakai.
* Di sini 2002 dipakai HANYA sebagai donor kovariat, bukan gelombang estimasi,
* sehingga anchor 2005 dipertahankan dan rantai GIS tidak perlu dibangun ulang.
* Perubahan definisi konflik di 2008 juga tidak tersentuh, karena outcome 2002
* tidak pernah dipakai.
*
* Jembatan id: chain_crosswalk_to_2005.csv sudah memuat id_parent_2003 DAN
* id_parent_2005, jadi tidak perlu membangun crosswalk mundur.
*
* CATATAN: satu desa 2002 yang pecah menjadi beberapa induk 2005 menyiarkan
* nilai kovariatnya ke semua keturunannya. Wajar (mereka berbagi kondisi awal),
* tetapi harus didokumentasikan di bagian Data.
*
* Output: log saja (2. log/verif_F_podes2003_lagdonor.log)
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_F_podes2003_lagdonor.log", replace text

di _dup(78) "="
di "VERIF F: PODES 2003 sebagai donor lag   $S_DATE $S_TIME"
di _dup(78) "="

local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

* ── 1. jembatan id_parent_2003 <-> id_parent_2005 ────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear stringcols(_all)
keep id_parent_2003 id_parent_2005
drop if mi(id_parent_2003) | mi(id_parent_2005)
duplicates drop
di "  pasangan unik (2003,2005): " _N
* levelsof gagal r(198) pada kardinalitas segini (batas panjang makro) -- pakai tag
qui bysort id_parent_2003: gen byte _t3 = (_n == 1)
qui count if _t3
di "  induk 2003 unik: " r(N)
qui bysort id_parent_2005: gen byte _t5 = (_n == 1)
qui count if _t5
di "  induk 2005 unik: " r(N)
drop _t3 _t5
tempfile bridge
qui save `bridge'

* ── 2. kovariat 2002 pada anchor 2003 ────────────────────────────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep if year_podes == 2002
di _newline "  baris 2002 di panel b2003: " _N
keep id_parent_2003 `CTRL'
* satu induk 2003 = satu baris; jaga-jaga bila ada duplikat
collapse (mean) `CTRL', by(id_parent_2003)
di "  induk 2003 dengan kovariat 2002: " _N
tempfile c2002
qui save `c2002'

* ── 3. siarkan ke induk 2005 ─────────────────────────────────────────────────
use `bridge', clear
merge m:1 id_parent_2003 using `c2002', keep(master match) nogenerate
* satu induk 2005 bisa menerima dari >1 induk 2003 (amalgamasi): rata-ratakan
collapse (mean) `CTRL', by(id_parent_2005)
foreach v of local CTRL {
    rename `v' D2002_`v'
}
di _newline "  induk 2005 menerima kovariat 2002: " _N
tempfile donor
qui save `donor'

* ── 4. tempel ke panel analisis ──────────────────────────────────────────────
* CATATAN: di podes_mmi_native_b2005.dta, variabel bernama id_parent_2003
* SEBENARNYA id_parent_2005 (di-rename oleh M1_dropin). Lihat M1:37-46.
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
rename id_parent_2003 id_parent_2005
gen wave_num = .
forvalues i = 2/8 {
    local yr : word `=`i'-1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' if year_podes == `yr'
}
merge m:1 id_parent_2005 using `donor', keep(master match) gen(_mdon)
di _newline "  hasil merge donor:"
tab _mdon
qui count if _mdon == 3 & wave_num == 2
di "  baris gelombang 2005 yang dapat donor: " r(N)

* isi L_ yang kosong di gelombang 2005 dengan nilai 2002 yang asli
di _newline "  ── ketersediaan L_ di gelombang 2005, SEBELUM vs SESUDAH donor ──"
foreach v of local CTRL {
    qui count if wave_num == 2 & !mi(L_`v')
    local before = r(N)
    replace L_`v' = D2002_`v' if wave_num == 2 & mi(L_`v') & !mi(D2002_`v')
    qui count if wave_num == 2 & !mi(L_`v')
    di "     " %-20s "L_`v'" "  sebelum: " %7.0f `before' "   sesudah: " %7.0f r(N)
}

* ── 5. kohort + treatment ────────────────────────────────────────────────────
preserve
    use "3. temp/firstexp_windowed_p2005.dta", clear
    rename id_parent_2005 idp
    keep idp g_wave
    tempfile fx
    qui save `fx'
restore
rename id_parent_2005 idp
merge m:1 idp using `fx', keep(master match) nogenerate
replace g_wave = 0 if mi(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

global ctrl_true "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ── 6. HASIL ─────────────────────────────────────────────────────────────────
di _newline(2) _dup(78) "="
di "F1. D_treat dengan LAG ASLI dari PODES 2003"
di _dup(78) "="
reghdfe conflict_any D_treat $ctrl_true, absorb(village_code wave_num) vce(cluster village_code)
di _newline "  Pembanding terverifikasi:"
di "    kontrol + indikator hilang, panel penuh = -0.01150 (0.00251), N=299.201"
di "    \$ctrl_base lama (gelombang 1 terbuang)  = -0.01857 (0.00326), N=245.657"

di _newline(2) _dup(78) "="
di "F2. PRE-TREND dengan lag asli"
di _dup(78) "="
gen rel  = wave_num - g_wave
gen relx = rel + 10
replace relx = 0 if g_wave == 0
qui reghdfe conflict_any ib9.relx $ctrl_true, absorb(village_code wave_num) vce(cluster village_code)
di "  N=" e(N)
foreach j in 6 7 8 {
    capture di "     lead relx=`j' (rel " %2.0f `j'-10 ") b=" %9.5f _b[`j'.relx] ///
        "  p=" %6.4f 2*ttail(e(df_r),abs(_b[`j'.relx]/_se[`j'.relx]))
}
di _newline "  uji gabungan lead:"
capture noisily testparm i(6 7 8).relx
di "  (panel penuh tanpa kontrol: F(3,42742)=2.41, p=0.065 LOLOS)"

di _newline(2) "==== VERIF F SELESAI  $S_TIME ===="
log close
