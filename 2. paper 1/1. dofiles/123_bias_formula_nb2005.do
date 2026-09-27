********************************************************************************
* 123_bias_formula_nb2005.do   (baru, 2026-09-27)
* Rumus bias reversi untuk desain stacked, dihitung HANYA dari data pra-paparan,
* lalu dibandingkan dengan estimasi desain standar yang sebenarnya.
*
* Asumsi (sama dengan desain riwayat): tanpa gempa, y mengikuti rantai Markov
* orde satu dengan persistensi rho = P(y=1|y_-1=1) - P(y=1|y_-1=0) yang sama untuk
* desa terpapar dan pembanding dalam provinsi. Maka E[y_{s+k} | y_{s-1}] =
* pi + rho^(k+1) (y_{s-1} - pi), dan estimasi DiD (FE desa, provinsi x gelombang)
* untuk kohort s tanpa efek gempa mendekati
*     b_s = rhobar_s * D_last_s - D_pre_s
* D_pre_s  : selisih terpapar - pembanding rata-rata gelombang pra-paparan
* D_last_s : selisih di gelombang terakhir pra-paparan (s-1)
*            (keduanya dalam provinsi x gelombang; regresi pada FE spw)
* rhobar_s : rata-rata rho^(k+1), k = 0..K_s-1, atas K_s gelombang pasca.
* Prediksi gabungan: rata-rata b_s berbobot n_s * P_s * K_s / (P_s + K_s)
* (bobot OLS perlakuan bertahap dalam FE desa, P_s gelombang pra).
* rho diestimasi pada desa never-exposed (seluruh gelombang berurutan).
* Output: 2. log/123_bias_formula_nb2005.log, 3. temp/bias_formula.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/123_bias_formula_nb2005.log", replace text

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
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_g = group(prov2)
keep village_code wave_num g_wave prov_g conflict_any conflict_gate
xtset village_code wave_num
tempfile base
save `base'

tempname P
postfile `P' str16 outcome int stack double n P K rho rhobar dpre dlast bpred using "3. temp/bias_formula.dta", replace

foreach y in conflict_gate conflict_any {
    * persistensi pada never-exposed
    use `base', clear
    keep if g_wave == 0
    gen l1 = L.`y'
    quietly summarize `y' if l1 == 1
    local p11 = r(mean)
    quietly summarize `y' if l1 == 0
    local p01 = r(mean)
    local rho = `p11' - `p01'
    di as text "  RESULT rho `y' = " %6.4f `rho' "  (P11 " %6.4f `p11' ", P01 " %6.4f `p01' ")"

    local num = 0
    local den = 0
    forvalues g = 3/8 {
        use `base', clear
        keep if g_wave == `g' | g_wave == 0
        gen byte T = (g_wave == `g')
        egen pw = group(prov_g wave_num)
        quietly reghdfe `y' T if wave_num < `g', absorb(pw)
        local dpre = _b[T]
        quietly reghdfe `y' T if wave_num == `g' - 1, absorb(prov_g)
        local dlast = _b[T]
        quietly levelsof village_code if T == 1
        local n = r(r)
        local Pn = `g' - 2          // gelombang pra (2 .. g-1)
        local Kn = 8 - `g' + 1      // gelombang pasca (g .. 8)
        local rb = 0
        forvalues k = 0/`=`Kn'-1' {
            local rb = `rb' + `rho'^(`k' + 1)
        }
        local rb = `rb' / `Kn'
        local bp = `rb' * `dlast' - `dpre'
        local w = `n' * `Pn' * `Kn' / (`Pn' + `Kn')
        local num = `num' + `w' * `bp'
        local den = `den' + `w'
        post `P' ("`y'") (`g') (`n') (`Pn') (`Kn') (`rho') (`rb') (`dpre') (`dlast') (`bp')
        di as text "  RESULT cohort`g' `y': n=" `n' " P=" `Pn' " K=" `Kn' " D_pre=" %7.4f `dpre' ///
            " D_last=" %7.4f `dlast' " rhobar=" %6.4f `rb' " predicted=" %8.4f `bp'
    }
    di as text "  RESULT pooled predicted `y' = " %8.4f (`num' / `den')
}
postclose `P'
log close
