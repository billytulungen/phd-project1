********************************************************************************
* 106_honestdid_sdid_wd_nb2005.do   (baru, 2026-09-26)
* Pemeriksaan pelengkap untuk naskah WD (Bagian 7).
*   (A) HonestDiD relative magnitudes pada event study desain STANDAR stacked
*       (tanpa riwayat): seberapa kecil pelanggaran tren paralel yang cukup
*       untuk menghapus penurunan. Target: gelombang paparan; rata-rata pasca.
*   (B) Synthetic DiD (Arkhangelsky dkk. 2021) pada panel desa seimbang tanpa
*       kohort always-treated, adopsi bertahap, SE placebo; dibandingkan DiD
*       biasa pada sampel yang sama.
* Tumpukan (A) persis seperti 98. Output: 2. log/106_honestdid_sdid_wd_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/106_honestdid_sdid_wd_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate crime_theft
tempfile base
save `base'

* ── bangun tumpukan ─────────────────────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v in conflict_any conflict_gate crime_theft {
        * pola riwayat penuh (S) dan dua gelombang terakhir (L)
        local sS ""
        local sL ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
            if `w' >= `g' - 2 local sL "`sL' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
        egen hL_`v' = group(`sL'), missing
        drop _h*
    }
    if `first' {
        save `stacks'
        local first = 0
    }
    else {
        append using `stacks'
        save `stacks', replace
    }
}
use `stacks', clear
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v in conflict_any conflict_gate crime_theft {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
    egen sLw_`v' = group(stack hL_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
tab stack if post == 1 & wave_num == stack


* ── (A) HonestDiD pada desain standar ───────────────────────────────────────
gen rel = wave_num - stack if g_wave == stack
gen byte e_m4 = rel <= -4 & !missing(rel)
gen byte e_m3 = rel == -3
gen byte e_m2 = rel == -2
gen byte e_p0 = rel == 0
gen byte e_p1 = rel == 1
gen byte e_p2 = rel >= 2 & !missing(rel)
matrix l0  = (1 \ 0 \ 0)
matrix lav = (1/3 \ 1/3 \ 1/3)
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' e_m4 e_m3 e_m2 e_p0 e_p1 e_p2, absorb(sv spw) vce(cluster kab_g)
    di as text _n "  RESULT hd `y' pre: " %7.4f _b[e_m4] " " %7.4f _b[e_m3] " " %7.4f _b[e_m2] "  post: " %7.4f _b[e_p0] " " %7.4f _b[e_p1] " " %7.4f _b[e_p2]
    di as text "  -- HonestDiD RM `y', target t0 --"
    capture noisily honestdid, pre(1/3) post(4/6) l_vec(l0) mvec(0(0.1)1) delta(rm)
    di as text "  -- HonestDiD RM `y', target rata-rata pasca --"
    capture noisily honestdid, pre(1/3) post(4/6) l_vec(lav) mvec(0(0.1)1) delta(rm)
}

* ── (B) Synthetic DiD pada panel desa seimbang ──────────────────────────────
use `base', clear
gen byte D = (g_wave >= 3 & wave_num >= g_wave)
bysort village_code: gen nobs = _N
keep if nobs == 7   // sdid mensyaratkan panel seimbang
quietly levelsof village_code if g_wave >= 3
di as text "  RESULT sdid desa terpapar = " r(r) "  N = " _N
foreach y in conflict_gate conflict_any {
    capture noisily sdid `y' village_code wave_num D, vce(placebo) reps(50) seed(42) method(did)
    if !_rc di as text "  RESULT did `y' = " %8.4f e(ATT) " (" %6.4f e(se) ")"
    capture noisily sdid `y' village_code wave_num D, vce(placebo) reps(50) seed(42) method(sdid)
    if !_rc di as text "  RESULT sdid `y' = " %8.4f e(ATT) " (" %6.4f e(se) ")"
}
log close
