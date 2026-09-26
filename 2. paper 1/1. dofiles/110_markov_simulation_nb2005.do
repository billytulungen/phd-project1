********************************************************************************
* 110_markov_simulation_nb2005.do   (baru, 2026-09-26)
* Simulasi terkalibrasi (tinjauan ketiga): riwayat NYATA pra-paparan
* dipertahankan; luaran pada gelombang pasca-paparan setiap tumpukan
* disimulasikan dari probabilitas transisi P(y_t = 1 | y_{t-1}, y_{t-2}) TANPA
* efek gempa (tau = 0), untuk desa terpapar dan pembanding; lalu desain standar
* (FE desa x tumpukan, prov x gelombang x tumpukan) dijalankan.
*   (a) probabilitas bersama, diestimasi dari desa never-exposed;
*   (b) probabilitas per kelompok: desa terpapar memakai probabilitasnya sendiri
*       sebelum paparan (mempertahankan perbedaan kecenderungan persisten).
* 200 undian per varian dalam 4 blok x 50 (seed 42+blok), blok yang ada dilewati.
* Output: 3. temp/markov_chunk_1..4.dta, 2. log/110_markov_simulation_nb2005.log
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
log using "2. log/110_markov_simulation_nb2005.log", replace text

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


xtset sv wave_num
foreach y in conflict_gate conflict_any {
    gen l1_`y' = L.`y'
    gen l2_`y' = L2.`y'
}
gen byte treated = (g_wave == stack)
gen byte prep = treated & wave_num < stack
* probabilitas transisi dari satu salinan tiap desa (tumpukan pertama tempat ia muncul)
egen byte firstcopy = tag(village_code wave_num)
foreach y in conflict_gate conflict_any {
    foreach grp in n e {
        if "`grp'" == "n" local cond "g_wave == 0 & firstcopy"
        else local cond "prep & firstcopy"
        forvalues a = 0/1 {
            quietly summarize `y' if `cond' & l1_`y' == `a' & missing(l2_`y')
            local p_`y'_`grp'_`a'x = r(mean)
            if r(N) == 0 {
                quietly summarize `y' if `cond' & l1_`y' == `a'
                local p_`y'_`grp'_`a'x = r(mean)
            }
            forvalues b = 0/1 {
                quietly summarize `y' if `cond' & l1_`y' == `a' & l2_`y' == `b'
                local p_`y'_`grp'_`a'`b' = r(mean)
                di as text "  RESULT trans `y' `grp' l1=`a' l2=`b': " %6.4f `p_`y'_`grp'_`a'`b'' "  N " r(N)
            }
        }
    }
}
keep sv spw stack wave_num treated post conflict_gate conflict_any l1_* l2_*
sort sv wave_num

forvalues k = 1/4 {
    capture confirm file "3. temp/markov_chunk_`k'.dta"
    if !_rc {
        di as text "  blok `k' sudah ada, dilewati"
        continue
    }
    set seed `=42 + `k''
    tempname P
    postfile `P' int draw str1 variant double b_gate b_any using "3. temp/markov_chunk_`k'.dta", replace
    forvalues r = 1/50 {
        foreach v in a b {
            quietly {
                foreach y in conflict_gate conflict_any {
                    capture drop s_`y'
                    gen double s_`y' = `y'
                    * simulasi berurutan per gelombang pasca-paparan
                    forvalues w = 3/8 {
                        by sv: replace s_`y' = . if wave_num == `w' & wave_num >= stack
                        by sv: gen double _l1 = s_`y'[_n-1] if wave_num == `w' & wave_num >= stack
                        by sv: gen double _l2 = s_`y'[_n-2] if wave_num == `w' & wave_num >= stack
                        gen double _p = .
                        forvalues a = 0/1 {
                            replace _p = `p_`y'_n_`a'x' if wave_num == `w' & wave_num >= stack & _l1 == `a' & missing(_l2) & (!treated | "`v'" == "a")
                            replace _p = `p_`y'_e_`a'x' if wave_num == `w' & wave_num >= stack & _l1 == `a' & missing(_l2) & treated & "`v'" == "b"
                            forvalues b = 0/1 {
                                replace _p = `p_`y'_n_`a'`b'' if wave_num == `w' & wave_num >= stack & _l1 == `a' & _l2 == `b' & (!treated | "`v'" == "a")
                                replace _p = `p_`y'_e_`a'`b'' if wave_num == `w' & wave_num >= stack & _l1 == `a' & _l2 == `b' & treated & "`v'" == "b"
                            }
                        }
                        replace s_`y' = (runiform() < _p) if wave_num == `w' & wave_num >= stack & !missing(_p)
                        drop _l1 _l2 _p
                    }
                }
                reghdfe s_conflict_gate post, absorb(sv spw)
                local bg = _b[post]
                reghdfe s_conflict_any post, absorb(sv spw)
                local ba = _b[post]
            }
            post `P' (`=(`k'-1)*50 + `r'') ("`v'") (`bg') (`ba')
        }
    }
    postclose `P'
    di as text "  blok `k' selesai"
}
di as text "  RESULT semua blok selesai"
log close
