********************************************************************************
* 23_disjoint_controls_nb2005.do
* Disjoint-control robustness (referee main52/54 blocker #4). The stacked event
* design (13_stacked) reuses never/not-yet-treated control villages across stacks,
* which is why the two-way (event x village) variance matrix was non-positive
* definite. Here each control village enters EXACTLY ONE earthquake: we restrict
* controls to NEVER-treated villages and randomly assign each (seed 42) to one of
* the usable earthquakes. Stacks are then independent, so earthquake-level
* clustering is clean and the reuse concern is removed by construction. If the
* pooled and treated-village-weighted estimates match the reused-control design,
* reuse does not drive the result.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/event_assignment_nb2005.csv
* Output: 2. log/23_disjoint_controls_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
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
log using "2. log/23_disjoint_controls_nb2005.log", replace text

di as text "==== Disjoint-control stacked design — $S_DATE $S_TIME ===="

* village -> first-event assignment
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

* outcome panel (in-sample)
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using `assign', keep(master match) nogenerate
gen own_onset = onset_wave
replace own_onset = 99 if missing(own_onset)
keep id_parent_2003 village_code wave_num conflict_any own_onset ev_id
tempfile base
save `base'

* usable events: onset 3-8, >=20 in-sample first-treated villages
use `base', clear
keep if own_onset >= 3 & own_onset <= 8
bysort ev_id id_parent_2003: keep if _n == 1
contract ev_id own_onset, freq(n_treat)
keep if n_treat >= 20
sort own_onset ev_id
gen ev_idx = _n
rename own_onset oe
keep ev_idx ev_id oe
local NEV = _N
di as text "  usable events = `NEV'"
tempfile evindex
save `evindex'

* ---- TREATED rows: villages first-treated by a usable event ----
use `base', clear
keep if own_onset >= 3 & own_onset <= 8
merge m:1 ev_id using `evindex', keep(match) nogenerate keepusing(oe ev_idx)
gen rel = wave_num - oe
keep if inrange(rel, -2, 2)
gen byte treated = 1
gen byte post = (wave_num >= oe)
gen byte D = post
gen stack = ev_id
keep id_parent_2003 village_code wave_num conflict_any treated post D rel stack
tempfile trows
save `trows'

* ---- CONTROL assignment: each never-treated village -> ONE random event ----
use `base', clear
keep if own_onset == 99
bysort id_parent_2003: keep if _n == 1
keep id_parent_2003
set seed 42
gen ev_idx = ceil(runiform()*`NEV')
merge m:1 ev_idx using `evindex', keep(match) nogenerate keepusing(ev_id oe)
tempfile ctrlassign
save `ctrlassign'
di as text "  never-treated controls assigned (1 event each): N=" _N

* ---- CONTROL rows: never-treated waves in their assigned event's window ----
use `base', clear
keep if own_onset == 99
drop ev_id      // stale (empty for never-treated); assigned ev_id comes from ctrlassign
merge m:1 id_parent_2003 using `ctrlassign', keep(match) nogenerate keepusing(ev_id oe)
gen rel = wave_num - oe
keep if inrange(rel, -2, 2)
gen byte treated = 0
gen byte post = (wave_num >= oe)
gen byte D = 0
gen stack = ev_id
keep id_parent_2003 village_code wave_num conflict_any treated post D rel stack
tempfile crows
save `crows'

* ---- assemble disjoint stacks ----
use `trows', clear
append using `crows'
egen stack_id = group(stack)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
* verify disjointness: each village in exactly one stack
bysort id_parent_2003 stack_id: gen byte _fs = (_n==1)
bysort id_parent_2003: egen nstacks = total(_fs)
summ nstacks
di as text "  max stacks per village (should be 1) = " r(max)
drop _fs nstacks
count if treated==1 & post==0
di as text "  treated pre-cells = " r(N)
count if treated==0 & post==0
di as text "  disjoint-control pre-cells = " r(N)

di as text ""
di as text "==== (1) pooled disjoint-control DiD ===="
reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
di as text "  RESULT disjoint_vclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
reghdfe conflict_any D, absorb(sv sw) vce(cluster stack_id)
di as text "  RESULT disjoint_eclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") nclust=" e(N_clust)

* ---- event-specific + treated-village-weighted mean + bootstrap ----
di as text ""
di as text "==== (2) event-specific (disjoint) + earthquake bootstrap ===="
tempname EB
postfile `EB' double b_event double n_treat double stackid using "3. temp/disjoint_event.dta", replace
levelsof stack_id, local(slist)
foreach s of local slist {
    capture drop _tv
    quietly egen _tv = tag(village_code) if stack_id==`s' & treated==1
    quietly count if _tv==1
    local nt = r(N)
    capture drop _tv
    if `nt' >= 20 {
        capture reghdfe conflict_any D if stack_id==`s', absorb(village_code wave_num) vce(cluster village_code)
        if !_rc post `EB' (_b[D]) (`nt') (`s')
    }
}
postclose `EB'

use "3. temp/disjoint_event.dta", clear
count
local nev = r(N)
quietly summ b_event [aw=n_treat]
local theta = r(mean)
di as text "  disjoint events = `nev'  treated-village-weighted mean=" %8.4f `theta'
tempfile evfile
save `evfile'
set seed 42
tempfile bd
postfile bpf double tb using `bd', replace
forvalues r = 1/9999 {
    use `evfile', clear
    bsample
    quietly summ b_event [aw=n_treat]
    post bpf (r(mean))
}
postclose bpf
use `bd', clear
quietly summ tb
local seb = r(sd)
_pctile tb, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if tb >= 0
local pg = r(N)/9999
quietly count if tb <= 0
local pl = r(N)/9999
local pv = 2*min(`pg', `pl')
if `pv' > 1 local pv = 1
di as text "  RESULT disjoint_boot: theta=" %8.4f `theta' "  SE=" %7.4f `seb' ///
    "  95% CI [" %7.4f `lo' ", " %7.4f `hi' "]  p=" %6.4f `pv'

* ================================================================
* Contribution to tab_event_inference_nb2005.tex, Panel A row 5 (added
* 2026-07-28). Assembled by 20_event_bootstrap_nb2005.do (master step B2b.5,
* the last do-file in this block); see that file's tail for the esttab/
* file-write export code.
* ================================================================
preserve
    clear
    set obs 1
    gen byte roworder = 5
    gen str48 rowlabel = "Disjoint controls, treated-wtd (event boot.)"
    gen double estimate = `theta'
    gen double se       = `seb'
    gen double cilo      = `lo'
    gen double cihi      = `hi'
    gen double p         = `pv'
    gen double events    = `nev'
    save "3. temp/tab_evinf_panelA_disjoint.dta", replace
    di as text "  Saved: 3. temp/tab_evinf_panelA_disjoint.dta (1 row)"
restore

di as text "23_disjoint_controls_nb2005.do DONE $S_DATE $S_TIME"
log close
