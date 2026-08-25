********************************************************************************
* zz_composition_ddd.do
* WITHIN-VILLAGE COMPOSITION DDD: the design that matches the paper's own claim.
*
* THE IDEA. "Motive Without Mobilization" is a claim about the COMPOSITION of
* conflict, not its level: village-vs-village fighting falls while within-village
* inter-group fighting does not. If the claim is compositional, the design should
* be compositional too.
*
*   y_{v,t,k} = beta (D_vt x Desa_k) + mu_{vt} + gamma_{vk} + delta_{tk} + e
*
* VILLAGE x WAVE fixed effects absorb EVERYTHING that happens to a village in a
* wave: regional conflict trajectories, the 2021 COVID collapse, cohort mean
* reversion, and any MMI measurement error that moves both conflict types alike.
* All four of the threats that killed the earlier designs are differenced out
* mechanically rather than assumed away.
*
* What remains to be assumed is far weaker: absent the earthquake, the GAP
* between inter-village and within-village conflict would have evolved similarly
* in shaken and unshaken villages. Levels may trend freely.
*
* WHY THIS MATTERS. The panel design passes its pre-test under province x wave FE
* but dies in HonestDiD at Mbar=0 without a sign restriction that assumes away
* the very threat of concern. The within-event design is cleaner but rests on 27
* shocks. This design has the full sample AND an FE structure that removes the
* confounds, so it is the one route that does not trade power for identification.
*
* Types: desa (inter-village) vs warga (within-village inter-group). suku is
* excluded: it is an order of magnitude rarer (0.0005 vs 0.013/0.017) and would
* add noise, not contrast. conflict_desa is not asked before 2008, so the sample
* is waves 3-8 (2008-2024).
*
* Output: 5. output/tables/tab_composition_ddd.csv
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
log using "2. log/zz_composition_ddd.log", replace text

di as text "==== Composition DDD — $S_DATE $S_TIME ===="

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
keep if wave_num >= 3                      // conflict_desa not asked before 2008

gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen rel = wave_num - g_wave if g_wave > 0

keep id_parent_2005 village_code wave_num prov g_wave D_treat rel ///
     conflict_desa conflict_warga
drop if missing(conflict_desa) | missing(conflict_warga)

qui count
di as text "  village-wave cells: " r(N)

* ── stack the two conflict types ──────────────────────────────────────────────
expand 2
bysort village_code wave_num: gen byte desa_k = (_n == 2)
gen byte y = cond(desa_k, conflict_desa, conflict_warga)
label define TK 0 "warga (dalam desa)" 1 "desa (antar desa)"
label values desa_k TK

qui count
di as text "  stacked village-wave-type rows: " r(N)
tabstat y, by(desa_k) stat(mean n) format(%9.5f)

egen vw = group(village_code wave_num)      // village x wave
egen vt = group(village_code desa_k)        // village x type
gen byte Dxdesa = D_treat * desa_k

* event-time interactions
replace rel = -3 if rel < -3 & !mi(rel)
replace rel =  3 if rel >  3 & !mi(rel)
forvalues k = 2/3 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(rel)
    gen byte Lx`k' = lead`k' * desa_k
}
forvalues k = 0/3 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(rel)
    gen byte Gx`k' = lag`k' * desa_k
}

tempname pf
postfile `pf' str28 spec str12 term double b se p n using "3. temp/_comp_ddd.dta", replace

* ── 1. benchmark: separate two-way FE regressions, one per type ───────────────
di as text _newline _dup(72) "="
di as text "1. PEMBANDING: regresi terpisah (FE desa + gelombang)"
di as text _dup(72) "="
foreach k in 0 1 {
    local nm = cond(`k'==1, "desa", "warga")
    qui reghdfe y D_treat if desa_k == `k', absorb(village_code wave_num) vce(cluster village_code)
    post `pf' ("1_separate_twfe") ("`nm'") (_b[D_treat]) (_se[D_treat]) ///
        (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N))
    di as text "  `nm': b=" %9.6f _b[D_treat] " se=" %8.6f _se[D_treat] ///
        " p=" %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
}

