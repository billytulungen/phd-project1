version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)

* Hitung n_waves unik per id_parent_2003
bysort id_parent_2003 year_podes: gen byte _first = (_n == 1)
bysort id_parent_2003: egen n_waves = total(_first)

* Flag balanced
gen byte balanced = (n_waves == 8)

di "================================================================"
di "DROP PER WAVE: BALANCED vs UNBALANCED"
di "================================================================"

* Total raw obs
di _newline "--- RAW OBS (sebelum collapse pemekaran) ---"
di "Total obs (matched): " _N

tabstat balanced, by(year_podes) stat(sum count) format(%9.0fc)

di _newline "--- DETAIL PER WAVE ---"
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr'
    local tot = r(N)
    count if year_podes == `yr' & balanced == 1
    local bal = r(N)
    local drop = `tot' - `bal'
    local pct  = `drop' / `tot' * 100
    di "Wave `yr':  total = " %7.0fc `tot' "  | balanced = " %7.0fc `bal' "  | drop = " %7.0fc `drop' "  (" %5.2f `pct' "%)"
}

count
local grand_tot = r(N)
count if balanced == 1
local grand_bal = r(N)
local grand_drop = `grand_tot' - `grand_bal'
di "─────────────────────────────────────────────────────────────────"
di "TOTAL:        total = " %7.0fc `grand_tot' "  | balanced = " %7.0fc `grand_bal' "  | drop = " %7.0fc `grand_drop' "  (" %5.2f (`grand_drop'/`grand_tot'*100) "%)"

* --- Setelah collapse pemekaran (parent×wave level) ---
di _newline "--- SETELAH COLLAPSE PEMEKARAN (parent×wave) ---"
bysort id_parent_2003 year_podes: keep if _n == 1

foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr'
    local tot = r(N)
    count if year_podes == `yr' & balanced == 1
    local bal = r(N)
    local drop = `tot' - `bal'
    local pct  = `drop' / `tot' * 100
    di "Wave `yr':  total = " %7.0fc `tot' "  | balanced = " %7.0fc `bal' "  | drop = " %7.0fc `drop' "  (" %5.2f `pct' "%)"
}

count
local grand_tot = r(N)
count if balanced == 1
local grand_bal = r(N)
local grand_drop = `grand_tot' - `grand_bal'
di "─────────────────────────────────────────────────────────────────"
di "TOTAL:        total = " %7.0fc `grand_tot' "  | balanced = " %7.0fc `grand_bal' "  | drop = " %7.0fc `grand_drop' "  (" %5.2f (`grand_drop'/`grand_tot'*100) "%)"

di _newline "Balanced panel: 56,326 desa × 8 wave = " %9.0fc 56326*8 " obs"
di "================================================================"
