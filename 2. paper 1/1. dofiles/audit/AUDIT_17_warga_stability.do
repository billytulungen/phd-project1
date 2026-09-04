********************************************************************************
* AUDIT_17_warga_stability.do
* Paper menyebut conflict_warga "definition-stable" dan di satu tempat "fully
* comparable across all seven waves". Kode produksi menunjukkan sebaliknya:
*   2002/2005 : warga = (gerbang==1 & jenis UTAMA == antar warga)  <- pilihan tunggal
*   2008+     : warga = (gerbang==1 & cacah warga > 0)             <- cacah apa pun
* Jadi 2005 secara mekanis mengurang-hitung warga ketika beberapa jenis terjadi
* bersamaan. Besarnya tidak teramati di 2005 karena kuesionernya hanya merekam
* jenis utama, tetapi bisa dibatasi dari 2008 yang merekam cacah tiap subtipe.
* Output: 2. log/AUDIT_17_warga_stability.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_17_warga_stability.log", replace text

use "00. rawdata/PODES/PODES 2008/podes08.dta", clear
foreach v in r1201a r1201ba_ r1201bb_ r1201bf_ {
    capture confirm string variable `v'
    if !_rc {
        qui gen double n_`v' = real(`v')
    }
    else qui gen double n_`v' = `v'
    qui replace n_`v' = 0 if mi(n_`v') & "`v'" != "r1201a"
}
qui count if n_r1201a == 1
local gate = r(N)
di as text "  AUDIT w_gate_2008 = `gate'"

* desa dengan cacah warga positif = definisi 2008+
qui count if n_r1201a == 1 & n_r1201ba_ > 0
local anyw = r(N)
di as text "  AUDIT w_any_warga_2008 = `anyw'"

* desa yang warga-nya BUKAN jenis dengan cacah tertinggi: inilah yang akan
* hilang kalau aturan pilihan-tunggal 2005 diterapkan ke data 2008
egen double _maxc = rowmax(n_r1201ba_ n_r1201bb_ n_r1201bf_)
qui count if n_r1201a == 1 & n_r1201ba_ > 0 & n_r1201ba_ < _maxc
local lost = r(N)
di as text "  AUDIT w_warga_not_modal = `lost'"
di as text "  AUDIT w_share_lost_under_2005rule = " %6.4f `lost'/`anyw'

* seri berapa besar bedanya secara level
qui count
local N = r(N)
di as text "  AUDIT w_rate_2008rule = " %7.5f `anyw'/`N'
di as text "  AUDIT w_rate_2005rule_applied = " %7.5f (`anyw'-`lost')/`N'
log close
