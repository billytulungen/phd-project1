********************************************************************************
* 80_onset_local_geography_nb2005.do
*
* KEBERATAN YANG DIJAWAB (referee, komentar utama 1). Pada lengan onset luaran
* pra-perlakuan nol menurut konstruksi, sehingga isi pengidentifikasi mendekati
* lintas-seksi: yang harus dipercaya adalah bahwa desa di atas dan di bawah MMI VI
* dalam gempa yang sama punya risiko onset sebanding. Guncangan terealisasi TIDAK
* ditugaskan acak; ia bervariasi dengan jarak ke rupture, topografi, dan pola
* permukiman. Padanan yang ada hanya menyamakan populasi, jalan, dan pos polisi,
* yang bukan penentu MMI.
*
* YANG DIKERJAKAN. Membangun pembanding yang benar-benar lokal secara spasial:
*   (a) caliper jarak 30/20/10 km antara desa terpapar dan pembandingnya
*   (b) efek tetap gempa x provinsi x gelombang, bukan gempa x gelombang ditambah
*       provinsi x gelombang secara terpisah
*   (c) efek tetap gempa x sel grid 25 km x gelombang
*   (d) kontrol jarak episentrum
* Semua di bawah klasifikasi riwayat penuh dari 79.
*
* YANG TIDAK BISA DIKERJAKAN dan harus dinyatakan: Vs30, elevasi, kemiringan, kelas
* tanah, dan night lights tidak tersedia di proyek ini, jadi pembanding lokal ini
* geografis dan geometris, bukan geofisika penuh.
*
* Output: 2. log/80_onset_local_geography_nb2005.log
*         5. output/tables/tab_onset_local_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/80_onset_local_geography_nb2005.log", replace text
di _dup(78) "="
di "80_onset_local_geography_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel seperti 79 (riwayat penuh), ditambah geografi.
*-------------------------------------------------------------------------------
import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 d_epi_km d_opp_km cell25 cal30 cal20 cal10
tempfile geo
save `geo'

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
merge m:1 event_id id_parent_2003 using `geo', keep(master match) nogenerate
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset

* bendera riwayat penuh, dihitung sebelum jendela dipotong
egen sv_all = group(event_id village_code)
gen _fullpre = conflict_any if rel < 0
bysort sv_all: egen ever_pre_full = max(_fullpre)
replace ever_pre_full = 0 if missing(ever_pre_full)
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
gen str2 prov2 = substr(id_parent_2003, 1, 2)
egen prov_id = group(prov2)
egen spw = group(stack_id prov_id wave_num)
egen cellid = group(stack_id cell25)
egen scw = group(cellid wave_num)

gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv_all: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
egen mcell = group(stack_id pre_conf_m1 ever_pre_full pop_t road_b pol_b)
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

