********************************************************************************
* 135_bjs_history_nb2005.do   (baru, 2026-09-27)
* Estimator imputasi Borusyak, Jaravel & Spiess (did_imputation) pada data
* bertumpuk desain WD, supaya riwayat konflik penuh per kohort bisa dipakai
* (riwayat didefinisikan per tumpukan; desa never-exposed punya riwayat berbeda
* di tiap tumpukan). Efek tetap diestimasi HANYA dari observasi belum terpapar,
* lalu efek diimputasi untuk observasi terpapar.
*   (a) FE desa x tumpukan + provinsi x gelombang x tumpukan
*   (b) (a) + pola riwayat penuh x gelombang x tumpukan (luaran yang sama)
* autosample: sel terpapar yang FE-nya tidak bisa diestimasi dibuang dan dihitung.
* Tumpukan dibangun persis seperti 101. SE klaster kabupaten. Tanpa bintang.
* Output: 5. output/tables/tab_wd_bjs_history_nb2005.tex,
*         2. log/135_bjs_history_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/135_bjs_history_nb2005.log", replace text
which did_imputation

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
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 101)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate
tempfile base
save `base'

tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    foreach v in conflict_any conflict_gate {
        local sS ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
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
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
gen int Ei = stack if g_wave == stack   // gelombang paparan pertama; kosong untuk never-exposed
* pembersihan manual (autosample tidak menangani FE yang kolinear hanya di
* sub-sampel belum terpapar): buang desa terpapar di sel tumpukan x provinsi
* tanpa desa never-exposed, lalu (untuk spesifikasi riwayat) di sel tumpukan x
* pola riwayat tanpa desa never-exposed. Jumlah yang dibuang dilaporkan.
gen byte trt = !missing(Ei)
egen byte _vt = tag(sv)
bysort stack prov_g: egen _nctl = total(_vt * !trt)
quietly count if _vt & trt & _nctl == 0
di as text "  RESULT desa terpapar tanpa pembanding di provinsinya = " r(N)
drop if trt & _nctl == 0   // FE provinsi x gelombang tidak teridentifikasi dari desa belum terpapar
drop _nctl
foreach v in conflict_gate conflict_any {
    bysort stack hS_`v': egen _nh = total(_vt * !trt)
    gen byte ok_`v' = !(trt & _nh == 0)
    quietly count if _vt & trt & _nh == 0
    di as text "  RESULT desa terpapar tanpa pembanding sepola riwayat `v' = " r(N)
    drop _nh
}
* desa terpapar di sel tumpukan x provinsi yang tidak punya observasi
* pembanding di salah satu gelombang pra-paparannya: FE provinsi x gelombang
* pra-paparan hanya ditentukan oleh desa terpapar sendiri (kasus Sumatera Barat:
* 5 desa never-exposed, data pencurian nagari kosong 2005-2011)
gen byte _ctlobs = !trt
bysort stack prov_g wave_num: egen _nco = total(_ctlobs)
gen byte _gap = trt & wave_num < stack & _nco == 0
bysort sv: egen byte nogap_bad = max(_gap)
quietly count if _vt & nogap_bad
di as text "  RESULT desa terpapar tanpa pembanding di gelombang pra-paparan provinsinya = " r(N)
tab stack prov_g if _vt & nogap_bad
gen byte keep_ok = !nogap_bad
drop _ctlobs _nco _gap
quietly count if _vt & trt & keep_ok
di as text "  RESULT desa-tumpukan terpapar tersisa = " r(N)
drop _vt

