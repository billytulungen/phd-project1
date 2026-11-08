********************************************************************************
* g5_01_honestdid.do
* HonestDiD (Rambachan & Roth 2023) untuk studi peristiwa desain global: kepekaan
* rata-rata enam bin sesudah gempa (0-35 bulan) terhadap pelanggaran tren paralel,
* relative magnitudes Mbar = 0, 0.5, 1, 1.5, 2 (PAP v1 bagian 5.4).
* b dan V dari g4_01 (V = kovarians bootstrap urutan, 2.000 ulangan).
* Argumen: suffix ("" untuk aktual, "_UJI" untuk uji kode).
* Output: 5. output/tables/g5_01_honestdid`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/g5_01_honestdid`suf'.log", replace text

import delimited using "5. output/tables/g4_01_es_bV`suf'.csv", clear varnames(1)
* rows/columns ordered: ES_-6 ... ES_-2 (pre, 5), ES_+0 ... ES_+5 (post, 6); reference bin -1 omitted
count
assert r(N) == 11
mkmat b, matrix(bt)
matrix b = bt'
ds bin b, not
local vv `r(varlist)'
mkmat `vv', matrix(V)
matrix l_vec = (1/6 \ 1/6 \ 1/6 \ 1/6 \ 1/6 \ 1/6)
honestdid, pre(1/5) post(6/11) b(b) vcov(V) l_vec(l_vec) delta(rm) mvec(0 0.5 1 1.5 2) gridPoints(1000)
mata: CI = `s(HonestEventStudy)'.CI
mata: st_matrix("CI", CI)
clear
svmat CI
rename (CI1 CI2 CI3) (mbar lb ub)
export delimited using "5. output/tables/g5_01_honestdid`suf'.csv", replace
list
log close
