********************************************************************************
* zz_within_event_dose.do
* Within-earthquake dose-response: same quake, more shaking, less conflict?
*
* WHY THIS DESIGN
* Every specification tested so far compares villages hit by an earthquake with
* villages not (yet) hit. That comparison needs parallel trends ACROSS
* earthquakes, and that is exactly where the evidence is weakest: HonestDiD
* breakdown below M=0.5 on the composite, and on the definition-consistent
* outcome without wave 2005 the Sun-Abraham interval already contains zero at
* M=0 with a Roth bias-to-effect ratio of 2.94
* (2. log/zz_sensitivity_on_new_primary.log).
*
* Meanwhile spatial randomization inference says the geographic pattern is real:
* actual −0.0187 against a placebo distribution with mean +0.0038 and SD 0.0087
* over 500 spatially-structured draws, one-sided p=0.002, recentered two-sided
* p=0.014 (5. output/tables/tab_spatial_placebo_nb2005.csv). Something
* structured is there; the across-earthquake design cannot pin its size.
*
* This design drops the across-earthquake comparison entirely. Inside a single
* earthquake's footprint, why one village got MMI VII and its neighbour MMI V is
* a question about distance, depth and local geology. Event x wave fixed effects
* absorb everything specific to that earthquake: its timing, its region, the
* government response, the media attention. What remains is the physical dose
* gradient, which is the paper's strongest identification asset.
*
* CONSTRUCTION
*   - One stack per usable earthquake: footprint = villages with any MMI reading
*     from that event (not only MMI>=VI), so the contrast is intensity, not
*     exposure status.
*   - Usable = onset wave 3-8 (so a pre-period exists inside the panel) and at
*     least 200 in-sample footprint villages, of which at least 20 reach MMI>=VI
*     (a footprint with no strong shaking carries no dose variation worth using).
*   - Window rel in [-2, +2] waves around onset.
*   - dose = mmi_mean_event for that village-event, centred within stack so the
*     coefficient reads as "per one MMI point above this quake's own mean".
*   - Absorb stack x village and stack x wave. Village FE remove level
*     differences; stack x wave FE remove everything common to the quake.
*
* ESTIMAND. d conflict / d MMI within a quake footprint, NOT the effect of being
* exposed versus unexposed. A null here would mean intensity does not grade the
* response, which is different from "earthquakes do not matter".
*
* Inference: clustered on village, and on stack, and two-way. With ~20 stacks the
* stack-clustered p-value is the honest one.
*
* Output: log only.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_within_event_dose.log", replace text

di as text _dup(78) "="
di as text "Within-earthquake dose-response   $S_DATE $S_TIME"
di as text _dup(78) "="

* ---- village x event MMI (the dose) ----------------------------------------
import delimited "3. temp/mmi_event_native_b2005.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
drop if missing(mmi_mean_event)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003        // panel key name, same content post-M1
rename event_id ev_id
keep id_parent_2003 ev_id mmi_mean_event
* one row per village-event: an event can touch a village once
bysort ev_id id_parent_2003 (mmi_mean_event): keep if _n == _N
tempfile dose
save `dose'
di as text "  village-event dose rows: " _N

* ---- event onset waves ------------------------------------------------------
import delimited "3. temp/event_summary_nb2005.csv", clear varnames(1) stringcols(1)
keep event_id onset_wave max_mmi
rename event_id ev_id
destring onset_wave max_mmi, replace force
keep if inrange(onset_wave, 3, 8)
tempfile onset
save `onset'
di as text "  events with onset inside the panel (waves 3-8): " _N

* ---- outcome panel ----------------------------------------------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
capture confirm variable conflict_suku
if !_rc {
    gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)
}
keep id_parent_2003 village_code wave_num conflict_any conflict_warga conflict_ws
tempfile panel
save `panel'

* Unique village list. The event-selection step below needs one row per village,
* not one per village-wave; merging the wave panel with m:1 fails r(459).
preserve
    bysort id_parent_2003 (wave_num): keep if _n == 1
    keep id_parent_2003 village_code
    tempfile vlist
    save `vlist'
restore

