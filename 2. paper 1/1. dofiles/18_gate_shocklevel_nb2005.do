********************************************************************************
* 18_gate_shocklevel_nb2005.do
* -> 5. output/tables/tab_gate_shocklevel_nb2005.tex
*
* Earthquake-level inference for the DEFINITION-STABLE mass-brawl gate.
* Treatment is assigned by earthquakes, not villages, so village clustering
* overstates precision. This estimates the treated-cohort effect earthquake by
* earthquake and prices uncertainty by resampling whole earthquakes.
* Mirrors 25_composition_shocklevel_nb2005.do, with conflict_gate in place of
* the theft-minus-warga divergence.
* Added 2026-09-21 with 17_gate_primary_nb2005.do.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/18_gate_shocklevel_nb2005.log", replace text
di as text "==== 18_gate_shocklevel  $S_DATE $S_TIME ===="
set seed 42

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 first_event_id onset_wave
tempfile assign
save `assign'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
gen byte nevertreated = missing(first_event_id) | first_event_id == ""

gen onset_year = .
replace onset_year = 2005 if onset_wave == 2
replace onset_year = 2008 if onset_wave == 3
replace onset_year = 2011 if onset_wave == 4
replace onset_year = 2014 if onset_wave == 5
replace onset_year = 2018 if onset_wave == 6
replace onset_year = 2021 if onset_wave == 7
replace onset_year = 2024 if onset_wave == 8

* usable earthquakes: onset wave 2008-2024, at least 20 in-sample first-treated villages
preserve
    keep if !nevertreated & onset_wave >= 3
    bysort first_event_id id_parent_2005: keep if _n == 1
    contract first_event_id onset_year, freq(n_treat)
    keep if n_treat >= 20
    di as text "  usable earthquakes = " _N
    levelsof first_event_id, local(evlist)
restore

tempfile maindata
save `maindata'

tempname EB
postfile `EB' str20 evid double att_gate double n_treat using "3. temp/gate_event.dta", replace
foreach e of local evlist {
    use `maindata', clear
    keep if (first_event_id == "`e'") | nevertreated
    quietly summ onset_year if first_event_id == "`e'", meanonly
    local oy = r(mean)
    gen byte treated  = (first_event_id == "`e'")
    gen byte D_treat  = treated * (year_podes >= `oy')
    egen _tv = tag(village_code) if treated == 1
    quietly count if _tv == 1
    local nt = r(N)
    capture reghdfe conflict_gate D_treat, absorb(village_code year_podes) vce(cluster village_code)
    if _rc {
        di as error "  gempa dilewati, rc=" _rc "  : `e'"
        continue
    }
    post `EB' ("`e'") (_b[D_treat]) (`nt')
}
postclose `EB'

use "3. temp/gate_event.dta", clear
drop if missing(att_gate)
local NE = _N
di as result _n "  RESULT gate events estimated = `NE'"

quietly summ att_gate [aw=n_treat]
local tvw = r(mean)
quietly summ att_gate
local eqm = r(mean)
local eqsd = r(sd)
local eqse = `eqsd'/sqrt(`NE')
local eqt  = `eqm'/`eqse'
local eqp  = 2*ttail(`NE'-1, abs(`eqt'))
di as text "  RESULT gate treated-village-weighted mean = " %8.5f `tvw'
di as text "  RESULT gate equal-event mean = " %8.5f `eqm' "  se=" %8.5f `eqse' "  p=" %6.4f `eqp'
quietly count if att_gate < 0
di as text "  RESULT gate events with negative effect = " r(N) " of `NE'"
local nneg = r(N)

* ---- block bootstrap over whole earthquakes ----
tempname BS
postfile `BS' double bs_tvw using "3. temp/gate_event_bs.dta", replace
forvalues b = 1/9999 {
    preserve
        bsample
        quietly summ att_gate [aw=n_treat]
        post `BS' (r(mean))
    restore
}
postclose `BS'

preserve
    use "3. temp/gate_event_bs.dta", clear
    quietly summ bs_tvw
    local bse = r(sd)
    _pctile bs_tvw, p(2.5 97.5)
    local lo = r(r1)
    local hi = r(r2)
    quietly count if bs_tvw >= 0
    local pboot = 2*min(r(N)/9999, 1 - r(N)/9999)
restore
di as text "  RESULT gate bootstrap se = " %8.5f `bse'
di as text "  RESULT gate 95% CI = [" %8.5f `lo' ", " %8.5f `hi' "]"
di as text "  RESULT gate two-sided bootstrap p = " %6.4f `pboot'

* ---- leave-one-earthquake-out ----
local loomin = .
local loomax = .
forvalues i = 1/`NE' {
    preserve
        drop in `i'
        quietly summ att_gate [aw=n_treat]
        local m = r(mean)
    restore
    if `loomin' == . | `m' < `loomin' local loomin = `m'
    if `loomax' == . | `m' > `loomax' local loomax = `m'
}
di as text "  RESULT gate leave-one-out range = [" %8.5f `loomin' ", " %8.5f `loomax' "]"

tempname fh
file open `fh' using "5. output/tables/tab_gate_shocklevel_nb2005.tex", write replace text
file write `fh' "% tab_gate_shocklevel_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/18_gate_shocklevel_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Mass-brawl gate \\" _n
file write `fh' "\midrule" _n
file write `fh' "Treated-village-weighted mean & " %8.4f (`tvw') " \\" _n
file write `fh' "\quad earthquake block-bootstrap SE & (" %6.4f (`bse') ") \\" _n
file write `fh' "\quad 95\% CI & [" %7.4f (`lo') ", " %7.4f (`hi') "] \\" _n
file write `fh' "\quad two-sided \(p\) & " %6.3f (`pboot') " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Equal-event mean & " %8.4f (`eqm') " \\" _n
file write `fh' "\quad SE & (" %6.4f (`eqse') ") \\" _n
file write `fh' "\quad two-sided \(p\) & " %6.3f (`eqp') " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Leave-one-earthquake-out range & [" %7.4f (`loomin') ", " %7.4f (`loomax') "] \\" _n
file write `fh' "Earthquakes with a negative effect & " %4.0f (`nneg') " of " %4.0f (`NE') " \\" _n
file write `fh' "Usable earthquakes & " %4.0f (`NE') " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{2}{p{0.82\textwidth}}{\footnotesize For each usable earthquake, defined as one whose first-treated cohort contains at least twenty in-sample villages and whose onset wave falls in 2008--2024, we estimate the absorbing treated-cohort effect on the definition-stable mass-brawl gate against never-treated controls, with village and wave fixed effects. The treated-village-weighted mean weights each earthquake by the number of villages it first treats; the equal-event mean weights every earthquake alike. The block bootstrap resamples whole earthquakes with replacement (9{,}999 draws, seed 42) and recomputes the weights in each draw, which is the correct unit of assignment and gives a materially larger standard error than village clustering.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di as text _n "  tabel ditulis: 5. output/tables/tab_gate_shocklevel_nb2005.tex"
di as text "18_gate_shocklevel_nb2005.do DONE $S_DATE $S_TIME"
log close
