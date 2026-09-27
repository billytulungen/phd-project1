********************************************************************************
* 102b_snpk_reversion_0514_nb2005.do   (baru, 2026-09-25)
* Uji reversi dengan sumber independen: SNPK (data kekerasan berbasis berita),
* panel kabupaten (kode 2003) x tahun, 2005-2014, 18 provinsi bercakupan konstan
* (sampel 08_snpk_analysis). Varian 102: versi 1998-2014 hanya menyisakan 39 kab.
* Desain stacked tahunan: tiap tumpukan = kohort tahun paparan pertama g
* (2007-2013, minimal dua tahun pra-paparan) + kabupaten never-/not-yet-treated, jendela g-5..g+3.
* FE kabupaten x tumpukan dan provinsi x tahun x tumpukan (padanan spesifikasi
* preferensi PODES). Luaran d_identitas (ada konflik identitas di tahun itu).
*   (a) event study tahunan tanpa kontrol riwayat
*   (b) efek pasca tanpa riwayat, dengan pola riwayat 2 tahun (t-2..t-1), dan
*       dengan jumlah tahun berkonflik di t-5..t-1
* Output: 2. log/102b_snpk_reversion_0514_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/102b_snpk_reversion_0514_nb2005.log", replace text

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
rename kab2003 parent98
gen prov98 = floor(parent98/100)
* 2026-09-27: batasi ke 18 provinsi bercakupan konstan (08_snpk_build.py COVERAGE_PROVS).
* Sebelumnya kabupaten terpapar di luar cakupan ikut masuk dengan luaran selalu nol.
quietly levelsof parent98 if !inlist(prov98, 11, 12, 18, 31, 32, 35, 36, 52, 53, 61) & !inlist(prov98, 62, 71, 72, 73, 81, 82, 91, 94)
di as text "  RESULT kabupaten di luar cakupan dibuang = " r(r)
keep if inlist(prov98, 11, 12, 18, 31, 32, 35, 36, 52, 53, 61) | inlist(prov98, 62, 71, 72, 73, 81, 82, 91, 94)   // 18 provinsi bercakupan konstan
drop if g_year < 2007 & !missing(g_year)   // kurang dari 2 tahun pra-periode (termasuk always-treated)
quietly levelsof parent98
di as text "  RESULT kabupaten = " r(r)
tab g_year if year == 2005, missing
tempfile base
save `base'

tempfile stacks
local first = 1
forvalues g = 2007/2013 {
    use `base', clear
    quietly count if g_year == `g' & year == 2005
    if r(N) == 0 continue
    keep if g_year == `g' | missing(g_year) | g_year > min(`g' + 3, 2014)
    keep if inrange(year, `g' - 5, `g' + 3)
    gen stack = `g'
    gen byte treat = (g_year == `g')
    gen rel = year - `g'
    gen byte post = treat & rel >= 0
    foreach k in 1 2 {
        gen _t = d_identitas if year == `g' - `k'
        bysort parent98: egen h`k' = max(_t)
        drop _t
    }
    gen _t = d_identitas if inrange(year, `g' - 5, `g' - 1)
    bysort parent98: egen hcount = total(_t)
    drop _t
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
egen sk   = group(stack parent98)
egen spy  = group(stack prov98 year)
egen hpat = group(h1 h2), missing
egen shp  = group(stack hpat year)
egen shc  = group(stack hcount year)
quietly count if treat & rel == 0
di as text "  RESULT kabupaten-kohort terpapar = " r(N) "   N = " _N

* (a) event study tanpa riwayat, referensi t-1
forvalues k = 5(-1)2 {
    gen byte m`k' = treat & rel == -`k'
}
forvalues k = 0/3 {
    gen byte p`k' = treat & rel == `k'
}
quietly reghdfe d_identitas m5 m4 m3 m2 p0 p1 p2 p3, absorb(sk spy) vce(cluster parent98)
foreach v in m5 m4 m3 m2 p0 p1 p2 p3 {
    di as text "  RESULT es `v' = " %8.4f _b[`v'] " (" %6.4f _se[`v'] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[`v']/_se[`v']))
}
quietly test m5 m4 m3 m2
di as text "  RESULT es joint leads p = " %6.4f r(p)

* (b) efek pasca: tanpa riwayat, pola 3 tahun, jumlah tahun berkonflik
quietly summarize d_identitas if treat & rel < 0
di as text "  RESULT pre-exposure mean treated = " %6.4f r(mean)
foreach h in none pat cnt {
    if "`h'" == "none" local ab "sk spy"
    if "`h'" == "pat"  local ab "sk spy shp"
    if "`h'" == "cnt"  local ab "sk spy shc"
    quietly reghdfe d_identitas post, absorb(`ab') vce(cluster parent98)
    di as text "  RESULT post hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  N = " e(N)
    quietly reghdfe n_identitas post, absorb(`ab') vce(cluster parent98)
    di as text "  RESULT count hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post]))
}
log close
