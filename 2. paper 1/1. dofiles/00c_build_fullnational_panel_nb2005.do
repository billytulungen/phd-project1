********************************************************************************
* 00c_build_fullnational_panel_nb2005.do
* Bangun panel nasional penuh (tanpa pembatasan KRB) untuk B5.11.
*
* CELAH YANG DITUTUP (2026-08-25). B5.11 (33_fullsample_twfe) membaca
* 4. cleandata/analysis_panel_fullnational_nb2005.dta, tetapi berkas itu hanya
* ada bila 00b_build_analysis_panel_nb2005.do dijalankan dengan $FULLSAMPLE=1,
* dan TIDAK ADA langkah master yang pernah melakukannya. Di mesin penulis
* B5.11 lolos hanya karena panel itu dibangun manual; di mesin bersih ia mati
* r(601). Pembungkus ini menutup celah tersebut.
*
* 00b menyimpan ke berkas berbeda saat $FULLSAMPLE=1, jadi panel in-sample
* (analysis_panel_nb2005.dta) TIDAK tertimpa. Global dibersihkan setelahnya
* supaya langkah berikutnya tidak mewarisi mode penuh.
********************************************************************************
version 19
set more off

local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/00c_build_fullnational_panel_nb2005.log", replace text

di as text "==== [00c] membangun panel nasional penuh (FULLSAMPLE=1) ===="
global FULLSAMPLE = "1"
do "1. dofiles/00b_build_analysis_panel_nb2005.do"
global FULLSAMPLE = ""
di as text "==== [00c] selesai; \$FULLSAMPLE dikosongkan kembali ===="
capture log close
