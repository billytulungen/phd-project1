********************************************************************************
* diag_rd_mmi6_feasibility_nb2005.do
* FEASIBILITY DIAGNOSTIC for a regression-discontinuity design in shaking
* intensity at the MMI VI threshold, within earthquake.
*
* This file does NOT estimate a treatment effect. It answers the two questions
* that must be settled before an RD is worth estimating at all:
*   (1) Is there enough village mass on both sides of MMI = 6, overall and
*       within individual earthquakes, to support local-linear estimation?
*   (2) Is the running variable's density smooth at the cutoff, or is there
*       bunching? MMI here is a raster interpolation, so heaping at integer
*       values is a live risk that would invalidate a local-polynomial design.
*
* IMPORTANT CAVEAT, stated here so it is not lost. MMI VI is a researcher-chosen
* classification boundary, not an institutional or physical trigger. Nothing in
* Indonesian disaster response is known to switch on at exactly MMI VI, and
* shaking itself is continuous. A sharp RD is therefore NOT identified by a jump
* in treatment receipt at the cutoff. What this design can legitimately do is:
*   (a) test whether the dose-response function E[conflict | MMI] is smooth at 6,
*       which is a FALSIFICATION check on the paper's binary threshold, and
*   (b) if a jump WERE found with no institutional trigger, that would indicate a
*       measurement or classification artifact at the boundary, not a causal
*       effect.
* Read the output accordingly.
*
* Output: 2. log/diag_rd_mmi6_feasibility_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/diag_rd_mmi6_feasibility_nb2005.log", replace text

di as text "============================================================"
di as text " RD feasibility at MMI VI (village x earthquake)"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

* ── What is in the village x event MMI file? ────────────────────────────────
di as text ""
di as text "==== structure of 4. cleandata/mmi_event_level.dta ===="
use "4. cleandata/mmi_event_level.dta", clear
describe, short
di as text ""
describe
di as text ""
di as text "First 5 rows:"
list in 1/5

* ── Distribution of the running variable ────────────────────────────────────
capture confirm variable mmi_mean_event
if _rc {
    di as error "mmi_mean_event not found; inspect the describe output above and adapt."
    log close
    exit 111
}

di as text ""
di as text "==== running variable: mmi_mean_event ===="
summarize mmi_mean_event, detail

di as text ""
di as text "==== mass around the MMI VI cutoff ===="
foreach lo in 5.0 5.25 5.5 5.75 {
    local hi = 12 - `lo'
}
count if mmi_mean_event >= 5.0 & mmi_mean_event < 6.0
di as text "  MMI in [5.0, 6.0): " r(N)
count if mmi_mean_event >= 6.0 & mmi_mean_event < 7.0
di as text "  MMI in [6.0, 7.0): " r(N)
count if mmi_mean_event >= 5.5 & mmi_mean_event < 6.0
di as text "  MMI in [5.5, 6.0): " r(N)
count if mmi_mean_event >= 6.0 & mmi_mean_event < 6.5
di as text "  MMI in [6.0, 6.5): " r(N)
count if mmi_mean_event >= 5.75 & mmi_mean_event < 6.0
di as text "  MMI in [5.75, 6.0): " r(N)
count if mmi_mean_event >= 6.0 & mmi_mean_event < 6.25
di as text "  MMI in [6.0, 6.25): " r(N)

* ── Heaping check: is the raster interpolation piling up on round values? ────
di as text ""
di as text "==== heaping check: fraction within 0.01 of each integer/half ===="
gen double _frac = mmi_mean_event - floor(mmi_mean_event)
count if abs(_frac) < 0.01 | abs(_frac - 1) < 0.01
di as text "  within 0.01 of an INTEGER: " r(N)
count if abs(_frac - 0.5) < 0.01
di as text "  within 0.01 of a HALF: " r(N)
count
di as text "  total village-event rows: " r(N)

di as text ""
di as text "==== fine histogram of the cutoff neighbourhood (0.1 bins) ===="
preserve
    keep if mmi_mean_event >= 5.0 & mmi_mean_event < 7.0
    gen bin = floor(mmi_mean_event*10)/10
    contract bin
    list, noobs clean
restore

* ── How many distinct earthquakes actually straddle the cutoff? ─────────────
di as text ""
di as text "==== earthquakes with villages on BOTH sides of MMI 6 ===="
capture confirm variable event_id
if _rc == 0 {
    preserve
        gen byte above = (mmi_mean_event >= 6)
        collapse (min) minA = above (max) maxA = above (count) n = mmi_mean_event, by(event_id)
        gen byte straddles = (minA == 0 & maxA == 1)
        count
        di as text "  total events: " r(N)
        count if straddles == 1
        di as text "  events straddling MMI 6: " r(N)
        summarize n if straddles == 1, detail
    restore
}
else di as error "  event_id not found; cannot count straddling events."

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
