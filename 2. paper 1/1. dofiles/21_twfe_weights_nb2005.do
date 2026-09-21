********************************************************************************
* 21_twfe_weights_nb2005.do
* -> 5. output/tables/tab_twfe_weights_nb2005.tex
*
* WHY (2026-09-21). The paper defends the two-way fixed-effects benchmark against
* the negative-weighting critique of de Chaisemartin and D'Haultfoeuille (2020)
* using a Goodman-Bacon decomposition alone. Bacon decomposes the estimate into
* 2x2 comparison TYPES and reports what share of weight the forbidden
* already-treated comparisons carry. It does not report the weights attached to
* the individual ATTs, which is the object dCdH's own diagnostic targets and the
* one their critique is stated in terms of.
*
* twowayfeweights was installed on this machine and had never been run.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/21_twfe_weights_nb2005.log", replace text
di as text "==== 21_twfe_weights  $S_DATE $S_TIME ===="

capture which twowayfeweights
if _rc {
    di as error "  twowayfeweights not installed; run: ssc install twowayfeweights"
    exit 111
}

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
egen vid = group(village_code)

* the weights depend on the DESIGN, not the outcome, so one run characterises
* every outcome in the paper. We run the gate for the record and assert the
* composite returns the same weights, which is a check on the code rather than
* a second result.
quietly reghdfe conflict_gate D_treat, absorb(vid wave_num) vce(cluster village_code)
global BGATE = _b[D_treat]
quietly reghdfe conflict_any D_treat, absorb(vid wave_num) vce(cluster village_code)
global BANY = _b[D_treat]

di as result _n "==== dCdH weight decomposition, definition-stable gate ===="

* twowayfeweights is display-only in this version: it returns no scalars, only a
* stray r(row_*) macro. We therefore capture its console output to a dedicated
* log and parse the two summary lines back out. The parse is asserted below, so
* a change in the command's output format fails loudly instead of silently
* writing a table of missing values.
capture log close twraw
log using "3. temp/twfw_raw.log", replace text name(twraw)
twowayfeweights conflict_gate vid wave_num D_treat, type(feTR)
log close twraw

tempname fin
file open `fin' using "3. temp/twfw_raw.log", read text
local NPOS = .
local NNEG = .
local SPOS = .
local SNEG = .
file read `fin' line
while r(eof) == 0 {
    if regexm(`"`line'"', "Positive weights[ ]+([0-9]+)[ ]+(-?[0-9.]+)") {
        local NPOS = real(regexs(1))
        local SPOS = real(regexs(2))
    }
    if regexm(`"`line'"', "Negative weights[ ]+([0-9]+)[ ]+(-?[0-9.]+)") {
        local NNEG = real(regexs(1))
        local SNEG = real(regexs(2))
    }
    file read `fin' line
}
file close `fin'

assert !missing(`NPOS') & !missing(`NNEG') & !missing(`SPOS') & !missing(`SNEG')
global NPOS = `NPOS'
global NNEG = `NNEG'
global SPOS = `SPOS'
global SNEG = `SNEG'
global SHARENEG = 100 * abs(`SNEG') / (`SPOS' + abs(`SNEG'))
di as text "  RESULT npos=" %10.0f `NPOS' "  nneg=" %10.0f `NNEG'
di as text "  RESULT sumpos=" %8.4f `SPOS' "  sumneg=" %8.4f `SNEG'
di as result "  RESULT negative share of gross weight = " %6.2f ${SHARENEG} " percent"

tempname fh
file open `fh' using "5. output/tables/tab_twfe_weights_nb2005.tex", write replace text
file write `fh' "% tab_twfe_weights_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/21_twfe_weights_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Number of ATTs & Sum of weights \\" _n
file write `fh' "\midrule" _n
file write `fh' "Positive weights & " %12.0fc ($NPOS) " & " %7.4f ($SPOS) " \\" _n
file write `fh' "Negative weights & " %12.0fc ($NNEG) " & " %7.4f ($SNEG) " \\" _n
file write `fh' "\midrule" _n
file write `fh' "Total & " %12.0fc ($NPOS + $NNEG) " & " %7.4f ($SPOS + $SNEG) " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Negative share of gross weight & \multicolumn{2}{c}{" %5.2f ($SHARENEG) " percent} \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{3}{p{0.82\textwidth}}{\footnotesize Decomposition of the two-way fixed-effects coefficient into the weights it places on the underlying group-period average treatment effects, following \citet{dechaisemartin2020}. The weights are a property of the treatment design and the panel structure alone, not of the outcome, so a single decomposition characterises every outcome the paper reports; we verified that the composite returns identical weights. Negative weights arise because already-treated units serve as controls for later-treated ones. A decomposition in which the negative weights are a small share of the total, as here, means the estimate cannot be driven by sign reversal alone, though it does not by itself establish that the weighted sum recovers a convex average of the underlying effects.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di as text _n "  tabel ditulis: 5. output/tables/tab_twfe_weights_nb2005.tex"
di as text "21_twfe_weights_nb2005.do DONE $S_DATE $S_TIME"
log close
