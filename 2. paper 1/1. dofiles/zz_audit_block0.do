********************************************************************************
* zz_audit_block0.do — ADVERSARIAL AUDIT of Block0 Fase 1-2 claims
* Created by auditor. Deletable. Writes no project data files.
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_audit_block0.log", replace text

di as text "==== AUDIT START $S_DATE $S_TIME ===="

* ---------- C1: does collapse (sum) fabricate 0 for all-missing groups? ----------
di as text _newline "---- C1: collapse (sum) all-missing group behavior ----"
clear
input byte g double x
1 .
1 .
2 5
2 .
3 0
end
gen byte one = 1
collapse (count) nn=x (sum) sx=x (max) mx=x (min) mnx=x (firstnm) fx=x, by(g)
list, noobs
* expectation per claim: g=1 sx==0 (fabricated), mx/mnx/fx missing
assert sx == 0 & nn == 0 & mi(mx) & mi(mnx) & mi(fx) if g == 1
assert sx == 5 & nn == 1 if g == 2
di as result "C1: (sum)->0, (count)->0, (max/min/firstnm)->missing CONFIRMED"

* ---------- C10: native vs p2005 panel equivalence ----------
di as text _newline "---- C10: podes_mmi_native_b2005 vs podes_mmi_p2005_b2005 ----"
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
rename id_parent_2005 id_parent_2003
rename prov_id_2005   prov_id_2003
rename region_id_2005 region_id_2003
rename kec_id_2005    kec_id_2003
rename desa_id_2005   desa_id_2003
tempfile p2005
save `p2005'
use "4. cleandata/podes_mmi_native_b2005.dta", clear
di "native N = " _N
count if in_sample == 1
di "native in_sample = " r(N)
codebook village_code, compact
* compare core variables cell-by-cell
merge 1:1 id_parent_2003 year_podes using `p2005', ///
    keepusing(conflict_any pop n_hh n_puskesmas pusk_avail n_schl_prm ///
              L_pop L_n_puskesmas L_pusk_avail in_sample L_mmi_mean) ///
    gen(_meq) update replace
tab _meq
* _meq: 3=match not updated (identical), 4=updated (differed), 5=conflict
count if inlist(_meq, 4, 5)
di "cells where panels DIFFER on compared vars (must be 0): " r(N)
assert !inlist(_meq, 4, 5)
count if _meq != 3
di "obs present in only one panel (must be 0): " r(N)

* ---------- C8: why did in_sample fall 296,093 -> 296,079? ----------
di as text _newline "---- C8: dropped-village forensics ----"
use "4. cleandata/podes_panel_p2005_unbalanced.dta", clear
* replicate the balance filter, then find villages failing ONLY the pop clause
gen _key_pop  = mi(pop) & year_podes <= 2011
gen _key_conf = mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2005: egen _maxpop  = max(_key_pop)
bysort id_parent_2005: egen _maxconf = max(_key_conf)
bysort id_parent_2005: gen _nw = _N
bysort id_parent_2005 (year_podes): gen _first = _n == 1
count if _first & _nw == 7 & _maxconf == 0 & _maxpop == 1
di "villages excluded from balanced panel SOLELY by the pop<=2011 clause: " r(N)
levelsof id_parent_2005 if _first & _nw == 7 & _maxconf == 0 & _maxpop == 1, ///
    local(dropvill) clean
foreach v of local dropvill {
    di as text "  village `v':"
    list year_podes pop n_hh conflict_intergroup n_raw_villages ///
        if id_parent_2005 == "`v'", noobs
}

* ---------- C8b: pusk_avail coverage in the analysis panel ----------
di as text _newline "---- C8b: pusk_avail by wave, full panel + in_sample ----"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
tabstat pusk_avail, by(year_podes) stat(n mean) format(%9.3f)
count if mi(pusk_avail)
di "pusk_avail missing overall: " r(N)
count if mi(L_pusk_avail) & year_podes > 2005
di "L_pusk_avail missing beyond first wave: " r(N)

* ---------- C6: independent re-derivation of headline numbers ----------
di as text _newline "---- C6: re-derive headline regressions ----"
keep if in_sample == 1
count
di "in_sample N = " r(N)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
global ctrl_ph3  "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

qui reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as result "no-ctrl:   b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat] " N=" e(N)
qui reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as result "old ctrl:  b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat] " N=" e(N)
qui reghdfe conflict_any D_treat $ctrl_ph3, absorb(village_code wave_num) vce(cluster village_code)
di as result "ph3 ctrl:  b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat] " N=" e(N)

* which waves survive the OLD ctrl_base listwise deletion?
egen byte _anymiss_old = rowmiss($ctrl_base)
tab year_podes if _anymiss_old == 0
* ph3 on the OLD-ctrl subsample: is the -0.020 driven by sample or by controls?
qui reghdfe conflict_any D_treat $ctrl_ph3 if _anymiss_old == 0, ///
    absorb(village_code wave_num) vce(cluster village_code)
di as result "ph3 ctrl on old-ctrl sample: b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat] " N=" e(N)
* no-controls on the ph3 estimation sample
qui reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
egen byte _anymiss_ph3 = rowmiss($ctrl_ph3)
qui reghdfe conflict_any D_treat if _anymiss_ph3 == 0 & !mi(conflict_any), ///
    absorb(village_code wave_num) vce(cluster village_code)
di as result "no-ctrl on ph3 sample:       b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat] " N=" e(N)

di as text _newline "==== AUDIT DONE $S_DATE $S_TIME ===="
log close
