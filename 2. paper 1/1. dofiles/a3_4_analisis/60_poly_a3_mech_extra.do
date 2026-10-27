********************************************************************************
* 60_poly_a3_mech_extra.do   (2026-10-04)
* One battery for every additional PODES mechanism candidate built by 09_raw_mech_extra_a3.py from the item-by-item
* questionnaire scan. Each candidate is estimated only on cohorts first exposed after its first observed wave
* (earlier cohorts have no pre-period for that item).
*   plain : TWFE event study, village FE + island x wave FE, SE by district
*   prov  : village FE + province x wave FE
*   base  : plain + own level in the first observed wave x wave dummies; the baseline wave itself is dropped from
*           the estimation sample (it is conditioned on, so it cannot also serve as a lead)
*   BJS   : imputation estimator, village FE + island x wave FE (only with DOBJS=1 in the environment: it takes
*           ~10 min per candidate, so the screen runs TWFE only and BJS is run for the candidates that pass)
* Reported: e0, mean of e0-e2, joint lead test; Benjamini-Hochberg q-values across candidates for plain e0.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Input : 4. cleandata/panel_poly2005_a3.dta, mmi_event_native_a3.csv, mech_extra_poly2005_a3.dta, mech_extra_vars_a3.csv
* Parallel use: CHUNK=k NCHUNK=n in the environment runs every n-th candidate; 60b_mech_extra_combine.py merges.
* Output: 5. output/tables/mech_extra_battery_a3.csv, 2. log/60_poly_a3_mech_extra[_k].log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
local CHUNK : env CHUNK
local NCHUNK : env NCHUNK
if "`CHUNK'" == "" local CHUNK 1
if "`NCHUNK'" == "" local NCHUNK 1
local sfx = cond(`NCHUNK' > 1, "_`CHUNK'", "")
log using "2. log/60_poly_a3_mech_extra`sfx'.log", replace text
set linesize 255

import delimited "4. cleandata/mech_extra_vars_a3.csv", clear varnames(1) stringcols(_all) delimiters(",") bindquote(strict)
gen long _i = _n
keep if mod(_i - 1, `NCHUNK') == `CHUNK' - 1     // parallel runs: CHUNK of NCHUNK
levelsof name, local(VARS) clean
local ONLY : env ONLY
if "`ONLY'" != "" local VARS "`ONLY'"          // run a named subset (e.g. BJS for the candidates that pass the screen)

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

merge 1:1 id_parent_2005 wave_num using "4. cleandata/mech_extra_poly2005_a3.dta", keep(master match) nogen
egen provwave = group(prov2 wave_num)
tempfile m
save `m'

* ── 3. battery ───────────────────────────────────────────────────────────────
tempname P
postfile `P' str32 y str6 spec int w0 double(mu e0 se0 avg02 seavg lp n nexp) using "3. temp/mech_extra_battery_a3`sfx'.dta", replace
foreach y of local VARS {
    use `m', clear
    capture confirm variable `y'
    if _rc continue
    qui count if !missing(`y')
    if r(N) == 0 continue
    qui su wave_num if !missing(`y')
    local w0 = r(min)
    drop if g_wave > 0 & g_wave <= `w0'           // no pre-period for this item
    egen _t = tag(village_code) if g_wave > 0 & !missing(`y')
    qui count if _t == 1
    local nexp = r(N)
    drop _t
    if `nexp' < 30 {
        di as text "  RESULT `y': only `nexp' exposed units with a pre-period, skipped"
        continue
    }
    qui su `y' if g_wave > 0 & rel == -1
    local mu = r(mean)
    foreach spec in plain prov base {
        preserve
        local fe islandwave
        local extra ""
        if "`spec'" == "prov" local fe provwave
        if "`spec'" == "base" {
            gen double _b0 = `y' if wave_num == `w0'
            bysort village_code (_b0): replace _b0 = _b0[1]
            forvalues k = `=`w0'+1'/8 {
                gen double _bw`k' = _b0 * (wave_num == `k')
                local extra "`extra' _bw`k'"
            }
            drop if wave_num == `w0'
        }
        capture reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5 `extra', absorb(village_code `fe') vce(cluster kab_g)
        if !_rc {
            local b0 = _b[ev_p0]
            local s0 = _se[ev_p0]
            capture lincom (ev_p0 + ev_p1 + ev_p2) / 3
            local ba = cond(_rc, ., r(estimate))
            local sa = cond(_rc, ., r(se))
            local lead ""
            foreach k in 6 5 4 3 2 {
                capture assert ev_m`k' == 0 if e(sample)
                if _rc local lead "`lead' ev_m`k'"
            }
            local lp = .
            if "`lead'" != "" {
                capture test `lead'
                if !_rc local lp = r(p)
            }
            post `P' ("`y'") ("`spec'") (`w0') (`mu') (`b0') (`s0') (`ba') (`sa') (`lp') (e(N)) (`nexp')
        }
        restore
    }
    local DOBJS : env DOBJS
    if "`DOBJS'" != "1" {
        di as text "  done `y' (first wave `w0', exposed units `nexp')"
        continue
    }
    capture did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) horizons(0/2) pretrends(3) autosample minn(0) cluster(kab_g)
    if !_rc {
        capture lincom (tau0 + tau1 + tau2) / 3
        local ba = cond(_rc, ., r(estimate))
        local sa = cond(_rc, ., r(se))
        post `P' ("`y'") ("BJS") (`w0') (`mu') (_b[tau0]) (_se[tau0]) (`ba') (`sa') (e(pre_p)) (e(N)) (`nexp')
    }
    di as text "  done `y' (first wave `w0', exposed units `nexp')"
}
postclose `P'

* ── 4. table (single run only; parallel chunks are combined by 60b_mech_extra_combine.py) ─────
if `NCHUNK' == 1 {
use "3. temp/mech_extra_battery_a3.dta", clear
gen double p0 = 2 * normal(-abs(e0 / se0))
gen double pavg = 2 * normal(-abs(avg02 / seavg))
preserve
keep if spec == "plain"
sort p0
gen int k = _n
gen double q = p0 * _N / k
gsort -k
replace q = min(q, q[_n-1]) if _n > 1
replace q = min(q, 1)
keep y q
tempfile qq
save `qq'
restore
merge m:1 y using `qq', nogen
order y spec w0 nexp mu e0 se0 p0 q avg02 seavg pavg lp n
sort y spec
export delimited using "5. output/tables/mech_extra_battery_a3.csv", replace
format mu e0 se0 avg02 seavg %8.4f
format p0 q pavg lp %6.3f
list y spec w0 nexp mu e0 se0 p0 q avg02 lp if spec == "plain" & (q < 0.10 | p0 < 0.05), noobs abbreviate(12)
}
di as text "  RESULT done"
log close