* ---- pick usable events -----------------------------------------------------
use `dose', clear
merge m:1 id_parent_2003 using `vlist', keep(match) nogenerate
bysort ev_id id_parent_2003: keep if _n == 1
gen byte strong = mmi_mean_event >= 6
collapse (count) n_foot = mmi_mean_event (sum) n_strong = strong, by(ev_id)
merge 1:1 ev_id using `onset', keep(match) nogenerate
keep if n_foot >= 200 & n_strong >= 20
sort n_foot
di as text _newline "  usable events (footprint>=200 in-sample, >=20 at MMI>=VI):"
list ev_id onset_wave n_foot n_strong max_mmi, noobs sep(0)
tempfile events
save `events'
quietly count
local NE = r(N)
di as text "  -> `NE' events enter the stack"

* ---- build the stack --------------------------------------------------------
tempfile stackfile
quietly {
    clear
    save `stackfile', emptyok replace
    use `events', clear
    levelsof ev_id, local(evlist)
}
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        local ow = onset_wave[1]

        use `dose', clear
        keep if ev_id == "`e'"
        keep id_parent_2003 mmi_mean_event
        rename mmi_mean_event dose
        merge 1:m id_parent_2003 using `panel', keep(match) nogenerate

        gen rel = wave_num - `ow'
        keep if inrange(rel, -2, 2)
        gen byte post = rel >= 0
        gen stack = "`e'"
        append using `stackfile'
        save `stackfile', replace
    }
}
use `stackfile', clear
egen stack_id = group(stack)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

* centre the dose within stack: coefficient reads per MMI point above this
* quake's own footprint mean, so stacks with different average intensity are
* comparable and the interaction is not absorbed by stack x wave FE.
bysort stack_id: egen dose_mean = mean(dose)
gen dose_c = dose - dose_mean
gen post_dose = post * dose_c

quietly count
di as text _newline "  stacked rows: " r(N)
quietly levelsof stack_id, local(sids)
di as text "  stacks: " `: word count `sids''
quietly summarize dose
di as text "  dose (MMI) mean=" %5.2f r(mean) "  sd=" %5.2f r(sd) "  min=" %5.2f r(min) "  max=" %5.2f r(max)
quietly summarize dose_c
di as text "  dose centred within stack: sd=" %5.2f r(sd)

* ---- estimation -------------------------------------------------------------
capture program drop _dose
program define _dose
    args y
    di as text _newline _dup(78) "-"
    di as text "outcome = `y'"
    di as text _dup(78) "-"
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster village_code)
    di as text "  cluster village : b=" %10.7f _b[post_dose] "  se=" %10.7f _se[post_dose] ///
        "  t=" %6.2f (_b[post_dose]/_se[post_dose]) "  N=" e(N)
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster stack_id)
    di as text "  cluster stack   : b=" %10.7f _b[post_dose] "  se=" %10.7f _se[post_dose] ///
        "  t=" %6.2f (_b[post_dose]/_se[post_dose])
    quietly reghdfe `y' post_dose, absorb(sv sw) vce(cluster stack_id village_code)
    di as text "  two-way         : b=" %10.7f _b[post_dose] "  se=" %10.7f _se[post_dose] ///
        "  t=" %6.2f (_b[post_dose]/_se[post_dose])
end

_dose conflict_any
_dose conflict_warga
capture confirm variable conflict_ws
if !_rc  _dose conflict_ws

* ---- pre-trend inside the design -------------------------------------------
* If the dose gradient is real and not a pre-existing difference, the
* interaction with the lead should be flat.
di as text _newline(2) _dup(78) "-"
di as text "placebo: dose x lead (rel = -1), should be flat"
di as text _dup(78) "-"
gen byte pre1 = rel == -1
gen pre1_dose = pre1 * dose_c
quietly reghdfe conflict_any post_dose pre1_dose, absorb(sv sw) vce(cluster stack_id)
di as text "  post x dose = " %10.7f _b[post_dose] " (" %9.7f _se[post_dose] ")"
di as text "  lead x dose = " %10.7f _b[pre1_dose] " (" %9.7f _se[pre1_dose] ")"

di as text _newline(2) _dup(78) "="
di as text "Read the stack-clustered row. A negative post x dose means that inside"
di as text "the same earthquake, harder-shaken villages saw conflict fall more."
di as text _dup(78) "="
log close
