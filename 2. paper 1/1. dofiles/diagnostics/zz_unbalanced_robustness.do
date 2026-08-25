********************************************************************************
* zz_unbalanced_robustness.do
* Robustness: does the BALANCED-PANEL requirement drive the headline result?
*
* Production keeps a village only if it is observed in all 7 waves AND has no
* missing pop(<=2011)/conflict_intergroup(>=2008) in ANY wave
* (12a_collapse_podes_p2005.do:176). The quality rule BROADCASTS: one bad cell
* deletes the village from all 7 waves (495 bad 2008 cells -> 466 villages
* dropped -> 3,262 village-cells lost, a 6.6x cost).
*
* Measured 2026-08-16: the panel covers 43,351 of the 49,793 villages that
* physically sit in KRB class 3-4 (87.06%), and the excluded ones are MORE
* shaken (ever MMI>=VII 16.76% vs 10.70%). This file tests whether relaxing the
* balance requirement moves the estimate.
*
* Three samples, identical specification:
*   S1 BALANCED   n_waves==7 & quality ok   = PRODUCTION (validity check)
*   S2 RELAXED    n_waves==7                = keep village, drop only bad cell
*   S3 UNBALANCED all villages              = every village ever observed
*
* Controls are deliberately OMITTED: $ctrl_base is baseline(2005) x wave, and
* villages entering after 2005 have no baseline, so conditioning on it would
* silently re-impose the very restriction under test. Compare against the
* production NO-CONTROL anchor m0 = -0.0186348 (0.0031610), N=303,457.
*
* Output: 5. output/tables/tab_unbalanced_robustness.csv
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
log using "2. log/zz_unbalanced_robustness.log", replace text

di as text "==== Unbalanced-panel robustness — $S_DATE $S_TIME ===="

* ── inputs ────────────────────────────────────────────────────────────────────
import delimited "4. cleandata/krb_flag_native_b2005.csv", clear ///
    stringcols(1) varnames(1)
keep id_parent_2005 in_sample
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
duplicates drop id_parent_2005, force
tempfile krb
save `krb'

import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile expo
save `expo'

* ── panel: UNBALANCED, before any balance/quality filter ──────────────────────
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
di as text "unbalanced input: N=" _N

* replicate 12a:167-171 exactly
gen _key_miss = mi(pop) & year_podes <= 2011
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2005 year_podes: egen _nmiss_cell = sum(_key_miss)
bysort id_parent_2005: egen _maxmiss = max(_nmiss_cell)
gen byte _bad = (_maxmiss > 0)
egen byte _tagw = tag(id_parent_2005 year_podes)
bysort id_parent_2005: egen _nw = sum(_tagw)

merge m:1 id_parent_2005 using `krb', keep(master match) nogenerate
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    capture replace `v' = 0 if missing(`v')
    if _rc gen byte `v' = 0
}

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

egen village_code = group(id_parent_2005)

* ── sample flags ──────────────────────────────────────────────────────────────
gen byte S1 = (_nw == 7 & _bad == 0 & in_sample == 1)   // production
gen byte S2 = (_nw == 7             & in_sample == 1)   // relaxed quality
gen byte S3 = (                       in_sample == 1)   // fully unbalanced

foreach s in S1 S2 S3 {
    qui count if `s' == 1
    local n_`s' = r(N)
    qui levelsof village_code if `s' == 1, local(vv)
    local v_`s' : word count `vv'
    di as text "`s': cells=" `n_`s'' "  villages=" `v_`s''
}

* ── estimation ────────────────────────────────────────────────────────────────
tempname pf
postfile `pf' str12 sample str20 outcome double b se n nvill base ///
    using "3. temp/_unbal_rob.dta", replace

foreach s in S1 S2 S3 {
    foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
        qui count if `s' == 1 & !mi(`y')
        if r(N) == 0 continue
        qui summ `y' if `s' == 1
        local bm = r(mean)
        qui reghdfe `y' D_treat if `s' == 1, ///
            absorb(village_code year_podes) vce(cluster village_code)
        local nv = e(N_clust)   // clusters = villages in the estimation sample
        post `pf' ("`s'") ("`y'") (_b[D_treat]) (_se[D_treat]) (e(N)) (`nv') (`bm')
        di as text "  `s' `y': b=" %9.6f _b[D_treat] "  se=" %8.6f _se[D_treat] ///
            "  N=" e(N) "  villages=" `nv'
    }
}
postclose `pf'

use "3. temp/_unbal_rob.dta", clear
gen double t = b / se
gen double p = 2*normal(-abs(t))
gen double relative = b / base
format b se %9.6f
format t p relative %8.4f
list, sepby(sample) noobs
export delimited using "5. output/tables/tab_unbalanced_robustness.csv", replace

di as text ""
di as text "==== VALIDITY CHECK ===="
di as text "S1 conflict_any must reproduce production m0:"
di as text "  target b = -0.0186348   se = 0.0031610   N = 303,457"
qui list b se n if sample == "S1" & outcome == "conflict_any"

log close
