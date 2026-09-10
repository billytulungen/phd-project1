********************************************************************************
* 85_composition_placebo_timing_nb2005.do
*
* Paper sekarang bersandar pada KONTRAS komposisi, dengan alasan bahwa perbedaan
* antardesa masuk ke semua luaran sama besar dan terdiferensiasi keluar. Klaim itu
* harus diuji dengan uji yang sama yang mematahkan margin onset: apakah kontrasnya
* sudah berbeda SEBELUM gempa datang.
*
* Kalau selisih pencurian-dikurangi-komunal antara desa terpapar dan pembanding
* sudah positif di periode pra, klaim inti paper jatuh sama seperti onset. Kalau
* nol di pra dan positif di paparan, klaim itu justru terbukti persis di titik
* tempat level gagal.
*
* Output: 2. log/85_composition_placebo_timing_nb2005.log
*         5. output/tables/tab_comp_placebo_timing_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/85_composition_placebo_timing_nb2005.log", replace text
di _dup(78) "="
di "85_composition_placebo_timing_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

* sampel bersama, konstruksi identik dengan 78
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery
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
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
rename conflict_any   y1
rename crime_theft    y2
rename conflict_warga y5
drop if missing(y1) | missing(y2) | missing(y5)
capture drop prov2
capture drop prov_id
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_id = group(prov2)
gen rel = wave_num - g_wave if g_wave > 0
drop if g_wave == 2

di as text _n "  RESULT desa-gelombang sampel bersama = " _N

*-------------------------------------------------------------------------------
* Luaran terdiferensiasi: pencurian dikurangi konflik komunal, dan pencurian
* dikurangi warga. Kontras inilah yang paper bawa sebagai hasil utama.
*-------------------------------------------------------------------------------
gen double d_tc = y2 - y1
gen double d_tw = y2 - y5

* waktu-peristiwa, dengan bin ujung supaya kategori referensi murni rel = -1
forvalues L = 2/4 {
    gen byte lead`L' = (rel == -`L') if !mi(rel)
    replace lead`L' = 0 if mi(lead`L')
}
forvalues G = 0/3 {
    gen byte lag`G' = (rel == `G') if !mi(rel)
    replace lag`G' = 0 if mi(lag`G')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar = (rel >= 4) if !mi(rel)
replace lagfar = 0 if mi(lagfar)
egen pw = group(prov_id wave_num)

foreach y in d_tc d_tw {
    local nm = cond("`y'"=="d_tc", "pencurian-komunal", "pencurian-warga")
    di _n _dup(78) "-"
    di "LUARAN TERDIFERENSIASI: `nm'"
    di _dup(78) "-"
    foreach fe in "village_code wave_num" "village_code pw" {
        local tag = cond("`fe'"=="village_code wave_num", "waveFE", "provwaveFE")
        quietly reghdfe `y' lead4 lead3 lead2 leadfar lag0 lag1 lag2 lag3 lagfar, ///
            absorb(`fe') vce(cluster village_code)
        di as text "  --- `tag' ---"
        local ff = cond("`tag'"=="waveFE","wave","prov")
        foreach v in lead4 lead3 lead2 {
            global B_`y'_`ff'_`v' = _b[`v']
            di as text "    RESULT `y' `tag' `v' = " %8.5f _b[`v'] " (" %7.5f _se[`v'] ")  p=" ///
                %6.4f 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
        }
        quietly test lead4 lead3 lead2
        global P_`y'_`ff' = r(p)
        di as text "    RESULT `y' `tag' PRA GABUNGAN: F=" %7.3f r(F) "  p=" %6.4f r(p)
        foreach v in lag0 lag1 {
            global B_`y'_`ff'_`v' = _b[`v']
            di as text "    RESULT `y' `tag' `v' = " %8.5f _b[`v'] " (" %7.5f _se[`v'] ")  p=" ///
                %6.4f 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
        }
        quietly lincom lag0 - lead2
        global W_`y'_`ff' = r(estimate)
        global WP_`y'_`ff' = r(p)
        di as text "    RESULT `y' `tag' PELEBARAN lag0-lead2 = " %8.5f r(estimate) ///
            " (" %7.5f r(se) ")  p=" %6.4f r(p)
    }
}

*-------------------------------------------------------------------------------
* TABEL
*-------------------------------------------------------------------------------
tempname fh
file open `fh' using "5. output/tables/tab_comp_placebo_timing_nb2005.tex", write replace text
file write `fh' "% tab_comp_placebo_timing_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/85_composition_placebo_timing_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\setlength{\tabcolsep}{5pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.34\textwidth}cccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Theft \$-\$ communal} & \multicolumn{2}{c}{Theft \$-\$ \emph{warga}} \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}" _n
file write `fh' " & Wave FE & Prov.\$\times\$wave & Wave FE & Prov.\$\times\$wave \\" _n
file write `fh' "\midrule" _n
* loop dibuka: di dalam foreach, escape dolar dikonsumsi saat badan loop dibaca,
* sehingga $t_ diurai sebagai makro global dan labelnya rusak.
file write `fh' "\$t_{-4}\$ & " %7.4f (${B_d_tc_wave_lead4}) " & " %7.4f (${B_d_tc_prov_lead4}) " & " %7.4f (${B_d_tw_wave_lead4}) " & " %7.4f (${B_d_tw_prov_lead4}) " \\" _n
file write `fh' "\$t_{-3}\$ & " %7.4f (${B_d_tc_wave_lead3}) " & " %7.4f (${B_d_tc_prov_lead3}) " & " %7.4f (${B_d_tw_wave_lead3}) " & " %7.4f (${B_d_tw_prov_lead3}) " \\" _n
file write `fh' "\$t_{-2}\$ & " %7.4f (${B_d_tc_wave_lead2}) " & " %7.4f (${B_d_tc_prov_lead2}) " & " %7.4f (${B_d_tw_wave_lead2}) " & " %7.4f (${B_d_tw_prov_lead2}) " \\" _n
file write `fh' "\quad joint pre-trend \$p\$"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %5.3f (${P_`y'_`f'})
    }
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\$t_{0}\$ & " %7.4f (${B_d_tc_wave_lag0}) " & " %7.4f (${B_d_tc_prov_lag0}) " & " %7.4f (${B_d_tw_wave_lag0}) " & " %7.4f (${B_d_tw_prov_lag0}) " \\" _n
file write `fh' "\$t_{+1}\$ & " %7.4f (${B_d_tc_wave_lag1}) " & " %7.4f (${B_d_tc_prov_lag1}) " & " %7.4f (${B_d_tw_wave_lag1}) " & " %7.4f (${B_d_tw_prov_lag1}) " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Change, \$t_{-2}\$ to \$t_{0}\$"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %7.4f (${W_`y'_`f'})
    }
}
file write `fh' " \\" _n
file write `fh' "\quad \$p\$"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %5.3f (${WP_`y'_`f'})
    }
}
file write `fh' " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.9\textwidth}}{\footnotesize Event-study coefficients on the differenced outcome, the object the composition result rests on, with endpoint bins so the reference category is \$t_{-1}\$ alone rather than a mixture that includes post-treatment cells. A pre-exposure divergence would mean shaken and comparison villages were already separating on the contrast before the earthquake, which is the failure the first-time margin exhibits. Village fixed effects throughout; standard errors clustered at the village. \$N = 161{,}646\$ village-waves on the crime-module common sample.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di _n "  tabel ditulis"

di _n _dup(78) "="
di "85_composition_placebo_timing_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
