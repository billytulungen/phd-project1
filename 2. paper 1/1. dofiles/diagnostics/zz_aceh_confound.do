********************************************************************************
* zz_aceh_confound.do
* Is the headline effect the Aceh peace agreement rather than the earthquakes?
*
* THE FINDING THAT FORCES THIS TEST. Exposure in this panel is extraordinarily
* concentrated: the single largest earthquake-window-wave cell is 24.5% of all
* exposed village-event cells, the top 3 are 60.1%, the top 5 are 76.6%. Waves
* 2005 and 2008 alone carry 79.0% of exposure. The top four cells are just TWO
* earthquakes:
*     Nias-Simeulue M8.6, 28 Mar 2005  -> 5,608 villages (waves 2005 and 2008)
*     Aceh tsunami,       26 Dec 2004  -> 2,543 villages (waves 2005 and 2008)
* Both in Aceh / North Sumatra, both immediately before the Helsinki MoU of
* August 2005 that ended a 30-year insurgency. PODES 2005 was enumerated in MAY
* 2005, i.e. BEFORE the MoU; PODES 2008 is after it.
*
* So the dominant treated-vs-control, before-vs-after contrast in the panel is
* Aceh before and after the peace agreement. That is a confound no fixed-effect
* structure in these data can remove, because it coincides with the treatment in
* both space and time.
*
* It also explains every earlier result at once: why cohort 2005 holds 75.4% of
* treated villages, why province x wave FE cleans the pre-trend (it absorbs
* Aceh's provincial trajectory) while shrinking the effect, why kabupaten x wave
* removes it, and why every tightening of identification kills it.
*
* Output: 5. output/tables/tab_aceh_confound.csv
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
log using "2. log/zz_aceh_confound.log", replace text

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
destring prov_s2, gen(prov) force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

di as text _newline "  desa in-sample per provinsi terbesar (wave 2005):"
tab prov if wave_num == 2 & D_treat == 1, sort

tempname pf
postfile `pf' str22 sample str8 fe str16 outcome double b se p n nvill ///
    using "3. temp/_aceh.dta", replace

foreach S in ALL NO_ACEH NO_ACEH_SUMUT NO_W2005_2008 ONLY_POST2011 {
    if "`S'" == "ALL"            local IF ""
    if "`S'" == "NO_ACEH"        local IF "if prov != 11"
    if "`S'" == "NO_ACEH_SUMUT"  local IF "if !inlist(prov, 11, 12)"
    if "`S'" == "NO_W2005_2008"  local IF "if !inlist(wave_num, 2, 3)"
    if "`S'" == "ONLY_POST2011"  local IF "if wave_num >= 4"

    di as text _newline _dup(74) "="
    di as text "SAMPEL = `S'"
    di as text _dup(74) "="
    foreach FE in wave provwave {
        if "`FE'" == "wave"     local ABS "village_code wave_num"
        if "`FE'" == "provwave" local ABS "village_code prov#wave_num"
        foreach y in conflict_any conflict_gate conflict_desa {
            qui count if !mi(`y') `=cond("`IF'"=="","","& " + subinstr("`IF'","if ","",1))'
            if r(N) == 0 continue
            qui reghdfe `y' D_treat `IF', absorb(`ABS') vce(cluster village_code)
            post `pf' ("`S'") ("`FE'") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                (2*normal(-abs(_b[D_treat]/_se[D_treat]))) (e(N)) (e(N_clust))
            di as text "  " %-9s "`FE'" %-16s "`y'" " b=" %10.6f _b[D_treat] ///
                " se=" %9.6f _se[D_treat] " p=" %6.4f ///
                2*normal(-abs(_b[D_treat]/_se[D_treat])) "  N=" %9.0fc e(N)
        }
    }
}
postclose `pf'

use "3. temp/_aceh.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(sample fe) noobs
export delimited using "5. output/tables/tab_aceh_confound.csv", replace

log close