*-------------------------------------------------------------------------------
* Diagnostik pemisahan geografis: seberapa jauh pembanding sebenarnya?
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. SEBERAPA LOKAL PEMBANDING YANG SEKARANG DIPAKAI"
di _dup(78) "="
preserve
    keep if rel == -1 & matched == 1 & ever_pre_full == 0
    foreach g in 1 0 {
        local lab = cond(`g'==1, "terpapar", "pembanding")
        quietly summarize d_epi_km if treated == `g', detail
        di as text "  `lab': jarak episentrum p50 = " %6.1f r(p50) " km, p90 = " %6.1f r(p90) " km"
        quietly summarize d_opp_km if treated == `g', detail
        di as text "  `lab': jarak ke desa berstatus berlawanan terdekat p50 = " %6.1f r(p50) " km"
    }
    foreach k in 30 20 10 {
        quietly count if treated == 1
        local nt = r(N)
        quietly count if treated == 1 & cal`k' == 1
        di as text "  RESULT terpapar dengan pembanding dalam `k' km = " r(N) " dari " `nt' ///
            " (" %5.1f 100*r(N)/`nt' " persen)"
    }
restore

*-------------------------------------------------------------------------------
* B. ESTIMASI ONSET DI BAWAH PEMBANDING YANG SEMAKIN LOKAL
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. ONSET, PEMBANDING SEMAKIN LOKAL (semua riwayat penuh)"
di _dup(78) "="

capture program drop _run
program define _run, rclass
    syntax , IF(string) ABSorb(string) TAG(string)
    capture quietly reghdfe conflict_any D if `if', absorb(`absorb') vce(cluster village_code)
    if _rc {
        di as error "    `tag' gagal, rc=" _rc
        return scalar ok = 0
        exit
    }
    return scalar b  = _b[D]
    return scalar se = _se[D]
    return scalar p  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    return scalar N  = e(N)
    quietly reghdfe conflict_any D if `if', absorb(`absorb') vce(cluster stack_id)
    return scalar seq = _se[D]
    return scalar pq  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    return scalar ok = 1
end

local base "matched == 1 & ever_pre_full == 0"

_run, if("`base'") absorb(sv sw) tag(c1)
local b1 = r(b) 
local s1 = r(se) 
local p1 = r(p) 
local q1 = r(pq) 
local n1 = r(N)
di as text "  RESULT c1 baseline (event x wave)      = " %8.5f `b1' " (" %7.5f `s1' ")  p=" %6.4f `p1' "  pq=" %6.4f `q1' "  N=" `n1'

_run, if("`base' & cal30 == 1") absorb(sv sw) tag(c2)
local b2 = r(b) 
local s2 = r(se) 
local p2 = r(p) 
local q2 = r(pq) 
local n2 = r(N)
di as text "  RESULT c2 caliper 30 km                = " %8.5f `b2' " (" %7.5f `s2' ")  p=" %6.4f `p2' "  pq=" %6.4f `q2' "  N=" `n2'

_run, if("`base' & cal20 == 1") absorb(sv sw) tag(c3)
local b3 = r(b) 
local s3 = r(se) 
local p3 = r(p) 
local q3 = r(pq) 
local n3 = r(N)
di as text "  RESULT c3 caliper 20 km                = " %8.5f `b3' " (" %7.5f `s3' ")  p=" %6.4f `p3' "  pq=" %6.4f `q3' "  N=" `n3'

_run, if("`base' & cal10 == 1") absorb(sv sw) tag(c4)
local b4 = r(b) 
local s4 = r(se) 
local p4 = r(p) 
local q4 = r(pq) 
local n4 = r(N)
di as text "  RESULT c4 caliper 10 km                = " %8.5f `b4' " (" %7.5f `s4' ")  p=" %6.4f `p4' "  pq=" %6.4f `q4' "  N=" `n4'

_run, if("`base'") absorb(sv spw) tag(c5)
local b5 = r(b) 
local s5 = r(se) 
local p5 = r(p) 
local q5 = r(pq) 
local n5 = r(N)
di as text "  RESULT c5 event x province x wave FE    = " %8.5f `b5' " (" %7.5f `s5' ")  p=" %6.4f `p5' "  pq=" %6.4f `q5' "  N=" `n5'

_run, if("`base'") absorb(sv scw) tag(c6)
local b6 = r(b) 
local s6 = r(se) 
local p6 = r(p) 
local q6 = r(pq) 
local n6 = r(N)
di as text "  RESULT c6 event x grid25 x wave FE      = " %8.5f `b6' " (" %7.5f `s6' ")  p=" %6.4f `p6' "  pq=" %6.4f `q6' "  N=" `n6'

*-------------------------------------------------------------------------------
* C. Sisa variasi perlakuan di tiap tingkat penyerapan.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. SISA VARIASI PERLAKUAN (R2 dari meregresi D pada efek tetap)"
di _dup(78) "="
quietly summarize D if `base'
local vD = r(Var)
foreach spec in "sv sw" "sv spw" "sv scw" {
    quietly reghdfe D if `base', absorb(`spec') residuals(_r)
    quietly summarize _r if `base'
    di as text "    absorb(`spec'): sisa varians D = " %6.4f r(Var)/`vD' " dari total"
    drop _r
}

di _n _dup(78) "="
di "80_onset_local_geography_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
