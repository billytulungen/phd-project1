* 79b_stack_kfix_check.do  (2026-10-09)  -- pemeriksaan bug 79 yang ditemukan review PAP 2026-10-08
* (quality_reports/reviews/PAP_REVIEW_2026-10-08.md: Agent 2 #2 dan #15, Agent 4 #4 dan #7). Eksploratif, bukan
* estimasi yang dibekukan; definisi pembanding, kolam, dan FE TIDAK diubah (sama dengan 25_episode_window_a3.py).
* (1) Bengkulu 2007 (stack 57): gelombang 2008 menyilang dan dibuang, jadi satu-satunya gelombang pra (2005) berkode
*     k = -2 dan tidak ada k = -1; di 79 Stata membuang b_p2 sehingga b_p0 diukur relatif terhadap k >= 2.
*     Perbaikan: kf = peringkat di antara gelombang yang dipertahankan (2005 -> kf = -1).
* (2) conflict_desa tidak ada di 2005: Yogyakarta 2006, Sumatra Barat 2007 (pasca pertama 2008) dan Bengkulu tidak
*     punya gelombang pra untuk luaran ini; di 79 koefisiennya relatif terhadap k >= 2. Perbaikan: per luaran hanya
*     tumpukan yang punya unit treated pada kf = -1 dengan luaran tidak missing.
* (3) Agregasi sesuai DESAIN v2 §6: satu regresi bertumpuk dengan bin x tumpukan (koefisien sama dengan regresi per
*     tumpukan), lalu lincom bobot n_e dan setara dengan VCOV klaster kab4 (pembanding bersama antar-tumpukan ikut
*     dihitung). Ibragimov-Mueller juga dihitung atas 5 grup wilayah (Sumatra 56/57/68, Jawa 54/67/116, Sulawesi
*     63/102, Maluku 107/117, Lombok 101).
* Output: 2. log/79b_stack_kfix_check.log, 5. output/tables/79b_stack_kfix_check.csv

clear all
set more off
set linesize 200
global ROOT "/Users/billytulungen/PhD Project/2. paper 1"
cap log close
log using "$ROOT/2. log/79b_stack_kfix_check.log", replace text

use "$ROOT/4. cleandata/stack_a3.dta", clear
destring kab4 prov2, replace
gen pw = pool_g * 100 + wave_num
gen spw = stack * 100000 + pw
egen us = group(stack unit)
egen tagu = tag(stack unit)

* (1) hanya tumpukan 57 yang punya gelombang menyilang (6 gelombang); yang lain 7
egen tagw = tag(stack wave_num)
bys stack: egen nw = total(tagw)
tab stack nw if tagu
assert nw == 7 if stack != 57
assert nw == 6 if stack == 57
gen kf = k
replace kf = k + 1 if stack == 57 & k < 0
gen tr = cls >= 2
gen fl = cls == 1
preserve
    keep if tr
    gen pre1 = kf == -1
    collapse (max) pre1, by(stack)
    assert pre1 == 1
restore
foreach g in b f {
    local c = cond("`g'" == "b", "tr", "fl")
    gen `g'_m3 = `c' & kf <= -3
    gen `g'_m2 = `c' & kf == -2
    gen `g'_p0 = `c' & kf == 0
    gen `g'_p1 = `c' & kf == 1
    gen `g'_p2 = `c' & kf >= 2 & kf < .
}
local bins b_m3 b_m2 b_p0 b_p1 b_p2 f_m3 f_m2 f_p0 f_p1 f_p2

tempname H
postfile `H' str14 outcome int stack long nT double b0 se0 b1 se1 bm2 sem2 prep fp0 fse0 using "$ROOT/3. temp/79b_est.dta", replace
tempname A
postfile `A' str14 outcome str24 stat double est se p q using "$ROOT/3. temp/79b_agg.dta", replace

foreach y in conflict_gate conflict_desa conflict_warga {
    cap drop okpre okstack
    gen okpre = tr & kf == -1 & !missing(`y')
    bys stack: egen okstack = max(okpre)
    levelsof stack if okstack, local(ok)
    local q : word count `ok'
    di _n "=================== `y': tumpukan sah (`q'): `ok' ==================="
    local X ""
    foreach s of local ok {
        foreach v of local bins {
            cap drop `v'_`s'
            gen byte `v'_`s' = `v' * (stack == `s')
            local X "`X' `v'_`s'"
        }
    }
    reghdfe `y' `X' if okstack, absorb(us spw) vce(cluster kab4)
    local N = e(N)
    local wexpr ""
    local eexpr ""
    local sumT = 0
    foreach s of local ok {
        qui count if tagu & tr & stack == `s'
        local nT_`s' = r(N)
        local sumT = `sumT' + r(N)
    }
    foreach s of local ok {
        local B0 = _b[b_p0_`s']
        local S0 = _se[b_p0_`s']
        local B1 = .
        local S1 = .
        cap local B1 = _b[b_p1_`s']
        cap local S1 = _se[b_p1_`s']
        if "`S1'" == "0" {
            local B1 = .
            local S1 = .
        }
        local BM = .
        local SM = .
        cap local BM = _b[b_m2_`s']
        cap local SM = _se[b_m2_`s']
        if "`SM'" == "0" {
            local BM = .
            local SM = .
        }
        local PP = .
        cap test b_m2_`s' b_m3_`s'
        if _rc == 0 & r(df) > 0 & r(df) < . local PP = r(p)
        post `H' ("`y'") (`s') (`nT_`s'') (`B0') (`S0') (`B1') (`S1') (`BM') (`SM') (`PP') (_b[f_p0_`s']) (_se[f_p0_`s'])
        local wexpr "`wexpr' + `=`nT_`s''/`sumT''*b_p0_`s'"
        local eexpr "`eexpr' + `=1/`q''*b_p0_`s'"
    }
    lincom `wexpr'
    post `A' ("`y'") ("bobot n_e (lincom)") (r(estimate)) (r(se)) (r(p)) (`q')
    lincom `eexpr'
    post `A' ("`y'") ("setara (lincom)") (r(estimate)) (r(se)) (r(p)) (`q')
    * pembanding: regresi gabungan dengan bin bersama (seperti 79), tumpukan sah saja
    qui reghdfe `y' `bins' if okstack, absorb(us spw) vce(cluster kab4)
    post `A' ("`y'") ("bin bersama (spt 79)") (_b[b_p0]) (_se[b_p0]) (2*normal(-abs(_b[b_p0]/_se[b_p0]))) (`q')
    qui test b_m3 b_m2
    post `A' ("`y'") ("bin bersama: pra-tren p") (.) (.) (r(p)) (`q')
    post `A' ("`y'") ("bin bersama: felt k=0") (_b[f_p0]) (_se[f_p0]) (2*normal(-abs(_b[f_p0]/_se[f_p0]))) (`q')
    drop `X'
}
postclose `H'

* Ibragimov-Mueller dan uji tanda: per tumpukan dan per 5 grup wilayah
use "$ROOT/3. temp/79b_est.dta", clear
gen grp = cond(inlist(stack, 56, 57, 68), 1, cond(inlist(stack, 54, 67, 116), 2, cond(inlist(stack, 63, 102), 3, ///
          cond(inlist(stack, 107, 117), 4, cond(stack == 101, 5, .)))))
assert grp < .
save "$ROOT/3. temp/79b_est.dta", replace
foreach y in conflict_gate conflict_desa conflict_warga {
    preserve
        keep if outcome == "`y'"
        qui sum b0
        local q = r(N)
        local t = r(mean) / (r(sd) / sqrt(`q'))
        post `A' ("`y'") ("IM per tumpukan t") (`t') (.) (2*ttail(`q'-1, abs(`t'))) (`q')
        qui count if b0 < 0
        local neg = r(N)
        post `A' ("`y'") ("tanda: jumlah negatif") (`neg') (.) (min(1, 2*min(binomial(`q', `neg', 0.5), 1 - binomial(`q', `neg'-1, 0.5)))) (`q')
        collapse (mean) b0 [aw = nT], by(grp)
        qui sum b0
        local g = r(N)
        local t = r(mean) / (r(sd) / sqrt(`g'))
        post `A' ("`y'") ("IM per grup wilayah t") (`t') (.) (2*ttail(`g'-1, abs(`t'))) (`g')
    restore
}
postclose `A'

use "$ROOT/3. temp/79b_est.dta", clear
merge m:1 stack using "$ROOT/3. temp/79_epmap.dta", nogen keep(1 3) keepusing(label)
format b0 se0 b1 se1 bm2 sem2 fp0 fse0 %8.4f
format prep %5.3f
sort outcome stack
list outcome label nT b0 se0 b1 se1 bm2 sem2 prep fp0 fse0, sepby(outcome) noobs
export delimited using "$ROOT/5. output/tables/79b_stack_kfix_check.csv", replace
use "$ROOT/3. temp/79b_agg.dta", clear
format est se %8.4f
format p %6.3f
list, sepby(outcome) noobs
log close
