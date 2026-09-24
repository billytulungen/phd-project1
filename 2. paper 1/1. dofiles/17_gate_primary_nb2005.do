********************************************************************************
* 17_gate_primary_nb2005.do
* -> 5. output/tables/tab_gate_primary_nb2005.tex
*
* WHY (2026-09-21). The paper describes its outcome as "whether any intergroup
* conflict or mass brawl occurred", which is the bare survey gate
* (r1202a/r1201a/r1301a, identical wording 2005-2024). The estimation, however,
* has run on `conflict_any` = max(intergroup, warga, desa, suku), the COMMUNAL
* SUBTYPE UNION. Those coincide in 2005, because that wave's intergroup item IS
* the bare gate, and diverge afterwards: the wedge widens from 0 percent in 2005
* to 33.7 percent in 2024. `conflict_any` therefore carries a definitional trend
* that wave effects absorb in level but not in interaction with treatment.
*
* `conflict_gate` is the definition-stable measure and is what the design
* intends. This file estimates the core results on it, alongside `conflict_any`
* and the `warga` subtype, so the three can be read together.
*
* The decisive fact it establishes: the gate barely attenuates under
* province-by-wave effects (-6 percent) where `conflict_any` loses a third.
*
* Input : 4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/firstexp_windowed_p2005.dta
* Output: 5. output/tables/tab_gate_primary_nb2005.tex, 2. log/17_gate_primary_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/17_gate_primary_nb2005.log", replace text
di as text "==== 17_gate_primary  $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
foreach v in conflict_gate conflict_any conflict_warga {
    capture confirm variable `v'
    if _rc {
        di as error "  MISSING VARIABLE: `v'"
        exit 111
    }
}
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2

capture drop prov4
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen _pid = group(prov4)
egen provwave = group(_pid wave_num)

*-------------------------------------------------------------------------------
* A. the definitional wedge, wave by wave
*-------------------------------------------------------------------------------
di as result _n "==== A. gate vs composite, by wave ===="
levelsof year_podes, local(WV)
foreach w of local WV {
    quietly summarize conflict_gate if year_podes == `w'
    local mg = r(mean)
    quietly summarize conflict_any if year_podes == `w'
    local ma = r(mean)
    local wd = cond(`mg' > 0, 100*(`mg' - `ma')/`mg', .)
    di as text "  RESULT wedge `w' gate=" %7.4f `mg' "  any=" %7.4f `ma' "  wedge=" %6.1f `wd' " persen"
    global GATE`w' = `mg'
    global ANY`w'  = `ma'
    global WEDGE`w' = `wd'
}