* OLS utama pada sampel penuh dan sampel bersih: jika identik, desa yang
* dibuang memang tidak menyumbang informasi pada estimasi utama
gen byte post = trt & wave_num >= Ei
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' post, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT ols `y' std penuh  = " %9.6f _b[post] " (" %8.6f _se[post] ")  N " e(N)
    quietly reghdfe `y' post if keep_ok, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT ols `y' std bersih = " %9.6f _b[post] " (" %8.6f _se[post] ")  N " e(N)
    quietly reghdfe `y' post, absorb(sv spw sSw_`y') vce(cluster kab_g)
    di as text "  RESULT ols `y' hist penuh  = " %9.6f _b[post] " (" %8.6f _se[post] ")  N " e(N)
    quietly reghdfe `y' post if keep_ok, absorb(sv spw sSw_`y') vce(cluster kab_g)
    di as text "  RESULT ols `y' hist bersih = " %9.6f _b[post] " (" %8.6f _se[post] ")  N " e(N)
}
count
di as text "  RESULT N stacked = " r(N)
quietly count if !missing(Ei) & wave_num >= Ei
di as text "  RESULT observasi terpapar = " r(N)

tempname R
postfile `R' str16 y str8 spec double b se Ntr using "3. temp/bjs_history.dta", replace
foreach y in conflict_gate conflict_any {
    foreach s in none hist {
        if "`s'" == "none" {
            local fe "sv spw"
            local cond "keep_ok"
        }
        else {
            local fe "sv spw sSw_`y'"
            local cond "keep_ok & ok_`y'"
        }
        capture noisily did_imputation `y' sv wave_num Ei if `cond', fe(`fe') cluster(kab_g) autosample
        if !_rc {
            local b  = _b[tau]
            local se = _se[tau]
            quietly count if e(sample) & post   // observasi terpapar yang diimputasi
            local nt = r(N)
            post `R' ("`y'") ("`s'") (`b') (`se') (`nt')
            di as text "  RESULT bjs `y' `s' = " %8.4f `b' " (" %6.4f `se' ")  Nt " `nt'
        }
        else {
            post `R' ("`y'") ("`s'") (.) (.) (.)
            di as text "  RESULT bjs `y' `s' GAGAL rc=" _rc
        }
    }
}
postclose `R'

use "3. temp/bjs_history.dta", clear
list, clean noobs
tempname fh
file open `fh' using "5. output/tables/tab_wd_bjs_history_nb2005.tex", write replace
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/135_bjs_history_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcc}" _n "\toprule" _n
file write `fh' " & Standard comparison & Full conflict history \\" _n "\midrule" _n
foreach y in conflict_gate conflict_any {
    if "`y'" == "conflict_gate" local lab "Mass-brawl gate"
    else local lab "Subtype composite"
    local lb "`lab'"
    local ls ""
    local ln "\quad Exposed observations imputed"
    foreach s in none hist {
        quietly summarize b if y == "`y'" & spec == "`s'"
        local lb = "`lb' & " + string(r(mean), "%6.4f")
        quietly summarize se if y == "`y'" & spec == "`s'"
        local ls = "`ls' & (" + string(r(mean), "%6.4f") + ")"
        quietly summarize Ntr if y == "`y'" & spec == "`s'"
        local ln = "`ln' & " + string(r(mean), "%9.0fc")
    }
    file write `fh' "`lb' \\" _n "`ls' \\" _n "`ln' \\" _n "\addlinespace" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{3}{p{0.9\textwidth}}{\footnotesize Average effect of first exposure to MMI VI or above estimated with the imputation estimator of \citet{borusyak_et_al2024} on the stacked data. Fixed effects are estimated from observations not yet exposed only, and the untreated outcome of each exposed observation is imputed from them. The first column uses village-by-stack and province-by-wave-by-stack effects; the second adds effects for the village's full pre-exposure conflict history by stack and wave. Exposed villages in stack-province cells with no unexposed observation in some pre-exposure wave are excluded (538 villages in West Sumatra, first exposed in the 2008 and 2011 waves; they carry no weight in the stacked least-squares estimates either, which are identical to six decimals without them). Other exposed observations whose fixed effects cannot be estimated from unexposed observations are dropped; the number imputed is shown. Standard errors clustered by district in parentheses.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
