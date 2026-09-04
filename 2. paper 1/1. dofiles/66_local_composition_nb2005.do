*===============================================================================
* 66_local_composition_nb2005.do
* Referee (prioritas #1): bawa kontras komposisi theft-minus-warga ke DALAM
* desain gempa-yang-sama. Perbandingan menahan gempa dan gelombang konstan:
* desa MMI>=VI lawan desa yang merasakan gempa SAMA pada intensitas sub-merusak
* (MMI in [4,6)). Objek yang dicari: beta_theft - beta_warga, dengan inferensi
* di tingkat gempa.
* EKSPLORASI: belum masuk paper.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/66_local_composition_nb2005.log", replace text
di _dup(70) "="
di "66_local_composition_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

*── keanggotaan stack: event x desa ───────────────────────────────────────────
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated
tempfile mem
save `mem'

*── outcome konflik ───────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num year_podes conflict_warga conflict_any
tempfile panel
save `panel'

*── outcome kejahatan ─────────────────────────────────────────────────────────
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 year_podes crime_theft
tempfile crime
save `crime'

use `panel', clear
merge 1:1 id_parent_2003 year_podes using `crime', keep(master match) nogen

*── gabungkan ke stack, jendela [-2,+2] ───────────────────────────────────────
joinby id_parent_2003 using `mem'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

* sampel bersama: kedua outcome harus ada
keep if !mi(conflict_warga) & !mi(crime_theft)
qui count
di as text "  baris desain lokal (sampel bersama) = " r(N)
qui levelsof stack_id, local(SL)
di as text "  gempa dalam desain = " `: word count `SL''
qui su D
di as text "  pangsa sel terpapar-pasca = " %5.3f r(mean)

*── (1) efek per outcome, dalam gempa yang sama ───────────────────────────────
di _n _dup(70) "="
di "  (1) EFEK PER OUTCOME DI DALAM GEMPA YANG SAMA"
di _dup(70) "="
foreach y in crime_theft conflict_warga conflict_any {
    qui reghdfe `y' D, absorb(sv sw) vce(cluster village_code)
    local b_`y' = _b[D]
    di as text "  `y' : D=" %9.5f _b[D] " (SE desa " %8.5f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
    qui reghdfe `y' D, absorb(sv sw) vce(cluster stack_id)
    di as text "        idem, klaster GEMPA: SE=" %8.5f _se[D] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " nclust=" e(N_clust)
}

*── (2) kontras komposisi: outcome ditumpuk, FE ter-interaksi outcome ─────────
di _n _dup(70) "="
di "  (2) KONTRAS KOMPOSISI DI DALAM GEMPA YANG SAMA"
di _dup(70) "="
preserve
    keep sv sw stack_id village_code D crime_theft conflict_warga
    rename crime_theft    y1
    rename conflict_warga y2
    gen long _row = _n
    reshape long y, i(_row) j(outcome)
    label define OC 1 "theft" 2 "warga"
    label values outcome OC
    egen ov = group(outcome sv)
    egen ow = group(outcome sw)
    egen oe = group(outcome stack_id)

    di _n as text "  -- klaster desa --"
    qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster village_code)
    qui lincom 1.outcome#c.D - 2.outcome#c.D
    di as text "    theft  = " %9.5f _b[1.outcome#c.D] "   warga = " %9.5f _b[2.outcome#c.D]
    di as text "    RESULT divergensi (theft-warga) = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p) " N=" e(N)

    di _n as text "  -- klaster GEMPA (unit penugasan) --"
    qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster stack_id)
    qui lincom 1.outcome#c.D - 2.outcome#c.D
    di as text "    RESULT divergensi klaster-gempa = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p) " nclust=" e(N_clust)

    di _n as text "  -- klaster gempa x outcome --"
    qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster oe)
    qui lincom 1.outcome#c.D - 2.outcome#c.D
    di as text "    RESULT divergensi klaster-oe = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p) " nclust=" e(N_clust)

    *── (3) uji pre-trend untuk divergensi, dalam desain yang sama ────────────
    di _n _dup(70) "-"
    di "  (3) PRE-TREND DIVERGENSI (hanya rel<0)"
    di _dup(70) "-"
restore
preserve
    keep if rel < 0
    gen byte Dpre = treated * (rel == -1)
    keep sv sw stack_id village_code Dpre crime_theft conflict_warga
    rename crime_theft y1
    rename conflict_warga y2
    gen long _row = _n
    reshape long y, i(_row) j(outcome)
    egen ov = group(outcome sv)
    egen ow = group(outcome sw)
    capture noisily reghdfe y ibn.outcome#c.Dpre, absorb(ov ow) vce(cluster village_code)
    if !_rc {
        qui lincom 1.outcome#c.Dpre - 2.outcome#c.Dpre
        di as text "    RESULT plasebo pra-perlakuan = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p)
    }
restore

di _n _dup(70) "="
di "66_local_composition_nb2005.do  DONE  $S_DATE $S_TIME"
log close
