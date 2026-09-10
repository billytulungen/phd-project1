********************************************************************************
* 14_spatial_randomization_nb2005.do
* SPATIAL randomization inference (referee: cohort-permutation RI destroys the
* spatial structure of earthquakes). Each of 500 placebo draws relocates every
* earthquake footprint to a random archipelago location (nearest-n villages,
* preserving count + compactness + onset timing; built by
* gis/11_build_spatial_randomization.py). We re-estimate the absorbing DiD under
* each placebo geography and compare the actual estimate to the placebo null.
* Reported statistic: one-sided randomization-inference p = (k+1)/(B+1), where k
* counts placebo draws at least as negative as the actual estimate. The (k+1)/(B+1)
* form is the standard RI p-value; a naive k/B can report exactly zero, which no
* finite number of draws can license.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, firstexp_windowed_nb2005.dta,
*         3. temp/spatial_placebo_assignments.csv (built by
*         gis/11_build_spatial_randomization.py, B=500, seed 42)
* Output: 2. log/14_spatial_randomization_nb2005.log, 3. temp/spatial_placebo_coefs.dta,
*         5. output/tables/tab_spatial_placebo_nb2005.tex + .csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/14_spatial_randomization_nb2005.log", replace text

di as text "==== Spatial randomization inference — $S_DATE $S_TIME ===="

* placebo assignments -> dta (sorted by draw), with per-draw row index for fast
* partial reads (use ... in range). All draws in the file are used.
import delimited "3. temp/spatial_placebo_assignments.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
sort draw
gen long _obs = _n
tempfile placebo
save `placebo'
quietly summ draw
local B = r(max)
* start/end obs per draw
preserve
    collapse (min) startobs=_obs (max) endobs=_obs, by(draw)
    mkmat draw startobs endobs, matrix(DIDX)
restore
di as text "  placebo draws B = `B'"

* base panel (in-sample)
use "4. cleandata/podes_mmi_native_b2005.dta", clear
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
rename g_wave real_g
keep id_parent_2003 village_code wave_num conflict_any real_g
tempfile base
save `base'

* ---- ACTUAL estimate: absorbing D_treat on the full sample (headline spec) ----
use `base', clear
gen byte D_treat = (wave_num >= real_g) & !missing(real_g) & real_g >= 2
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local actual    = _b[D_treat]
local actual_se = _se[D_treat]          // village-clustered SE; benchmarked against the spatial null sd below
local actual_n  = e(N)
di as text "  ACTUAL absorbing D_treat = " %8.4f `actual' "  clustered SE=" %8.4f `actual_se' "  N=" `actual_n'

