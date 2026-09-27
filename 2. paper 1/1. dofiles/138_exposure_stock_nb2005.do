********************************************************************************
* 138_exposure_stock_nb2005.do   (baru, 2026-09-27)
* Masukan promotor: paparan gempa kontinu yang menangkap margin intensif dan
* akumulasi beberapa gempa (gaya market access dengan diskonto waktu), dari
* 1. dofiles/gis/137_exposure_stock.py.
*   Panel A, rumus promotor : sum_k exp(-theta a) * M_k / d_ik^2 (hiposentral)
*   Panel B, versi MMI      : sum_k exp(-theta a) * max(0, MMI_ik - 4)
* Utama: waktu paruh 6 tahun, jendela 10 tahun; kepekaan: 3/9 tahun, jendela
* seluruh katalog. Stok distandardisasi (per simpangan baku di sampel).
* Sampel sama dengan desain utama (KRB sedang/tinggi, tanpa always-treated,
* luaran lengkap). Spesifikasi:
*   (1) FE desa + provinsi x gelombang
*   (2) (1) + stok gelombang berikutnya (uji lead; gelombang 2024 dibuang)
*   (3) (1) + FE pola konflik dua gelombang sebelumnya x gelombang (gelombang
*       2011 ke atas; padanan desain riwayat)
* SE klaster kabupaten; p wild cluster bootstrap klaster provinsi (FWL +
* boottest, Webb, 9.999, seed 42). Tanpa bintang.
* Output: 5. output/tables/tab_wd_exposure_stock_nb2005.tex,
*         2. log/138_exposure_stock_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/138_exposure_stock_nb2005.log", replace text
do "1. dofiles/auxiliary/wd_tabfmt.do"

import delimited "3. temp/exposure_stock_p2005.csv", clear stringcols(1) case(preserve)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile stock
save `stock'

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
drop if g_wave == 2   // always-treated: tanpa pra-periode (sama dengan desain utama)
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
merge 1:1 id_parent_2005 year_podes using `stock', keep(master match)
count if _merge == 1
di as text "  RESULT desa-gelombang tanpa stok = " r(N)
drop _merge
* stok gelombang berikutnya (lead), dari berkas yang sama
gen int next_year = .
replace next_year = 2008 if year_podes == 2005
replace next_year = 2011 if year_podes == 2008
replace next_year = 2014 if year_podes == 2011
replace next_year = 2018 if year_podes == 2014
replace next_year = 2021 if year_podes == 2018
replace next_year = 2024 if year_podes == 2021
preserve
    use `stock', clear
    rename year_podes next_year
    foreach v of varlist g* {
        rename `v' L_`v'
    }
    tempfile lead
    save `lead'
restore
merge m:1 id_parent_2005 next_year using `lead', keep(master match) nogenerate

* pola konflik dua gelombang sebelumnya (dari panel lengkap, sebelum sampel bersama)
sort village_code wave_num
foreach y in conflict_gate conflict_any {
    by village_code: gen l1_`y' = `y'[_n-1] if wave_num[_n-1] == wave_num - 1
    by village_code: gen l2_`y' = `y'[_n-2] if wave_num[_n-2] == wave_num - 2
}
* pola konflik di SEMUA gelombang sebelumnya (padanan riwayat penuh desain utama)
foreach y in conflict_gate conflict_any {
    forvalues w = 2/7 {
        gen _t = `y' if wave_num == `w'
        bysort village_code: egen _v`w' = max(_t)
        drop _t
    }
    gen str8 hp_`y' = ""
    forvalues w = 2/7 {
        replace hp_`y' = hp_`y' + cond(missing(_v`w'), "m", string(_v`w')) if wave_num > `w'
    }
    drop _v*
}
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan desain utama)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)
foreach y in conflict_gate conflict_any {
    egen hw_`y' = group(l1_`y' l2_`y' wave_num) if !missing(l1_`y') & !missing(l2_`y')
}
foreach y in conflict_gate conflict_any {
    egen hf_`y' = group(hp_`y' wave_num)
}

* standardisasi per simpangan baku di sampel; lead memakai skala yang sama
local G "gR_h6_m10 gM_h6_m10 gR_h3_m10 gR_h9_m10 gR_h6_m99 gM_h3_m10 gM_h9_m10 gM_h6_m99"
foreach g of local G {
    quietly summarize `g'
    local sd_`g' = r(sd)
    gen double z_`g' = `g' / r(sd)
    gen double zL_`g' = L_`g' / r(sd)
    di as text "  RESULT stock `g': mean " %9.4g r(mean) "  sd " %9.4g r(sd)
}
count
di as text "  RESULT N sampel = " r(N)