* ── 2. the composition DDD ────────────────────────────────────────────────────
di as text _newline _dup(72) "="
di as text "2. DDD KOMPOSISI: FE desa x gelombang + desa x jenis + jenis x gelombang"
di as text _dup(72) "="
qui reghdfe y Dxdesa, absorb(vw vt desa_k#wave_num) vce(cluster village_code)
post `pf' ("2_composition_ddd") ("Dxdesa") (_b[Dxdesa]) (_se[Dxdesa]) ///
    (2*normal(-abs(_b[Dxdesa]/_se[Dxdesa]))) (e(N))
di as text "  Dxdesa: b=" %9.6f _b[Dxdesa] " se=" %8.6f _se[Dxdesa] ///
    " p=" %6.4f 2*normal(-abs(_b[Dxdesa]/_se[Dxdesa])) " N=" e(N)
di as text "  (efek utama D_treat terserap FE desa x gelombang -- itu intinya)"

* ── 3. event study on the composition ─────────────────────────────────────────
di as text _newline _dup(72) "="
di as text "3. EVENT STUDY KOMPOSISI (referensi rel=-1)"
di as text _dup(72) "="
qui reghdfe y Lx3 Lx2 Gx0 Gx1 Gx2 Gx3, absorb(vw vt desa_k#wave_num) vce(cluster village_code)
local NN = e(N)
foreach t in Lx3 Lx2 Gx0 Gx1 Gx2 Gx3 {
    post `pf' ("3_eventstudy") ("`t'") (_b[`t']) (_se[`t']) ///
        (2*normal(-abs(_b[`t']/_se[`t']))) (`NN')
    di as text "    " %-5s "`t'" " b=" %10.6f _b[`t'] " se=" %9.6f _se[`t'] ///
        " p=" %6.4f 2*normal(-abs(_b[`t']/_se[`t']))
}
qui test Lx3 Lx2
di as text _newline "  UJI GABUNGAN PRA-PERIODE: F=" %6.3f r(F) "  p=" %6.4f r(p)
post `pf' ("3_eventstudy") ("leads_joint") (.) (.) (r(p)) (`NN')

* ── 4. future-exposure placebo on the composition ─────────────────────────────
gen byte D_future = (g_wave == wave_num + 1) if g_wave == 0 | wave_num < g_wave
gen byte Fxdesa = D_future * desa_k
qui reghdfe y Fxdesa if g_wave == 0 | wave_num < g_wave, ///
    absorb(vw vt desa_k#wave_num) vce(cluster village_code)
post `pf' ("4_placebo") ("Fxdesa") (_b[Fxdesa]) (_se[Fxdesa]) ///
    (2*normal(-abs(_b[Fxdesa]/_se[Fxdesa]))) (e(N))
di as text _newline "4. PLASEBO paparan masa depan: b=" %9.6f _b[Fxdesa] ///
    " se=" %8.6f _se[Fxdesa] " p=" %6.4f 2*normal(-abs(_b[Fxdesa]/_se[Fxdesa]))

* ── 5. robustness: cluster at kabupaten, and drop wave 7 (COVID) ──────────────
di as text _newline _dup(72) "="
di as text "5. ROBUSTNESS"
di as text _dup(72) "="
gen str4 kab_s2 = substr(id_parent_2005, 1, 4)
destring kab_s2, gen(kab) force
qui reghdfe y Dxdesa, absorb(vw vt desa_k#wave_num) vce(cluster kab)
post `pf' ("5_cluster_kab") ("Dxdesa") (_b[Dxdesa]) (_se[Dxdesa]) ///
    (2*normal(-abs(_b[Dxdesa]/_se[Dxdesa]))) (e(N))
di as text "  klaster kabupaten: b=" %9.6f _b[Dxdesa] " se=" %8.6f _se[Dxdesa] ///
    " p=" %6.4f 2*normal(-abs(_b[Dxdesa]/_se[Dxdesa]))

qui reghdfe y Dxdesa if wave_num != 7, absorb(vw vt desa_k#wave_num) vce(cluster village_code)
post `pf' ("5_drop_covid") ("Dxdesa") (_b[Dxdesa]) (_se[Dxdesa]) ///
    (2*normal(-abs(_b[Dxdesa]/_se[Dxdesa]))) (e(N))
di as text "  tanpa gelombang 2021: b=" %9.6f _b[Dxdesa] " se=" %8.6f _se[Dxdesa] ///
    " p=" %6.4f 2*normal(-abs(_b[Dxdesa]/_se[Dxdesa])) " N=" e(N)

postclose `pf'
use "3. temp/_comp_ddd.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(spec) noobs
export delimited using "5. output/tables/tab_composition_ddd.csv", replace

log close
