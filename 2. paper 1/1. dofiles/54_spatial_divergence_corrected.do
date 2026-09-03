version 19
clear all
set more off
capture log close
local scr "/private/tmp/claude-501/-Users-billytulungen/63fd8db8-ff9d-484e-b877-8a6c8b714897/scratchpad"
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/54_spatial_divergence_corrected.log", replace text

* divergensi aktual, presisi penuh
use "`scr'/diag_base.dta", clear
quietly reghdfe y2 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b2 = _b[D_treat]
quietly reghdfe y5 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local d_act = `b2' - _b[D_treat]
di as text _n "  divergensi aktual = " %9.6f `d_act'

* sampler TERKOREKSI: seragam menurut desa, bukan menurut luas
import delimited "`scr'/spatial_placebo_villageuniform.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
sort draw
gen long _obs = _n
tempfile pl
save `pl'
quietly summ draw
local B = r(max)
preserve
    collapse (min) s=_obs (max) e=_obs, by(draw)
    mkmat draw s e, matrix(IX)
restore
di as text "  undian = `B'"

tempname PV
postfile `PV' int draw double dv using "3. temp/vu_divergence_coefs.dta", replace
forvalues b = 1/`B' {
    local s = IX[`b',2]
    local e = IX[`b',3]
    use id_parent_2003 g_wave_placebo in `s'/`e' using `pl', clear
    rename g_wave_placebo gp
    tempfile pb
    quietly save `pb'
    use "`scr'/diag_nvbase.dta", clear
    quietly merge m:1 id_parent_2003 using `pb', keep(master match) nogenerate
    gen byte Dp = (wave_num >= gp) & !missing(gp)
    quietly count if Dp == 1
    if r(N) < 50 continue
    capture quietly reghdfe y2 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc continue
    local t2 = _b[Dp]
    capture quietly reghdfe y5 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc continue
    post `PV' (`b') (`t2' - _b[Dp])
    if mod(`b',100)==0 di as text "  undian `b'/`B'"
}
postclose `PV'

use "3. temp/vu_divergence_coefs.dta", clear
quietly count
local N = r(N)
quietly summarize dv
local m = r(mean)
local sd = r(sd)
quietly count if dv >= `d_act'
local ge = r(N)
di _n _dup(70) "="
di "SAMPLER TERKOREKSI (seragam menurut desa)"
di _dup(70) "="
di as text "  divergensi aktual   : " %9.6f `d_act'
di as text "  undian berhasil     : `N' dari `B'"
di as text "  rata-rata null      : " %9.6f `m' "   sd " %9.6f `sd'
di as text "  jarak dari pusat    : " %6.2f (`d_act'-`m')/`sd' " sd"
di as text "  placebo >= aktual   : `ge'"
di as text "  p satu sisi         : " %6.4f (`ge'+1)/(`N'+1)
log close
