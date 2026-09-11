********************************************************************************
* AUDIT_20_contrast_wildboot_nb2005.do
* AUDIT_19 gagal menjalankan bagian bootstrap: `which boottest` mengembalikan rc
* di lingkungan batch, dan lagi pula catatan di 08_balance_boottest_nb2005.do
* sudah memperingatkan bahwa boottest tidak mendukung reghdfe dengan dua atau
* lebih efek tetap terserap. Di sini dipakai jalan yang sama seperti do-file itu:
* areg untuk menyerap pasangan desa-gempa, sisanya sebagai dummy eksplisit.
*
* Dengan 24 klaster gempa, CRVE biasa terlalu optimis. Wild cluster bootstrap
* dengan bobot Webb adalah uji yang seharusnya dipakai untuk selisih antar lengan.
* EKSPLORASI. Belum masuk paper. Tidak menulis tabel.
* Output: 2. log/AUDIT_20_contrast_wildboot_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_20_contrast_wildboot_nb2005.log", replace text
di _dup(78) "="
di "AUDIT_20_contrast_wildboot_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

di _n "  adopath saat ini:"
adopath
capture which boottest
di as text "  rc(which boottest) = " _rc

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
* [2026-09-11] Populasi dasar 2005, DIHITUNG SEBELUM JENDELA DIPOTONG.
*
* BPS berhenti menyebarkan populasi desa sesudah PODES 2011, jadi `pop` kosong
* secara struktural dari 2014. Untuk gempa dengan e_onset >= 6, rel = -1 jatuh di
* 2014 atau sesudahnya, sehingga base_pop kosong, pop_t kosong, `egen group()`
* mengembalikan mcell KOSONG, dan `bysort mcell` memperlakukan SELURUH baris
* ber-mcell-kosong sebagai SATU kelompok. Tiap desa di kohort 2018, 2021, dan
* 2024 lalu otomatis "lolos common support" tanpa pernah dipadankan.
*
* Nilai ini WAJIB dihitung sebelum `keep if inrange(rel, ...)`: sesudah jendela
* dipotong, gelombang 2005 sudah tidak ada lagi untuk kohort akhir dan cacatnya
* terulang. Dikunci ke village_code karena populasi atribut desa, bukan gempa.
gen double _p05 = pop if wave_num == 2
bysort village_code: egen base_pop05 = max(_p05)
drop _p05

keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
egen mcell = group(stack_id pre_conf_m1 ever_pre pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)
gen byte D = treated * post
egen sw = group(stack_id wave_num)
sort sv rel
by sv: gen int cum_prior = sum(conflict_any) - conflict_any
gen byte atrisk = (cum_prior == 0)
gen byte grp = ever_pre
egen gsw = group(grp sw)
qui su gsw
di as text "  jumlah level gsw (dipakai sbg dummy) = " r(max)

* sampel analisis: lengan kelanjutan penuh + lengan onset pada himpunan berisiko
keep if matched == 1 & (grp == 1 | atrisk == 1)
gen D0 = D * (grp == 0)
gen D1 = D * (grp == 1)

*-------------------------------------------------------------------------------
* A. areg + dummy gsw, klaster gempa. Harus mereproduksi AUDIT_19 B4/B5/B6.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. areg, KLASTER GEMPA (replikasi AUDIT_19 B)"
di _dup(78) "="
areg conflict_any D0 D1 i.gsw, absorb(sv) cluster(stack_id)
di as text "    A1 arm0 (onset, risk set) = " %9.5f _b[D0] "  (" %8.5f _se[D0] ")"
di as text "    A2 arm1 (kelanjutan)      = " %9.5f _b[D1] "  (" %8.5f _se[D1] ")"
qui lincom D1 - D0
di as text "    A3 selisih = " %9.5f r(estimate) "  (" %8.5f r(se) ")  p = " %6.4f r(p) ///
    "   klaster = " e(N_clust)

*-------------------------------------------------------------------------------
* B. WILD CLUSTER BOOTSTRAP, bobot Webb, 9999 replikasi.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. WILD CLUSTER BOOTSTRAP (Webb), KLASTER GEMPA"
di _dup(78) "="
capture noisily boottest (D1 - D0 = 0), reps(9999) weighttype(webb) nograph seed(20260906)
if !_rc {
    di as text "    B1 wild_p_selisih = " %6.4f r(p)
    capture matrix CI = r(CI)
    if !_rc di as text "    B2 wild_CI_selisih = [" %8.5f CI[1,1] ", " %8.5f CI[1,2] "]"
}
else {
    di as error "    boottest gagal pada selisih, rc = " _rc
}

di _n as text "  lengan onset sendiri:"
capture noisily boottest (D0 = 0), reps(9999) weighttype(webb) nograph seed(20260906)
if !_rc {
    di as text "    B3 wild_p_onset = " %6.4f r(p)
    capture matrix CI = r(CI)
    if !_rc di as text "    B4 wild_CI_onset = [" %8.5f CI[1,1] ", " %8.5f CI[1,2] "]"
}
else {
    di as error "    boottest gagal pada onset, rc = " _rc
}

di _n as text "  lengan kelanjutan sendiri:"
capture noisily boottest (D1 = 0), reps(9999) weighttype(webb) nograph seed(20260906)
if !_rc {
    di as text "    B5 wild_p_kelanjutan = " %6.4f r(p)
    capture matrix CI = r(CI)
    if !_rc di as text "    B6 wild_CI_kelanjutan = [" %8.5f CI[1,1] ", " %8.5f CI[1,2] "]"
}
else {
    di as error "    boottest gagal pada kelanjutan, rc = " _rc
}

di _n _dup(78) "="
di "AUDIT_20_contrast_wildboot_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
