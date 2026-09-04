version 19
unicode encoding set "utf-8"
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_08b_p08_subtypes.log", replace text
use "00. rawdata/PODES/PODES 2008/podes08.dta", clear
foreach v in r1201a r1201ba_ r1201bb_ r1201bf_ {
    capture confirm variable `v'
    if _rc {
        di as error "  TIDAK ADA: `v'"
        continue
    }
    capture confirm string variable `v'
    if !_rc {
        qui gen double _n_`v' = real(`v')
        di as text "  `v' : string"
    }
    else {
        qui gen double _n_`v' = `v'
        di as text "  `v' : numerik"
    }
    qui count if mi(_n_`v')
    di as text "    hilang = " r(N)
    qui su _n_`v'
    di as text "    min = " r(min) "  max = " r(max) "  mean = " %8.5f r(mean)
}
qui count if _n_r1201a == 1
local g = r(N)
di as text "  AUDIT g08 = `g'"
* perlakukan subtipe hilang sebagai nol, sesuai kode produksi
foreach s in ba bb bf {
    qui gen byte _p_`s' = (_n_r1201`s'_ > 0) if !mi(_n_r1201`s'_)
    qui replace _p_`s' = 0 if mi(_n_r1201`s'_)
}
egen byte _comm = rowmax(_p_ba _p_bb _p_bf)
qui count if _n_r1201a == 1 & _comm == 0
di as text "  AUDIT p08_gate_no_communal = " r(N)
di as text "  AUDIT p08_share_no_communal = " %6.4f r(N)/`g'
qui count if _n_r1201a != 1 & _comm == 1
di as text "  AUDIT p08_communal_without_gate = " r(N)
log close