capture program drop st_est
program define st_est, rclass
    syntax varlist(min=2) [if], ab(string) [wcb]
    gettoken y x : varlist
    gettoken x1 : x
    quietly reghdfe `y' `x' `if', absorb(`ab') vce(cluster kab_g)
    return scalar b  = _b[`x1']
    return scalar se = _se[`x1']
    return scalar N  = e(N)
    return scalar nc = e(N_clust)
    local nx : word count `x'
    if `nx' > 1 {
        local x2 : word 2 of `x'
        return scalar bL  = _b[`x2']
        return scalar seL = _se[`x2']
    }
    tempvar s
    gen byte `s' = e(sample)
    quietly summarize `y' if `s'
    return scalar mu = r(mean)
    return scalar p = .
    if "`wcb'" != "" {
        capture drop _ry _rp
        quietly reghdfe `y' if `s', absorb(`ab') resid(_ry)
        quietly reghdfe `x1' if `s', absorb(`ab') resid(_rp)
        quietly regress _ry _rp if `s', noconstant vce(cluster prov_g)
        quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
        return scalar p = r(p)
        drop _ry _rp
    }
end

tempname R
postfile `R' str12 g str16 y str4 spec double b se bL seL p mu N nc using "3. temp/exposure_stock.dta", replace
foreach g of local G {
    local w ""
    if inlist("`g'", "gR_h6_m10", "gM_h6_m10") local w "wcb"
    foreach y in conflict_gate conflict_any {
        st_est `y' z_`g', ab(village_code provwave) `w'
        post `R' ("`g'") ("`y'") ("fe") (r(b)) (r(se)) (.) (.) (r(p)) (r(mu)) (r(N)) (r(nc))
        di as text "  RESULT st `g' `y' fe = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N)
        st_est `y' z_`g' zL_`g' if year_podes < 2024, ab(village_code provwave)
        post `R' ("`g'") ("`y'") ("lead") (r(b)) (r(se)) (r(bL)) (r(seL)) (.) (r(mu)) (r(N)) (r(nc))
        di as text "  RESULT st `g' `y' lead: stock = " %8.4f r(b) " (" %6.4f r(se) ")  next-wave stock = " %8.4f r(bL) " (" %6.4f r(seL) ")  N " r(N)
        st_est `y' z_`g' if wave_num >= 3, ab(village_code provwave) `w'
        post `R' ("`g'") ("`y'") ("fes") (r(b)) (r(se)) (.) (.) (r(p)) (r(mu)) (r(N)) (r(nc))
        di as text "  RESULT st `g' `y' fe, sampel riwayat = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N)
        st_est `y' z_`g' if wave_num >= 3, ab(village_code provwave hf_`y') `w'
        post `R' ("`g'") ("`y'") ("hist") (r(b)) (r(se)) (.) (.) (r(p)) (r(mu)) (r(N)) (r(nc))
        di as text "  RESULT st `g' `y' hist = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N)
    }
}
postclose `R'

* ── diagnostik: riwayat penuh, tanpa kohort 2021, tanpa NTB (Lombok) ────────
foreach g in gR_h6_m10 gM_h6_m10 {
    foreach y in conflict_gate conflict_any {
        st_est `y' z_`g' if wave_num >= 3, ab(village_code provwave hf_`y') wcb
        di as text "  RESULT diag `g' `y' histfull (2008-24) = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N)
        st_est `y' z_`g' if wave_num >= 3, ab(village_code provwave)
        di as text "  RESULT diag `g' `y' fe (2008-24) = " %8.4f r(b) " (" %6.4f r(se) ")  N " r(N)
        st_est `y' z_`g' if g_wave != 7, ab(village_code provwave)
        di as text "  RESULT diag `g' `y' fe tanpa kohort 2021 = " %8.4f r(b) " (" %6.4f r(se) ")  N " r(N)
        st_est `y' z_`g' if g_wave != 7 & wave_num >= 3, ab(village_code provwave hf_`y')
        di as text "  RESULT diag `g' `y' histfull tanpa kohort 2021 = " %8.4f r(b) " (" %6.4f r(se) ")  N " r(N)
        st_est `y' z_`g' if prov2 != "52", ab(village_code provwave)
        di as text "  RESULT diag `g' `y' fe tanpa NTB = " %8.4f r(b) " (" %6.4f r(se) ")  N " r(N)
        st_est `y' z_`g' if prov2 != "52" & wave_num >= 3, ab(village_code provwave hf_`y')
        di as text "  RESULT diag `g' `y' histfull tanpa NTB = " %8.4f r(b) " (" %6.4f r(se) ")  N " r(N)
    }
}

