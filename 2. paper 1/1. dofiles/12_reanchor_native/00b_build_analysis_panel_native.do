********************************************************************************
* 00b_build_analysis_panel_native.do
* Year-generic analysis panel: native anchor exposure + bad-control-proof
* baseline controls + the version's own wave arithmetic.
*
* Usage: do "1. dofiles/12_reanchor_native/00b_build_analysis_panel_native.do" 2008
*
* WHY BASELINE CONTROLS (carried over from the 2026-07-28 resolution). The old
* $ctrl_base had two defects at once: (a) it was entirely lagged covariates, and
* a lag does not exist at the first wave, so conditioning on it deleted 17.9% of
* the panel and inflated the estimate from -0.0112 to -0.0186; (b) four of the
* seven covariates are themselves MOVED by earthquakes (first-stage: n_schl_prm
* +0.115, rd_asph +0.032, police -0.013, any_hh_elec +0.005), so conditioning on
* them closes the reconstruction channel, which is textbook bad control.
* The fix is to take control values from a wave that is pre-treatment by
* construction and interact them with wave dummies.
*
* WHICH WAVE SUPPLIES THE BASELINE, per anchor:
*   2005 -> 2002   2008 -> 2005   2011 -> 2008   2003 -> 2002 (its own first wave)
* The 2003 anchor has no earlier cleaned wave, so its baseline is contemporaneous
* with the anchor wave. That is standard "baseline covariate x time" practice and
* the main effect is absorbed by village FE, but b0_* is then not strictly
* pre-determined for villages already exposed before August 2002. The
* b0_contaminated flag exists so that companion row can be run and reported.
*
* BROADCASTING. One pre-wave village that later splits into several anchor-year
* parents broadcasts its baseline to every descendant. That is defensible (they
* share initial conditions) but belongs in the Data section.
*
* WHAT THIS PANEL CARRIES THAT THE p2005 VERSION DID NOT. wave_num, g_wave,
* D_treat, first_event and the windowed exposure columns are KEPT, not dropped.
* The 2005-era downstream files rebuilt them from a hardcoded wave list; with
* four different wave lists in play that is exactly the thing to compute once,
* here, where the anchor year is known. Tier-B files guard their own
* construction with `capture confirm variable` and use these when present.
*
* Input : 4. cleandata/podes_mmi_p<ANCHOR>_b<ANCHOR>.dta      (from 12b)
*         4. cleandata/podes_panel_harmonized.dta             (has every wave)
*         3. temp/chain_crosswalk_to_<ANCHOR>.csv             (2003 <-> anchor)
*         3. temp/firstexp_windowed_p<ANCHOR>.dta             (from 12d)
*         3. temp/exposure_windowed_p<ANCHOR>.csv             (from 06_build)
* Output: 4. cleandata/analysis_panel_v<ANCHOR>.dta
********************************************************************************
version 19
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
args ANCHOR
if !inlist("`ANCHOR'", "2003", "2005", "2008", "2011") {
    di as error "00b_build_analysis_panel_native.do requires an anchor year (2003/2005/2008/2011)"
    exit 198
}

log using "2. log/00b_build_analysis_panel_v`ANCHOR'.log", replace text

