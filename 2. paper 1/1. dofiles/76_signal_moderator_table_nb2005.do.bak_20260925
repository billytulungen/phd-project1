********************************************************************************
* 76_signal_moderator_table_nb2005.do
*
* CELAH YANG DITUTUP. Naskah menyebut uji moderator sinyal seluler sebagai bukti
* mekanisme terkuat dalam paper, tetapi angkanya hanya hidup sebagai prosa dan
* tidak punya tabel di mana pun. Aturan struktur naskah mensyaratkan tiap klaim
* yang dinaikkan statusnya punya buktinya di dalam berkas yang dikirim.
*
* ISI. Panel A memuat uji moderator itu sendiri untuk dua luaran kali dua rezim
* efek tetap. Panel B memuat horserace terhadap tiga input infrastruktur lain,
* supaya pembaca bisa menilai sendiri apakah sinyal hanya memproksikan
* keterpencilan. Rutin ini menggantikan 56 dan 56b sebagai sumber tabel; angkanya
* harus identik dengan kedua log itu.
*
* Moderator ditetapkan pada baseline 2005, sebelum kohort teridentifikasi mana
* pun diperlakukan, sehingga uji ini tidak menuntut pra-tren pada moderatornya.
*
* Output: 2. log/76_signal_moderator_table_nb2005.log
*         5. output/tables/tab_signal_moderator_nb2005.tex
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/76_signal_moderator_table_nb2005.log", replace text
di _dup(78) "="
di "76_signal_moderator_table_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel dibangun persis seperti 56 / 56b supaya angkanya sebanding baris demi baris.
*-------------------------------------------------------------------------------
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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3

* moderator pra-perlakuan: sinyal seluler pada gelombang 2005
gen _s05 = mblphn if wave_num == 2
bysort id_parent_2005: egen sig05 = max(_s05)
drop if missing(sig05)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_id2 = group(prov2)
egen pw = group(prov_id2 wave_num)

quietly summarize sig05 if wave_num == 2
local share05 = r(mean)
local nvill   = r(N)
di as text _n "  RESULT share_signal_2005 = " %6.4f `share05' "   desa = " `nvill'

* moderator infrastruktur pembanding, semua dipatok pada 2005
foreach v in rd_asph police dist_district_cap {
    gen _b`v' = `v' if wave_num == 2
    bysort id_parent_2005: egen b_`v' = max(_b`v')
}
quietly summarize b_dist_district_cap
replace b_dist_district_cap = (b_dist_district_cap - r(mean))/r(sd)
gen byte b_road = (b_rd_asph > 0) if !missing(b_rd_asph)
gen byte b_pol  = (b_police  > 0) if !missing(b_police)

*-------------------------------------------------------------------------------
* PANEL A. Uji moderator, dua luaran kali dua rezim efek tetap.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "PANEL A. UJI MODERATOR"
di _dup(78) "="
local k = 0
foreach y in conflict_any conflict_warga {
    foreach fe in wave_num pw {
        local ++k
        di as text _n "  --- kolom `k': `y', absorb(desa, `fe') ---"
        quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 `fe') ///
            vce(cluster id_parent_2005)
        local A_b0`k'  = _b[D_treat]
        local A_s0`k'  = _se[D_treat]
        local A_p0`k'  = 2*normal(-abs(_b[D_treat]/_se[D_treat]))
        local A_bi`k'  = _b[c.D_treat#c.sig05]
        local A_si`k'  = _se[c.D_treat#c.sig05]
        local A_pi`k'  = 2*normal(-abs(_b[c.D_treat#c.sig05]/_se[c.D_treat#c.sig05]))
        local A_N`k'   = e(N)
        quietly lincom D_treat + c.D_treat#c.sig05
        local A_b1`k'  = r(estimate)
        local A_s1`k'  = r(se)
        local A_p1`k'  = r(p)
        di as text "    RESULT A`k' main   = " %8.4f `A_b0`k'' " (" %6.4f `A_s0`k'' ")  p = " %6.4f `A_p0`k''
        di as text "    RESULT A`k' inter  = " %8.4f `A_bi`k'' " (" %6.4f `A_si`k'' ")  p = " %6.4f `A_pi`k''
        di as text "    RESULT A`k' withsig= " %8.4f `A_b1`k'' " (" %6.4f `A_s1`k'' ")  p = " %6.4f `A_p1`k''
        di as text "    RESULT A`k' N      = " `A_N`k''
    }
}

