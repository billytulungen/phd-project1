********************************************************************************
* 101_placebo_reversion_tost_nb2005.do   (baru, 2026-09-25)
* (A) Plasebo gempa palsu. Untuk tiap tumpukan kohort g, desa terpapar asli
*     dibuang dan diganti desa never-treated dengan POLA RIWAYAT KONFLIK yang
*     sama (jumlah per pola sama dengan kohort asli), diberi paparan palsu pada
*     gelombang g, lalu diestimasi dengan desain standar TANPA kontrol riwayat
*     (FE desa x tumpukan, prov x gelombang x tumpukan). 100 undian, seed 42.
*     Bila penurunan serupa muncul tanpa gempa, reversi terbukti langsung.
* (B) Uji ekuivalensi (TOST): SK 90% wild cluster bootstrap klaster provinsi
*     untuk efek berkontrol seluruh jalur riwayat (FWL + boottest).
* Tumpukan dibangun persis seperti 98. Output: 2. log/101_placebo_reversion_tost_nb2005.log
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
log using "2. log/101_placebo_reversion_tost_nb2005.log", replace text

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

* ── (B) uji ekuivalensi: SK 90% WCB klaster provinsi, kontrol seluruh jalur ──
foreach y in conflict_gate conflict_any {
    capture drop _ry _rp
    quietly reghdfe `y', absorb(sv spw sSw_`y') resid(_ry)
    quietly reghdfe post, absorb(sv spw sSw_`y') resid(_rp)
    quietly regress _ry _rp, noconstant vce(cluster prov_g)
    di as text _n "  RESULT tost `y' b = " %8.4f _b[_rp]
    boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) level(90) nograph
    di as text "  RESULT tost `y' WCB 90% CI = [" %8.4f r(CI)[1,1] ", " %8.4f r(CI)[1,2] "]  => ekuivalen pada batas +/- " %6.4f max(abs(r(CI)[1,1]), abs(r(CI)[1,2]))
}
drop _ry _rp

* ── (A) plasebo gempa palsu ─────────────────────────────────────────────────
* estimasi asli (tanpa riwayat) sebagai pembanding
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' post, absorb(sv spw) vce(cluster village_code)
    di as text "  RESULT real `y' = " %8.4f _b[post] " (" %6.4f _se[post] ")"
}
egen byte vtag = tag(sv)
gen byte treated = (g_wave == stack)
* jumlah desa terpapar asli per sel (tumpukan x pola riwayat komposit)
egen n_cell = total(vtag * treated), by(stack hS_conflict_any)
drop if treated   // desa terpapar asli keluar dari sampel plasebo
tempname P
postfile `P' int draw double b_gate b_any int n_fake using "3. temp/placebo_reversion_draws.dta", replace
set seed 42
forvalues r = 1/100 {
    quietly {
        capture drop u rk fake_v fake post_f
        gen double u = runiform() if vtag
        bysort stack hS_conflict_any (u): gen long rk = _n if vtag
        gen byte fake_v = (rk <= n_cell) if vtag
        egen byte fake = max(fake_v), by(sv)
        gen byte post_f = fake & wave_num >= stack
        count if fake_v == 1
        local nf = r(N)
        reghdfe conflict_gate post_f, absorb(sv spw)
        local bg = _b[post_f]
        reghdfe conflict_any post_f, absorb(sv spw)
        local ba = _b[post_f]
    }
    post `P' (`r') (`bg') (`ba') (`nf')
    if mod(`r', 10) == 0 di as text "  undian `r': gate " %8.4f `bg' "  komposit " %8.4f `ba' "  n_palsu " `nf'
}
postclose `P'
preserve
use "3. temp/placebo_reversion_draws.dta", clear
foreach v in b_gate b_any {
    quietly summarize `v', detail
    di as text "  RESULT placebo `v': mean = " %8.4f r(mean) "  sd = " %6.4f r(sd) "  p5 = " %8.4f r(p5) "  p95 = " %8.4f r(p95) "  N = " r(N)
}
quietly summarize n_fake
di as text "  RESULT placebo n_fake mean = " %8.1f r(mean)
restore
log close
