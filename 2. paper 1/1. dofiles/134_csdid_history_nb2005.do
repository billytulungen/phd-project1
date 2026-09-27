********************************************************************************
* 134_csdid_history_nb2005.do   (baru, 2026-09-27)
* Callaway-Sant'Anna (csdid, pembanding never-treated, dripw) dengan riwayat
* konflik sebagai kovariat pra-perlakuan (Sant'Anna & Zhao 2020). csdid hanya
* menerima kovariat yang sama untuk semua kohort, jadi riwayat yang dipakai
* adalah konflik gelombang 2005, pra-paparan bagi semua kohort 2008-2024.
*   (a) tanpa kovariat (mereproduksi 114)
*   (b) kovariat: luaran yang sama pada 2005
*   (c) (b) + karakteristik desa 2005 dari 133 (nilai kosong: nol + penanda)
* Sampel sama dengan 114. SE klaster kabupaten. Tanpa bintang.
* Output: 5. output/tables/tab_wd_csdid_history_nb2005.tex,
*         2. log/134_csdid_history_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/134_csdid_history_nb2005.log", replace text
which csdid

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault agri_income n_worship n_tki
tempfile mech
save `mech'

import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
keep kab eth_polar00
rename kab kab4
replace kab4 = string(real(kab4), "%04.0f") if !mi(real(kab4))
isid kab4   // satu nilai polarisasi per kabupaten
tempfile polar
save `polar'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge 1:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
gen str4 kab4  = substr(id_parent_2005, 1, 4)
merge m:1 kab4 using `polar', keep(master match) nogenerate
egen kab_g  = group(kab4)
gen double lpop = ln(pop + 1)
gen double lhh  = ln(n_hh + 1)
gen double ltki = ln(n_tki + 1)
gen double lworship = ln(n_worship + 1)

* nilai 2005 dari panel lengkap, sebelum sampel bersama dibentuk
local X "conflict_gate conflict_any lpop lhh any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap agri_income lworship ltki"
foreach v of local X {
    gen double _t = `v' if wave_num == 2
    bysort village_code: egen double b5_`v' = max(_t)
    drop _t
}
gen double b5_polar = eth_polar00
local C ""
foreach v in lpop lhh any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap agri_income lworship ltki polar {
    gen byte b5m_`v' = missing(b5_`v')
    replace b5_`v' = 0 if b5m_`v'
    quietly summarize b5m_`v'
    if r(max) == 1 local C "`C' b5_`v' b5m_`v'"
    else {
        drop b5m_`v'
        local C "`C' b5_`v'"
    }
}
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft) ///
    | missing(crime_robbery) | missing(crime_assault)   // sampel bersama lima luaran (sama dengan 114)
quietly count if missing(b5_conflict_gate) | missing(b5_conflict_any)
di as text "  RESULT observasi tanpa konflik 2005 = " r(N) " dari " _N
gen int gvar = g_wave            // 0 = never-exposed (konvensi csdid)
xtset village_code wave_num

tempname R
postfile `R' str16 y str8 spec double b se N using "3. temp/csdid_history.dta", replace
foreach y in conflict_gate conflict_any {
    foreach s in none hist histX {
        if "`s'" == "none"  local cov ""
        if "`s'" == "hist"  local cov "b5_`y'"
        if "`s'" == "histX" local cov "b5_`y' `C'"
        capture noisily csdid `y' `cov', ivar(village_code) time(wave_num) gvar(gvar) cluster(kab_g) method(dripw)
        if !_rc {
            local nn = e(N)
            quietly csdid_estat simple
            matrix S = r(table)
            post `R' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (`nn')
            di as text "  RESULT cs `y' `s' = " %8.4f S[1,1] " (" %6.4f S[2,1] ")  N " `nn'
        }
        else {
            post `R' ("`y'") ("`s'") (.) (.) (.)
            di as text "  RESULT cs `y' `s' GAGAL rc=" _rc
        }
    }
}
postclose `R'

* ── tabel ───────────────────────────────────────────────────────────────────
use "3. temp/csdid_history.dta", clear
tempname fh
file open `fh' using "5. output/tables/tab_wd_csdid_history_nb2005.tex", write replace
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/134_csdid_history_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccc}" _n "\toprule" _n
file write `fh' "Pre-exposure covariates & None & Conflict in 2005 & Conflict and village characteristics in 2005 \\" _n "\midrule" _n
foreach y in conflict_gate conflict_any {
    if "`y'" == "conflict_gate" local lab "Mass-brawl gate"
    else local lab "Subtype composite"
    local lb "`lab'"
    local ls ""
    foreach s in none hist histX {
        quietly summarize b if y == "`y'" & spec == "`s'"
        local lb = "`lb' & " + string(r(mean), "%6.4f")
        quietly summarize se if y == "`y'" & spec == "`s'"
        local ls = "`ls' & (" + string(r(mean), "%6.4f") + ")"
    }
    file write `fh' "`lb' \\" _n "`ls' \\" _n "\addlinespace" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.95\textwidth}}{\footnotesize Overall average effect of first exposure to MMI VI or above in the estimator of \citet{callaway_santanna2021}, with never-exposed villages as controls and the doubly robust estimator of \citet{sant_anna_zhao2020}. Covariates enter as pre-exposure values: the village's report of the same outcome in the 2005 wave, which precedes exposure for every cohort, and in the last column also log population, log households, household electricity, paved road, internet, police post, health centre, primary schools, distance to the district capital, farming as the main source of income, log places of worship, log residents working abroad and district ethnic polarisation, all measured in 2005 (missing values set to zero with an indicator). Same sample as Table~\ref{tab:estimators}. Standard errors clustered by district in parentheses.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
