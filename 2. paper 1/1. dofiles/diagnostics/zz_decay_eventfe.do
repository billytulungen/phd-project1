********************************************************************************
* zz_decay_eventfe.do
* A VALID decay test: does the effect fade with time since the earthquake?
*
* WHY THIS REPLACES zz_timing_gradient.do. That file entered d6_w0..d6_w3 together
* and found no decay, but the test was confounded by composition: each window was
* dominated by a DIFFERENT earthquake in a DIFFERENT wave (w0 was 88% wave 2005
* and w3 88% wave 2008, both the Aceh tsunami and Nias-Simeulue villages; w2 was
* Palu and Lombok in wave 2021). Comparing those coefficients compared events, not
* elapsed times, so "no decay" did not follow.
*
* THE FIX. For every village-wave, identify the MOST RECENT earthquake that shook
* it at MMI>=VI, and the months elapsed to that wave's enumeration. Adding EVENT
* fixed effects then identifies each lag coefficient WITHIN the same earthquake:
* one quake is observed at successive lags as later waves arrive, so lag varies
* within event across waves while event FE absorbs the event's own level.
* Composition is still concentrated (the top event supplies 26-66% of a bin),
* which is exactly why the event FE is required rather than optional.
*
* WHY IT MATTERS FOR THE PAPER. The absorbing estimate does not fade: it peaks
* around 4.6 years and is still full strength near 13 years. Disruption of
* mobilisation cannot behave that way, but an unabsorbed differential trend can.
* This is therefore the paper's mechanism test, not a robustness check:
*     decay present -> the disruption story is supported and can be written
*     flat profile  -> the mechanism claim must be dropped, whatever the
*                      reduced-form association shows
*
* Reference group: village-waves with no prior MMI>=VI exposure on record.
*
* Output: 5. output/tables/tab_decay_eventfe.csv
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
log using "2. log/zz_decay_eventfe.log", replace text

import delimited "3. temp/lag_since_event.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
destring year_podes lag_m lagbin mmi_mean_event, replace force
egen event_num = group(event_id)
keep id_parent_2005 year_podes lagbin lag_m event_num mmi_mean_event
tempfile lagf
save `lagf'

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
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force

merge m:1 id_parent_2005 year_podes using `lagf', keep(master match) nogenerate
replace lagbin   = 0 if missing(lagbin)      // no prior exposure = reference
replace event_num = 0 if missing(event_num)

label define LB 0 "belum pernah" 1 "0-12 bln" 2 "12-24" 3 "24-36" 4 "36-48" ///
                5 "48-72" 6 "72-120" 7 "120+"
label values lagbin LB
di as text _newline "  sebaran lagbin (in_sample):"
tab lagbin

tempname pf
postfile `pf' str14 spec str16 outcome int bin double b se p n ///
    using "3. temp/_decay.dta", replace

foreach SPEC in noeventfe eventfe eventfe_provwave {
    if "`SPEC'" == "noeventfe"        local ABS "village_code wave_num"
    if "`SPEC'" == "eventfe"          local ABS "village_code wave_num event_num"
    if "`SPEC'" == "eventfe_provwave" local ABS "village_code prov#wave_num event_num"

    di as text _newline _dup(76) "="
    di as text "SPEC = `SPEC'"
    di as text _dup(76) "="
    foreach y in conflict_any conflict_gate conflict_desa {
        qui count if !mi(`y')
        if r(N) == 0 continue
        qui summ `y'
        local base = r(mean)
        qui reghdfe `y' ib0.lagbin, absorb(`ABS') vce(cluster village_code)
        local NN = e(N)
        di as text _newline "  `y'  (basis " %6.4f `base' ", N=" %9.0fc `NN' ")"
        forvalues b = 1/7 {
            capture local bb = _b[`b'.lagbin]
            if _rc continue
            local ss = _se[`b'.lagbin]
            local pp = 2*normal(-abs(`bb'/`ss'))
            post `pf' ("`SPEC'") ("`y'") (`b') (`bb') (`ss') (`pp') (`NN')
            local st = cond(`pp'<.01,"***",cond(`pp'<.05,"** ",cond(`pp'<.1,"*  ","   ")))
            di as text "    bin " %1.0f `b' " " %-10s "`: label LB `b''" ///
                " b=" %10.6f `bb' "`st' se=" %9.6f `ss' "  %basis=" %7.1f 100*`bb'/`base'
        }
        * decay test: recent (bins 1-2) versus distant (bins 6-7)
        qui test 1.lagbin + 2.lagbin = 6.lagbin + 7.lagbin
        di as text "    UJI PELURUHAN (bin1+2 = bin6+7): F=" %6.3f r(F) "  p=" %6.4f r(p)
        post `pf' ("`SPEC'") ("`y'") (99) (.) (.) (r(p)) (`NN')
    }
}
postclose `pf'

use "3. temp/_decay.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(spec outcome) noobs
export delimited using "5. output/tables/tab_decay_eventfe.csv", replace

log close
