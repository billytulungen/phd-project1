********************************************************************************
* AUDIT_18_onset_riskset_nb2005.do
* Dua koreksi yang diminta literatur, diuji terhadap spesifikasi yang berlaku.
*
* (1) RISK SET. Bazzi & Blattman (2014, AEJ Macro) mendefinisikan onset pada
*     tingkat OBSERVASI: persamaan onset memuat semua tahun damai plus tahun
*     pertama onset, setara dengan mencatat tahun konflik berlanjut sebagai
*     missing. Spesifikasi kita sekarang mengunci ever_pre pada tingkat DESA
*     dari dua gelombang pra-paparan, lalu mempertahankan seluruh gelombang
*     rel -2..+2. Jadi gelombang kelanjutan pasca-onset ikut masuk lengan onset.
*     Di sini kita bangun himpunan berisiko yang benar dan estimasi ulang.
*
* (2) UJI SELISIH. Paper melaporkan dua ATT terpisah tanpa uji formal apakah
*     keduanya berbeda. Kita tumpuk kedua lengan dengan efek tetap yang tetap
*     spesifik-lengan (sv sudah bersarang dalam lengan; sw dibuat per lengan),
*     sehingga koefisiennya identik dengan regresi terpisah tetapi kovariansnya
*     bersama, dan selisihnya bisa diuji. Ini BUKAN regresi incidence gabungan
*     yang justru ditolak Bazzi & Blattman.
*
* (3) Sebagai pelengkap: versi tanpa pemadanan, untuk melihat berapa banyak dari
*     lengan kelanjutan yang datang dari pemadanan pada outcome pra-perlakuan.
*
* EKSPLORASI. Belum masuk paper. Tidak menulis tabel apa pun.
* Output: 2. log/AUDIT_18_onset_riskset_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_18_onset_riskset_nb2005.log", replace text
di _dup(78) "="
di "AUDIT_18_onset_riskset_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel dibangun persis seperti AUDIT_06 / 72, supaya angkanya bisa dibandingkan
* baris demi baris.
*-------------------------------------------------------------------------------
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

