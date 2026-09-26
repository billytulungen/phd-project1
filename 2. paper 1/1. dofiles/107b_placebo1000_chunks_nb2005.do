********************************************************************************
* 107b_placebo1000_chunks_nb2005.do   (baru, 2026-09-26)
* Pengganti bagian (B) 107. Run 107 terhenti tanpa pesan setelah undian 400 dan
* postfile tidak sempat ditutup, sehingga semua undian hilang. Di sini 1.000
* undian dibagi 10 blok x 100; tiap blok memakai seed 42+blok, ditutup dan
* disimpan sendiri (3. temp/placebo1000_chunk_k.dta), dan blok yang sudah ada
* dilewati, sehingga run yang terputus bisa dilanjutkan. Desain plasebo identik
* dengan 107: strata provinsi x kohort x pola riwayat, tanpa kontrol riwayat.
* Output: 3. temp/placebo1000_chunk_1..10.dta, 3. temp/placebo1000_real.dta
*         2. log/107b_placebo1000_chunks_nb2005.log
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
log using "2. log/107b_placebo1000_chunks_nb2005.log", replace text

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



quietly reghdfe conflict_gate post, absorb(sv spw) vce(cluster kab_g)
local rg = _b[post]
quietly reghdfe conflict_any post, absorb(sv spw) vce(cluster kab_g)
local ra = _b[post]
preserve
clear
set obs 1
gen double real_gate = `rg'
gen double real_any  = `ra'
save "3. temp/placebo1000_real.dta", replace
restore
di as text "  RESULT real gate = " %8.4f `rg' "  any = " %8.4f `ra'

egen byte vtag = tag(sv)
gen byte treated = (g_wave == stack)
egen n_cell = total(vtag * treated), by(stack prov_g hS_conflict_any)
drop if treated   // desa terpapar asli keluar dari sampel plasebo
keep sv stack prov_g hS_conflict_any vtag n_cell wave_num conflict_gate conflict_any spw

forvalues k = 1/10 {
    capture confirm file "3. temp/placebo1000_chunk_`k'.dta"
    if !_rc {
        di as text "  blok `k' sudah ada, dilewati"
        continue
    }
    set seed `=42 + `k''
    tempname P
    postfile `P' int draw double b_gate b_any long n_fake using "3. temp/placebo1000_chunk_`k'.dta", replace
    forvalues r = 1/100 {
        quietly {
            capture drop u rk fake_v fake post_f
            gen double u = runiform() if vtag
            bysort stack prov_g hS_conflict_any (u): gen long rk = _n if vtag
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
        post `P' (`=(`k'-1)*100 + `r'') (`bg') (`ba') (`nf')
    }
    postclose `P'
    di as text "  blok `k' selesai: undian terakhir gate " %8.4f `bg' "  komposit " %8.4f `ba' "  n_palsu " `nf'
}
di as text "  RESULT semua blok selesai"
log close
