********************************************************************************
* 77_placebo_admin_table_nb2005.do
*
* CACAT YANG DIPERBAIKI. tab_placebo_admin_nb2005.tex sebelumnya dibangun oleh
* coverage/build_placebo_admin_table.py, yang MENULISKAN KOEFISIENNYA SEBAGAI
* TEKS KERAS dan hanya mengambil N dari log. Akibatnya tiga hal:
*   (1) Kolom konflik komunal Panel B memuat angka sampel penuh, bukan estimasi
*       subsampel yang sama seperti yang dijanjikan judul kolomnya.
*   (2) Nilai p pra-tren Panel B dihitung sebelum koreksi 2026-08-27, yaitu
*       ketika sel rel<=-5 dan rel>=+5 masih jatuh ke kategori referensi bersama
*       rel=-1 sehingga baselinenya tercemar observasi pasca-perlakuan.
*   (3) Koefisien usia kades Panel B tidak muncul di log mana pun.
* Panel B aslinya berasal dari "plac_pw.do" yang tidak ada di pohon proyek.
*
* Rutin ini mengestimasi KEDUA panel dan menulis tabelnya sendiri, sehingga tiap
* angka di dalamnya berasal dari eksekusi yang terekam. Konvensi pra-tren memakai
* bin ujung, sama dengan 23_preferred_nb2005.do.
*
* Output: 2. log/77_placebo_admin_table_nb2005.log
*         5. output/tables/tab_placebo_admin_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/77_placebo_admin_table_nb2005.log", replace text
di _dup(78) "="
di "77_placebo_admin_table_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel dibangun persis seperti 33 supaya Panel A bisa dibandingkan baris demi baris.
*-------------------------------------------------------------------------------
import delimited "3. temp/placebo_admin_nb2005.csv", clear stringcols(1)
tempfile plac
save `plac'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `plac', keep(master match) nogenerate

gen str2 prov2 = substr(id_parent_2003, 1, 2)
egen prov = group(prov2)

*-------------------------------------------------------------------------------
* PANEL A. Efek tetap gelombang.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "PANEL A. EFEK TETAP GELOMBANG"
di _dup(78) "="

foreach y in kades_age kades_female {
    quietly csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet long2
    quietly csdid_estat simple
    matrix T = r(table)
    local cs_b_`y'  = T[1,1]
    local cs_se_`y' = T[2,1]
    local cs_p_`y'  = T[4,1]
    quietly csdid_estat pretrend
    local cs_pt_`y' = r(pchi2)
    di as text "  RESULT A cs `y' = " %9.4f `cs_b_`y'' " (" %7.4f `cs_se_`y'' ")  p = " %6.4f `cs_p_`y'' "   pretrend p = " %6.4f `cs_pt_`y''
}

foreach y in kades_age kades_female {
    quietly reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local aw_b_`y'  = _b[D_treat]
    local aw_se_`y' = _se[D_treat]
    local aw_p_`y'  = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    local aw_N_`y'  = e(N)
    di as text "  RESULT A twfe `y' = " %9.4f `aw_b_`y'' " (" %7.4f `aw_se_`y'' ")  p = " %6.4f `aw_p_`y'' "  N = " `aw_N_`y''
}
quietly reghdfe conflict_any D_treat if !missing(kades_female), ///
    absorb(village_code wave_num) vce(cluster village_code)
