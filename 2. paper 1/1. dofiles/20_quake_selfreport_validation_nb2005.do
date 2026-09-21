********************************************************************************
* 20_quake_selfreport_validation_nb2005.do
* -> 5. output/tables/tab_quake_selfreport_nb2005.tex
*
* WHY (2026-09-21). The paper's deepest measurement vulnerability is that USGS
* ShakeMap coverage for this catalogue breaks at 2013: before it, the products
* are model reconstructions built years after the event, with no stations; from
* 2013 they are instrumental. The paper discloses this and can do nothing about
* it, because it has no independent measure of whether a village was actually
* shaken.
*
* It does have one, and it was never used. PODES asks every village, in every
* wave from 2008, whether an earthquake occurred there over the recall window
* (r513d_2 in 2008, r60104k2 in 2011, r601d_k2 in 2014, r601dk2 in 2018/2021/2024).
* That is the village's own report, collected independently of USGS.
*
* This file asks whether the ShakeMap treatment predicts the village's own
* report, and whether it does so WORSE in the reconstructed era than in the
* instrumental one. A stable relationship across the break is the strongest
* available answer to the provenance objection; an unstable one quantifies it
* honestly.
*
* Regressor is the EPISODIC within-window exposure (D_exposure_interval), not the
* absorbing indicator, because the survey item asks about the window, not about
* history.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/20_quake_selfreport_validation_nb2005.log", replace text
di as text "==== 20_quake_selfreport_validation  $S_DATE $S_TIME ===="

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes quake_self
tempfile q
save `q'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
merge 1:1 id_parent_2005 year_podes using `q', keep(master match) nogenerate
drop if missing(quake_self)
drop if missing(D_exposure_interval)

gen byte era_post2013 = inlist(year_podes, 2018, 2021, 2024)
label define ERA 0 "reconstructed (2008-2014)" 1 "instrumental (2018-2024)"
label values era_post2013 ERA

capture drop prov4
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen _pid = group(prov4)
egen provwave = group(_pid year_podes)

di as result _n "==== A. raw agreement, ShakeMap against the village's own report ===="
foreach e in 0 1 {
    local nm = cond(`e'==0, "reconstructed 2008-2014", "instrumental 2018-2024")
    di as result _n "---- `nm' ----"
    quietly count if era_post2013 == `e'
    di as text "  village-waves = " r(N)
    quietly summarize quake_self if era_post2013 == `e'
    di as text "  RESULT era`e' share reporting a quake      = " %7.4f r(mean)
    quietly summarize D_exposure_interval if era_post2013 == `e'
    di as text "  RESULT era`e' share with ShakeMap MMI>=VI  = " %7.4f r(mean)
    quietly summarize quake_self if era_post2013 == `e' & D_exposure_interval == 1
    global SENS`e' = r(mean)
    di as text "  RESULT era`e' P(reports quake | ShakeMap>=VI) = " %7.4f r(mean) "   n=" %8.0f r(N)
    quietly summarize quake_self if era_post2013 == `e' & D_exposure_interval == 0
    global BASE`e' = r(mean)
    di as text "  RESULT era`e' P(reports quake | no ShakeMap) = " %7.4f r(mean) "   n=" %8.0f r(N)
    global GAP`e' = ${SENS`e'} - ${BASE`e'}
    di as result "  RESULT era`e' RAW GAP = " %7.4f ${GAP`e'}
}

di as result _n "==== B. regression: does ShakeMap exposure predict the village's report? ===="
quietly reghdfe quake_self D_exposure_interval, absorb(village_code year_podes) vce(cluster village_code)
global BALL = _b[D_exposure_interval]
global SALL = _se[D_exposure_interval]
global NALL = e(N)
di as text "  RESULT pooled b=" %9.5f _b[D_exposure_interval] " (" %8.5f _se[D_exposure_interval] ")  N=" %9.0f e(N)

foreach e in 0 1 {
    quietly reghdfe quake_self D_exposure_interval if era_post2013 == `e', ///
        absorb(village_code year_podes) vce(cluster village_code)
    global B`e' = _b[D_exposure_interval]
    global S`e' = _se[D_exposure_interval]
    global N`e' = e(N)
    di as text "  RESULT era`e' b=" %9.5f _b[D_exposure_interval] " (" %8.5f _se[D_exposure_interval] ")  N=" %9.0f e(N)
}

* formal test of era equality, interacted
quietly reghdfe quake_self c.D_exposure_interval##i.era_post2013, ///
    absorb(village_code year_podes) vce(cluster village_code)
quietly test 1.era_post2013#c.D_exposure_interval
global PDIFF = r(p)
di as result "  RESULT era difference p = " %6.4f r(p)

tempname fh
file open `fh' using "5. output/tables/tab_quake_selfreport_nb2005.tex", write replace text
file write `fh' "% tab_quake_selfreport_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/20_quake_selfreport_validation_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Reconstructed & Instrumental & All \\" _n
file write `fh' " & 2008--2014 & 2018--2024 & waves \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel A. Raw agreement}} \\" _n
file write `fh' "P(village reports a quake \(\mid\) ShakeMap MMI\(\geq\)VI) & " %6.3f ($SENS0) " & " %6.3f ($SENS1) " & \\" _n
file write `fh' "P(village reports a quake \(\mid\) no ShakeMap MMI\(\geq\)VI) & " %6.3f ($BASE0) " & " %6.3f ($BASE1) " & \\" _n
file write `fh' "\quad difference & " %6.3f ($GAP0) " & " %6.3f ($GAP1) " & \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel B. Village and wave fixed effects}} \\" _n
file write `fh' "ShakeMap MMI\(\geq\)VI in the window & " %7.4f ($B0) " & " %7.4f ($B1) " & " %7.4f ($BALL) " \\" _n
file write `fh' " & (" %6.4f ($S0) ") & (" %6.4f ($S1) ") & (" %6.4f ($SALL) ") \\" _n
file write `fh' "Observations & " %10.0fc ($N0) " & " %10.0fc ($N1) " & " %10.0fc ($NALL) " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\(p\), equality of the two eras & \multicolumn{3}{c}{" %6.3f ($PDIFF) "} \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.9\textwidth}}{\footnotesize The outcome is the village's own report, in the PODES disaster block, that an earthquake occurred over the recall window; it is collected independently of USGS. The regressor is episodic ShakeMap exposure at MMI\(\geq\)VI within the same window rather than the absorbing indicator, because the survey item asks about the window and not about history. USGS ShakeMap products for events before 2013 in this catalogue are model reconstructions built years afterwards from no station data; from 2013 they are instrumental. Columns one and two split the panel at that break. A relationship of similar size on both sides is evidence that the reconstructed products carry real information about which villages were shaken; a much weaker one on the left would quantify how much the early treatment is attenuated. Standard errors clustered at the village.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di as text _n "  tabel ditulis: 5. output/tables/tab_quake_selfreport_nb2005.tex"
di as text "20_quake_selfreport_validation_nb2005.do DONE $S_DATE $S_TIME"
log close
