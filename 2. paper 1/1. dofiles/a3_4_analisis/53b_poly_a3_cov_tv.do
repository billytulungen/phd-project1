********************************************************************************
* 53b_poly_a3_cov_tv.do   (2026-10-06)
* Robustness for the csdid covariate specification of 53 (B): pre-treatment covariates measured in the wave before
* each cohort's first strong shaking (g-1) instead of in 2005 for every cohort.
* With panel data csdid uses only the base-period value of each covariate (csdid help, "Only base period values are
* used"), so passing the per-wave values (03b_raw_cov_tv_a3.py) conditions each post-treatment ATT(g,t) on the
* characteristics at g-1. Geography (coastal, slope, valley, centroid, area) does not change and stays at 2005.
* Time-varying: forest_in, forest_edge, agri (main income agriculture), ln_pop. Population is not disseminated
* from PODES 2014 on, so ln_pop carries the 2011 value forward (cohorts 2018-2024 are conditioned on 2011 population).
* Specifications, conflict_gate and conflict_any:
*   none  : island covariates only (= 50 and 53)
*   cov05 : + 2005 covariates (= 53 spec "cov"; reproduces its log line as a check)
*   covtv : + geography 2005, forest/agri/pop at the base period
* Sections 1-2 are copied from 53_poly_a3_mech_cov.do.
* Input : 4. cleandata/panel_poly2005_a3.dta, mmi_event_native_a3.csv, cov2005_poly_a3.dta, cov_tv_poly2005_a3.dta
* Output: 5. output/tables/cs_cov_tv_a3.csv, 2. log/53b_poly_a3_cov_tv.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/53b_poly_a3_cov_tv.log", replace text
set linesize 255
set varabbrev off   // forest_in must not abbreviate forest_in_tv
which csdid

* ── 1. first exposure from unit polygons ──────────────────────────────────────
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
* guard: the 04a run of 30-09 17:25 was cut off (BILLY disk disconnected) and silently stopped at 2018-03-02
qui su ev
di as text "  events: " %td r(min) " to " %td r(max) "; rows " _N
assert r(max) >= mdy(1, 1, 2024)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
gen double ev_hit = ev if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev_hit, by(unit_id2005)
format first_event %td
gen byte g_wave = 0
local i = 1
* cohort = first wave whose enumeration starts after the event. Field months (questionnaires and manuals, checked
* 2026-10-05): 2011 and 2014 April (Pedoman Pencacah 2011; 2014 form dated April 2014), 2021 June (its disaster item
* covers Jan-May 2021), 2018 and 2024 May; 2005 and 2008 undocumented, May assumed. Until 2026-10-05 the cutoff was
* 1 May for every wave, which put 28 units hit on 24 Apr 2011 (during enumeration) into cohort 2011.
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    local ++i
    local m0 = cond(inlist(`w', 2011, 2014), 4, cond(`w' == 2021, 6, 5))
    replace g_wave = `i' if g_wave == 0 & !missing(first_event) & first_event < mdy(`m0', 1, `w')
}
rename unit_id2005 id_parent_2005
tempfile fx
save `fx'

* ── 2. panel ─────────────────────────────────────────────────────────────────
use "4. cleandata/panel_poly2005_a3.dta", clear
isid id_parent_2005 wave_num
merge m:1 id_parent_2005 using `fx'
count if _merge == 1
di as text "  RESULT panel unit-waves without an event-file record = " r(N)
* Units with no ShakeMap footprint in the 1990-2024 catalog are never exposed (g_wave = 0). On 2026-09-30 these were
* 68 Kutai Kartanegara/Kutai Barat units; since the 30 Sep 21:15 exposure rerun every panel unit has a record.
replace g_wave = 0 if _merge == 1
assert inlist(substr(id_parent_2005, 1, 4), "6402", "6403", "6404") if _merge == 1
count if _merge == 2
di as text "  units in the event file outside the panel (dropped) = " r(N)
drop if _merge == 2   // units outside the panel sample
drop _merge
egen long village_code = group(id_parent_2005)
egen kab_g = group(kab4)
gen byte island = .
replace island = 1 if inrange(real(prov2), 11, 21)
replace island = 2 if inrange(real(prov2), 31, 36)
replace island = 3 if inrange(real(prov2), 51, 53)
replace island = 4 if inrange(real(prov2), 61, 65)
replace island = 5 if inrange(real(prov2), 71, 76)
replace island = 6 if inrange(real(prov2), 81, 82)
replace island = 7 if inrange(real(prov2), 91, 94)
assert !missing(island)
egen islandwave = group(island wave_num)
forvalues k = 2/7 {
    gen byte isl`k' = island == `k'
}
preserve
bysort village_code: keep if _n == 1
di as text "  Units per cohort (before dropping the 2005 cohort):"
tab g_wave
tab island g_wave
restore
egen byte _t2 = tag(village_code) if g_wave == 2
count if _t2 == 1
di as text "  RESULT cohort 2005 (exposed <= May 2005) dropped: units = " r(N)
drop _t2
drop if g_wave == 2   // no pre-period
gen byte D_post = g_wave > 0 & wave_num >= g_wave
gen int rel = wave_num - g_wave if g_wave > 0
forvalues k = 6(-1)2 {
    gen byte ev_m`k' = rel == -`k'
}
forvalues k = 0/5 {
    gen byte ev_p`k' = rel == `k'
}
gen int Ei = g_wave if g_wave > 0
egen byte _t = tag(village_code)
count if _t == 1
local nvil = r(N)
qui tab kab_g
di as text "  RESULT sample: rows = " _N "; units = `nvil'; districts = " r(r)
qui tab kab_g if g_wave > 0
di as text "  RESULT districts with exposed units = " r(r)
preserve
keep if _t == 1
tab g_wave
restore
drop _t
tempfile full
save `full'

* ── 3. covariates ────────────────────────────────────────────────────────────
merge m:1 id_parent_2005 using "4. cleandata/cov2005_poly_a3.dta"
count if _merge == 1
di as text "  RESULT merge 2005 covariates: unmatched panel rows = " r(N)
assert _merge != 1
drop if _merge == 2   // units outside the sample (cohort 2005 and non-KRB)
drop _merge
* rename before merging: forest_in/forest_edge also exist in cov2005, and merge keeps the master's values
preserve
use "4. cleandata/cov_tv_poly2005_a3.dta", clear
rename (forest_in forest_edge agri ln_pop) (forest_in_tv forest_edge_tv agri_tv ln_pop_tv)
tempfile ctv
save `ctv'
restore
merge 1:1 id_parent_2005 wave_num using `ctv'
count if _merge == 1
di as text "  RESULT merge time-varying covariates: unmatched panel rows = " r(N)
assert _merge != 1
drop if _merge == 2   // units outside the sample
drop _merge
* continuous covariates standardized as in 53 (CS estimates are invariant to the scale of X)
foreach v in ln_pop05 c_lat c_lon ln_area ln_pop_tv {
    qui su `v'
    replace `v' = (`v' - r(mean)) / r(sd)
}
* how far the base-period values move away from 2005, exposed units at g-1
gen byte _base = g_wave > 0 & wave_num == g_wave - 1
foreach p in forest_in forest_edge agri {
    local q = cond("`p'" == "agri", "agri05", "`p'")
    qui count if _base & `p'_tv != `q'
    local nd = r(N)
    qui count if _base
    di as text "  RESULT exposed units whose `p' at g-1 differs from 2005: " `nd' " of " r(N)
}
qui corr ln_pop_tv ln_pop05 if _base
di as text "  RESULT exposed units: corr(ln_pop at g-1, ln_pop 2005) = " %6.4f r(rho)
drop _base
local GEO "coastal topo_slope topo_valley c_lat c_lon ln_area"
local X05 "`GEO' forest_in forest_edge agri05 ln_pop05"
local XTV "`GEO' forest_in_tv forest_edge_tv agri_tv ln_pop_tv"

* ── 4. csdid ─────────────────────────────────────────────────────────────────
tempname E
postfile `E' str14 y str6 spec double(e0 se0 p0 e1 se1 att seatt patt chi2 df ppre) long N using "3. temp/cs_cov_tv_a3.dta", replace
foreach y in conflict_gate conflict_any {
    foreach spec in none cov05 covtv {
        local xs = cond("`spec'" == "cov05", "`X05'", cond("`spec'" == "covtv", "`XTV'", ""))
        qui csdid `y' isl2-isl7 `xs', ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
        local N = e(N)
        qui csdid_estat simple
        matrix T = r(table)
        local bC = T[1,1]
        local sC = T[2,1]
        local pC = T[4,1]
        qui csdid_estat pretrend
        local chi = r(chi2)
        local df = r(df)
        local pp = r(pchi2)
        qui csdid_estat event
        matrix T = r(table)
        local cn : colnames T
        local j = 0
        foreach c of local cn {
            local ++j
            if "`c'" == "Tp0" {
                local b0 = T[1,`j']
                local s0 = T[2,`j']
                local p0 = T[4,`j']
            }
            if "`c'" == "Tp1" {
                local b1 = T[1,`j']
                local s1 = T[2,`j']
            }
        }
        di as text "  RESULT CS `y' `spec': e0 = " %8.5f `b0' " (" %7.5f `s0' ") p = " %6.4f `p0' " | e1 = " %8.5f `b1' " (" %7.5f `s1' ") | ATT = " %8.5f `bC' " (" %7.5f `sC' ") p = " %6.4f `pC' " | pre-trend cells chi2(" `df' ") = " %7.2f `chi' " p = " %6.4f `pp' " | N = " `N'
        post `E' ("`y'") ("`spec'") (`b0') (`s0') (`p0') (`b1') (`s1') (`bC') (`sC') (`pC') (`chi') (`df') (`pp') (`N')
    }
}
postclose `E'
use "3. temp/cs_cov_tv_a3.dta", clear
export delimited using "5. output/tables/cs_cov_tv_a3.csv", replace
list, noobs abbreviate(8)
di as text "  RESULT done"
log close