* ---- PLACEBO loop ----
* [2026-09-11] Posting langsung ke jalur bersama TIDAK aman. `postfile , replace`
* memotong berkas pada saat DIBUKA, tetapi barisnya baru dikomit pada
* `postclose`. Pada 10 September dua sesi master berjalan bersamaan (instance
* St71598 dan St71673); postclose sesi kedua mendarat di atas 500 baris yang
* sudah dikomit sesi pertama, dan berkasnya berakhir 1.000 baris dengan tiap
* draw muncul dua kali. Sekarang posting masuk ke tempfile per-sesi, divalidasi,
* baru disimpan ke jalur bersama sebagai satu operasi.
tempname PC
tempfile coefs
postfile `PC' int draw double b_placebo using `coefs'
forvalues b = 1/`B' {
    local s = DIDX[`b', 2]
    local e = DIDX[`b', 3]
    use id_parent_2003 g_wave_placebo in `s'/`e' using `placebo', clear
    rename g_wave_placebo gp
    tempfile pb
    quietly save `pb'
    use `base', clear
    keep if missing(real_g)          // NEVER-treated only: no real effect can contaminate the null
    quietly merge m:1 id_parent_2003 using `pb', keep(master match) nogenerate
    gen byte Dp = (wave_num >= gp) & !missing(gp)
    quietly reghdfe conflict_any Dp, absorb(village_code wave_num) vce(cluster village_code)
    post `PC' (`b') (_b[Dp])
    if mod(`b',50)==0 di as text "  placebo draw `b'/`B' done"
}
postclose `PC'

* ---- spatial p-value ----
use `coefs', clear
count
local Bdone = r(N)
* Asersi lama membandingkan r(max) dengan r(N) berkas yang sama, jadi ia lolos
* untuk 500 baris berisi draw 1-498 plus 500 dua kali. Sekarang jumlah baris
* diadu ke B yang diukur dari berkas penugasan, dan draw wajib kunci unik.
assert `Bdone' == `B'
isid draw
quietly summ draw
assert r(min) == 1 & r(max) == `B'
* Hanya himpunan yang sudah lolos validasi yang menyentuh jalur bersama.
save "3. temp/spatial_placebo_coefs.dta", replace
quietly summ b_placebo
local pmean = r(mean)
local psd   = r(sd)
local pmin  = r(min)

* One-sided (REPORTED): the estimate is negative, so ask how many placebo
* geographies are at least as negative as the actual estimate.
count if b_placebo <= `actual'
local k_one = r(N)
local p_one = (`k_one' + 1)/(`Bdone' + 1)

* Recentered two-sided (REPORTED as the sensitivity to the right-shifted null):
* the placebo pool is mildly right-shifted, so ask whether the actual deviation
* from the null's OWN mean exceeds the placebo deviations from that same mean.
* This is the direct answer to "does the shift drive the result?".
local dev_actual = abs(`actual' - `pmean')
count if abs(b_placebo - `pmean') >= `dev_actual'
local k_rc = r(N)
local p_rc = (`k_rc' + 1)/(`Bdone' + 1)

* Two-sided on raw |b| (DIAGNOSTIC only, not reported): ignores the shift, so it
* is neither the one-sided test nor the recentered one. Kept for transparency.
count if abs(b_placebo) >= abs(`actual')
local k_two = r(N)
local p_two = (`k_two' + 1)/(`Bdone' + 1)

local sdratio = `psd'/`actual_se'

di as text ""
di as text "==================== SPATIAL RANDOMIZATION RESULT ===================="
di as text "  placebo draws B        = `Bdone'"
di as text "  actual estimate        = " %8.4f `actual'
di as text "  actual clustered SE    = " %8.4f `actual_se'
di as text "  placebo mean           = " %8.4f `pmean'
di as text "  placebo sd             = " %8.4f `psd'
di as text "  placebo min            = " %8.4f `pmin'
di as text "  sd / clustered SE      = " %6.2f `sdratio'
di as text "  ---- REPORTED: one-sided ----"
di as text "  k (placebo <= actual)  = `k_one'"
di as text "  RESULT p_one=(k+1)/(B+1) = " %8.5f `p_one'
di as text "  ---- REPORTED: recentered two-sided (sensitivity to right-shift) ----"
di as text "  actual deviation from null mean = " %8.4f `dev_actual'
di as text "  k (|placebo-mean| >= |actual-mean|) = `k_rc'"
di as text "  RESULT p_recentered=(k+1)/(B+1) = " %8.5f `p_rc'
di as text "  ---- diagnostic only: two-sided on raw |b| ----"
di as text "  k (|placebo| >= |actual|) = `k_two'"
di as text "  p_two=(k+1)/(B+1)         = " %8.5f `p_two'

* ---- audit trail: paper numbers must have a file, not a console ----
file open PT using "5. output/tables/tab_spatial_placebo_nb2005.tex", write replace
* [2026-07-30] SAPUAN: setiap `$' tak-ter-escape di dalam file write dibaca
* Stata sebagai MAKRO GLOBAL dan dikembangkan menjadi kosong, sehingga .tex
* memuat `($)' dan LaTeX gagal "Missing $ inserted". Perbaikan 29 Jul hanya
* menyentuh $B$; $k$ dan $p=(k+1)/(B+1)$ terlewat. Semua di-escape sekarang.
file write PT "% Generated by 14_spatial_randomization_nb2005.do -- do not edit by hand." _n
file write PT "\begin{tabular}{lr}" _n "\toprule" _n
* [2026-07-29] `$B$` -> Stata mengembangkan $B sebagai MAKRO GLOBAL (kosong),
* sehingga .tex memuat "($)" dan LaTeX gagal "Missing $ inserted".
* Escape dengan \$ agar Stata menulisnya harfiah.
file write PT "Placebo draws (\$B\$) & `Bdone' \\" _n
file write PT "Actual estimate & " %8.4f (`actual') " \\" _n
file write PT "Clustered SE (village) & " %8.4f (`actual_se') " \\" _n
file write PT "\midrule" _n
file write PT "Placebo mean & " %8.4f (`pmean') " \\" _n
file write PT "Placebo sd & " %8.4f (`psd') " \\" _n
file write PT "Placebo minimum & " %8.4f (`pmin') " \\" _n
file write PT "Placebo sd / clustered SE & " %6.2f (`sdratio') " \\" _n
file write PT "\midrule" _n
file write PT "Draws at least as negative (\$k\$) & `k_one' \\" _n
file write PT "One-sided \$p=(k+1)/(B+1)\$ & " %8.4f (`p_one') " \\" _n
file write PT "\midrule" _n
file write PT "Recentered: draws deviating at least as far (\$k\$) & `k_rc' \\" _n
file write PT "Recentered two-sided \$p=(k+1)/(B+1)\$ & " %8.4f (`p_rc') " \\" _n
file write PT "\bottomrule" _n "\end{tabular}" _n
file close PT

file open PC2 using "5. output/tables/tab_spatial_placebo_nb2005.csv", write replace
file write PC2 "statistic,value" _n
file write PC2 "B,`Bdone'" _n
file write PC2 "actual," %9.6f (`actual') _n
file write PC2 "actual_se," %9.6f (`actual_se') _n
file write PC2 "actual_n,`actual_n'" _n
file write PC2 "placebo_mean," %9.6f (`pmean') _n
file write PC2 "placebo_sd," %9.6f (`psd') _n
file write PC2 "placebo_min," %9.6f (`pmin') _n
file write PC2 "sd_over_clustered_se," %9.6f (`sdratio') _n
file write PC2 "k_one,`k_one'" _n
file write PC2 "p_one," %9.6f (`p_one') _n
file write PC2 "dev_actual_from_null_mean," %9.6f (`dev_actual') _n
file write PC2 "k_recentered,`k_rc'" _n
file write PC2 "p_recentered," %9.6f (`p_rc') _n
file write PC2 "k_two_raw,`k_two'" _n
file write PC2 "p_two_raw," %9.6f (`p_two') _n
file close PC2
di as text "  wrote 5. output/tables/tab_spatial_placebo_nb2005.{tex,csv}"

di as text "14_spatial_randomization_nb2005.do DONE $S_DATE $S_TIME"
log close
