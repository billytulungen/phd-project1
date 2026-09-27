********************************************************************************
* 127_conflict_correlates_nb2005.do   (baru, 2026-09-27)
* Penyaring kandidat mekanisme (deskriptif, BUKAN klaim kausal): ciri desa apa
* yang berkaitan dengan konflik, diukur pada pengamatan yang TIDAK tersentuh
* gempa (desa never-exposed seluruh gelombang; desa terpapar hanya gelombang
* sebelum paparan pertama; always-treated dibuang).
*   (A) Antar-desa: konflik ~ ciri, FE provinsi x gelombang.
*   (B) Dalam-desa: konflik ~ ciri, FE desa + provinsi x gelombang.
* Tiap ciri diestimasi terpisah pada gelombang yang tersedia; ciri hitungan
* distandardisasi (z) supaya sebanding. SE klaster kabupaten. Luaran gate dan
* komposit. Lalu dibandingkan dengan respons ciri itu terhadap gempa (log 113).
* Output: 2. log/127_conflict_correlates_nb2005.log,
*         5. output/tables/tab_wd_correlates_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/127_conflict_correlates_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft siskam_build gotong_any agri_income n_linmas n_worship n_tki
tempfile mech
save `mech'

import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
keep kab eth_polar00
rename kab kab4
replace kab4 = string(real(kab4), "%04.0f") if !mi(real(kab4))
tempfile pol
save `pol'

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
drop if g_wave == 2   // always-treated: tanpa pengamatan pra-paparan
drop if g_wave >= 3 & wave_num >= g_wave   // pengamatan sesudah paparan: dikeluarkan (tersentuh gempa)
merge 1:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate)   // luaran hilang
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
merge m:1 kab4 using `pol', keep(master match) nogenerate
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)
count
di as text "  RESULT N pengamatan tak tersentuh gempa = " r(N)

* ciri hitungan -> z
foreach v in n_linmas n_worship n_tki n_schl_prm n_puskesmas {
    capture confirm variable `v'
    if !_rc {
        quietly summarize `v'
        gen z_`v' = (`v' - r(mean)) / r(sd)
    }
}
quietly summarize eth_polar00
gen z_polar = (eth_polar00 - r(mean)) / r(sd)

local VARS police siskam_build z_n_linmas rd_asph z_n_worship gotong_any agri_income z_n_tki any_hh_elec internet pusk_avail z_n_schl_prm crime_theft z_polar
tempname R
postfile `R' str16 v str16 y double bx sx bw sw nw using "3. temp/correlates.dta", replace
foreach v of local VARS {
    capture confirm variable `v'
    if _rc {
        di as text "  RESULT `v' tidak ada"
        continue
    }
    foreach y in conflict_gate conflict_any {
        quietly reghdfe `y' `v', absorb(provwave) vce(cluster kab_g)
        local bx = _b[`v']
        local sx = _se[`v']
        capture quietly reghdfe `y' `v', absorb(village_code provwave) vce(cluster kab_g)
        if _rc | "`v'" == "z_polar" {
            local bw = .
            local sw = .
            local nw = .
        }
        else {
            local bw = _b[`v']
            local sw = _se[`v']
            local nw = e(N)
        }
        post `R' ("`v'") ("`y'") (`bx') (`sx') (`bw') (`sw') (`nw')
        di as text "  RESULT cor `v' `y': between " %8.4f `bx' " (" %6.4f `sx' ")  within " %8.4f `bw' " (" %6.4f `sw' ")  N " `nw'
    }
}
postclose `R'

use "3. temp/correlates.dta", clear
tempname fh
file open `fh' using "5. output/tables/tab_wd_correlates_nb2005.tex", write replace text
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/127_conflict_correlates_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{llcccc}" _n "\toprule" _n
file write `fh' " & & \multicolumn{2}{c}{Mass-brawl gate} & \multicolumn{2}{c}{Subtype composite} \\" _n
file write `fh' "\cmidrule(lr){3-4}\cmidrule(lr){5-6}" _n
file write `fh' "Channel & Village characteristic & Across villages & Within villages & Across villages & Within villages \\" _n "\midrule" _n
local C_police "Order"
local C_siskam_build "Order"
local C_z_n_linmas "Order"
local C_rd_asph "Contact"
local C_z_n_worship "Contact"
local C_gotong_any "Cooperation"
local C_agri_income "Livelihood"
local C_z_n_tki "Livelihood"
local C_any_hh_elec "Services"
local C_internet "Services"
local C_pusk_avail "Services"
local C_z_n_schl_prm "Services"
local C_crime_theft "Disorder"
local C_z_polar "Identity"
local L_police "Police station"
local L_siskam_build "Community security post"
local L_z_n_linmas "Civil-defence members (s.d.)"
local L_rd_asph "Paved main road"
local L_z_n_worship "Places of worship (s.d.)"
local L_gotong_any "Any mutual aid"
local L_agri_income "Farming main income"
local L_z_n_tki "Residents working abroad (s.d.)"
local L_any_hh_elec "Households with electricity"
local L_internet "Internet signal"
local L_pusk_avail "Health centre"
local L_z_n_schl_prm "Primary schools (s.d.)"
local L_crime_theft "Theft reported"
local L_z_polar "District ethnic polarisation (s.d.)"
levelsof v, local(vs) clean
foreach v in police siskam_build z_n_linmas rd_asph z_n_worship gotong_any agri_income z_n_tki any_hh_elec internet pusk_avail z_n_schl_prm crime_theft z_polar {
    quietly count if v == "`v'"
    if r(N) == 0 continue
    local l1 "`C_`v'' & `L_`v''"
    local l2 " & "
    foreach y in conflict_gate conflict_any {
        foreach k in x w {
            quietly summarize b`k' if v == "`v'" & y == "`y'"
            local bb = r(mean)
            quietly summarize s`k' if v == "`v'" & y == "`y'"
            local ss = r(mean)
            if missing(`bb') {
                local l1 "`l1' & ."
                local l2 "`l2' & "
            }
            else {
                local l1 "`l1' & `: di %7.4f `bb''"
                local l2 "`l2' & (`: di %6.4f `ss'')"
            }
        }
    }
    file write `fh' "`l1' \\" _n "`l2' \\" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{6}{p{0.97\textwidth}}{\footnotesize Association between each village characteristic and reported conflict, estimated separately for each characteristic on village-waves untouched by earthquakes: all waves of never-exposed villages and the waves before first exposure of later-exposed villages. Across villages: province-by-wave effects. Within villages: village and province-by-wave effects. Counts are standardised (s.d.). District polarisation does not vary within villages. These are descriptive associations, not causal effects. Standard errors clustered by district in parentheses.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
