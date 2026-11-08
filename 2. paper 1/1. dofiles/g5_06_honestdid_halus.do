********************************************************************************
* g5_06_honestdid_halus.do
* EKSPLORATIF E25 (log_deviasi.md, 8 Nov 2026): HonestDiD untuk rata-rata enam bin
* sesudah gempa (target sama dengan PAP), grid relative magnitudes halus
* (Mbar 0-1, langkah 0.05) dan smoothness restriction (DeltaSD).
* Output: 5. output/tables/g5_06_honestdid_halus.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/g5_06_honestdid_halus.log", replace text

import delimited using "5. output/tables/g4_01_es_bV.csv", clear varnames(1)
count
assert r(N) == 11
mkmat b, matrix(bt)
matrix b = bt'
ds bin b, not
local vv `r(varlist)'
mkmat `vv', matrix(V)
matrix l_vec = (1/6 \ 1/6 \ 1/6 \ 1/6 \ 1/6 \ 1/6)

honestdid, pre(1/5) post(6/11) b(b) vcov(V) l_vec(l_vec) delta(rm) mvec(0(0.05)1) gridPoints(1000)
mata: CI = `s(HonestEventStudy)'.CI
mata: st_matrix("CI", CI)
honestdid, pre(1/5) post(6/11) b(b) vcov(V) l_vec(l_vec) delta(sd) mvec(0 0.001 0.002 0.005)
mata: CI2 = `s(HonestEventStudy)'.CI
mata: st_matrix("CI2", CI2)

clear
svmat CI
rename (CI1 CI2 CI3) (mbar lb ub)
gen str2 jenis = "rm"
tempfile rm
save `rm'
clear
svmat CI2
rename (CI21 CI22 CI23) (mbar lb ub)
gen str2 jenis = "sd"
append using `rm'
export delimited using "5. output/tables/g5_06_honestdid_halus.csv", replace
list, clean
log close