local KEY "id_parent_`ANCHOR'"
local FIRSTWAVE = `ANCHOR'

* The wave supplying baseline controls, and its enumeration date.
* PREWAVE is expressed in podes_panel_harmonized's labelling, which calls the
* first wave 2002 where the pre-aggregate calls it 2003. Verified 2026-08-11.
if `ANCHOR' == 2003      local PREWAVE 2002
else if `ANCHOR' == 2005 local PREWAVE 2002
else if `ANCHOR' == 2008 local PREWAVE 2005
else                     local PREWAVE 2008
local PREMONTH = cond(`PREWAVE' == 2002, 8, 5)

local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
local WAVES ""
local NW = 0
foreach w of local ALLWAVES {
    if `w' >= `FIRSTWAVE' {
        local WAVES "`WAVES' `w'"
        local NW = `NW' + 1
    }
}

di _dup(78) "="
di "00b analysis panel   ANCHOR = `ANCHOR'   $S_DATE $S_TIME"
di "  key              : `KEY'"
di "  waves            :`WAVES'   (`NW' waves, wave_num 2..`=`NW'+1')"
di "  baseline controls: PODES wave `PREWAVE' (enumerated `PREMONTH'/`PREWAVE')"
di _dup(78) "="

local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

* ── 1. bridge id_parent_2003 <-> anchor id ───────────────────────────────────
* The native crosswalk already carries both columns, so no backward crosswalk is
* needed. For the 2003 anchor the bridge is the identity map.
import delimited "3. temp/chain_crosswalk_to_`ANCHOR'.csv", clear stringcols(_all)
keep id_parent_2003 `KEY'
drop if mi(id_parent_2003) | mi(`KEY')
duplicates drop
di "  (2003, `ANCHOR') pairs: " _N
tempfile bridge
qui save `bridge'

* ── 2. baseline values at the pre-wave, on the 2003 anchor ───────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep if year_podes == `PREWAVE'
qui count
if r(N) == 0 {
    di as error "  podes_panel_harmonized.dta has no wave `PREWAVE' — cannot build baseline controls"
    exit 459
}
keep id_parent_2003 `CTRL'
collapse (mean) `CTRL', by(id_parent_2003)
di "  2003 parents with wave-`PREWAVE' values: " _N
tempfile cpre
qui save `cpre'

* ── 3. broadcast onto anchor parents ─────────────────────────────────────────
use `bridge', clear
merge m:1 id_parent_2003 using `cpre', keep(master match) nogenerate
collapse (mean) `CTRL', by(`KEY')
foreach v of local CTRL {
    rename `v' b0_`v'
    label var b0_`v' "Baseline `v' (PODES wave `PREWAVE')"
}
di "  anchor parents receiving a baseline: " _N
tempfile base
qui save `base'

* ── 4. main panel ────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_p`ANCHOR'_b`ANCHOR'.dta", clear
keep if in_sample == 1
di "  in_sample rows: " _N

* Wave indexing starts at 2 in every version, matching 12d. The 2005-era battery
* was written against a panel whose first wave was index 2, so its literals
* (`g_wave > 2`, `cohort == 2`, `bxw_*_3`) only keep their meaning if every
* version numbers its first panel wave 2. The offset does not affect estimation:
* relative time is wave_num - g_wave.
gen wave_num = .
local i = 1
foreach w of local WAVES {
    local i = `i' + 1
    replace wave_num = `i' if year_podes == `w'
}
local LASTW = `i'
label var wave_num "PODES wave index (2 = `FIRSTWAVE' ... `LASTW' = 2024)"
assert !mi(wave_num)