*-------------------------------------------------------------------------------
* B. level, absorbing first exposure
*-------------------------------------------------------------------------------
di as result _n "==== B. level ===="
local k = 0
foreach y in conflict_gate conflict_any conflict_warga {
    local ++k
    di as result _n "---- `y' ----"
    quietly summarize `y' if D_treat == 0 & g_wave >= 3
    global PRE`k' = r(mean)
    di as text "  RESULT `y' pre-exposure mean (ever-treated, untreated rows) = " %7.4f r(mean)

    * [2026-09-23] `if g_wave != 2` DITAMBAHKAN. Panel A sebelumnya diestimasi
    * pada 303.457 desa-gelombang, yaitu SELURUH panel termasuk kohort 2005 yang
    * selalu-terpapar, padahal Persamaan (1) naskah menyatakan `g_v != 2005`,
    * Panel B di berkas ini sudah membuangnya (`drop if g_wave == 2`), batas
    * HonestDiD juga membuangnya (N=232.778), dan catatan 2026-08-16 menetapkan
    * buang-kohort-2005 sebagai spesifikasi utama final. Dugaan bahwa kohort itu
    * tidak berpengaruh karena D_treat-nya tanpa variasi dalam-desa TERNYATA
    * SALAH: mereka tetap masuk estimasi FE provinsi x gelombang, dan
    * membuangnya menggeser gate -0,01553 -> -0,01726 (diverifikasi di
    * 2. log/zz_chk_always_sample.log). g_wave == 0 = tak pernah terpapar dan
    * TETAP DIPAKAI sebagai kontrol; yang dibuang hanya g_wave == 2.
    quietly reghdfe `y' D_treat if g_wave != 2, absorb(village_code wave_num) vce(cluster village_code)
    global BW`k' = _b[D_treat]
    global SW`k' = _se[D_treat]
    global PW`k' = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    global NW`k' = e(N)
    di as text "  RESULT `y' waveFE  b=" %9.5f _b[D_treat] "  se=" %8.5f _se[D_treat] ///
        "  p=" %6.4f ${PW`k'} "  N=" %9.0f e(N)

    quietly reghdfe `y' D_treat if g_wave != 2, absorb(village_code provwave) vce(cluster village_code)
    global BP`k' = _b[D_treat]
    global SP`k' = _se[D_treat]
    global PP`k' = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
    di as text "  RESULT `y' provwave b=" %9.5f _b[D_treat] "  se=" %8.5f _se[D_treat] ///
        "  p=" %6.4f ${PP`k'}
    global ATT`k' = 100*(${BP`k'})/(${PRE`k'})
    global RET`k' = 100*(${BP`k'})/(${BW`k'})
    di as text "  RESULT `y' effect as pct of pre-exposure mean = " %6.1f ${ATT`k'}
    di as text "  RESULT `y' share of wave-FE estimate retained = " %6.1f ${RET`k'} " persen"
}

*-------------------------------------------------------------------------------
* C. event study on the gate, endpoints binned, reference t-1
*-------------------------------------------------------------------------------
di as result _n "==== C. event study, gate, endpoints binned ===="
gen int rel = wave_num - g_wave if g_wave > 0
replace rel = -99 if g_wave == 0
preserve
drop if g_wave == 2
gen byte leadfar = (rel <= -5 & rel != -99)
gen byte lead4   = (rel == -4)
gen byte lead3   = (rel == -3)
gen byte lead2   = (rel == -2)
gen byte lag0    = (rel ==  0)
gen byte lag1    = (rel ==  1)
gen byte lag2    = (rel ==  2)
gen byte lag3    = (rel ==  3)
gen byte lagfar  = (rel >=  4 & rel != -99)

foreach fe in wave provwave {
    di as result _n "---- gate, village + `fe' FE ----"
    if "`fe'" == "wave" {
        quietly reghdfe conflict_gate leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lagfar, ///
            absorb(village_code wave_num) vce(cluster village_code)
    }
    else {
        quietly reghdfe conflict_gate leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lagfar, ///
            absorb(village_code provwave) vce(cluster village_code)
    }
    foreach v in leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lagfar {
        global ES_`fe'_`v'   = _b[`v']
        global ESS_`fe'_`v'  = _se[`v']
        di as text "  RESULT gate `fe' `v' = " %9.5f _b[`v'] " (" %8.5f _se[`v'] ")  p=" ///
            %6.4f 2*ttail(e(df_r), abs(_b[`v']/_se[`v']))
    }
    quietly test lead4 lead3 lead2
    global ESPI_`fe' = r(p)
    di as result "  RESULT gate `fe' joint interior leads: F=" %8.3f r(F) "  p=" %6.4f r(p)
    quietly test leadfar lead4 lead3 lead2
    global ESPA_`fe' = r(p)
    di as result "  RESULT gate `fe' joint all leads incl bin: F=" %8.3f r(F) "  p=" %6.4f r(p)
}
restore

*-------------------------------------------------------------------------------
* C2. composition with the gate as the communal outcome
*    (the composition tables elsewhere use conflict_any; this checks the contrast
*     is not an artefact of which communal measure is used)
*-------------------------------------------------------------------------------
di as result _n "==== C2. composition, gate as communal outcome ===="
preserve
    import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
    tempfile crimec
    save `crimec'
restore
preserve
    merge 1:1 id_parent_2005 year_podes using `crimec', keep(master match) nogenerate
    drop if missing(conflict_gate) | missing(crime_theft) | missing(crime_robbery) ///
          | missing(crime_assault) | missing(conflict_warga)
    di as text "  common-sample N = " _N
    rename conflict_gate y1
    rename crime_theft   y2
    rename crime_robbery y3
    rename crime_assault y4
    keep id_parent_2005 village_code wave_num D_treat provwave y1 y2 y3 y4
    reshape long y, i(village_code wave_num) j(outcome)
    egen ovill     = group(outcome village_code)
    egen owave     = group(outcome wave_num)
    egen oprovwave = group(outcome provwave)
    foreach fe in owave oprovwave {
        local tag = cond("`fe'"=="owave","wave","provwave")
        di as result _n "---- gate composition, `tag' ----"
        quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill `fe') ///
            vce(cluster village_code) noconstant
        forvalues j = 1/4 {
            global CB_`tag'_`j' = _b[`j'.outcome#c.D_treat]
            global CS_`tag'_`j' = _se[`j'.outcome#c.D_treat]
        }
        quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
        global CP_`tag' = r(p)
        di as result "  RESULT gate-composition `tag' theft=gate F=" %8.3f r(F) "  p=" %6.4f r(p)
        di as text "     gate  b=" %9.5f ${CB_`tag'_1} " (" %8.5f ${CS_`tag'_1} ")"
        di as text "     theft b=" %9.5f ${CB_`tag'_2} " (" %8.5f ${CS_`tag'_2} ")"
    }
restore

*-------------------------------------------------------------------------------
* D. table
*-------------------------------------------------------------------------------
tempname fh
file open `fh' using "5. output/tables/tab_gate_primary_nb2005.tex", write replace text
file write `fh' "% tab_gate_primary_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/17_gate_primary_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Mass-brawl gate & Subtype composite & \emph{Warga} subtype \\" _n
file write `fh' " & (definition-stable) & (\texttt{conflict\_any}) & \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{4}{l}{\textit{Panel A. Effect of first exposure at MMI \(\geq\) VI}} \\" _n
file write `fh' "Village \(+\) wave FE"
forvalues k = 1/3 {
    file write `fh' " & " %8.4f (${BW`k'})
}
file write `fh' " \\" _n
file write `fh' " "
forvalues k = 1/3 {
    file write `fh' " & (" %6.4f (${SW`k'}) ")"
}
file write `fh' " \\" _n
file write `fh' "Village \(+\) province \(\times\) wave FE"
forvalues k = 1/3 {
    file write `fh' " & " %8.4f (${BP`k'})
}
file write `fh' " \\" _n
file write `fh' " "
forvalues k = 1/3 {
    file write `fh' " & (" %6.4f (${SP`k'}) ")"
}
file write `fh' " \\" _n
file write `fh' "\quad \(p\)"
forvalues k = 1/3 {
    file write `fh' " & " %6.4f (${PP`k'})
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Pre-exposure mean"
forvalues k = 1/3 {
    file write `fh' " & " %6.4f (${PRE`k'})
}
file write `fh' " \\" _n
file write `fh' "Effect as \% of that mean"
forvalues k = 1/3 {
    file write `fh' " & " %6.1f (${ATT`k'})
}
file write `fh' " \\" _n
file write `fh' "\% of wave-FE estimate retained"
forvalues k = 1/3 {
    file write `fh' " & " %6.1f (${RET`k'})
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n
* [2026-09-22] Panel B mewarisi header kolom Panel A ("Mass-brawl gate |
* Subtype composite | Warga"), padahal kolomnya BUKAN itu: keduanya gate, yang
* berbeda struktur fixed effects-nya (ES_wave_* vs ES_provwave_*). Pembaca tabel
* membaca enam koefisien di bawah label yang salah. Ditambahkan baris sub-header
* yang menimpa warisan itu untuk Panel B saja.
file write `fh' "\multicolumn{4}{l}{\textit{Panel B. Gate in event time, endpoints binned, reference \(t_{-1}\)}} \\" _n
file write `fh' " & \textit{Village} \(+\) \textit{wave FE} & \textit{Village} \(+\) \textit{prov.} \(\times\) \textit{wave FE} & \\" _n
file write `fh' "\cmidrule(lr){2-2}\cmidrule(lr){3-3}" _n
foreach v in leadfar lead4 lead3 lead2 lag0 lag1 {
    if "`v'" == "leadfar" file write `fh' "\quad \(t_{\leq -5}\) (binned)"
    if "`v'" == "lead4"   file write `fh' "\quad \(t_{-4}\)"
    if "`v'" == "lead3"   file write `fh' "\quad \(t_{-3}\)"
    if "`v'" == "lead2"   file write `fh' "\quad \(t_{-2}\)"
    if "`v'" == "lag0"    file write `fh' "\quad \(t_{0}\)"
    if "`v'" == "lag1"    file write `fh' "\quad \(t_{+1}\)"
    file write `fh' " & " %8.4f (${ES_wave_`v'}) " & " %8.4f (${ES_provwave_`v'}) " & \\" _n
    file write `fh' "  & (" %6.4f (${ESS_wave_`v'}) ") & (" %6.4f (${ESS_provwave_`v'}) ") & \\" _n
}
file write `fh' "\quad joint \(p\), interior leads & " %6.3f (${ESPI_wave}) " & " %6.3f (${ESPI_provwave}) " & \\" _n
file write `fh' "\quad joint \(p\), incl.\ binned & " %6.3f (${ESPA_wave}) " & " %6.3f (${ESPA_provwave}) " & \\" _n
file write `fh' "\midrule" _n
file write `fh' "Observations & " %12.0fc (${NW1}) " & " %12.0fc (${NW2}) " & " %12.0fc (${NW3}) " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.92\textwidth}}{\footnotesize The mass-brawl gate is the survey's own yes/no item on whether any mass brawl occurred in the village in the past twelve months, asked in identical terms in every wave from 2005 to 2024. The subtype composite is the union of the named communal subtypes, which coincides with the gate in 2005 and is progressively narrower thereafter, so it carries a definitional trend that wave effects absorb in level but not in interaction with treatment. Panel A reports the absorbing first-exposure effect under the two fixed-effect structures the paper compares; the row labelled \% of wave-FE estimate retained is the ratio of the province-by-wave coefficient to the wave-FE coefficient, and is the quantity of interest for how much of each estimate is between-province rather than within. Panel B reports the gate in event time on the same sample with the always-treated cohort dropped, endpoints binned rather than discarded, at or before \(t_{-5}\) and at or after \(t_{+4}\), so that the reference period is \(t_{-1}\) alone. Standard errors clustered at the village.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

* [2026-09-22] Sinkronkan ke 6. paper/tables/ di sini, supaya tabel naskah tak
* bisa lagi tertinggal di belakang produsernya.
copy "5. output/tables/tab_gate_primary_nb2005.tex" ///
     "6. paper/tables/tab_gate_primary_nb2005.tex", replace
di as result "  disalin ke 6. paper/tables/tab_gate_primary_nb2005.tex"
di as text _n "  tabel ditulis: 5. output/tables/tab_gate_primary_nb2005.tex"
di as text "17_gate_primary_nb2005.do DONE $S_DATE $S_TIME"
log close
