*===============================================================================
* 57_timing_artifact_nb2005.do
* Kontribusi kedua: artefak penentuan waktu pada panel survei berjarak tak sama.
* Membandingkan lag terdistribusi dengan (a) lag TAHUN KALENDER dan (b) jendela
* paparan yang DISELARASKAN ke bulan pencacahan Mei, pada SAMPEL YANG SAMA.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/57_timing_artifact_nb2005.log", replace text

di _dup(70) "="
di "57_timing_artifact_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1

* ── jendela paparan selaras-survei (Mei ke Mei) ────────────────────────────────
preserve
    import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
    rename id_parent_2003 id_parent_2005
    keep id_parent_2005 year_podes d6_w1 d6_w2 d6_w3
    duplicates drop id_parent_2005 year_podes, force
    tempfile W
    save `W'
restore
merge 1:1 id_parent_2005 year_podes using `W', keep(master match) nogen

* ── sampel bersama: kedua penentuan waktu harus terdefinisi ───────────────────
gen byte common = !mi(L1_D_mmi6, L2_D_mmi6, L3_D_mmi6, d6_w1, d6_w2, d6_w3, conflict_any, conflict_warga)
count if common == 1
di as text "  sampel bersama N = " r(N)

tempname M
postfile `M' str14 outcome str10 timing str6 term double(b se p) long n ///
    using "3. temp/timing_artifact_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    * (a) lag tahun kalender  ── penentuan waktu yang salah selaras
    reghdfe `y' L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 if common == 1, ///
        absorb(village_code year_podes) vce(cluster village_code)
    local N = e(N)
    foreach k in 1 2 3 {
        local b = _b[L`k'_D_mmi6]
        local s = _se[L`k'_D_mmi6]
        local p = 2*normal(-abs(`b'/`s'))
        post `M' ("`y'") ("calendar") ("lag`k'") (`b') (`s') (`p') (`N')
        di as text "  RESULT `y' calendar lag`k': b=" %9.5f `b' " se=" %8.5f `s' " p=" %6.4f `p' " N=`N'"
    }

    * (b) jendela selaras survei  ── penentuan waktu yang benar
    reghdfe `y' d6_w1 d6_w2 d6_w3 if common == 1, ///
        absorb(village_code year_podes) vce(cluster village_code)
    local N = e(N)
    foreach k in 1 2 3 {
        local b = _b[d6_w`k']
        local s = _se[d6_w`k']
        local p = 2*normal(-abs(`b'/`s'))
        post `M' ("`y'") ("aligned") ("lag`k'") (`b') (`s') (`p') (`N')
        di as text "  RESULT `y' aligned  lag`k': b=" %9.5f `b' " se=" %8.5f `s' " p=" %6.4f `p' " N=`N'"
    }
}
postclose `M'

di _dup(70) "="
di "57_timing_artifact_nb2005.do  DONE  $S_DATE $S_TIME"
log close