* windowed exposure
preserve
    import delimited "3. temp/exposure_windowed_p`ANCHOR'.csv", clear stringcols(1)
    tempfile expo
    qui save `expo'
restore
merge m:1 `KEY' year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    replace `v' = 0 if missing(`v')
}

* first-exposure cohort
preserve
    use "3. temp/firstexp_windowed_p`ANCHOR'.dta", clear
    keep `KEY' g_wave first_event
    tempfile fx
    qui save `fx'
restore
merge m:1 `KEY' using `fx', keep(master match) nogenerate
replace g_wave = 0 if mi(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
label var D_treat "Exposed to MMI>=VI (absorbing, window-aligned)"
label var g_wave  "First-exposure wave index (0 = never exposed in the panel window)"

di _newline "  cohort composition (g_wave, in_sample rows):"
tab g_wave

* baseline controls
merge m:1 `KEY' using `base', keep(master match) gen(_mb)
di _newline "  baseline merge:"
tab _mb
drop _mb

* baseline contamination: first exposed before the baseline wave was enumerated
gen byte b0_contaminated = (!mi(first_event) & first_event < mdy(`PREMONTH', 1, `PREWAVE'))
label var b0_contaminated "Baseline wave `PREWAVE' is post-exposure (first_event < `PREMONTH'/1/`PREWAVE')"
qui count if b0_contaminated == 1
local ncont = r(N)
qui count
di "  rows with a contaminated baseline: `ncont' / " r(N) " (" %5.2f 100*`ncont'/r(N) "%)"

* nagari marker (West Sumatra, questionnaire r1101)
bysort `KEY': egen byte nagari = max(type == 3)
label var nagari "Nagari unit (West Sumatra, questionnaire r1101)"

* ── 5. baseline x wave controls, as plain variables ──────────────────────────
* Plain variables rather than factor syntax, so csdid and reghdfe both take them
* unchanged and one global holds the whole list. Wave index 2, the first panel
* wave, is omitted: it is the baseline wave, and its interaction is collinear
* with the level that village FE already absorb.
global ctrl_b0  ""
global ctrl_bxw ""
foreach v of local CTRL {
    global ctrl_b0 "$ctrl_b0 b0_`v'"
    forvalues w = 3/`LASTW' {
        gen double bxw_`v'_`w' = b0_`v' * (wave_num == `w')
        label var bxw_`v'_`w' "Baseline `v' x wave `w'"
        global ctrl_bxw "$ctrl_bxw bxw_`v'_`w'"
    }
}
di _newline "  \$ctrl_b0  (baseline levels, for csdid): $ctrl_b0"
di "  \$ctrl_bxw (baseline x wave, for reghdfe): " wordcount("$ctrl_bxw") " variables"

* ── 6. provenance + downstream-compatibility aliases ─────────────────────────
* 12a already creates prov_id_<ANCHOR>; only make it if it is absent, otherwise
* this is r(110) and the whole panel build dies at the last step.
capture confirm variable prov_id_`ANCHOR'
if _rc {
    gen int prov_id_`ANCHOR' = real(substr(`KEY', 1, 2))
}
label var prov_id_`ANCHOR' "Province code (first 2 digits of `KEY')"
capture confirm variable anchor_year
if _rc {
    gen int anchor_year = `ANCHOR'
}
label var anchor_year "Baseline boundary year this panel is anchored on"
assert anchor_year == `ANCHOR'

* Tier-B files merge on id_parent_2003, which in the 2005-era panels actually
* held 2005 values after the M1 rename. Keeping both names with identical
* content lets those files run unedited. The variable NAME does not identify the
* vintage; anchor_year does. Do not "fix" a merge key on the strength of its name.
if `ANCHOR' != 2003 {
    gen str10 id_parent_2003 = `KEY'
    label var id_parent_2003 "Alias of `KEY' (downstream compatibility; identical content)"
    qui count if id_parent_2003 != `KEY'
    assert r(N) == 0
    di _newline "  alias id_parent_2003 created (identical to `KEY')"
}

* ── 7. verification on the two primary outcomes ──────────────────────────────
di _newline(2) _dup(78) "="
di "VERIFICATION  (anchor `ANCHOR')"
di _dup(78) "="
di "  N = " _N
qui count if !mi(b0_rd_asph)
di "  rows with a baseline value: " r(N) "  (" %5.1f 100*r(N)/_N "%)"

foreach y in conflict_gate conflict_communal conflict_any {
    di _newline "  --- `y' ---"
    qui summ `y'
    di "   mean = " %6.4f r(mean) "   N = " r(N)
    capture noisily reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    capture noisily reghdfe `y' D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
}

compress
save "4. cleandata/analysis_panel_v`ANCHOR'.dta", replace
di _newline "  saved: 4. cleandata/analysis_panel_v`ANCHOR'.dta"
di _newline(2) "==== 00b DONE  anchor `ANCHOR'  $S_TIME ===="
log close
