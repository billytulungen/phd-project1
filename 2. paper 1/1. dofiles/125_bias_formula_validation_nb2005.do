********************************************************************************
* 125_bias_formula_validation_nb2005.do   (baru, 2026-09-27)
* Memperkokoh rumus bias reversi (123): b_s = rhobar_s * D_last_s - D_pre_s.
*   (A) Validasi pada gempa plasebo: 100 undian dengan prosedur 107b (strata
*       provinsi x kohort x pola riwayat, seed 42+blok), dan untuk tiap undian
*       prediksi rumus dari data pra-paparan desa palsu dibandingkan dengan
*       estimasi desain standar pada sampel plasebo yang sama.
*   (B) Persistensi per provinsi: rho_p dari desa never-exposed di provinsi p;
*       selisih pra dan akhir dihitung per provinsi x kohort (rerata sederhana
*       terpapar - pembanding per gelombang); prediksi diagregasi dengan bobot
*       jumlah desa terpapar, lalu antar-kohort dengan bobot seperti 123.
* rho umum = 0,1120 (gate) dan 0,0981 (komposit), dari log 123.
* Output: 2. log/125_bias_formula_validation_nb2005.log,
*         3. temp/bias_formula_placebo.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/125_bias_formula_validation_nb2005.log", replace text

local rho_conflict_gate = 0.1120
local rho_conflict_any  = 0.0981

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
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103, 107b)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_g = group(prov2)
keep village_code wave_num g_wave prov_g conflict_any conflict_gate
xtset village_code wave_num
tempfile base
save `base'

* ── (B) persistensi per provinsi ─────────────────────────────────────────────
foreach y in conflict_gate conflict_any {
    use `base', clear
    keep if g_wave == 0
    gen l1 = L.`y'
    collapse (mean) m = `y', by(prov_g l1)
    drop if missing(l1)
    reshape wide m, i(prov_g) j(l1)
    gen rho_p = m1 - m0
    replace rho_p = `rho_`y'' if missing(rho_p)   // provinsi tanpa desa berkonflik: rho umum
    keep prov_g rho_p
    quietly summarize rho_p
    di as text "  RESULT rho_p `y': mean " %6.4f r(mean) " min " %6.4f r(min) " max " %6.4f r(max)
    tempfile rp_`y'
    save `rp_`y''
}
foreach y in conflict_gate conflict_any {
    local num = 0
    local den = 0
    forvalues g = 3/8 {
        use `base', clear
        keep if g_wave == `g' | g_wave == 0
        gen byte T = (g_wave == `g')
        * rerata per provinsi x gelombang x kelompok
        collapse (mean) m = `y' (count) n = `y', by(prov_g wave_num T)
        reshape wide m n, i(prov_g wave_num) j(T)
        drop if missing(m1) | missing(m0)   // provinsi tanpa desa terpapar atau pembanding
        gen d = m1 - m0
        bysort prov_g: egen dpre = mean(cond(wave_num < `g', d, .))
        bysort prov_g: egen dlast = max(cond(wave_num == `g' - 1, d, .))
        bysort prov_g: egen nT = max(cond(wave_num == `g' - 1, n1, .))
        keep if wave_num == `g' - 1
        merge m:1 prov_g using `rp_`y'', keep(master match) nogenerate
        local Kn = 8 - `g' + 1
        gen rb = 0
        forvalues k = 0/`=`Kn'-1' {
            replace rb = rb + rho_p^(`k' + 1)
        }
        replace rb = rb / `Kn'
        gen bp = rb * dlast - dpre
        quietly summarize bp [aw = nT]
        local bs = r(mean)
        quietly summarize nT
        local n = r(sum)
        local Pn = `g' - 2
        local w = `n' * `Pn' * `Kn' / (`Pn' + `Kn')
        local num = `num' + `w' * `bs'
        local den = `den' + `w'
        di as text "  RESULT provrho cohort`g' `y' = " %8.4f `bs' "  (n " `n' ")"
    }
    di as text "  RESULT provrho pooled `y' = " %8.4f (`num' / `den')
}

* ── (A) validasi pada gempa plasebo ─────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    local sS ""
    forvalues w = 2/`=`g'-1' {
        gen _t = conflict_any if wave_num == `w'
        bysort village_code: egen _h`w' = max(_t)
        drop _t
        local sS "`sS' _h`w'"
    }
    egen hS_conflict_any = group(`sS'), missing
    drop _h*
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
egen byte vtag = tag(sv)
gen byte treated = (g_wave == stack)
egen n_cell = total(vtag * treated), by(stack prov_g hS_conflict_any)
drop if treated   // desa terpapar asli keluar dari sampel plasebo (sama dengan 107b)
keep sv stack prov_g hS_conflict_any vtag n_cell wave_num conflict_gate conflict_any spw

tempname P
postfile `P' int draw double b_gate b_any pred_gate pred_any using "3. temp/bias_formula_placebo.dta", replace
set seed 42
forvalues r = 1/100 {
    quietly {
        capture drop u rk fake_v fake post_f
        gen double u = runiform() if vtag
        bysort stack prov_g hS_conflict_any (u): gen long rk = _n if vtag
        gen byte fake_v = (rk <= n_cell) if vtag
        egen byte fake = max(fake_v), by(sv)
        gen byte post_f = fake & wave_num >= stack
        reghdfe conflict_gate post_f, absorb(sv spw)
        local bg = _b[post_f]
        reghdfe conflict_any post_f, absorb(sv spw)
        local ba = _b[post_f]
        foreach y in conflict_gate conflict_any {
            local num = 0
            local den = 0
            forvalues g = 3/8 {
                reghdfe `y' fake if stack == `g' & wave_num < `g', absorb(spw)
                local dpre = _b[fake]
                reghdfe `y' fake if stack == `g' & wave_num == `g' - 1, absorb(spw)
                local dlast = _b[fake]
                count if fake_v == 1 & stack == `g'
                local n = r(N)
                local Pn = `g' - 2
                local Kn = 8 - `g' + 1
                local rb = 0
                forvalues k = 0/`=`Kn'-1' {
                    local rb = `rb' + `rho_`y''^(`k' + 1)
                }
                local rb = `rb' / `Kn'
                local w = `n' * `Pn' * `Kn' / (`Pn' + `Kn')
                local num = `num' + `w' * (`rb' * `dlast' - `dpre')
                local den = `den' + `w'
            }
            local p_`y' = `num' / `den'
        }
    }
    post `P' (`r') (`bg') (`ba') (`p_conflict_gate') (`p_conflict_any')
    if mod(`r', 10) == 0 di as text "  undian `r' selesai"
}
postclose `P'
use "3. temp/bias_formula_placebo.dta", clear
foreach y in gate any {
    quietly summarize b_`y'
    local mb = r(mean)
    quietly summarize pred_`y'
    local mp = r(mean)
    quietly correlate b_`y' pred_`y'
    di as text "  RESULT placebo `y': mean estimate " %8.4f `mb' "  mean predicted " %8.4f `mp' "  corr " %6.3f r(rho)
    gen dif_`y' = b_`y' - pred_`y'
    quietly summarize dif_`y'
    di as text "  RESULT placebo `y': mean (estimate - predicted) " %8.4f r(mean) "  sd " %6.4f r(sd)
}
log close
