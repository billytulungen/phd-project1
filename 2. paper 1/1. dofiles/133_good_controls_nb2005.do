********************************************************************************
* 133_good_controls_nb2005.do   (baru, 2026-09-27)
* Uji kontrol yang baik (good controls). Desain stacked naskah WD, dengan dan
* tanpa kovariat, pada sampel yang sama.
*   Kontrol baik: nilai 2005 (pra-paparan untuk semua kohort 2008-2024, karena
*   desa always-treated dibuang) x tumpukan x gelombang, sehingga desa dengan
*   kondisi awal berbeda boleh punya tren konflik berbeda (paralel tren
*   bersyarat; Sant'Anna & Zhao 2020; Roth dkk. 2023). Daftar mengikuti faktor
*   penentu konflik desa di PODES menurut Barron dkk. (2009): populasi, rumah
*   tangga, listrik, jalan aspal, internet, pos polisi, puskesmas, SD, jarak ke
*   ibu kota kabupaten, pertanian sebagai sumber utama, tempat ibadah, warga
*   bekerja di luar negeri, ditambah polarisasi etnis kabupaten (Bazzi &
*   Gudgeon 2021; Montalvo & Reynal-Querol 2005).
*   Kontrol buruk (hanya ilustrasi, di log): nilai kovariat yang sama pada
*   gelombang berjalan, yang bisa digerakkan gempa (Angrist & Pischke 2009;
*   Cinelli, Forney & Pearl 2022).
* SE klaster kabupaten; p wild cluster bootstrap klaster provinsi (FWL +
* boottest, Webb, 9.999, seed 42). Tanpa bintang.
* Output: 5. output/tables/tab_wd_controls_nb2005.tex,
*         2. log/133_good_controls_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/133_good_controls_nb2005.log", replace text

* ── luaran kejahatan dan proksi dari berkas mekanisme ──────────────────────
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft agri_income n_worship n_tki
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
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
merge m:1 kab4 using `polar', keep(master match) nogenerate
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
gen double lpop = ln(pop + 1)
gen double lhh  = ln(n_hh + 1)
gen double ltki = ln(n_tki + 1)
gen double lworship = ln(n_worship + 1)

* nilai 2005 (pra-paparan) disiarkan ke semua gelombang desa, dihitung dari
* panel lengkap sebelum sampel bersama dibentuk
local X "lpop lhh any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap agri_income lworship ltki"
foreach v of local X {
    gen double _t = `v' if wave_num == 2
    bysort village_code: egen double b5_`v' = max(_t)
    drop _t
}
gen double b5_polar = eth_polar00
* nilai kosong: diisi nol plus penanda kosong, keduanya ikut berinteraksi dengan
* tumpukan x gelombang, sehingga sampel sama dengan desain utama
local B ""
foreach v in `X' polar {
    gen byte b5m_`v' = missing(b5_`v')
    quietly count if b5m_`v' & wave_num == 2
    di as text "  RESULT kovariat 2005 kosong `v' = " r(N) " desa"
    replace b5_`v' = 0 if b5m_`v'
    quietly summarize b5m_`v'
    if r(max) == 1 local B "`B' b5_`v' b5m_`v'"
    else {
        drop b5m_`v'
        local B "`B' b5_`v'"
    }
}
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 101/105)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate `B' `X'
tempfile base
save `base'

* ── tumpukan (seperti 101) ──────────────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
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
egen sw  = group(stack wave_num)
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
egen byte _vt = tag(village_code)
quietly count if _vt & g_wave > 0
di as text "  RESULT desa terpapar = " r(N)
quietly count if _vt & g_wave == 0
di as text "  RESULT desa never-exposed = " r(N)
drop _vt

* kontrol baik: nilai 2005 x tumpukan x gelombang (lereng heterogen di absorb)
local XB ""
foreach b of local B {
    local XB "`XB' i.sw#c.`b'"
}

* ── keseimbangan: apakah kovariat 2005 memprediksi paparan? ─────────────────
preserve
keep if wave_num == 2
bysort village_code: keep if _n == 1
gen byte exposed = g_wave > 0
foreach b of local B {
    quietly summarize `b' if exposed
    local m1 = r(mean)
    local s1 = r(sd)
    quietly summarize `b' if !exposed
    di as text "  RESULT balance `b': exposed " %9.3f `m1' "  never " %9.3f r(mean) "  normdiff " %6.3f (`m1' - r(mean)) / sqrt((`s1'^2 + r(sd)^2) / 2)
}
restore

