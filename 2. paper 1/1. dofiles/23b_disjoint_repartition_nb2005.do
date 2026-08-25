********************************************************************************
* 23b_disjoint_repartition_nb2005.do
* Referee main55: the disjoint-control design used ONE random partition of
* never-treated controls across earthquakes; report the DISTRIBUTION of the pooled
* estimate across many random partitions to show the result does not depend on a
* lucky allocation. We repeat the random assignment 300 times (seed 42) and record
* the pooled stacked coefficient each time.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/event_assignment_nb2005.csv
* Output: 2. log/23b_disjoint_repartition_nb2005.log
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
log using "2. log/23b_disjoint_repartition_nb2005.log", replace text

di as text "==== Disjoint-control repartition distribution — $S_DATE $S_TIME ===="

* assignment + panel (mirror 23)
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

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

* usable events with onset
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
tempfile evindex
save `evindex'

* TREATED rows (fixed across partitions)
use `base', clear
keep if own_onset >= 3 & own_onset <= 8
merge m:1 ev_id using `evindex', keep(match) nogenerate keepusing(oe ev_idx)
gen rel = wave_num - oe
keep if inrange(rel, -2, 2)
gen byte treated = 1
gen byte post = (wave_num >= oe)
gen byte D = post
gen stack = ev_id
keep id_parent_2003 village_code wave_num conflict_any treated post D stack
tempfile trows
save `trows'

* never-treated village-wave rows (control pool, fixed)
use `base', clear
keep if own_onset == 99
keep id_parent_2003 village_code wave_num conflict_any
tempfile ntpanel
save `ntpanel'
* distinct never-treated villages
bysort id_parent_2003: keep if _n == 1
keep id_parent_2003
tempfile ntvill
save `ntvill'
count
di as text "  never-treated control villages = " r(N)

* ---- repeat random partitions ----
tempname RP
postfile `RP' double dhat using "3. temp/disjoint_repartition.dta", replace
set seed 42
local R = 300
forvalues r = 1/`R' {
    * random event per never-treated village
    use `ntvill', clear
    gen ev_idx = ceil(runiform()*`NEV')
    merge m:1 ev_idx using `evindex', keep(match) nogenerate keepusing(ev_id oe)
    rename ev_id ev_id_assigned
    rename oe oe_assigned
    tempfile ca
    save `ca'
    * control rows in assigned window
    use `ntpanel', clear
    merge m:1 id_parent_2003 using `ca', keep(match) nogenerate keepusing(ev_id_assigned oe_assigned)
    gen rel = wave_num - oe_assigned
    keep if inrange(rel, -2, 2)
    gen byte treated = 0
    gen byte post = (wave_num >= oe_assigned)
    gen byte D = 0
    gen stack = ev_id_assigned
    keep id_parent_2003 village_code wave_num conflict_any treated post D stack
    append using `trows'
    egen stack_id = group(stack)
    egen sv = group(stack_id village_code)
    egen sw = group(stack_id wave_num)
    quietly reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
    post `RP' (_b[D])
    if mod(`r', 50) == 0 di as text "  ... `r'/`R' partitions done"
}
postclose `RP'

use "3. temp/disjoint_repartition.dta", clear
summ dhat, detail
di as text ""
di as text "  RESULT repartition: N=" r(N) "  mean=" %8.5f r(mean) "  SD=" %8.5f r(sd) ///
    "  min=" %8.5f r(min) "  max=" %8.5f r(max)
di as text "  p5=" %8.5f r(p5) "  p50=" %8.5f r(p50) "  p95=" %8.5f r(p95)

di as text "23b_disjoint_repartition_nb2005.do DONE $S_DATE $S_TIME"
log close
