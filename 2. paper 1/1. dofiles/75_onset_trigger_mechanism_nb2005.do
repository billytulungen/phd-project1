********************************************************************************
* 75_onset_trigger_mechanism_nb2005.do
*
* CELAH YANG DITUTUP. Bukti mekanisme paper menjelaskan penurunan RATA-RATA:
* kapasitas berorganisasi melemah, pencurian naik, kekerasan komunal turun.
* Tetapi hasil utama paper sekarang adalah margin konflik pertama kali, dan
* tidak ada satu pun estimasi yang menghubungkan mekanisme itu ke margin
* tersebut. Kerangka di Bagian teori menyatakan onset bersifat trigger-elastic
* dan bahwa guncangan memasok pemicunya, termasuk kenaikan predasi individual.
* Itu prediksi yang bisa diuji dan belum pernah diuji.
*
* UJINYA. Di dalam desain gempa-yang-sama yang terpadan, belah sampel menurut
* riwayat konflik pra-paparan, lalu estimasi efek paparan pada PENCURIAN di tiap
* lengan. Kalau pencurian naik justru di lengan tanpa riwayat konflik, tempat
* konflik pertama kali muncul, ceritanya tertutup dari ujung ke ujung. Kalau
* pencurian hanya naik di lengan berriwayat, hubungan mekanisme ke onset tidak
* didukung dan itu harus dilaporkan.
*
* Sekunder: apakah efek onset per gempa bergerak searah dengan respons pencurian
* per gempa. Dengan 23 gempa dayanya rendah dan dilaporkan apa adanya.
*
* Output: 2. log/75_onset_trigger_mechanism_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/75_onset_trigger_mechanism_nb2005.log", replace text
di _dup(78) "="
di "75_onset_trigger_mechanism_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Luaran kejahatan berasal dari CSV, sama seperti 39/39b.
*-------------------------------------------------------------------------------
tempfile crime
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
rename id_parent_2005 id_parent_2003
save `crime'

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
keep id_parent_2003 village_code wave_num year_podes conflict_any pop rd_asph police dist_district_cap
merge 1:1 id_parent_2003 year_podes using `crime', keep(master match) nogenerate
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

* riwayat konflik pra-paparan dan pemadanan, persis seperti 72
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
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

* modul kejahatan hanya lima gelombang; batasi ke baris tempat theft terdefinisi
qui count if matched == 1
di as text _n "  baris terpadan (semua luaran) = " r(N)
qui count if matched == 1 & !missing(crime_theft)
di as text "  baris terpadan dengan theft terdefinisi = " r(N)

*-------------------------------------------------------------------------------
* A. UJI UTAMA: efek pada PENCURIAN, dibelah menurut riwayat konflik
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. EFEK PADA PENCURIAN, DIBELAH MENURUT RIWAYAT KONFLIK PRA-PAPARAN"
di _dup(78) "="
forvalues g = 0/1 {
    local lab = cond(`g'==0, "TANPA riwayat (lengan onset)", "ADA riwayat (lengan kelanjutan)")
    di as text _n "  --- `lab' ---"
    foreach y in crime_theft conflict_any crime_robbery {
        capture noisily qui reghdfe `y' D if matched == 1 & ever_pre == `g', ///
            absorb(sv sw) vce(cluster village_code)
        if !_rc {
            di as text "    RESULT g`g'_`y' = " %9.5f _b[D] "  (SE " %8.5f _se[D] ")  p = " ///
                %6.4f 2*ttail(e(df_r), abs(_b[D]/_se[D])) "   N = " e(N)
        }
    }
    qui summarize crime_theft if matched == 1 & ever_pre == `g' & treated == 0 & post == 1
    di as text "    laju pencurian, pembanding pasca = " %7.4f r(mean) "   N = " r(N)
}

*-------------------------------------------------------------------------------
* B. UJI FORMAL: apakah respons pencurian BERBEDA antar lengan?
*    Efek tetap dijaga spesifik-lengan, seperti pada uji selisih margin.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. APAKAH RESPONS PENCURIAN BERBEDA ANTAR LENGAN?"
di _dup(78) "="
gen byte grp = ever_pre
egen gsw = group(grp sw)
qui reghdfe crime_theft i.grp#c.D if matched == 1, absorb(sv gsw) vce(cluster village_code)
di as text "    RESULT theft_arm0 = " %9.5f _b[0.grp#c.D] "  (SE " %8.5f _se[0.grp#c.D] ")"
di as text "    RESULT theft_arm1 = " %9.5f _b[1.grp#c.D] "  (SE " %8.5f _se[1.grp#c.D] ")"
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
di as text "    RESULT theft_arm_diff = " %9.5f r(estimate) "  (SE " %8.5f r(se) ")  p = " %6.4f r(p)

*-------------------------------------------------------------------------------
* C. KOVARIASI TINGKAT GEMPA: apakah gempa yang menaikkan pencurian lebih banyak
*    juga menaikkan onset lebih banyak? Dengan 23 gempa dayanya rendah.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. KOVARIASI PER GEMPA (daya rendah, dilaporkan apa adanya)"
di _dup(78) "="
preserve
    keep if matched == 1 & ever_pre == 0
    qui levelsof stack_id, local(SL)
    tempfile MD
    qui save `MD'
    tempname EV
    postfile `EV' double sid double b_onset double b_theft double n_t using "3. temp/onset_trigger_events.dta", replace
    foreach s of local SL {
        use `MD', clear
        keep if stack_id == `s'
        qui count if treated == 1 & post == 0
        local nt = r(N)
        if `nt' < 10 continue
        capture qui reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
        if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
            di as error "  gempa dilewati, rc=" _rc
            continue
        }
        local bo = _b[D]
        capture qui reghdfe crime_theft D, absorb(sv sw) vce(cluster village_code)
        if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
            di as error "  gempa dilewati, rc=" _rc
            continue
        }
        post `EV' (`s') (`bo') (_b[D]) (`nt')
    }
    postclose `EV'
restore

use "3. temp/onset_trigger_events.dta", clear
qui count
di as text "  gempa dengan kedua estimasi = " r(N)
if r(N) > 3 {
    qui corr b_onset b_theft
    di as text "    RESULT corr_onset_theft = " %7.4f r(rho) "   n = " r(N)
    qui regress b_onset b_theft [aw=n_t]
    di as text "    RESULT slope_onset_on_theft = " %9.5f _b[b_theft] "  (SE " %8.5f _se[b_theft] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[b_theft]/_se[b_theft]))
}

di _n _dup(78) "="
di "75_onset_trigger_mechanism_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