*-------------------------------------------------------------------------------
* A. REPLIKASI. Harus persis sama dengan AUDIT_06, kalau tidak, hentikan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. REPLIKASI SPESIFIKASI BERLAKU (harus = AUDIT_06)"
di _dup(78) "="
forvalues g = 0/1 {
    qui reghdfe conflict_any D if matched == 1 & ever_pre == `g', ///
        absorb(sv sw) vce(cluster village_code)
    local lab = cond(`g' == 0, "onset (tanpa riwayat)", "kelanjutan (ada riwayat)")
    di as text "  A`g' current_everpre`g' = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N) "   `lab'"
}

*-------------------------------------------------------------------------------
* B. HIMPUNAN BERISIKO. Sebuah observasi berisiko mengalami konflik PERTAMA
*    kalau belum ada konflik pada gelombang mana pun sebelumnya di dalam jendela
*    pasangan itu. Aturan ini berlaku simetris untuk desa terpapar dan pembanding.
*    Hasilnya: semua gelombang damai plus gelombang konflik pertama dipertahankan,
*    gelombang sesudah konflik pertama dibuang.
*-------------------------------------------------------------------------------
sort sv rel
by sv: gen int cum_prior = sum(conflict_any) - conflict_any
gen byte atrisk = (cum_prior == 0)

di _n _dup(78) "="
di "B. SEBERAPA BESAR MASALAHNYA"
di _dup(78) "="
qui count if matched == 1 & ever_pre == 0
local n_all = r(N)
qui count if matched == 1 & ever_pre == 0 & atrisk == 0
local n_drop = r(N)
di as text "  B1 onsetarm_obs_total      = `n_all'"
di as text "  B2 onsetarm_obs_postonset  = `n_drop'"
di as text "  B3 onsetarm_share_dropped  = " %6.4f `n_drop'/`n_all'
qui count if matched == 1 & ever_pre == 0 & atrisk == 0 & treated == 1
di as text "  B4 onsetarm_postonset_treated = " r(N)
qui count if matched == 1 & ever_pre == 0 & atrisk == 0 & treated == 0
di as text "  B5 onsetarm_postonset_control = " r(N)
* berapa desa-gempa yang kehilangan setidaknya satu gelombang
preserve
    qui keep if matched == 1 & ever_pre == 0
    qui bysort sv: egen byte lost = max(atrisk == 0)
    qui keep sv lost treated
    qui duplicates drop
    qui count
    local nsv = r(N)
    qui count if lost == 1
    di as text "  B6 onsetarm_pairs_total    = `nsv'"
    di as text "  B7 onsetarm_pairs_affected = " r(N) "   (" %5.3f r(N)/`nsv' ")"
restore

*-------------------------------------------------------------------------------
* C. ONSET PADA HIMPUNAN BERISIKO YANG BENAR
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. ONSET, RISK SET ALA BAZZI-BLATTMAN"
di _dup(78) "="
qui reghdfe conflict_any D if matched == 1 & ever_pre == 0 & atrisk == 1, ///
    absorb(sv sw) vce(cluster village_code)
di as text "  C1 onset_riskset          = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
    %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N)
qui reghdfe conflict_any D if matched == 1 & ever_pre == 0 & atrisk == 1, ///
    absorb(sv sw) vce(cluster stack_id)
di as text "  C2 onset_riskset_eqclust  = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
    %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  klaster = " e(N_clust)

* laju mentah pada himpunan berisiko
qui su conflict_any if matched == 1 & ever_pre == 0 & atrisk == 1 & treated == 0 & post == 1
di as text "  C3 riskset_rate_control_post = " %7.4f r(mean) "   N = " r(N)
qui su conflict_any if matched == 1 & ever_pre == 0 & atrisk == 1 & treated == 1 & post == 1
di as text "  C4 riskset_rate_treated_post = " %7.4f r(mean) "   N = " r(N)

*-------------------------------------------------------------------------------
* D. UJI SELISIH ANTAR LENGAN. Efek tetap tetap spesifik-lengan: sv sudah
*    bersarang dalam lengan menurut konstruksi, sw dibuat per lengan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "D. APAKAH KEDUA LENGAN BERBEDA?"
di _dup(78) "="
gen byte grp = ever_pre
egen gsw = group(grp sw)

di as text "  D-i. pada sampel spesifikasi berlaku"
qui reghdfe conflict_any i.grp#c.D if matched == 1, absorb(sv gsw) vce(cluster village_code)
di as text "    D1 arm0 = " %9.5f _b[0.grp#c.D] "  (" %8.5f _se[0.grp#c.D] ")"
di as text "    D2 arm1 = " %9.5f _b[1.grp#c.D] "  (" %8.5f _se[1.grp#c.D] ")"
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
di as text "    D3 selisih (kelanjutan - onset) = " %9.5f r(estimate) ///
    "  (" %8.5f r(se) ")  p = " %6.4f r(p)

di as text "  D-ii. pada himpunan berisiko untuk lengan onset"
qui reghdfe conflict_any i.grp#c.D if matched == 1 & (grp == 1 | atrisk == 1), ///
    absorb(sv gsw) vce(cluster village_code)
di as text "    D4 arm0 = " %9.5f _b[0.grp#c.D] "  (" %8.5f _se[0.grp#c.D] ")"
di as text "    D5 arm1 = " %9.5f _b[1.grp#c.D] "  (" %8.5f _se[1.grp#c.D] ")"
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
di as text "    D6 selisih (kelanjutan - onset) = " %9.5f r(estimate) ///
    "  (" %8.5f r(se) ")  p = " %6.4f r(p)

*-------------------------------------------------------------------------------
* E. TANPA PEMADANAN. Berapa banyak dari lengan kelanjutan yang berasal dari
*    pemadanan pada outcome pra-perlakuan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "E. DENGAN DAN TANPA PEMADANAN PADA OUTCOME PRA-PERLAKUAN"
di _dup(78) "="
forvalues g = 0/1 {
    local lab = cond(`g' == 0, "onset", "kelanjutan")
    qui reghdfe conflict_any D if ever_pre == `g', absorb(sv sw) vce(cluster village_code)
    di as text "  E`g'a unmatched_`lab' = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N)
}
qui reghdfe conflict_any D if ever_pre == 0 & atrisk == 1, absorb(sv sw) vce(cluster village_code)
di as text "  E2 unmatched_onset_riskset = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
    %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N)

di _n _dup(78) "="
di "AUDIT_18_onset_riskset_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