*-------------------------------------------------------------------------------
* PANEL B. Horserace terhadap infrastruktur, efek tetap provinsi kali gelombang.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "PANEL B. HORSERACE, PROVINSI x GELOMBANG"
di _dup(78) "="
local j = 0
foreach y in conflict_any conflict_warga {
    * kolom sinyal saja
    local ++j
    quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pw) ///
        vce(cluster id_parent_2005)
    local B_bs`j' = _b[c.D_treat#c.sig05]
    local B_ss`j' = _se[c.D_treat#c.sig05]
    local B_ps`j' = 2*normal(-abs(_b[c.D_treat#c.sig05]/_se[c.D_treat#c.sig05]))
    local B_hasr`j' = 0
    local B_N`j'  = e(N)
    di as text _n "    RESULT B`j' signal_only = " %8.4f `B_bs`j'' " (" %6.4f `B_ss`j'' ")  p = " %6.4f `B_ps`j''

    * kolom sinyal plus infrastruktur
    local ++j
    quietly reghdfe `y' c.D_treat##c.sig05 c.D_treat##c.b_road ///
        c.D_treat##c.b_pol c.D_treat##c.b_dist_district_cap, ///
        absorb(id_parent_2005 pw) vce(cluster id_parent_2005)
    local B_bs`j' = _b[c.D_treat#c.sig05]
    local B_ss`j' = _se[c.D_treat#c.sig05]
    local B_ps`j' = 2*normal(-abs(_b[c.D_treat#c.sig05]/_se[c.D_treat#c.sig05]))
    local B_br`j' = _b[c.D_treat#c.b_road]
    local B_sr`j' = _se[c.D_treat#c.b_road]
    local B_pr`j' = 2*normal(-abs(_b[c.D_treat#c.b_road]/_se[c.D_treat#c.b_road]))
    local B_bp`j' = _b[c.D_treat#c.b_pol]
    local B_sp`j' = _se[c.D_treat#c.b_pol]
    local B_pp`j' = 2*normal(-abs(_b[c.D_treat#c.b_pol]/_se[c.D_treat#c.b_pol]))
    local B_bd`j' = _b[c.D_treat#c.b_dist_district_cap]
    local B_sd`j' = _se[c.D_treat#c.b_dist_district_cap]
    local B_pd`j' = 2*normal(-abs(_b[c.D_treat#c.b_dist_district_cap]/_se[c.D_treat#c.b_dist_district_cap]))
    local B_hasr`j' = 1
    local B_N`j'  = e(N)
    di as text "    RESULT B`j' signal_race = " %8.4f `B_bs`j'' " (" %6.4f `B_ss`j'' ")  p = " %6.4f `B_ps`j''
    di as text "    RESULT B`j' road        = " %8.4f `B_br`j'' " (" %6.4f `B_sr`j'' ")  p = " %6.4f `B_pr`j''
    di as text "    RESULT B`j' police      = " %8.4f `B_bp`j'' " (" %6.4f `B_sp`j'' ")  p = " %6.4f `B_pp`j''
    di as text "    RESULT B`j' distance    = " %8.4f `B_bd`j'' " (" %6.4f `B_sd`j'' ")  p = " %6.4f `B_pd`j''
}

*-------------------------------------------------------------------------------
* Tabel LaTeX. Dibangkitkan, tidak pernah diedit tangan.
*-------------------------------------------------------------------------------
capture program drop _stars
program define _stars, rclass
    args p
    local s ""
    if `p' < 0.10 local s "*"
    if `p' < 0.05 local s "**"
    if `p' < 0.01 local s "***"
    return local s "`s'"
end

