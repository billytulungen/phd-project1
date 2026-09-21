********************************************************************************
* 78_composition_provwave_table_nb2005.do
*
* CELAH YANG DITUTUP. Kontras komposisi di bawah spesifikasi preferen dibawa
* naskah sebagai prosa saja: delapan estimasi dan lima uji kesetaraan, dirujuk
* dua kali di simpulan, tanpa satu pun tabel. Aturan struktur naskah mensyaratkan
* klaim yang dipikul argumen punya buktinya di berkas yang dikirim.
*
* SEKALIGUS MEMPERBAIKI. Blok ringkasan 50_composition_provwave_nb2005.do memanggil
* `estimates restore` lalu `matrix a = r(table)`. Sesudah restore, r(table) kosong,
* jadi seluruh koefisien tercetak sebagai titik dan tidak pernah masuk log. Di sini
* koefisien diambil langsung sesudah tiap estimasi.
*
* Rutin ini mengulang tiga spesifikasi 50 apa adanya; uji Fnya harus identik.
*
* Output: 2. log/78_composition_provwave_table_nb2005.log
*         5. output/tables/tab_composition_provwave_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/78_composition_provwave_table_nb2005.log", replace text
di _dup(78) "="
di "78_composition_provwave_table_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="
set seed 42

*-------------------------------------------------------------------------------
* Sampel bersama, replika persis dari 50.
*-------------------------------------------------------------------------------
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
gen str2 prov2 = substr(id_parent_2005, 1, 2)
* [2026-09-13] g_wave dipertahankan. Naskah membela keputusan MEMPERTAHANKAN
* kohort always-treated di sampel kejahatan dengan tiga angka (theft naik dari
* +0.052 ke +0.074, F theft-lawan-komunal naik dari 54.0 ke 91.3, dan uji
* theft-lawan-perampokan di bawah FE provinsi-kali-gelombang praktis tak
* berubah), tetapi tidak ada berkas hidup yang menghitung varian buang-kohort
* itu. Blok di akhir berkas ini menghitungnya, jadi klaim itu bisa direplikasi.
keep id_parent_2005 village_code wave_num D_treat prov2 g_wave y1 y2 y3 y4 y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
egen prov_id = group(prov2)
quietly levelsof village_code
local nvill : display %9.0fc r(r)
local nvill = trim("`nvill'")
quietly levelsof prov_id
local nprov = r(r)
di as text _n "  RESULT sampel bersama: desa = `nvill'   provinsi = `nprov'"

reshape long y, i(village_code wave_num) j(outcome)
egen ovill = group(outcome village_code)
egen owave = group(outcome wave_num)
egen oprovwave = group(outcome prov_id wave_num)

*-------------------------------------------------------------------------------
* Tiga spesifikasi. Koefisien diambil langsung, bukan lewat estimates restore.
*-------------------------------------------------------------------------------
local SPECNAME1 "A. wave FE (LPM)"
local SPECNAME2 "B. province x wave FE (LPM)"
local SPECNAME3 "C. province x wave FE (Poisson)"

