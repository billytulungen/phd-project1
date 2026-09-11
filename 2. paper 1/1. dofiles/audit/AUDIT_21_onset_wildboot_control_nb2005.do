********************************************************************************
* AUDIT_21_onset_wildboot_control_nb2005.do
* AUDIT_20 menemukan lengan onset TIDAK lolos wild cluster bootstrap tingkat
* gempa (p = 0,168) pada himpunan berisiko. Sebelum menyalahkan koreksi risk set,
* uji yang sama harus dijalankan pada SAMPEL PAPER YANG SEKARANG. Kalau kedua
* versi sama-sama gagal, masalahnya bukan koreksi risk set melainkan prosedur
* inferensi tingkat gempa mana yang dipakai.
*
* Pembanding di paper: agregasi per gempa dengan bobot desa terpapar dan block
* bootstrap, +0,0078 (0,0028), p = 0,011. Itu prosedur berbeda dari wild cluster
* bootstrap pada regresi terkumpul, dan perbedaannya harus dilaporkan.
*
* EKSPLORASI. Belum masuk paper. Tidak menulis tabel.
* Output: 2. log/AUDIT_21_onset_wildboot_control_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_21_onset_wildboot_control_nb2005.log", replace text
di _dup(78) "="
di "AUDIT_21_onset_wildboot_control_nb2005.do  START  $S_DATE $S_TIME"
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

keep if matched == 1 & ever_pre == 0

*-------------------------------------------------------------------------------
* (1) SAMPEL PAPER SEKARANG: semua gelombang, tanpa koreksi risk set
* (2) SAMPEL RISK SET
* Untuk keduanya: klaster desa, klaster gempa, dan wild cluster bootstrap Webb.
*-------------------------------------------------------------------------------
foreach v in 1 2 {
    if `v' == 1 {
        local cond ""
        local lab "SAMPEL PAPER SEKARANG (semua gelombang)"
    }
    else {
        local cond "if atrisk == 1"
        local lab "SAMPEL RISK SET (buang gelombang pasca-konflik pertama)"
    }
    di _n _dup(78) "="
    di "`lab'"
    di _dup(78) "="

    qui reghdfe conflict_any D `cond', absorb(sv sw) vce(cluster village_code)
    di as text "    V`v'_1 klaster desa   = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "   N = " e(N)

    qui reghdfe conflict_any D `cond', absorb(sv sw) vce(cluster stack_id)
    di as text "    V`v'_2 klaster gempa  = " %9.5f _b[D] "  (" %8.5f _se[D] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "   klaster = " e(N_clust)

    * boottest butuh satu FE terserap saja; sw masuk sebagai dummy
    qui areg conflict_any D i.sw `cond', absorb(sv) cluster(stack_id)
    di as text "    V`v'_3 areg, klaster gempa = " %9.5f _b[D] "  (" %8.5f _se[D] ")"
    capture noisily boottest (D = 0), reps(9999) weighttype(webb) nograph seed(20260906)
    if !_rc {
        di as text "    V`v'_4 wild bootstrap p = " %6.4f r(p)
        capture matrix CI = r(CI)
        if !_rc di as text "    V`v'_5 wild CI = [" %8.5f CI[1,1] ", " %8.5f CI[1,2] "]"
    }
    else di as error "    boottest gagal, rc = " _rc
}

di _n _dup(78) "="
di "AUDIT_21_onset_wildboot_control_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
