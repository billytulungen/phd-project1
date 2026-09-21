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
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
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
keep if inlist(year_podes, $CRIMEWAVES)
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

*-------------------------------------------------------------------------------
* DIAGNOSTIK DUKUNGAN KOHORT (ditambahkan 2026-09-10).
*
* Modul kejahatan hanya ada di lima gelombang: ALL SEVEN waves 2005-2024 [comment corrected 2026-09-21; the old five-wave claim was an extraction bug, not a survey fact].
* Gelombang 2011 dan 2014 hilang, jadi indeks `rel` berlubang dan tiap sel
* waktu-peristiwa diisi oleh KUMPULAN KOHORT YANG BERBEDA. Akibatnya selisih
* lag0 dikurangi lead2 bukan lintasan satu kohort, melainkan selisih dua
* koefisien yang diestimasi pada desa yang sebagian besar tidak beririsan.
* Blok ini mengukur irisannya supaya klaim di naskah bisa dibatasi dengan angka,
* bukan dengan kata sifat.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "DUKUNGAN KOHORT PER SEL WAKTU-PERISTIWA"
di _dup(78) "="
di as text "  peta kohort x waktu-peristiwa (desa-gelombang):"
tab g_wave rel if !mi(rel)

* Kutip makro bersarang pernah memicu rc=198 di proyek ini, jadi
* daftar kohort disalin ke satu makro bernama tetap sebelum dicetak.
foreach r in -4 -3 -2 -1 0 1 {
    local nm = cond(`r' < 0, "m" + string(abs(`r')), "p" + string(`r'))
    qui levelsof g_wave if rel == `r', local(KHERE)
    local K`nm' "`KHERE'"
    qui count if rel == `r'
    di as text "  RESULT support_rel`nm' : kohort {`KHERE'}   desa-gelombang = " r(N)
}

* Irisan yang menopang PELEBARAN lag0 - lead2. Kalau irisannya kosong, selisih
* itu SEPENUHNYA lintas-kohort dan tidak ada satu desa pun yang menyumbang
* kedua sel.
local BOTH ""
foreach k of local Km2 {
    local hit : list k in Kp0
    if `hit' local BOTH "`BOTH' `k'"
}
local BOTH = trim("`BOTH'")
di as text "  RESULT cohorts_rel_m2  = `Km2'"
di as text "  RESULT cohorts_rel_p0  = `Kp0'"
di as text "  RESULT cohorts_in_BOTH = `BOTH'"
if "`BOTH'" == "" {
    di as text "  RESULT n_villages_both_cells = 0   (selisih sepenuhnya lintas-kohort)"
}
else {
    tempvar inboth
    gen byte `inboth' = 0
    foreach k of local BOTH {
        qui replace `inboth' = 1 if g_wave == `k'
    }
    qui count if `inboth' == 1 & rel == 0
    local nb = r(N)
    qui count if `inboth' == 1 & rel == -2
    di as text "  RESULT n_villagewaves_both_cells = " `nb' " di rel=0 dan " r(N) " di rel=-2"
    drop `inboth'
}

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
        global NOBS = e(N)
        foreach v in leadfar lead4 lead3 lead2 {
            global B_`y'_`ff'_`v' = _b[`v']
            global S_`y'_`ff'_`v' = _se[`v']
            global PV_`y'_`ff'_`v' = 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
            di as text "    RESULT `y' `tag' `v' = " %8.5f _b[`v'] " (" %7.5f _se[`v'] ")  p=" ///
                %6.4f 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
        }
        * joint test INCLUDING the binned far lead: the honest version, because
        * excluding the endpoint bin is what made an earlier draft read as a pass.
        quietly test leadfar lead4 lead3 lead2
        global PALL_`y'_`ff' = r(p)
        di as text "    RESULT `y' `tag' PRA GABUNGAN (termasuk bin jauh): F=" %7.3f r(F) "  p=" %6.4f r(p)
        quietly test lead4 lead3 lead2
        global P_`y'_`ff' = r(p)
        di as text "    RESULT `y' `tag' PRA GABUNGAN: F=" %7.3f r(F) "  p=" %6.4f r(p)
        foreach v in lag0 lag1 {
            global B_`y'_`ff'_`v' = _b[`v']
            global S_`y'_`ff'_`v' = _se[`v']
            global PV_`y'_`ff'_`v' = 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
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

* Coefficient rows: estimate on one line, standard error in parentheses below.
foreach row in leadfar lead4 lead3 lead2 {
    if "`row'" == "leadfar" file write `fh' "\(t_{\leq -5}\) (binned)"
    if "`row'" == "lead4"   file write `fh' "\(t_{-4}\)"
    if "`row'" == "lead3"   file write `fh' "\(t_{-3}\)"
    if "`row'" == "lead2"   file write `fh' "\(t_{-2}\)"
    foreach y in d_tc d_tw {
        foreach f in wave prov {
            file write `fh' " & " %7.4f (${B_`y'_`f'_`row'})
        }
    }
    file write `fh' " \\" _n
    file write `fh' " "
    foreach y in d_tc d_tw {
        foreach f in wave prov {
            file write `fh' " & (" %6.4f (${S_`y'_`f'_`row'}) ")"
        }
    }
    file write `fh' " \\" _n
}

file write `fh' "\quad joint pre-trend \$p\$, interior leads"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %5.3f (${P_`y'_`f'})
    }
}
file write `fh' " \\" _n
file write `fh' "\quad joint pre-trend \$p\$, incl.\ binned bin"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %5.3f (${PALL_`y'_`f'})
    }
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

foreach row in lag0 lag1 {
    if "`row'" == "lag0" file write `fh' "\(t_{0}\)"
    if "`row'" == "lag1" file write `fh' "\(t_{+1}\)"
    foreach y in d_tc d_tw {
        foreach f in wave prov {
            file write `fh' " & " %7.4f (${B_`y'_`f'_`row'})
        }
    }
    file write `fh' " \\" _n
    file write `fh' " "
    foreach y in d_tc d_tw {
        foreach f in wave prov {
            file write `fh' " & (" %6.4f (${S_`y'_`f'_`row'}) ")"
        }
    }
    file write `fh' " \\" _n
}
file write `fh' "\quad \$p\$ on \$t_{0}\$ (the jump from the \$t_{-1}\$ reference)"
foreach y in d_tc d_tw {
    foreach f in wave prov {
        file write `fh' " & " %5.3f (${PV_`y'_`f'_lag0})
    }
}
file write `fh' " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "Memo: change \$t_{-2}\$ to \$t_{0}\$"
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
file write `fh' "\multicolumn{5}{p{0.9\textwidth}}{\footnotesize Event-study coefficients on the differenced outcome, the object the composition result rests on. The reference period is \$t_{-1}\$, and the endpoints are binned rather than dropped, so the coefficient on \$t_{0}\$ is itself the jump at exposure. We report the joint pre-trend test twice: over the interior leads, and again including the binned far-lead term, because excluding that term is what made an earlier draft of this table read as a clean pass. The memo row gives the change from \$t_{-2}\$, which is the most negative lead, and is therefore an upper bound on the movement at exposure rather than the movement itself. Standard errors, clustered at the village, in parentheses. \$N = \$ " %12.0fc ($NOBS) " village-waves on the crime-module common sample, all seven waves.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di _n "  tabel ditulis"

di _n _dup(78) "="
di "85_composition_placebo_timing_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
