********************************************************************************
* 42b_event_threshold_table_nb2005.do
* Menulis tabel LaTeX sensitivitas ambang dari hasil 42_event_threshold.
* Tidak mengestimasi ulang apa pun; hanya membaca 3. temp/_thrres.dta.
* Output: 5. output/tables/tab_event_threshold_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/42b_event_threshold_table_nb2005.log", replace text

use "3. temp/_thrres.dta", clear
gsort -thr

file open T using "5. output/tables/tab_event_threshold_nb2005.tex", write replace
file write T "\setlength{\tabcolsep}{3pt}\footnotesize" _n
file write T "\begin{tabular}{lcccccc}" _n
file write T "\toprule" _n
file write T " & \multicolumn{2}{c}{Sample} & \multicolumn{2}{c}{Treated-village-weighted} & \multicolumn{2}{c}{Equal-event mean} \\" _n
file write T "\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}" _n
file write T "Minimum treated villages & Events & Villages & Estimate & \(p\) & Estimate & \(p\) \\" _n
file write T "\midrule" _n

forvalues i = 1/`=_N' {
    local t  = thr[`i']
    local ne = n_events[`i']
    local nv = n_villages[`i']
    local b  : di %7.4f tvw[`i']
    local bp : di %5.3f boot_p[`i']
    local e  : di %7.4f eqmean[`i']
    local ep : di %5.3f eq_p[`i']
    local tag = ""
    if `t' == 20 local tag " (paper)"
    file write T "\(\geq\) `t'`tag' & `ne' & `nv' & \(`b'\) & `bp' & \(`e'\) & `ep' \\" _n
}

file write T "\bottomrule" _n
file write T "\end{tabular}" _n
file close T

di as text "  ditulis: 5. output/tables/tab_event_threshold_nb2005.tex"
type "5. output/tables/tab_event_threshold_nb2005.tex"
log close
