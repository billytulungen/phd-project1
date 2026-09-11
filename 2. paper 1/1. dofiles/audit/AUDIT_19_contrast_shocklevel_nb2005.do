********************************************************************************
* AUDIT_19_contrast_shocklevel_nb2005.do
* AUDIT_18 menemukan selisih onset lawan kelanjutan = -0,0335 (0,0166), p = 0,043,
* TETAPI dengan klaster desa. Paper ini justru berargumen bahwa unit inferensi
* yang benar adalah gempa, bukan desa. Jadi selisih itu harus lolos standarnya
* sendiri sebelum boleh dipakai. Kalau tidak, referee akan memakai argumen paper
* untuk membantah paper.
*
* Diuji: klaster gempa (24 klaster) dan wild cluster bootstrap pada selisihnya.
* EKSPLORASI. Belum masuk paper. Tidak menulis tabel.
* Output: 2. log/AUDIT_19_contrast_shocklevel_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_19_contrast_shocklevel_nb2005.log", replace text
di _dup(78) "="
di "AUDIT_19_contrast_shocklevel_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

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

*-------------------------------------------------------------------------------
* Berapa gempa yang benar-benar menyumbang ke KEDUA lengan? Kalau lengan
* kelanjutan cuma ditopang segelintir gempa, klaster gempa akan runtuh, dan itu
* informasi yang harus dilaporkan, bukan disembunyikan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. DUKUNGAN TINGKAT GEMPA"
di _dup(78) "="
qui levelsof stack_id if matched == 1 & grp == 0, local(g0)
di as text "  A1 gempa_dengan_lengan_onset      = " wordcount("`g0'")
qui levelsof stack_id if matched == 1 & grp == 1, local(g1)
di as text "  A2 gempa_dengan_lengan_kelanjutan = " wordcount("`g1'")
qui levelsof stack_id if matched == 1 & grp == 1 & treated == 1, local(g1t)
di as text "  A3 gempa_dengan_terpapar_berriwayat = " wordcount("`g1t'")

*-------------------------------------------------------------------------------
* B. SELISIH DENGAN KLASTER GEMPA
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. SELISIH ANTAR LENGAN, KLASTER GEMPA"
di _dup(78) "="

di as text "  B-i. sampel spesifikasi berlaku"
qui reghdfe conflict_any i.grp#c.D if matched == 1, absorb(sv gsw) vce(cluster stack_id)
di as text "    B1 arm0 = " %9.5f _b[0.grp#c.D] "  (" %8.5f _se[0.grp#c.D] ")"
di as text "    B2 arm1 = " %9.5f _b[1.grp#c.D] "  (" %8.5f _se[1.grp#c.D] ")"
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
di as text "    B3 selisih = " %9.5f r(estimate) "  (" %8.5f r(se) ")  p = " %6.4f r(p) ///
    "   klaster = " e(N_clust)

di as text "  B-ii. himpunan berisiko untuk lengan onset"
qui reghdfe conflict_any i.grp#c.D if matched == 1 & (grp == 1 | atrisk == 1), ///
    absorb(sv gsw) vce(cluster stack_id)
di as text "    B4 arm0 = " %9.5f _b[0.grp#c.D] "  (" %8.5f _se[0.grp#c.D] ")"
di as text "    B5 arm1 = " %9.5f _b[1.grp#c.D] "  (" %8.5f _se[1.grp#c.D] ")"
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
di as text "    B6 selisih = " %9.5f r(estimate) "  (" %8.5f r(se) ")  p = " %6.4f r(p) ///
    "   klaster = " e(N_clust)

*-------------------------------------------------------------------------------
* C. WILD CLUSTER BOOTSTRAP pada selisihnya. Dengan 24 klaster, CRVE biasa
*    terlalu optimis; ini uji yang seharusnya dipakai.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. WILD CLUSTER BOOTSTRAP PADA SELISIH"
di _dup(78) "="
capture which boottest
if _rc {
    di as error "  boottest TIDAK TERPASANG. Lewati bagian C."
}
else {
    qui reghdfe conflict_any i.grp#c.D if matched == 1 & (grp == 1 | atrisk == 1), ///
        absorb(sv gsw) vce(cluster stack_id)
    capture noisily boottest 1.grp#c.D - 0.grp#c.D = 0, reps(9999) nograph seed(20260906)
    if !_rc {
        di as text "    C1 wild_p_selisih = " %6.4f r(p)
        matrix CI = r(CI)
        di as text "    C2 wild_CI = [" %8.5f CI[1,1] ", " %8.5f CI[1,2] "]"
    }
}

*-------------------------------------------------------------------------------
* D. Sebagai pembanding, lengan onset sendiri di bawah wild bootstrap gempa.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "D. LENGAN ONSET SENDIRI, INFERENSI TINGKAT GEMPA"
di _dup(78) "="
qui reghdfe conflict_any D if matched == 1 & grp == 0 & atrisk == 1, ///
    absorb(sv sw) vce(cluster stack_id)
di as text "    D1 onset_riskset_eqclust = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
    %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "   klaster = " e(N_clust)
capture which boottest
if !_rc {
    capture noisily boottest D = 0, reps(9999) nograph seed(20260906)
    if !_rc {
        di as text "    D2 onset_wild_p = " %6.4f r(p)
        matrix CI2 = r(CI)
        di as text "    D3 onset_wild_CI = [" %8.5f CI2[1,1] ", " %8.5f CI2[1,2] "]"
    }
}

di _n _dup(78) "="
di "AUDIT_19_contrast_shocklevel_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
