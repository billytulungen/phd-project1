********************************************************************************
* diag_panel_equiv_2003_2005.do
* Determine whether the id_parent_2003 "native" panel and the id_parent_2005
* "p2005" panel are the SAME analysis units (relabeling) or genuinely different.
* Decides the regeneration strategy. Output: 2. log/diag_panel_equiv_2003_2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_panel_equiv_2003_2005.log", replace text

di as text "==== NATIVE panel (podes_mmi_native_b2005.dta) ===="
use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "  N obs: " _N
capture confirm variable id_parent_2003
di as text "  has id_parent_2003: " (_rc==0)
capture confirm variable id_parent_2005
di as text "  has id_parent_2005: " (_rc==0)
quietly levelsof village_code, local(vc_native)
local n_native_vc : word count `vc_native'
di as text "  unique village_code: " `n_native_vc'
quietly count if in_sample==1
di as text "  in_sample==1 obs: " r(N)

di as text ""
di as text "==== P2005 panel (podes_mmi_p2005_b2005.dta) ===="
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
di as text "  N obs: " _N
capture confirm variable id_parent_2003
di as text "  has id_parent_2003: " (_rc==0)
capture confirm variable id_parent_2005
di as text "  has id_parent_2005: " (_rc==0)
capture confirm variable village_code
if !_rc {
    quietly levelsof village_code, local(vc_p2005)
    local n_p2005_vc : word count `vc_p2005'
    di as text "  unique village_code: " `n_p2005_vc'
}
capture confirm variable in_sample
if !_rc {
    quietly count if in_sample==1
    di as text "  in_sample==1 obs: " r(N)
}

di as text ""
di as text "==== KEY QUESTION: same village_code universe? ===="
di as text "  (if unique village_code counts match AND CS N=220,575 both, panels are equivalent units)"

di as text ""
di as text "==== DONE ===="
log close
