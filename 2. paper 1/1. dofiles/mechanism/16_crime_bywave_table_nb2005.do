********************************************************************************
* 16_crime_bywave_table_nb2005.do
* -> 5. output/tables/tab_crime_bywave_nb2005.tex
*
* Descriptive incidence of the four acts of disorder by wave, on the composition
* common sample. Added 2026-09-21: the manuscript's title outcomes (theft,
* robbery, assault) previously appeared in NO descriptive table.
* Input: 4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/16_crime_bywave_table_nb2005.log", replace text
di as text "==== 16_crime_bywave_table  $S_DATE $S_TIME ===="

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
drop if missing(conflict_any) | missing(crime_theft) | missing(crime_robbery) ///
      | missing(crime_assault) | missing(conflict_warga)

di as text "  common-sample village-waves N = " _N
tempvar _tagv
egen `_tagv' = tag(id_parent_2005)
quietly count if `_tagv' == 1
local nvill = r(N)
local nobs = _N
di as text "  villages = `nvill'"

levelsof year_podes, local(WV)

tempname fh
file open `fh' using "5. output/tables/tab_crime_bywave_nb2005.tex", write replace text
file write `fh' "% tab_crime_bywave_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/mechanism/16_crime_bywave_table_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccccc}" _n
file write `fh' "\toprule" _n
file write `fh' "Wave & Communal & \emph{Warga} & Theft & Robbery & Assault \\" _n
file write `fh' " & conflict & subtype & & & \\" _n
file write `fh' "\midrule" _n

foreach w of local WV {
    file write `fh' "`w'"
    foreach v in conflict_any conflict_warga crime_theft crime_robbery crime_assault {
        quietly summarize `v' if year_podes == `w'
        file write `fh' " & " %6.3f (r(mean))
        di as text "    `w' `v' mean = " %7.4f r(mean) "  n=" %8.0f r(N)
    }
    file write `fh' " \\" _n
}

file write `fh' "\midrule" _n
file write `fh' "All waves"
foreach v in conflict_any conflict_warga crime_theft crime_robbery crime_assault {
    quietly summarize `v'
    file write `fh' " & " %6.3f (r(mean))
}
file write `fh' " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{6}{p{0.92\textwidth}}{\footnotesize Share of village-waves reporting each act in the preceding twelve months, on the composition common sample: village-waves inside the medium and high seismic-hazard zones for which all five outcomes are non-missing. Communal conflict is the composite mass-brawl measure; \emph{warga} is the civilian-versus-civilian subtype whose wording is near-stable across waves; theft, robbery and assault are items 01, 02 and 04 of the same security module. \$N = \$ " %12.0fc (`nobs') " village-waves, `nvill' villages.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di as text _n "  tabel ditulis: 5. output/tables/tab_crime_bywave_nb2005.tex"
di as text "16_crime_bywave_table_nb2005.do DONE $S_DATE $S_TIME"
log close
