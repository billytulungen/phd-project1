********************************************************************************
* zz_verify_csdid.do
* Do the CS(2021) anchors still hold on the panel that exists today?
*
* The abstract's headline ("approximately 1.1 percentage points") rests on
* CS(2021), not on TWFE. The TWFE anchors were re-verified today and reproduce to
* seven decimals, but every table main.tex \inputs was built 8-12 August while
* analysis_panel_nb2005.dta was rebuilt 15 August 17:09, so the CS numbers have to
* be re-estimated rather than assumed to have travelled unchanged.
*
* Anchors on trial (2026-08-09 Tier-B run, CLAUDE.md §8):
*   composite  -0.0150***   N=227,045
*   warga      -0.0060*     N=227,045
* An older anchor of -0.0117 also circulates and matches the abstract's 1.1pp
* better than -0.0150 does; this run establishes which value the current panel
* actually produces.
*
* Spec follows the recorded convention: time(wave_num) NOT time(year_podes)
* (csdid mishandles unevenly spaced calendar years), long2 so pretrends/honestdid
* are available, notyet as the comparison group.
*
* Output: 5. output/tables/tab_verify_csdid.csv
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
log using "2. log/zz_verify_csdid.log", replace text

di as text "==== Verifikasi CS(2021) — $S_DATE $S_TIME ===="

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

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

di as text "  desa in_sample: " %9.0fc `=_N/7'
tab g_wave if wave_num == 2

xtset village_code wave_num

tempname pf
postfile `pf' str18 outcome str10 stat double b se n using "3. temp/_vcs.dta", replace

foreach y in conflict_any conflict_warga conflict_desa conflict_gate {
    capture confirm variable `y'
    if _rc continue
    di as text _newline _dup(78) "="
    di as text "OUTCOME = `y'"
    di as text _dup(78) "="

    capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) long2 notyet
    if _rc {
        di as error "  csdid gagal rc=" _rc
        continue
    }
    qui estat simple
    matrix S = r(table)
    local b  = S[1,1]
    local se = S[2,1]
    post `pf' ("`y'") ("simple") (`b') (`se') (e(N))
    di as text "  ATT simple: b=" %10.6f `b' " se=" %9.6f `se' ///
        " p=" %6.4f 2*normal(-abs(`b'/`se')) "  N=" %9.0fc e(N)

    capture qui estat pretrend
    if !_rc {
        di as text "  pretrend joint: chi2=" %8.3f r(chi2) " p=" %6.4f r(p)
        post `pf' ("`y'") ("pretrend") (r(chi2)) (.) (r(p))
    }
}
postclose `pf'

use "3. temp/_vcs.dta", clear
format b se %11.6f
list, noobs
export delimited using "5. output/tables/tab_verify_csdid.csv", replace

di as text _newline "TARGET: komposit -0.0150 / warga -0.0060, N=227.045 keduanya"
di as text "        jangkar lama -0.0117 (cocok dengan klaim 1,1pp di abstrak)"

log close
