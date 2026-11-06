********************************************************************************
* 63_poly_a3_contact_het.do   (2026-10-05)
* Mobilisation channel: if quakes reduce mass fights by making it harder for groups to gather and move between
* villages, the drop in INTER-village fights should be larger where villages were better connected before the quake.
* Pre-quake connectivity (time-invariant, PODES 2005 and unit polygons):
*   rd_allyear05  inter-village road passable by 4-wheel vehicles all year (r901b2 == 1)
*   rd_asph05     widest road surface asphalt/concrete
*   n_5km         number of other units with a centroid within 5 km (13_unit_neighbors_a3.py)
*   dist_camat05  distance to the subdistrict capital (km), entered with a minus sign
* conn = mean of the four standardized items; hi_conn = above the median. Event-time dummies are split by group
* (leads and lags), so each group has its own pre-trend test; e0 difference tested.
* Outcomes: conflict_desa (inter-village) and conflict_warga on waves 2008+ (cohorts 2011+); conflict_gate (all waves).
* Sections 1-2 are copied from 50_poly_a3_estimates.do.
* Output: 2. log/63_poly_a3_contact_het.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/63_poly_a3_contact_het.log", replace text
set linesize 255

use id_parent_2005 wave_num rd_asph using "4. cleandata/mech_poly2005_a3.dta" if wave_num == 2, clear
rename rd_asph rd_asph05
drop wave_num
tempfile a
save `a'
use id_parent_2005 wave_num rd_allyear dist_camat using "4. cleandata/mech_extra_poly2005_a3.dta" if wave_num == 2, clear
rename (rd_allyear dist_camat) (rd_allyear05 dist_camat05)
drop wave_num
merge 1:1 id_parent_2005 using `a', nogen
tempfile base
save `base'
import delimited "4. cleandata/unit_neighbors_a3.csv", clear varnames(1) stringcols(1)
rename unit_id2005 id_parent_2005
merge 1:1 id_parent_2005 using `base', keep(using match) nogen
save `base', replace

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

* ── 3. connectivity index ────────────────────────────────────────────────────
merge m:1 id_parent_2005 using `base', keep(master match)
count if _merge == 1
di as text "  panel rows without baseline connectivity: " r(N)
drop _merge
gen double neg_dist = -ln(1 + dist_camat05)
gen double ln_n5 = ln(1 + n_5km)
preserve
bysort village_code: keep if _n == 1
foreach v in rd_allyear05 rd_asph05 ln_n5 neg_dist {
    qui su `v'
    local m_`v' = r(mean)
    local s_`v' = r(sd)
}
restore
foreach v in rd_allyear05 rd_asph05 ln_n5 neg_dist {
    gen double z_`v' = (`v' - `m_`v'') / `s_`v''
}
egen double conn = rowmean(z_rd_allyear05 z_rd_asph05 z_ln_n5 z_neg_dist)
preserve
bysort village_code: keep if _n == 1
qui su conn, detail
local med = r(p50)
restore
gen byte hi_conn = conn > `med' if !missing(conn)
egen byte _t = tag(village_code)
tab hi_conn g_wave if _t, missing
drop _t
drop if missing(hi_conn)
foreach v of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
    gen byte `v'_h = `v' * (hi_conn == 1)
    gen byte `v'_l = `v' * (hi_conn == 0)
}
tempfile full2
save `full2'

* ── 4. estimation ────────────────────────────────────────────────────────────
foreach y in conflict_desa conflict_warga conflict_gate {
    use `full2', clear
    if "`y'" != "conflict_gate" {
        drop if wave_num == 2
        drop if g_wave == 3
    }
    qui su `y' if g_wave > 0 & rel == -1 & hi_conn == 1
    local mh = r(mean)
    qui su `y' if g_wave > 0 & rel == -1 & hi_conn == 0
    local ml = r(mean)
    qui reghdfe `y' ev_m6_h-ev_m2_h ev_m6_l-ev_m2_l ev_p0_h-ev_p5_h ev_p0_l-ev_p5_l, absorb(village_code islandwave) vce(cluster kab_g)
    local bh = _b[ev_p0_h]
    local sh = _se[ev_p0_h]
    local bl = _b[ev_p0_l]
    local sl = _se[ev_p0_l]
    qui test ev_p0_h = ev_p0_l
    local pd = r(p)
    capture qui test ev_m5_h ev_m4_h ev_m3_h ev_m2_h
    local lh = r(p)
    capture qui test ev_m5_l ev_m4_l ev_m3_l ev_m2_l
    local ll = r(p)
    di as text "  RESULT `y': e0 high connectivity " %8.4f `bh' " (" %7.4f `sh' ") [pre mean " %6.4f `mh' ", leads p " %6.4f `lh' ///
        "] | e0 low connectivity " %8.4f `bl' " (" %7.4f `sl' ") [pre mean " %6.4f `ml' ", leads p " %6.4f `ll' "] | diff p " %6.4f `pd' " | N " e(N)
    * each item separately: e0 x item (item time-invariant, absorbed in levels by village FE)
    foreach v in z_rd_allyear05 z_rd_asph05 z_ln_n5 z_neg_dist conn {
        capture drop _i*
        foreach w of varlist ev_m6-ev_m2 ev_p0-ev_p5 {
            gen double _i`w' = `w' * `v'
        }
        qui reghdfe `y' ev_m6-ev_m2 ev_p0-ev_p5 _iev_m6-_iev_m2 _iev_p0-_iev_p5, absorb(village_code islandwave) vce(cluster kab_g)
        capture qui test _iev_m5 _iev_m4 _iev_m3 _iev_m2
        local lp = r(p)
        di as text "    `y' x `v': e0 x item " %8.4f _b[_iev_p0] " (" %7.4f _se[_iev_p0] ") | lead-interaction p " %6.4f `lp'
    }
}
di as text "  RESULT done"
log close
