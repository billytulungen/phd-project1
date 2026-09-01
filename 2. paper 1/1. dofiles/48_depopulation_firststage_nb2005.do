********************************************************************************
* 48_depopulation_firststage_nb2005.do
*
* PERTANYAAN. Paper menyatakan perpindahan penduduk sebagai ancaman yang "cannot
* test", dengan alasan PODES mencatat populasi hanya sampai 2011 sementara
* gelombang 2014 ke atas memikul sebagian besar variasi identifikasi. Alasan itu
* benar untuk kohort belakangan, TETAPI kohort 2008 dan 2011 punya gelombang
* pasca-paparan di dalam jendela yang populasinya masih tercatat. First stage
* parsial karena itu MUNGKIN dijalankan, dan mengubah "tidak bisa diuji" menjadi
* "sudah diuji di tempat yang memungkinkan".
*
* DESAIN. Outcome: log populasi dan log jumlah rumah tangga. Sampel dibatasi ke
* gelombang yang mencatat keduanya. Estimasi pada kohort yang punya minimal satu
* gelombang pasca-paparan di dalam jendela itu.
*
* Output: 2. log/48_depopulation_firststage_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/48_depopulation_firststage_nb2005.log", replace text
di _dup(78) "="
di "48_depopulation_firststage  START  $S_DATE $S_TIME"
di _dup(78) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2

di _n "==== ketersediaan populasi per gelombang ===="
table year_podes, statistic(count pop) statistic(count n_hh) nformat(%9.0fc)

di _n "==== gelombang mana yang punya populasi ===="
quietly levelsof year_podes if !missing(pop), local(YRS)
di as text "  tahun dengan pop: `YRS'"

* Batasi ke gelombang yang mencatat populasi.
keep if !missing(pop) & !missing(n_hh) & pop > 0 & n_hh > 0
gen double lpop = ln(pop)
gen double lhh  = ln(n_hh)
di as text "  village-waves dengan populasi tercatat = " _N

di _n "==== kohort yang bisa diidentifikasi di jendela ini ===="
preserve
    bysort id_parent_2003: egen byte anypost = max(D_treat)
    bysort id_parent_2003: keep if _n == 1
    tab g_wave anypost, missing
restore

di _n "==== FIRST STAGE: apakah paparan mengurangi populasi? ===="
foreach y in lpop lhh {
    quietly reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local b  = _b[D_treat]
    local se = _se[D_treat]
    local p  = 2*ttail(e(df_r), abs(`b'/`se'))
    di as text "  `y': b = " %8.4f `b' " (" %6.4f `se' ")  p = " %6.4f `p' ///
        "  N = " %9.0fc e(N) "   setara " %6.2f 100*(exp(`b')-1) " persen"
    * batas atas selang keyakinan, untuk pernyataan ekuivalensi
    di as text "        95% CI [" %7.4f `b'-1.96*`se' ", " %7.4f `b'+1.96*`se' "]" ///
        "  yaitu [" %6.2f 100*(exp(`b'-1.96*`se')-1) ", " %6.2f 100*(exp(`b'+1.96*`se')-1) "] persen"
}

di _n "==== kontrol: konflik komunal pada sampel terbatas yang sama ===="
quietly reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  conflict_any: b = " %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")  N = " %9.0fc e(N)

di _n _dup(78) "="
di "48_depopulation_firststage  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
