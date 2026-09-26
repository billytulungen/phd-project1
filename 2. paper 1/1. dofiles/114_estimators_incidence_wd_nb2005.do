********************************************************************************
* 114_estimators_incidence_wd_nb2005.do   (baru, 2026-09-26)
* Bahan lampiran naskah World Development, diangkat dari naskah lama tetapi
* dihitung ulang pada sampel WD.
*   (A) Kejadian per gelombang: gate, komposit, pencurian, perampokan,
*       penganiayaan; 43.351 desa KRB sedang/tinggi, sampel bersama lima luaran.
*   (B) Perbandingan estimator untuk paparan pertama (absorbing), sampel WD:
*       desa never-exposed + kohort 2008-2024 (always-treated dibuang), tanpa
*       kontrol riwayat. TWFE (FE desa + gelombang; FE desa + provinsi x
*       gelombang), Callaway-Sant'Anna (csdid, pembanding never-treated,
*       agregat sederhana), Sun-Abraham (eventstudyinteract, FE desa +
*       provinsi x gelombang), Borusyak-Jaravel-Spiess (did_imputation, FE desa
*       + gelombang; FE provinsi x gelombang gagal r(481)). SE klaster kabupaten.
* Tanpa bintang. Output: 5. output/tables/tab_wd_incidence_nb2005.tex,
*   5. output/tables/tab_wd_estimators_nb2005.tex,
*   2. log/114_estimators_incidence_wd_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/114_estimators_incidence_wd_nb2005.log", replace text
which csdid
which eventstudyinteract
which did_imputation

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft) ///
    | missing(crime_robbery) | missing(crime_assault)   // sampel bersama lima luaran (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)

* ── (A) kejadian per gelombang ──────────────────────────────────────────────
quietly count
local NA = r(N)
quietly levelsof village_code
local VA = r(r)
di as text "  RESULT incidence N=`NA' villages=`VA'"
tempname fa
file open `fa' using "5. output/tables/tab_wd_incidence_nb2005.tex", write replace text
file write `fa' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/114_estimators_incidence_wd_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fa' "\begin{tabular}{lccccc}" _n "\toprule" _n
file write `fa' "Wave & Mass-brawl gate & Subtype composite & Theft & Robbery & Assault \\" _n "\midrule" _n
forvalues w = 2/9 {
    if `w' <= 8 {
        local lab : word `=`w'-1' of 2005 2008 2011 2014 2018 2021 2024
        local cond "wave_num == `w'"
    }
    else {
        file write `fa' "\midrule" _n
        local lab "All waves"
        local cond "1"
    }
    file write `fa' "`lab'"
    foreach y in conflict_gate conflict_any crime_theft crime_robbery crime_assault {
        quietly summarize `y' if `cond'
        file write `fa' " & " %5.3f (r(mean))
        di as text "  RESULT inc `lab' `y' = " %6.4f r(mean)
    }
    file write `fa' " \\" _n
}
file write `fa' "\bottomrule" _n
file write `fa' "\multicolumn{6}{p{0.92\textwidth}}{\footnotesize Share of village-waves reporting each act in the twelve months before enumeration, for villages in the medium and high seismic hazard zones with all five outcomes observed (" %9.0fc (`NA') " village-waves, " %6.0fc (`VA') " villages). The gate and the composite coincide in 2005; the composite narrows afterwards as the census adds named subtypes.} \\" _n
file write `fa' "\end{tabular}" _n
file close `fa'

* ── (B) perbandingan estimator ──────────────────────────────────────────────
drop if g_wave == 2   // always-treated: tanpa pra-periode
gen byte D = (g_wave >= 3 & wave_num >= g_wave)
gen int gvar = g_wave            // 0 = never-exposed (konvensi csdid)
gen cohort = g_wave if g_wave >= 3
gen byte never_treat = (g_wave == 0)
gen rel = wave_num - g_wave if g_wave >= 3
gen byte Tm3 = (rel <= -3) & !missing(rel)
gen byte Tm2 = (rel == -2)
gen byte Tp0 = (rel == 0)
gen byte Tp1 = (rel == 1)
gen byte Tp2 = (rel == 2)
gen byte Tp3 = (rel >= 3) & !missing(rel)
xtset village_code wave_num

foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' D, absorb(village_code wave_num) vce(cluster kab_g)
    local tw1_`y' = _b[D]
    local tw1s_`y' = _se[D]
    di as text "  RESULT est `y' twfe_wave = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)
    quietly reghdfe `y' D, absorb(village_code provwave) vce(cluster kab_g)
    local tw2_`y' = _b[D]
    local tw2s_`y' = _se[D]
    di as text "  RESULT est `y' twfe_provwave = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)

    capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(gvar) cluster(kab_g)
    if !_rc {
        quietly csdid_estat simple
        matrix S = r(table)
        local cs_`y' = S[1,1]
        local css_`y' = S[2,1]
        di as text "  RESULT est `y' cs_never = " %8.4f S[1,1] " (" %6.4f S[2,1] ")"
    }
    else {
        local cs_`y' = .
        local css_`y' = .
        di as text "  RESULT est `y' cs GAGAL rc=" _rc
    }

    capture noisily eventstudyinteract `y' Tm3 Tm2 Tp0 Tp1 Tp2 Tp3, ///
        cohort(cohort) control_cohort(never_treat) absorb(village_code provwave) vce(cluster kab_g)
    if !_rc {
        matrix b = e(b_iw)
        matrix V = e(V_iw)
        local sa0_`y' = b[1,3]
        local sa0s_`y' = sqrt(V[3,3])
        local sa1_`y' = b[1,4]
        local sa1s_`y' = sqrt(V[4,4])
        di as text "  RESULT est `y' sa_t0 = " %8.4f b[1,3] " (" %6.4f sqrt(V[3,3]) ")  t1 = " %8.4f b[1,4] " (" %6.4f sqrt(V[4,4]) ")  tm2 = " %8.4f b[1,2] " (" %6.4f sqrt(V[2,2]) ")"
    }
    else {
        foreach k in sa0 sa0s sa1 sa1s {
            local `k'_`y' = .
        }
        di as text "  RESULT est `y' sa GAGAL rc=" _rc
    }

    gen gbjs = cond(g_wave >= 3, g_wave, .)
    * BJS dengan FE provinsi x gelombang gagal (r(481): FE kolinear di subsampel
    * D==0, juga setelah sel tanpa pengamatan tak-terpapar dibuang), jadi BJS
    * memakai FE desa + gelombang, sama dengan CS.
    capture noisily did_imputation `y' village_code wave_num gbjs, fe(village_code wave_num) cluster(kab_g) autosample
    if !_rc {
        local bj_`y' = _b[tau]
        local bjs_`y' = _se[tau]
        di as text "  RESULT est `y' bjs = " %8.4f _b[tau] " (" %6.4f _se[tau] ")"
    }
    else {
        local bj_`y' = .
        local bjs_`y' = .
        di as text "  RESULT est `y' bjs GAGAL rc=" _rc
    }
    drop gbjs
}

tempname fb
file open `fb' using "5. output/tables/tab_wd_estimators_nb2005.tex", write replace text
file write `fb' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/114_estimators_incidence_wd_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fb' "\begin{tabular}{lcc}" _n "\toprule" _n
file write `fb' "Estimator & Mass-brawl gate & Subtype composite \\" _n "\midrule" _n
foreach r in tw1 tw2 cs sa0 sa1 bj {
    if "`r'" == "tw1" local lab "Two-way fixed effects, village and wave effects"
    if "`r'" == "tw2" local lab "Two-way fixed effects, village and province-by-wave effects"
    if "`r'" == "cs"  local lab "Callaway and Sant'Anna, never-exposed controls, overall average"
    if "`r'" == "sa0" local lab "Sun and Abraham, wave of exposure"
    if "`r'" == "sa1" local lab "Sun and Abraham, wave after exposure"
    if "`r'" == "bj"  local lab "Borusyak, Jaravel and Spiess, overall average"
    local b1 = ``r'_conflict_gate'
    local s1 = ``r's_conflict_gate'
    local b2 = ``r'_conflict_any'
    local s2 = ``r's_conflict_any'
    file write `fb' "`lab' & " %7.4f (`b1') " & " %7.4f (`b2') " \\" _n
    file write `fb' " & (" %6.4f (`s1') ") & (" %6.4f (`s2') ") \\" _n
}
file write `fb' "\bottomrule" _n
file write `fb' "\multicolumn{3}{p{0.92\textwidth}}{\footnotesize Effect of first exposure to MMI VI or above on the probability of reported conflict, estimated on the same sample as the stacked design: never-exposed villages and villages first exposed between the 2008 and 2024 waves. None of the estimators conditions on the history of conflict. Callaway and Sant'Anna and Borusyak, Jaravel and Spiess use village and wave effects; Sun and Abraham adds province-by-wave effects. Standard errors clustered by district in parentheses.} \\" _n
file write `fb' "\end{tabular}" _n
file close `fb'
log close