tempname fh
file open `fh' using "5. output/tables/tab_signal_moderator_nb2005.tex", write replace text
file write `fh' "% tab_signal_moderator_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/76_signal_moderator_table_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Any conflict} & \multicolumn{2}{c}{\textit{Warga} conflict} \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}" _n
file write `fh' " & (1) & (2) & (3) & (4) \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel A. First exposure interacted with 2005 mobile signal}} \\" _n

file write `fh' "First exposure"
forvalues k = 1/4 {
    _stars `A_p0`k''
    file write `fh' " & " %7.4f (`A_b0`k'') "\$^{`r(s)'}\$"
}
file write `fh' " \\" _n
file write `fh' "\quad (villages without 2005 signal)"
forvalues k = 1/4 {
    file write `fh' " & (" %6.4f (`A_s0`k'') ")"
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "First exposure \$\times\$ 2005 signal"
forvalues k = 1/4 {
    _stars `A_pi`k''
    file write `fh' " & " %7.4f (`A_bi`k'') "\$^{`r(s)'}\$"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues k = 1/4 {
    file write `fh' " & (" %6.4f (`A_si`k'') ")"
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "Implied effect, villages with signal"
forvalues k = 1/4 {
    _stars `A_p1`k''
    file write `fh' " & " %7.4f (`A_b1`k'') "\$^{`r(s)'}\$"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues k = 1/4 {
    file write `fh' " & (" %6.4f (`A_s1`k'') ")"
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Village fixed effects & Yes & Yes & Yes & Yes \\" _n
file write `fh' "Wave fixed effects & Yes & \multicolumn{1}{c}{---} & Yes & \multicolumn{1}{c}{---} \\" _n
file write `fh' "Province \$\times\$ wave fixed effects & \multicolumn{1}{c}{---} & Yes & \multicolumn{1}{c}{---} & Yes \\" _n
file write `fh' "Observations"
forvalues k = 1/4 {
    file write `fh' " & " %9.0fc (`A_N`k'')
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "\multicolumn{5}{l}{\textit{Panel B. Horse race against other 2005 infrastructure, province \$\times\$ wave fixed effects}} \\" _n
file write `fh' "First exposure \$\times\$ 2005 signal"
forvalues j = 1/4 {
    _stars `B_ps`j''
    file write `fh' " & " %7.4f (`B_bs`j'') "\$^{`r(s)'}\$"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues j = 1/4 {
    file write `fh' " & (" %6.4f (`B_ss`j'') ")"
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "\quad \$\times\$ paved road"
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 {
        _stars `B_pr`j''
        file write `fh' " & " %7.4f (`B_br`j'') "\$^{`r(s)'}\$"
    }
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 file write `fh' " & (" %6.4f (`B_sr`j'') ")"
    else file write `fh' " & "
}
file write `fh' " \\" _n

file write `fh' "\quad \$\times\$ police post"
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 {
        _stars `B_pp`j''
        file write `fh' " & " %7.4f (`B_bp`j'') "\$^{`r(s)'}\$"
    }
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 file write `fh' " & (" %6.4f (`B_sp`j'') ")"
    else file write `fh' " & "
}
file write `fh' " \\" _n

file write `fh' "\quad \$\times\$ distance to district capital"
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 {
        _stars `B_pd`j''
        file write `fh' " & " %7.4f (`B_bd`j'') "\$^{`r(s)'}\$"
    }
    else file write `fh' " & \multicolumn{1}{c}{---}"
}
file write `fh' " \\" _n
file write `fh' " "
forvalues j = 1/4 {
    if `B_hasr`j'' == 1 file write `fh' " & (" %6.4f (`B_sd`j'') ")"
    else file write `fh' " & "
}
file write `fh' " \\" _n
file write `fh' "Observations"
forvalues j = 1/4 {
    file write `fh' " & " %9.0fc (`B_N`j'')
}
file write `fh' " \\" _n
file write `fh' "\bottomrule" _n

local sharepct = 100*`share05'
file write `fh' "\multicolumn{5}{p{0.93\textwidth}}{\footnotesize The moderator is an indicator for mobile-phone signal recorded in the 2005 PODES wave, fixed before any identified cohort is treated and held by " %4.1f (`sharepct') " percent of villages. Because it is pre-determined, the test does not require a parallel trend in the moderator itself. All columns absorb village fixed effects and cluster standard errors at the village. Panel A reports the effect of first exposure among villages without 2005 signal, its interaction with signal, and the implied effect among villages with signal. Panel B re-estimates the province-by-wave columns adding interactions of first exposure with three other 2005 inputs: an indicator for a paved road, an indicator for a village police post, and distance to the district capital standardised to mean zero and unit standard deviation. The signal indicator itself is absorbed by the village fixed effects. Panel B has fewer observations because some villages lack a 2005 value for one of the three added inputs. \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di _n "  tabel ditulis ke 5. output/tables/tab_signal_moderator_nb2005.tex"
di _n _dup(78) "="
di "76_signal_moderator_table_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
