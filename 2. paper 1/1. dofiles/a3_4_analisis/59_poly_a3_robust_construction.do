********************************************************************************
* 59_poly_a3_robust_construction.do   (2026-10-04)
* Robustness to how outcomes and units are built (variable audit of 4 Oct 2026):
*   all         main sample (as in 50)
*   neversplit  units with exactly one raw member village in every wave (the max over several members is
*               mechanically higher, and exposed units split more often)
*   no2021      wave 2021 dropped (every outcome roughly halves in 2021 with unchanged wording; COVID window)
*   post2008    waves 2008-2024 and cohorts 2011+ only, so fights between resident groups (warga), villages (desa,
*               asked from 2008) and ethnic groups (suku) are compared on the same sample
* Outcomes: conflict_gate, conflict_any (2005 now gate & warga/suku), crime_robbery, crime_theft, crime_theft_broad
*   (theft | looting in 2005-2008, when looting was a separate category).
* Estimators as in 50: TWFE event study (village FE + island x wave, SE by district), BJS imputation.
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Input : 4. cleandata/panel_poly2005_a3.dta, 4. cleandata/mmi_event_native_a3.csv
* Output: 3. temp/robust_construction_a3.dta, 2. log/59_poly_a3_robust_construction.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/59_poly_a3_robust_construction.log", replace text
set linesize 255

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

* ── 3. estimation ────────────────────────────────────────────────────────────
tempname R
postfile `R' str18 y str10 smp str6 est double(b se p n) using "3. temp/robust_construction_a3.dta", replace
foreach smp in all neversplit no2021 post2008 {
    foreach y in conflict_gate conflict_any conflict_warga conflict_desa conflict_suku crime_robbery crime_theft crime_theft_broad {
        if "`smp'" == "post2008" & !inlist("`y'", "conflict_gate", "conflict_any", "conflict_warga", "conflict_desa", "conflict_suku") continue
        if "`smp'" != "post2008" & "`smp'" != "all" & inlist("`y'", "conflict_warga", "conflict_desa", "conflict_suku") continue
        if "`smp'" == "all" & "`y'" == "conflict_desa" continue
        use `full', clear
        if "`smp'" == "neversplit" keep if never_split == 1
        if "`smp'" == "no2021" drop if wave_num == 7
        if "`smp'" == "post2008" {          // inter-village fights exist from 2008: same sample for every sub-type
            drop if wave_num == 2
            drop if g_wave == 3
        }
        egen _t = tag(village_code)
        qui count if _t & g_wave > 0
        local ne = r(N)
        qui su `y' if g_wave > 0 & rel == -1
        local mu = r(mean)
        qui reghdfe `y' ev_m6 ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        local b = _b[ev_p0]
        local s = _se[ev_p0]
        qui test ev_m6 ev_m5 ev_m4 ev_m3 ev_m2
        local lp = r(p)
        post `R' ("`y'") ("`smp'") ("TWFE") (`b') (`s') (`lp') (e(N))
        qui did_imputation `y' village_code wave_num Ei, fe(village_code islandwave) delta(1) horizons(0/5) pretrends(5) ///
            autosample cluster(kab_g)
        post `R' ("`y'") ("`smp'") ("BJS") (_b[tau0]) (_se[tau0]) (e(pre_p)) (e(N))
        di as text "  RESULT `smp' `y' (exposed units `ne', pre mean " %6.4f `mu' "): TWFE e0 " %8.5f `b' " (" %7.5f `s' ///
            ") leads p " %6.4f `lp' " | BJS e0 " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") pre p " %6.4f e(pre_p) " | N " e(N)
    }
}
postclose `R'
di as text "  RESULT done"
log close
