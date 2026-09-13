********************************************************************************
* _run_dropaceh_warga.do
* Pembungkus: jalankan 08_dropaceh_g6_nb2005.do untuk conflict_warga saja.
*
* Dipecah karena delapan panggilan csdid dengan long2 memakan sekitar enam menit
* masing-masing, jadi satu invokasi menembus batas satu jam sesi server Stata dan
* dibunuh di tengah jalan. Terjadi tiga kali 13 September. Tiap luaran juga menulis
* ke jalur postfile sendiri, jadi tidak ada dua penulis berbagi satu berkas.
*
* Log sendiri dibuka dan ditutup DI SINI, sebelum anaknya dipanggil, supaya
* gerbang Z.1d tidak menandai pembungkus ini sebagai langkah tanpa log. Hasil
* estimasinya ada di log anak, 08_dropaceh_g6_nb2005_conflict_warga.log.
********************************************************************************
version 19
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/_run_dropaceh_warga.log", replace text
di as text "pembungkus _run_dropaceh_warga: DA_ONLY = conflict_warga"
di as text "hasil estimasi ada di 2. log/08_dropaceh_g6_nb2005_conflict_warga.log"
log close
global DA_ONLY "conflict_warga"
do "1. dofiles/08_dropaceh_g6_nb2005.do"