* ── estimasi ────────────────────────────────────────────────────────────────
capture program drop gc_est
program define gc_est, rclass
    syntax varname, ab(string)
    quietly reghdfe `varlist' post, absorb(`ab') vce(cluster kab_g)
    return scalar b  = _b[post]
    return scalar se = _se[post]
    return scalar N  = e(N)
    capture drop _ry _rp
    quietly reghdfe `varlist', absorb(`ab') resid(_ry)
    quietly reghdfe post, absorb(`ab') resid(_rp)
    quietly regress _ry _rp, noconstant vce(cluster prov_g)
    quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
    return scalar p = r(p)
    drop _ry _rp
end

tempname R
postfile `R' str16 y str8 spec double b se p N using "3. temp/good_controls.dta", replace
foreach y in conflict_gate conflict_any {
    foreach s in std stdX hist histX {
        if "`s'" == "std"   local ab "sv spw"
        if "`s'" == "stdX"  local ab "sv spw `XB'"
        if "`s'" == "hist"  local ab "sv spw sSw_`y'"
        if "`s'" == "histX" local ab "sv spw sSw_`y' `XB'"
        gc_est `y', ab(`ab')
        post `R' ("`y'") ("`s'") (r(b)) (r(se)) (r(p)) (r(N))
        di as text "  RESULT gc `y' `s' = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N)
    }
}
postclose `R'

* ── ilustrasi kontrol buruk: kovariat gelombang berjalan (pasca-paparan) ────
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' post `X', absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT badcontrol `y' std + kovariat berjalan = " %8.4f _b[post] " (" %6.4f _se[post] ")  N " e(N)
}

* ── tabel ───────────────────────────────────────────────────────────────────
use "3. temp/good_controls.dta", clear
tempname fh
file open `fh' using "5. output/tables/tab_wd_controls_nb2005.tex", write replace
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/133_good_controls_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccc}" _n "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Standard design} & \multicolumn{2}{c}{Full conflict history} \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}" _n
file write `fh' "2005 village characteristics $\times$ wave & No & Yes & No & Yes \\" _n "\midrule" _n
foreach y in conflict_gate conflict_any {
    if "`y'" == "conflict_gate" local lab "Mass-brawl gate"
    else local lab "Subtype composite"
    local lb "`lab'"
    local ls ""
    local lp ""
    foreach s in std stdX hist histX {
        quietly summarize b if y == "`y'" & spec == "`s'"
        local lb = "`lb' & " + string(r(mean), "%6.4f")
        quietly summarize se if y == "`y'" & spec == "`s'"
        local ls = "`ls' & (" + string(r(mean), "%6.4f") + ")"
        quietly summarize p if y == "`y'" & spec == "`s'"
        local lp = "`lp' & [" + string(r(mean), "%5.3f") + "]"
    }
    file write `fh' "`lb' \\" _n "`ls' \\" _n "`lp' \\" _n "\addlinespace" _n
}
quietly summarize N if spec == "std" & y == "conflict_gate"
local n1 = string(r(mean), "%12.0fc")
file write `fh' "Observations & \multicolumn{4}{c}{`n1'} \\" _n "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.95\textwidth}}{\footnotesize Effect of first exposure to MMI VI or above on the probability that the village reports each outcome, in the stacked design with village-by-stack and province-by-wave-by-stack effects; columns 3 and 4 add effects for the village's full pre-exposure conflict history by stack and wave. Columns 2 and 4 let villages with different conditions in 2005, before any cohort was exposed, follow different conflict paths, by interacting each characteristic with stack-by-wave effects: log population, log households, household electricity, paved road, internet, police post, health centre, primary schools, distance to the district capital, farming as the main source of income, log places of worship, log residents working abroad, and district ethnic polarisation. Values measured after exposure are not used, because the earthquake may change them. Missing 2005 values are set to zero and flagged with an indicator that is interacted in the same way, so all columns use the same sample as the main estimates. Observation counts vary slightly across columns because singleton groups are dropped; the count shown is for column 1. Standard errors clustered by district in parentheses; wild cluster bootstrap p-values clustered by province (Webb weights, 9,999 replications) in brackets.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
