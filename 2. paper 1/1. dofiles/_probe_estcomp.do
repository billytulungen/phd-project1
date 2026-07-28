********************************************************************************
* _probe_estcomp.do
* Uji terisolasi: apakah 11_export_estimator_comparison_nb2005.do masih
* menggantung setelah did_imputation dipindah dari 42 kontrol interaksi ke 7
* level baseline? Dijalankan sendiri, BUKAN lewat master, supaya kalau menggantung
* lagi yang hilang hanya menit -- bukan run dua jam untuk kedua kalinya.
********************************************************************************
version 19
clear all
set more off
capture log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_probe_estcomp.log", replace text name(probe)

di "PROBE MULAI $S_DATE $S_TIME"
capture noisily do "1. dofiles/11_export_estimator_comparison_nb2005.do"
di "PROBE rc=" _rc
di "PROBE SELESAI $S_DATE $S_TIME"
capture confirm file "5. output/tables/tab_estimator_comparison.tex"
di "tabel terbentuk? rc=" _rc
log close probe
