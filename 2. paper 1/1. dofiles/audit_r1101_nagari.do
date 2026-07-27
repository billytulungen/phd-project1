********************************************************************************
* audit_r1101_nagari.do
* LAYOUT AUDIT (read-only): does the PODES 2011 nagari/jorong r1101 block support
* the same warga/desa/suku conflict harmonisation as the desa r1301 block?
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/audit_r1101_nagari.log", replace text

local PDS "00. rawdata/PODES"

di _dup(78) "="
di "r1101 LAYOUT AUDIT   $S_DATE $S_TIME"
di _dup(78) "="

********************************************************************************
* A. Jorong d2: the conflict block
********************************************************************************
di _newline as text "=== A. jorong d2: r1101 block ==="
import dbase "`PDS'/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d2.dbf", ///
    clear case(lower)
di "  obs (jorong records): " _N

cap destring r1101a, replace
di _newline "  A1. gate r1101a (expected 1=Ada perkelahian massal, 2=Tidak):"
tab r1101a, missing

di _newline "  A2. sub-type counts r1101b{a..g}k2 -- non-missing, >0, mean:"
foreach s in a b c d e f g {
    cap confirm variable r1101b`s'k2
    if _rc {
        di "    r1101b`s'k2: DOES NOT EXIST"
        continue
    }
    qui count if !mi(r1101b`s'k2)
    local nn = r(N)
    qui count if r1101b`s'k2 > 0 & !mi(r1101b`s'k2)
    local npos = r(N)
    qui summ r1101b`s'k2
    di "    r1101b`s'k2: nonmiss=`nn'  >0=`npos'  mean=" %6.4f r(mean) "  max=" r(max)
}

di _newline "  A3. are sub-type counts nested inside the gate?"
foreach s in a b c d e f g {
    cap confirm variable r1101b`s'k2
    if _rc continue
    qui count if r1101b`s'k2 > 0 & !mi(r1101b`s'k2) & r1101a != 1
    di "    r1101b`s'k2 > 0 while gate != 1 (should be 0): " r(N)
}
qui count if r1101a == 1
local ngate = r(N)
egen _anysub = rowmax(r1101bak2 r1101bbk2 r1101bck2 r1101bdk2 r1101bek2 r1101bfk2 r1101bgk2)
qui count if r1101a == 1 & (_anysub == 0 | mi(_anysub))
di "    gate==1 but NO sub-type positive (should be 0): " r(N) " / `ngate'"

********************************************************************************
* B. Desa 2011: the reference block, same statistics
********************************************************************************
di _newline as text "=== B. desa 2011: r1301 block (the reference) ==="
use "`PDS'/PODES 2011/podes11.dta", clear
di "  obs (desa records): " _N
cap destring r1301a, replace
di _newline "  B1. gate r1301a:"
tab r1301a, missing
di _newline "  B2. sub-type counts r1301b{1..7}k -- non-missing, >0, mean:"
foreach j in 1 2 3 4 5 6 7 {
    local v ""
    cap confirm variable r1301b`j'k
    if !_rc local v r1301b`j'k
    if "`v'" == "" {
        cap confirm variable r1301b`j'k2
        if !_rc local v r1301b`j'k2
    }
    if "`v'" == "" {
        di "    r1301b`j'k(2): DOES NOT EXIST"
        continue
    }
    cap destring `v', replace
    qui count if !mi(`v')
    local nn = r(N)
    qui count if `v' > 0 & !mi(`v')
    local npos = r(N)
    qui summ `v'
    di "    `v': nonmiss=`nn'  >0=`npos'  mean=" %6.4f r(mean) "  max=" r(max)
}

********************************************************************************
* C. Nagari d2: what IS r1101 there? (the cleaner reads conflict from jorong,
*    but the nagari file also has an r1101 -- confirm they are different blocks)
********************************************************************************
di _newline as text "=== C. nagari d2: r1101/r1102 block ==="
import dbase "`PDS'/PODES 2011/PODES 2011 Nagari/DATA/podes_nagari_2011_d2.dbf", ///
    clear case(lower)
di "  obs (nagari records): " _N
foreach v in r1101a r1101b r1101c r1102k4 r1103 {
    cap confirm variable `v'
    if _rc continue
    di _newline "  `v':"
    tab `v', missing
}
di _newline "  r1102{01..10}k2 positives (a 10-item grid, NOT the 7-type conflict list):"
forvalues j = 1/10 {
    local jj : di %02.0f `j'
    cap confirm variable r1102`jj'k2
    if _rc continue
    cap destring r1102`jj'k2, replace
    qui count if r1102`jj'k2 == 1
    di "    r1102`jj'k2 == 1: " r(N) " / " _N
}

********************************************************************************
* D. Aggregation arithmetic: jorong -> nagari
********************************************************************************
di _newline as text "=== D. how many jorong per nagari? (max-aggregation risk) ==="
import dbase "`PDS'/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d2.dbf", ///
    clear case(lower)
bysort kode_prov kode_kab kode_kec kode_desa: gen int njor = _N
preserve
    bysort kode_prov kode_kab kode_kec kode_desa: keep if _n == 1
    di "  nagari with jorong records: " _N
    summ njor, detail
restore
cap destring r1101a, replace
qui count if r1101a == 1
di _newline "  jorong-level conflict gate rate: " %6.4f r(N)/_N
* nagari-level rate under max aggregation
preserve
    gen byte g = r1101a == 1
    collapse (max) g_max = g (count) nj = g, by(kode_prov kode_kab kode_kec kode_desa)
    qui summ g_max
    di "  nagari-level rate under (max) over jorong: " %6.4f r(mean)
    di "  ratio to jorong-level rate = mechanical inflation from aggregation"
    table nj, stat(mean g_max) stat(count g_max) nototals
restore

di _newline "==== r1101 AUDIT DONE $S_TIME ===="
log close
