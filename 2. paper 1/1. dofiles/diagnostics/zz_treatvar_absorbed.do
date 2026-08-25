********************************************************************************
* zz_treatvar_absorbed.do
* How much TREATMENT variation survives each FE structure?
*
* Province x wave FE cleans the pre-trend and keeps the effect. Kabupaten x wave
* FE cleans the pre-trend but kills the effect. Two readings:
*   (a) the effect was regional confounding all along, or
*   (b) kab x wave absorbs the treatment itself -- earthquake footprints are
*       large (median 2,118 in-sample villages), so within one kabupaten in one
*       wave there may be almost no exposure contrast left.
* These have opposite implications, and the residual variance of D_treat
* separates them. If little variation survives, the kab x wave null is
* mechanical and uninformative, not evidence against the effect.
*
* Output: 5. output/tables/tab_treatvar_absorbed.csv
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
log using "2. log/zz_treatvar_absorbed.log", replace text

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
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
gen str4 kab_s2  = substr(id_parent_2005, 1, 4)
destring prov_s2, gen(prov) force
destring kab_s2,  gen(kab)  force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

qui summ D_treat
local v_tot = r(sd)^2
di as text "  Var(D_treat) mentah = " %9.7f `v_tot'  "   mean = " %6.4f r(mean)

tempname pf
postfile `pf' str16 fe double r2 var_resid share_left n using "3. temp/_tvar.dta", replace

foreach FE in "village_code wave_num" "village_code prov#wave_num" "village_code kab#wave_num" {
    local tag = cond("`FE'"=="village_code wave_num","wave", ///
                cond("`FE'"=="village_code prov#wave_num","provwave","kabwave"))
    qui reghdfe D_treat, absorb(`FE') residuals(_r_`tag')
    local r2 = e(r2)
    qui summ _r_`tag'
    local vr = r(sd)^2
    local sh = `vr' / `v_tot'
    post `pf' ("`tag'") (`r2') (`vr') (`sh') (e(N))
    di as text "  FE=" %-12s "`tag'" "  R2=" %6.4f `r2' ///
        "  Var(resid)=" %9.7f `vr' "  sisa variasi=" %6.2f 100*`sh' "%"
    drop _r_`tag'
}
postclose `pf'

use "3. temp/_tvar.dta", clear
format r2 share_left %8.4f
list, noobs
export delimited using "5. output/tables/tab_treatvar_absorbed.csv", replace

log close
