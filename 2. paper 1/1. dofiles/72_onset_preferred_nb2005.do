********************************************************************************
* 72_onset_preferred_nb2005.do
* Simetri terhadap 71. Divergensi komposisi sudah diuji di bawah counterfactual
* preferensi dan melemah. Kalau paper kini bersandar pada dua pilar setara,
* pilar kedua (onset, ketergantungan-keadaan) harus lolos uji yang sama, kalau
* tidak wasit akan menyerang asimetrinya.
*
* Desain onset SUDAH dalam-gempa secara konstruksi: desa MMI>=VI dibandingkan
* dengan desa yang merasakan gempa yang SAMA di intensitas sub-merusak, terpadan
* pada riwayat konflik dan geografi kasar. Jadi trajektori spesifik-provinsi
* sebagian besar sudah terdiferensiasi. Di sini kita paksakan lebih jauh:
*   (a) tambahkan FE provinsi x gelombang di atas FE tumpukan;
*   (b) batasi pembanding ke provinsi yang SAMA dengan desa terpapar.
* Output: 2. log/72_onset_preferred_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
set seed 42
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/72_onset_preferred_nb2005.log", replace text
di as text "==== Onset di bawah counterfactual preferensi ===="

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
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)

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
qui count if missing(mcell)
di as text "  baris sel kosong (mcell) = " r(N)
replace matched = 0 if missing(mcell)

* [2026-09-13] PENJAGA SEL KOSONG. `egen group()` mengembalikan MISSING kalau
* salah satu komponen kosong, dan `bysort` lalu memperlakukan SELURUH baris
* ber-sel-kosong sebagai SATU kelompok lintas gempa, yang otomatis memuat
* treated dan kontrol sehingga lolos common support tanpa pernah dipadankan.
* Asersi pop_t hanya menutup populasi; road_b dan pol_b didefinisikan
* `if !missing(...)` sehingga tetap bisa kosong. Ini menutup sisanya.

di as text _newline "(0) Dasar, FE tumpukan saja (pembanding untuk baris di bawah)"
qui reghdfe conflict_any D if matched == 1 & ever_pre == 0, absorb(sv sw) vce(cluster village_code)
di as text "  AUDIT O_base = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N = " e(N)

di as text _newline "(a) Tambah FE provinsi x gelombang di atas FE tumpukan"
qui reghdfe conflict_any D if matched == 1 & ever_pre == 0, absorb(sv sw prov#wave_num) vce(cluster village_code)
di as text "  AUDIT O_provwave = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N = " e(N)

di as text _newline "(b) Batasi sel padanan ke provinsi yang sama"
egen mcell_p = group(stack_id prov pre_conf_m1 ever_pre pop_t road_b pol_b)
bysort mcell_p: egen has_tp = max(treated == 1)
bysort mcell_p: egen has_cp = max(treated == 0)
gen byte matched_p = (has_tp == 1 & has_cp == 1)
qui count if missing(mcell_p)
di as text "  baris sel kosong (mcell_p) = " r(N)
replace matched_p = 0 if missing(mcell_p)
qui count if matched_p == 1 & ever_pre == 0
di as text "  AUDIT O_withinprov_N = " r(N)
qui reghdfe conflict_any D if matched_p == 1 & ever_pre == 0, absorb(sv sw) vce(cluster village_code)
di as text "  AUDIT O_withinprov = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N = " e(N)
qui levelsof stack_id if matched_p == 1 & ever_pre == 0, local(sp)
di as text "  AUDIT O_withinprov_events = " wordcount("`sp'")

di as text _newline "(c) Klaster gempa, dua-duanya"
qui reghdfe conflict_any D if matched == 1 & ever_pre == 0, absorb(sv sw prov#wave_num) vce(cluster stack_id)
di as text "  AUDIT O_provwave_eqcl = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  klaster = " e(N_clust)
qui reghdfe conflict_any D if matched_p == 1 & ever_pre == 0, absorb(sv sw) vce(cluster stack_id)
di as text "  AUDIT O_withinprov_eqcl = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  klaster = " e(N_clust)
log close
