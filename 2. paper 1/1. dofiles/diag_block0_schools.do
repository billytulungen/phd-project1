********************************************************************************
* diag_block0_schools.do
* Follow-up to diag_block0_pre.do. The 2008 SD-swasta component is 35.9% missing,
* which after the collapse fix would make n_schl_prm missing for ~38% of 2008 and
* therefore drop ~38% of wave 2011 from every $ctrl_base regression (L_ of 2008).
* QUESTION: is 36% missing normal for the private-school component, or is 2008 an
* artifact? Compare the missing rate of the SD private component across waves.
* If neighbours are ~0% missing, 2008 is a coding artifact and "missing = zero"
* is defensible. If neighbours are also high, missing is a real survey feature.
* Read-only, aggregate output only.
* Output: 2. log/diag_block0_schools.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_schools.log", replace text

di as text "==== SD private-component missingness across waves — $S_DATE $S_TIME ===="

* wave | file | public var | private var   (per verified layout mapping)
*  2005 | podes05 | r601bk2  | r601bk3
*  2008 | podes08 | r601b_2  | r601b_3
*  2011 | podes11 | r701bk2  | r701bk3
*  2014 | podes14 | r701b_k2 | r701b_k3
*  2018 | podes18 | r701ck2  | r701ck3   (2018 letter scheme: c = SD/MI)
*  2021 | podes21 | r701dk2  | r701dk3   (2021 scheme: d = SD)  <- code wrongly uses c

capture program drop _chk
program define _chk
    args wave pub prv
    * raw PODES ships several of these as strings; the cleaner destrings too
    capture confirm string variable `pub'
    if !_rc quietly destring `pub', replace
    capture confirm string variable `prv'
    if !_rc quietly destring `prv', replace
    quietly count
    local tot = r(N)
    quietly count if mi(`pub')
    local mpub = r(N)
    quietly count if mi(`prv')
    local mprv = r(N)
    quietly count if `prv' == 0 & !mi(`prv')
    local zprv = r(N)
    quietly count if mi(`pub') + mi(`prv') > 0
    local msum = r(N)
    di as text "  `wave': N=`tot'"
    di as text "     public  `pub' missing = `mpub'  (" %5.3f `mpub'/`tot' ")"
    di as text "     private `prv' missing = `mprv'  (" %5.3f `mprv'/`tot' ")"
    di as text "     private `prv' == 0    = `zprv'  (" %5.3f `zprv'/`tot' ")"
    di as text "     SUM would be missing  = `msum'  (" %5.3f `msum'/`tot' ")"
end

di as text _newline "-- 2005 --"
use "00. rawdata/PODES/PODES 2005/podes05.dta", clear
_chk 2005 r601bk2 r601bk3

di as text _newline "-- 2008 (the suspect) --"
use "00. rawdata/PODES/PODES 2008/podes08.dta", clear
_chk 2008 r601b_2 r601b_3

di as text _newline "-- 2011 --"
use "00. rawdata/PODES/PODES 2011/podes11.dta", clear
_chk 2011 r701bk2 r701bk3

di as text _newline "-- 2014 --"
use "00. rawdata/PODES/PODES 2014/podes14.dta", clear
_chk 2014 r701b_k2 r701b_k3

di as text _newline "-- 2018 (letter c = SD/MI in 2018 scheme) --"
use "00. rawdata/PODES/PODES 2018/podes18.dta", clear
_chk 2018 r701ck2 r701ck3

di as text _newline "-- 2021 (letter d = SD; code wrongly reads c = RA/BA) --"
use "00. rawdata/PODES/PODES 2021/podes21_desa_2.dta", clear
capture _chk 2021 r701dk2 r701dk3
if _rc di as error "  r701dk2/dk3 not in podes21_desa_2.dta — check file split"

di as text _newline "==== INTERPRETATION ===================================================="
di as text "  If 2008 private-missing is FAR above its neighbours, 2008 is an"
di as text "  artifact -> 'missing private = 0' is defensible."
di as text "  If all waves are similar, missing is a real survey feature and the"
di as text "  honest fix is to let it propagate (and accept the wave-2011 loss)."

di as text _newline "==== diag_block0_schools.do DONE $S_DATE $S_TIME ===="
log close