* ── tabel ───────────────────────────────────────────────────────────────────
use "3. temp/exposure_stock.dta", clear
tempname fh
file open `fh' using "5. output/tables/tab_wd_exposure_stock_nb2005.tex", write replace text
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/138_exposure_stock_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccccccc}" _n "\toprule" _n
file write `fh' " & \multicolumn{4}{c}{Mass-brawl gate} & \multicolumn{4}{c}{Subtype composite} \\" _n
file write `fh' "\cmidrule(lr){2-5}\cmidrule(lr){6-9}" _n
file write `fh' " & (1) & (2) & (3) & (4) & (5) & (6) & (7) & (8) \\" _n "\midrule" _n
foreach g in gR_h6_m10 gM_h6_m10 {
    if "`g'" == "gR_h6_m10" file write `fh' "\multicolumn{9}{l}{\textit{Panel A. Magnitude over squared distance}} \\" _n
    else file write `fh' "\addlinespace" _n "\multicolumn{9}{l}{\textit{Panel B. Shaking intensity (MMI above IV)}} \\" _n
    local lb "Exposure stock (per SD)"
    local ls ""
    local lp ""
    local ll "Next-wave exposure stock (per SD)"
    local lls ""
    local lm "Mean of outcome"
    local ln "Observations"
    foreach y in conflict_gate conflict_any {
        foreach s in fe lead fes hist {
            quietly summarize b if g == "`g'" & y == "`y'" & spec == "`s'"
            wdnum `r(mean)'
            local lb "`lb' & `r(s)'"
            quietly summarize se if g == "`g'" & y == "`y'" & spec == "`s'"
            wdse `r(mean)'
            local ls "`ls' & `r(s)'"
            quietly summarize p if g == "`g'" & y == "`y'" & spec == "`s'"
            if r(N) & !missing(r(mean)) local lp = "`lp' & [" + strtrim(string(r(mean), "%5.3f")) + "]"
            else local lp "`lp' & "
            if "`s'" == "lead" {
                quietly summarize bL if g == "`g'" & y == "`y'" & spec == "`s'"
                wdnum `r(mean)'
                local ll "`ll' & `r(s)'"
                quietly summarize seL if g == "`g'" & y == "`y'" & spec == "`s'"
                wdse `r(mean)'
                local lls "`lls' & `r(s)'"
            }
            else {
                local ll "`ll' & "
                local lls "`lls' & "
            }
            quietly summarize mu if g == "`g'" & y == "`y'" & spec == "`s'"
            wdnum `r(mean)'
            local lm "`lm' & `r(s)'"
            quietly summarize N if g == "`g'" & y == "`y'" & spec == "`s'"
            local ln = "`ln' & " + strtrim(string(r(mean), "%12.0fc"))
        }
    }
    file write `fh' "`lb' \\" _n " `ls' \\" _n " `lp' \\" _n "`ll' \\" _n " `lls' \\" _n "`lm' \\" _n "`ln' \\" _n
}
file write `fh' "\addlinespace" _n "Waves & 2005--24 & 2005--21 & 2008--24 & 2008--24 & 2005--24 & 2005--21 & 2008--24 & 2008--24 \\" _n
file write `fh' "Conflict in all previous waves $\times$ wave effects & No & No & No & Yes & No & No & No & Yes \\" _n
file write `fh' "Village and province-by-wave effects & Yes & Yes & Yes & Yes & Yes & Yes & Yes & Yes \\" _n "\bottomrule" _n
file write `fh' "\multicolumn{9}{p{0.97\textwidth}}{\footnotesize An observation is a village in a census wave, in the same sample as the main estimates. Linear probability model of reported conflict on a continuous, time-discounted stock of earthquake exposure, standardised to one standard deviation. Panel A follows the market-access form: the sum over earthquakes of magnitude 5 or above of magnitude divided by squared hypocentral distance from the village centroid. Panel B sums shaking above MMI IV from ShakeMap. In both, each earthquake is weighted by exp(-ln 2 times its age in years divided by 6), a half-life of six years, over the ten years before enumeration. Columns 2 and 6 add the stock at the next census wave as a test for anticipation or pre-existing trends. Columns 3 and 7 restrict the sample to waves with at least one previous observation; columns 4 and 8 add effects for the village's pattern of reported conflict in every previous wave, interacted with wave. Because the stock accumulates, earlier outcomes may themselves reflect earlier earthquakes. Standard errors clustered by district in parentheses; wild cluster bootstrap p-values clustered by province (Webb weights, 9,999 replications) in brackets.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