forvalues c = 1/3 {
    di _n _dup(78) "-"
    di "`SPECNAME`c''"
    di _dup(78) "-"
    local ok`c' = 1
    if `c' == 1 {
        quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) ///
            vce(cluster village_code) noconstant
    }
    else if `c' == 2 {
        quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill oprovwave) ///
            vce(cluster village_code) noconstant
    }
    else {
        capture quietly ppmlhdfe y ibn.outcome#c.D_treat, ///
            absorb(ovill oprovwave) cluster(village_code)
        local ok`c' = (_rc == 0)
    }
    if `ok`c'' {
        local N`c' = e(N)
        forvalues j = 1/5 {
            local b`c'_`j'  = _b[`j'.outcome#c.D_treat]
            local s`c'_`j'  = _se[`j'.outcome#c.D_treat]
            local p`c'_`j'  = 2*normal(-abs(`b`c'_`j''/`s`c'_`j''))
            di as text "    RESULT spec`c' outcome`j' = " %9.4f `b`c'_`j'' " (" %7.4f `s`c'_`j'' ")  p = " %6.4f `p`c'_`j''
        }
        quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
        local Fc`c' = r(F)
        local Pc`c' = r(p)
        quietly test 2.outcome#c.D_treat = 5.outcome#c.D_treat
        local Fw`c' = r(F)
        local Pw`c' = r(p)
        quietly test 2.outcome#c.D_treat = 3.outcome#c.D_treat
        local Fr`c' = r(F)
        local Pr`c' = r(p)
        di as text "    RESULT spec`c' theft_vs_communal F = " %8.2f `Fc`c'' "  p = " %6.4f `Pc`c''
        di as text "    RESULT spec`c' theft_vs_warga    F = " %8.2f `Fw`c'' "  p = " %6.4f `Pw`c''
        di as text "    RESULT spec`c' theft_vs_robbery  F = " %8.2f `Fr`c'' "  p = " %6.4f `Pr`c''
    }
    else di as error "    spesifikasi `c' gagal, rc = " _rc
}

*-------------------------------------------------------------------------------
* Tabel LaTeX.
*-------------------------------------------------------------------------------
capture program drop _st
program define _st, rclass
    args p
    local s ""
    if `p' < 0.10 local s "*"
    if `p' < 0.05 local s "**"
    if `p' < 0.01 local s "***"
    return local s "`s'"
end

tempname fh
file open `fh' using "5. output/tables/tab_composition_provwave_nb2005.tex", write replace text
file write `fh' "% tab_composition_provwave_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/78_composition_provwave_table_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Linear} & Proportional \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-4}" _n
file write `fh' " & (1) & (2) & (3) \\" _n
file write `fh' " & Wave & Province \$\times\$ wave & Province \$\times\$ wave \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel A. Effect of first exposure, outcome by outcome}} \\" _n
local LAB1 "Communal conflict"
local LAB2 "Theft"
local LAB3 "Robbery"
local LAB4 "Assault"
local LAB5 "\emph{Warga} conflict"
forvalues j = 1/5 {
    file write `fh' "`LAB`j''"
    forvalues c = 1/3 {
        if `ok`c'' {
            _st `p`c'_`j''
            file write `fh' " & " %8.4f (`b`c'_`j'') "\$^{`r(s)'}\$"
        }
        else file write `fh' " & \multicolumn{1}{c}{---}"
    }
    file write `fh' " \\" _n
    file write `fh' " "
    forvalues c = 1/3 {
        if `ok`c'' file write `fh' " & (" %6.4f (`s`c'_`j'') ")"
        else file write `fh' " & "
    }
    file write `fh' " \\" _n
}
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel B. Equality of treatment effects across outcomes}} \\" _n
file write `fh' "\quad Theft \$=\$ communal, \$p\$"
forvalues c = 1/3 {
    if `ok`c'' file write `fh' " & " %5.3f (`Pc`c'')
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' "\quad Theft \$=\$ \emph{warga}, \$p\$"
forvalues c = 1/3 {
    if `ok`c'' file write `fh' " & " %5.3f (`Pw`c'')
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' "\quad Theft \$=\$ robbery, \$p\$"
forvalues c = 1/3 {
    if `ok`c'' file write `fh' " & " %5.3f (`Pr`c'')
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Observations"
forvalues c = 1/3 {
    if `ok`c'' file write `fh' " & " %9.0fc (`N`c'')
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.86\textwidth}}{\footnotesize All five outcomes are stacked and interacted with first exposure so that each column is one regression, with outcome-by-village effects throughout. Columns (1) and (2) run on one common sample of `nvill' villages across `nprov' provinces and all seven crime-module waves (2005--2024). Column (3) does NOT: the Poisson estimator drops any outcome-village group whose outcome is zero in every wave, and because the base rates differ by more than an order of magnitude, theft retains almost every village while the rarer communal series retain only those with at least one recorded episode. The proportional equality tests in column (3) therefore compare outcomes measured on different village sets, which is why we read them alongside the linear tests rather than in place of them. Columns (1) and (2) differ only in whether the time effects are outcome-by-wave or outcome-by-province-by-wave; column (3) repeats column (2) as a Poisson model, so its coefficients are proportional rather than in percentage points. Panel B tests equality of the treatment effect between theft and each of the other outcomes within the same regression. The theft-versus-robbery comparison is the one the framework signs, since both are property offences recorded on the same form. Standard errors are clustered at the village level. \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di _n "  tabel ditulis ke 5. output/tables/tab_composition_provwave_nb2005.tex"
*-------------------------------------------------------------------------------
* VARIAN BUANG-KOHORT. [2026-09-13] DITAMBAHKAN.
*
* Desa always-treated (g_wave == 2) tidak menyumbang variasi dalam-desa pada
* koefisien perlakuan, jadi mempertahankannya tidak bisa membiaskan kontras secara
* langsung; ia hanya ikut mengidentifikasi efek gelombang dan provinsi-kali-
* gelombang. Naskah menyatakan bahwa membuangnya menggeser hasil ke arah yang
* MENDUKUNG bacaannya, dan angka itu perlu bisa direproduksi.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "VARIAN: KOHORT ALWAYS-TREATED DIBUANG"
di _dup(78) "="
qui count if g_wave == 2
di as text "  baris always-treated dibuang = " r(N)

preserve
    drop if g_wave == 2
    qui levelsof village_code, local(_vv)
    di as text "  desa tersisa = " wordcount(`"`_vv'"')

    quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) ///
        vce(cluster village_code) noconstant
    di as text "    RESULT noalways waveFE theft = " %9.5f _b[2.outcome#c.D_treat] ///
        " (" %8.5f _se[2.outcome#c.D_treat] ")"
    di as text "    RESULT noalways waveFE communal = " %9.5f _b[1.outcome#c.D_treat] ///
        " (" %8.5f _se[1.outcome#c.D_treat] ")"
    quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
    di as text "    RESULT noalways waveFE theft_vs_communal F = " %8.2f r(F) "  p = " %6.4f r(p)
    quietly test 2.outcome#c.D_treat = 3.outcome#c.D_treat
    di as text "    RESULT noalways waveFE theft_vs_robbery  F = " %8.2f r(F) "  p = " %6.4f r(p)

    quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill oprovwave) ///
        vce(cluster village_code) noconstant
    di as text "    RESULT noalways provwave theft = " %9.5f _b[2.outcome#c.D_treat] ///
        " (" %8.5f _se[2.outcome#c.D_treat] ")"
    quietly test 2.outcome#c.D_treat = 3.outcome#c.D_treat
    di as text "    RESULT noalways provwave theft_vs_robbery F = " %8.2f r(F) "  p = " %6.4f r(p)
restore

di _n _dup(78) "="
di "78_composition_provwave_table_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
