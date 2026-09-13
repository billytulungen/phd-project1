********************************************************************************
* _combine_dropaceh.do  [2026-09-13]
*
* Menggabungkan dua keluaran per-luaran 08_dropaceh_g6_nb2005.do menjadi satu
* berkas dan CSV yang dibaca coverage/build_dropaceh_table.py.
*
* Kenapa dipecah: delapan panggilan csdid dengan long2 menembus batas satu jam
* sesi server Stata dan dibunuh di tengah jalan tiga kali hari ini. Menjalankan
* tiap luaran terpisah memangkas separuh waktunya dan, karena tiap luaran punya
* jalur postfile sendiri, juga menghapus peluang dua penulis berbagi satu berkas.
*
* Output: 3. temp/dropaceh_g6_nb2005.dta
*         5. output/tables/tab_dropaceh_g6_nb2005.csv
********************************************************************************
version 19
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/_combine_dropaceh.log", replace text

foreach y in conflict_any conflict_warga {
    capture confirm file "3. temp/dropaceh_g6_`y'.dta"
    if _rc {
        di as error "  3. temp/dropaceh_g6_`y'.dta tidak ada."
        di as error "  Jalankan: global DA_ONLY \"`y'\"  lalu 08_dropaceh_g6_nb2005.do"
        exit 601
    }
}

use "3. temp/dropaceh_g6_conflict_any.dta", clear
append using "3. temp/dropaceh_g6_conflict_warga.dta"

* 8 = 2 luaran x 4 spesifikasi. Kalau salah satu invokasi mati di tengah jalan,
* asersi ini menangkapnya di sini, bukan sesudah tabelnya terlanjur dibangun.
qui count
di as text "  baris gabungan = " r(N) "  (harus 8)"
assert _N == 8
qui duplicates report outcome spec
assert r(unique_value) == 8

sort outcome spec
list, sepby(outcome) noobs
save "3. temp/dropaceh_g6_nb2005.dta", replace
export delimited using "5. output/tables/tab_dropaceh_g6_nb2005.csv", replace

di as text _n "==== DONE ===="
log close
