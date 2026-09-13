********************************************************************************
* 74_onset_randomization_inference_nb2005.do
*
* MASALAH. Margin konflik pertama kali bertahan di bawah prosedur agregasi
* tingkat gempa yang paper utamakan (+0,0078, block bootstrap p = 0,011), tetapi
* hanya p = 0,054 di bawah wild cluster bootstrap pada regresi terkumpul. Paper
* saat ini menjawab dengan memilih satu prosedur di atas prosedur lain, dan itu
* adalah adu bootstrap yang bisa diperdebatkan referee.
*
* GAGASAN. Uji randomisasi menjawab pertanyaan yang berbeda dan lebih dekat ke
* desain: dengan jumlah desa terpapar per gempa apa adanya, seberapa mungkin
* efek sebesar ini muncul kalau label "terguncang di atas ambang" disusun ulang
* di antara desa-desa di dalam gempa yang sama? Nullnya menghormati struktur
* penugasan, karena penyusunan ulang dilakukan DI DALAM tiap gempa, bukan lintas
* gempa, dan jumlah desa terpapar tiap gempa dipertahankan.
*
* BATASNYA, dan harus dinyatakan. Desa mana yang melewati MMI VI ditentukan
* geologi dan jarak, bukan undian. Jadi ini uji randomisasi bersyarat pada sampel
* terpadan, bukan relokasi tapak secara penuh seperti uji spasial pada level.
* Ia menjawab "bisakah ini kebetulan mengingat berapa banyak desa yang terpapar
* per gempa", bukan "apakah penugasannya acak".
*
* Output: 2. log/74_onset_randomization_inference_nb2005.log
*         3. temp/onset_ri_draws.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/74_onset_randomization_inference_nb2005.log", replace text
di _dup(78) "="
di "74_onset_randomization_inference_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel dibangun persis seperti 72 / AUDIT_06 supaya angkanya sebanding.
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
egen sw = group(stack_id wave_num)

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

keep if matched == 1 & ever_pre == 0
gen byte D = treated * post

*-------------------------------------------------------------------------------
* A. ESTIMASI SEBENARNYA
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. ESTIMASI SEBENARNYA"
di _dup(78) "="
qui reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
scalar b_act = _b[D]
di as text "  RESULT actual_onset_att = " %9.5f b_act "  (SE " %8.5f _se[D] ")  N = " e(N)

qui levelsof stack_id, local(SL)
di as text "  gempa dalam sampel terpadan = " wordcount("`SL'")

* struktur penugasan: berapa desa terpapar per gempa
preserve
    qui keep if rel == -1
    qui bysort stack_id: egen n_t = total(treated)
    qui bysort stack_id: gen n_all = _N
    qui keep stack_id n_t n_all
    qui duplicates drop
    di as text "  desa terpapar per gempa (ringkasan):"
    qui summarize n_t, detail
    di as text "    min = " r(min) "  p50 = " r(p50) "  maks = " r(max) "  total = " r(sum)
restore

*-------------------------------------------------------------------------------
* B. UJI RANDOMISASI: susun ulang label terpapar DI DALAM tiap gempa,
*    pertahankan jumlah terpapar per gempa. Label konstan dalam desa-gempa.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. UJI RANDOMISASI, PENYUSUNAN ULANG DI DALAM GEMPA"
di _dup(78) "="

* tabel level desa-gempa: satu baris per sv, dengan label aslinya
preserve
    qui keep sv stack_id treated
    qui duplicates drop
    tempfile SVTAB
    qui save `SVTAB'
    qui count
    di as text "  unit desa-gempa yang diacak = " r(N)
restore

tempfile ANALYSIS
qui save `ANALYSIS'

local B = 500
tempname RI
postfile `RI' double bdraw using "3. temp/onset_ri_draws.dta", replace
set seed 20260907

quietly {
    forvalues b = 1/`B' {
        use `SVTAB', clear
        gen double u = runiform()
        * urutkan acak di dalam gempa, lalu berikan label terpapar ke n_t teratas
        bysort stack_id (u): gen long _r = _n
        bysort stack_id: egen double _nt = total(treated)
        gen byte treated_p = (_r <= _nt)
        keep sv treated_p
        tempfile PERM
        save `PERM'

        use `ANALYSIS', clear
        merge m:1 sv using `PERM', keep(master match) nogenerate
        gen byte Dp = treated_p * post
        capture reghdfe conflict_any Dp, absorb(sv sw)
        if !_rc post `RI' (_b[Dp])
    }
}
postclose `RI'

use "3. temp/onset_ri_draws.dta", clear
qui count
local nd = r(N)
qui summarize bdraw
di as text "  draw berhasil = `nd'   rata-rata null = " %9.6f r(mean) "   sd null = " %8.5f r(sd)
di as text "  (rata-rata null harus dekat nol; kalau tidak, samplernya bias)"

qui count if bdraw >= b_act
local ge = r(N)
di as text "  RESULT ri_p_one_sided = " %6.4f `ge'/`nd' "   (`ge' dari `nd' draw >= " %7.5f b_act ")"
qui count if abs(bdraw) >= abs(b_act)
local ab = r(N)
di as text "  RESULT ri_p_two_sided = " %6.4f `ab'/`nd'
_pctile bdraw, p(2.5 97.5)
di as text "  RESULT ri_null_95 = [" %9.6f r(r1) ", " %9.6f r(r2) "]"
_pctile bdraw, p(95)
di as text "  RESULT ri_null_p95 = " %9.6f r(r1)

di _n _dup(78) "="
di "74_onset_randomization_inference_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
