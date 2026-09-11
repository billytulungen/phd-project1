********************************************************************************
* AUDIT_06_onset_share_nb2005.do
* Klaim abstrak: "sembilan dari sepuluh desa terpapar tanpa konflik sebelumnya".
* Dihitung ulang pada desain yang menghasilkan angka onset (+0,0070), yaitu
* DiD terpadan dalam-gempa, bukan pada kerangka staggered.
* Output: 2. log/AUDIT_06_onset_share_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_06_onset_share_nb2005.log", replace text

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
keep id_parent_2003 village_code wave_num conflict_any conflict_warga pop rd_asph police dist_district_cap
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

di as text _newline "==== PANGSA DESA TERPAPAR TANPA KONFLIK SEBELUMNYA ===="

* (a) pasangan desa x gempa terpadan, sisi terpapar
qui count if matched == 1 & treated == 1 & rel == -1
local den = r(N)
qui count if matched == 1 & treated == 1 & rel == -1 & ever_pre == 0
di as text "  AUDIT onset_treated_pairs = `den'"
di as text "  AUDIT onset_treated_pairs_noprior = " r(N)
di as text "  AUDIT onset_share_pairs = " %6.4f r(N)/`den'

* (b) desa unik (satu desa bisa muncul di lebih dari satu gempa)
preserve
    qui keep if matched == 1 & treated == 1
    bysort village_code: egen byte anyprior = max(ever_pre)
    keep village_code anyprior
    duplicates drop
    qui count
    local dv = r(N)
    qui count if anyprior == 0
    di as text "  AUDIT onset_treated_villages = `dv'"
    di as text "  AUDIT onset_treated_villages_noprior = " r(N)
    di as text "  AUDIT onset_share_villages = " %6.4f r(N)/`dv'
restore

* (c) desa-gelombang pasca-perlakuan, yang jadi dasar N di Panel A
qui count if matched == 1 & ever_pre == 0
local a = r(N)
qui count if matched == 1 & ever_pre == 1
di as text "  AUDIT onset_obs_noprior = `a'"
di as text "  AUDIT onset_obs_prior = " r(N)
di as text "  AUDIT onset_share_obs = " %6.4f `a'/(`a' + r(N))

* (d) jumlah gempa dengan dukungan terpadan
qui levelsof stack_id if matched == 1, local(ms)
di as text "  AUDIT onset_matched_events = " wordcount("`ms'")

*-------------------------------------------------------------------------------
* (e) ATT onset itu sendiri. Audit pertama hanya memverifikasi PANGSA-nya,
*     bukan estimasinya, padahal +0,0070 adalah separuh cerita utama paper.
*-------------------------------------------------------------------------------
di as text _newline "==== ATT ONSET, DIESTIMASI ULANG ===="
gen byte D = treated * post
egen sw = group(stack_id wave_num)
di as text "  Panel A, pembelahan menurut riwayat konflik pra-paparan:"
forvalues g = 0/1 {
    qui reghdfe conflict_any D if matched == 1 & ever_pre == `g', absorb(sv sw) vce(cluster village_code)
    local lab = cond(`g' == 0, "tanpa riwayat (onset)", "ada riwayat (kontinuasi)")
    di as text "    AUDIT onsetatt_everpre`g' = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N) "   `lab'"
}
di as text "  Gabungan:"
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' D if matched == 1, absorb(sv sw) vce(cluster village_code)
    di as text "    AUDIT onsetatt_pooled_`y' = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  N = " e(N)
}
qui reghdfe conflict_any D if matched == 1, absorb(sv sw) vce(cluster stack_id)
di as text "    AUDIT onsetatt_pooled_eqcluster = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
    %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "  klaster = " e(N_clust)
di as text "  Laju onset (Panel B):"
qui su conflict_any if matched == 1 & ever_pre == 0 & treated == 0 & post == 1
di as text "    AUDIT onsetrate_control_post = " %7.4f r(mean) "   N = " r(N)
qui su conflict_any if matched == 1 & ever_pre == 0 & treated == 1 & post == 1
di as text "    AUDIT onsetrate_treated_post = " %7.4f r(mean) "   N = " r(N)
log close