local aw_b_conf  = _b[D_treat]
local aw_se_conf = _se[D_treat]
local aw_p_conf  = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
local aw_N_conf  = e(N)
di as text "  RESULT A twfe conflict_same_sub = " %9.4f `aw_b_conf' " (" %7.4f `aw_se_conf' ")  p = " %6.4f `aw_p_conf' "  N = " `aw_N_conf'

*-------------------------------------------------------------------------------
* PANEL B. Efek tetap provinsi kali gelombang, dengan pra-tren berbin ujung.
*   Bin ujung membuat kategori referensi murni rel = -1, bukan campuran
*   rel = -1 dengan rel <= -5 dan rel >= +5. Lihat 23_preferred_nb2005.do.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "PANEL B. EFEK TETAP PROVINSI x GELOMBANG (pra-tren berbin ujung)"
di _dup(78) "="

gen rel = wave_num - g_wave if g_wave > 0
forvalues L = 2/4 {
    gen byte lead`L' = (rel == -`L') if !mi(rel)
    replace lead`L' = 0 if mi(lead`L')
}
forvalues G = 0/4 {
    gen byte lag`G' = (rel == `G') if !mi(rel)
    replace lag`G' = 0 if mi(lag`G')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar = (rel >= 5) if !mi(rel)
replace lagfar = 0 if mi(lagfar)
local RHS lead4 lead3 lead2 leadfar lag0 lag1 lag2 lag3 lag4 lagfar
local PRE lead4 lead3 lead2

foreach y in kades_age kades_female conflict_any {
    local tag = cond("`y'"=="conflict_any", "conf", "`y'")
    if "`y'" == "conflict_any" {
        quietly reghdfe `y' D_treat if !missing(kades_female), ///
            absorb(village_code prov#wave_num) vce(cluster village_code)
    }
    else {
        quietly reghdfe `y' D_treat, absorb(village_code prov#wave_num) ///
            vce(cluster village_code)
    }
    local bw_b_`tag'  = _b[D_treat]
    local bw_se_`tag' = _se[D_treat]
    local bw_p_`tag'  = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    local bw_N_`tag'  = e(N)

    if "`y'" == "conflict_any" {
        quietly reghdfe `y' `RHS' if !missing(kades_female), ///
            absorb(village_code prov#wave_num) vce(cluster village_code)
    }
    else {
        quietly reghdfe `y' `RHS', absorb(village_code prov#wave_num) ///
            vce(cluster village_code)
    }
    quietly test `PRE'
    local bw_pt_`tag' = r(p)
    di as text "  RESULT B `y' = " %9.4f `bw_b_`tag'' " (" %7.4f `bw_se_`tag'' ")  p = " %6.4f `bw_p_`tag'' "  N = " `bw_N_`tag'' "   pretrend (bin ujung) p = " %6.4f `bw_pt_`tag''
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
file open `fh' using "5. output/tables/tab_placebo_admin_nb2005.tex", write replace text
file write `fh' "% tab_placebo_admin_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/77_placebo_admin_table_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{@{}lccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Placebo outcomes} & Same-sample \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-4}" _n
file write `fh' " & Head age (years) & Female head & Communal conflict \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel A: wave fixed effects}} \\" _n
_st `cs_p_kades_age'
local s1 "`r(s)'"
_st `cs_p_kades_female'
local s2 "`r(s)'"
file write `fh' "CS(2021) ATT & " %8.4f (`cs_b_kades_age') "\$^{`s1'}\$ & " %8.4f (`cs_b_kades_female') "\$^{`s2'}\$ & \\" _n
file write `fh' " & (" %6.4f (`cs_se_kades_age') ") & (" %6.4f (`cs_se_kades_female') ") & \\" _n
file write `fh' "\quad pre-trend \$\chi^2\$ \$p\$ & " %5.3f (`cs_pt_kades_age') " & "
if `cs_pt_kades_female' < 0.001 file write `fh' "\$<\$0.001"
else file write `fh' %5.3f (`cs_pt_kades_female')
file write `fh' " & \\" _n
_st `aw_p_kades_age'
local s1 "`r(s)'"
_st `aw_p_kades_female'
local s2 "`r(s)'"
_st `aw_p_conf'
local s3 "`r(s)'"
file write `fh' "TWFE & " %8.4f (`aw_b_kades_age') "\$^{`s1'}\$ & " %8.4f (`aw_b_kades_female') "\$^{`s2'}\$ & " %8.4f (`aw_b_conf') "\$^{`s3'}\$ \\" _n
file write `fh' " & (" %6.4f (`aw_se_kades_age') ") & (" %6.4f (`aw_se_kades_female') ") & (" %6.4f (`aw_se_conf') ") \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel B: province \$\times\$ wave fixed effects}} \\" _n
_st `bw_p_kades_age'
local s1 "`r(s)'"
_st `bw_p_kades_female'
local s2 "`r(s)'"
_st `bw_p_conf'
local s3 "`r(s)'"
file write `fh' "TWFE & " %8.4f (`bw_b_kades_age') "\$^{`s1'}\$ & " %8.4f (`bw_b_kades_female') "\$^{`s2'}\$ & " %8.4f (`bw_b_conf') "\$^{`s3'}\$ \\" _n
file write `fh' " & (" %6.4f (`bw_se_kades_age') ") & (" %6.4f (`bw_se_kades_female') ") & (" %6.4f (`bw_se_conf') ") \\" _n
file write `fh' "\quad pre-trend joint \$p\$ & " %5.3f (`bw_pt_kades_age') " & " %5.3f (`bw_pt_kades_female') " & " %5.3f (`bw_pt_conf') " \\" _n
file write `fh' "Observations & " %9.0fc (`bw_N_kades_age') " & " %9.0fc (`bw_N_kades_female') " & " %9.0fc (`bw_N_conf') " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.92\textwidth}}{\footnotesize Placebos are village-head age and a female-head indicator from the raw PODES apparatus module (six waves; 2011 excluded, coding unverifiable), aggregated to constant 2005-parent boundaries. The third column re-estimates communal conflict on the identical subsample, so effect and placebo are read off the same villages and waves under the same specification. Pre-trend tests bin the endpoints (\$\text{rel} \leq -5\$ and \$\text{rel} \geq +5\$) so that the reference category is \$\text{rel} = -1\$ alone rather than a mixture that includes post-treatment cells. Standard errors are clustered at the village level. \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di _n "  tabel ditulis ke 5. output/tables/tab_placebo_admin_nb2005.tex"
di _n _dup(78) "="
di "77_placebo_admin_table_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
