version 19
clear all
set more off
set linesize 250
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_02_vars_nb2005.log", replace text

di as text "=== variabel analysis_panel_nb2005.dta ==="
use "4. cleandata/analysis_panel_nb2005.dta", clear
qui ds
di as text "  AUDIT panel_nvars = " wordcount("`r(varlist)'")
foreach v of varlist * {
    if !strmatch("`v'","bxw_*") & !strmatch("`v'","b0_*") di as text "  VAR `v'"
}
di as text "  --- b0_* dan bxw_* (jumlah saja) ---"
qui ds b0_*
di as text "  AUDIT n_b0 = " wordcount("`r(varlist)'")
qui ds bxw_*
di as text "  AUDIT n_bxw = " wordcount("`r(varlist)'")

di as text _newline "=== variabel podes_mmi_native_b2005.dta ==="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
foreach v of varlist * {
    if strmatch("`v'","*mmi*") | strmatch("`v'","*pga*") | strmatch("`v'","*treat*") ///
       | strmatch("`v'","*krb*") | strmatch("`v'","*sample*") di as text "  VARN `v'"
}
log close
