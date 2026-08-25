********************************************************************************
* 31_warga_shocklevel_nb2005.do
* EXPLORATORY (referee main74 #2): give the definition-stable WARGA outcome the SAME
* earthquake-level treatment as the composite Panel C. Replicates the windowed stacked
* event-by-event design (13_stacked) but on conflict_warga: per-event ATT, then the
* treated-village-weighted mean with an event-level block bootstrap, plus the
* equal-event mean. NOT written into the paper.
* Output: 2. log/31_warga_shocklevel_nb2005.log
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
log using "2. log/31_warga_shocklevel_nb2005.log", replace text

* ---- village -> first-event assignment ----
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

* ---- outcome panel (in-sample) ----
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
keep id_parent_2003 village_code wave_num conflict_warga own_onset ev_id
tempfile base
save `base'

* ---- usable events: onset 3-8, >=20 in-sample first-treated ----
use `base', clear
preserve
    keep if own_onset >= 3 & own_onset <= 8
    bysort ev_id id_parent_2003: keep if _n == 1
    contract ev_id own_onset, freq(n_treat)
    keep if n_treat >= 20
    tempfile events
    save `events'
restore

* ---- build stacks ----
tempfile stackacc
local first = 1
levelsof ev_id if own_onset >= 3 & own_onset <= 8, local(evlist)
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        if _N == 0 continue
        local oe = own_onset[1]
    }
    use `base', clear
    gen byte treated = (ev_id == "`e'") & !missing(ev_id)
    keep if treated == 1 | own_onset == 99 | own_onset > `oe'
    drop if treated == 0 & wave_num >= own_onset
    gen rel = wave_num - `oe'
    keep if inrange(rel, -2, 2)
    gen byte post = (wave_num >= `oe')
    gen byte D = treated * post
    gen stack = "`e'"
    keep id_parent_2003 village_code wave_num conflict_warga treated post D rel stack
    if `first' == 1 {
        save `stackacc', replace
        local first = 0
    }
    else {
        append using `stackacc'
        save `stackacc', replace
    }
}
use `stackacc', clear
egen stack_id = group(stack)

* ---- per-event ATT on WARGA ----
tempname EB
postfile `EB' double bw double sew double n_treat_event double stackid using "3. temp/warga_event_specific.dta", replace
levelsof stack_id, local(slist)
foreach s of local slist {
    capture drop _tv
    quietly egen _tv = tag(village_code) if stack_id == `s' & treated == 1
    quietly count if _tv == 1
    local nt = r(N)
    capture drop _tv
    capture reghdfe conflict_warga D if stack_id == `s', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc post `EB' (_b[D]) (_se[D]) (`nt') (`s')
}
postclose `EB'

* ---- aggregation + earthquake-level block bootstrap (mirror of composite Panel C) ----
use "3. temp/warga_event_specific.dta", clear
drop if missing(bw)
quietly count
local NE = r(N)
quietly summ bw [aw=n_treat_event]
local tw = r(mean)
quietly count if bw < 0
local neg = r(N)
ttest bw == 0
local eq = r(mu_1)
local eqp = r(p)
set seed 42
tempname bpf
tempfile draws
postfile `bpf' double tb using `draws', replace
forvalues r = 1/9999 {
    preserve
        bsample
        quietly summ bw [aw=n_treat_event]
        post `bpf' (r(mean))
    restore
}
postclose `bpf'
use `draws', clear
quietly summ tb
local se = r(sd)
_pctile tb, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if tb >= 0
local pg = r(N)/9999
quietly count if tb <= 0
local pval = 2*min(`pg', r(N)/9999)
if `pval' > 1 local pval = 1

di as text _newline _dup(72) "="
di as text "WARGA earthquake-level inference (mirror of composite Panel C):"
di as text "  events = `NE'"
di as text "  treated-village-weighted ATT (warga) = " %8.5f `tw'
di as text "  event block-bootstrap SE             = " %8.5f `se'
di as text "  95% percentile CI                    = [" %8.5f `lo' ", " %8.5f `hi' "]"
di as text "  two-sided bootstrap p-value          = " %6.4f `pval'
di as text "  equal-event mean (warga)             = " %8.5f `eq' "  (t-test p=" %6.4f `eqp' ")"
di as text "  events negative                      = `neg'/`NE'"
di as text _dup(72) "="
di as text "31_warga_shocklevel_nb2005.do DONE $S_DATE $S_TIME"
log close
