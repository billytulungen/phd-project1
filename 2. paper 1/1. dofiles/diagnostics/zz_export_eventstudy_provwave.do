********************************************************************************
* zz_export_eventstudy_provwave.do
* Export the province x wave event study (coefficients + vcov) for HonestDiD.
*
* This is the specification that RESCUED the panel design on 2026-08-16:
* replacing year FE with province x wave FE moves the joint pre-trend test from
* p=0.0039 to p=0.7909 on conflict_any while the effect survives at -0.0120
* (p=0.0021). conflict_desa is essentially unattenuated (-0.0165, leads p=0.24).
*
* HonestDiD then answers the question a clean pre-test cannot: how large would a
* violation of parallel trends have to be before the result is overturned. The
* Stata port supports only delta(rm)/delta(sd); the SIGN RESTRICTION lives in
* the R package, so b and V are written to CSV for the R stage.
*
* Vector order is chronological, pre then post, reference rel=-1 omitted:
*   lead4 lead3 lead2 | lag0 lag1 lag2 lag3 lag4     (numPre=3, numPost=5)
*
* Output: 3. temp/honest_provwave_b_<outcome>.csv
*         3. temp/honest_provwave_V_<outcome>.csv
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
log using "2. log/zz_export_eventstudy_provwave.log", replace text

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
gen rel = wave_num - g_wave if g_wave > 0
replace rel = -4 if rel < -4 & !mi(rel)
replace rel =  4 if rel >  4 & !mi(rel)
forvalues k = 2/4 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(rel)
}
forvalues k = 0/4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(rel)
}

local ORDER lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4

foreach y in conflict_any conflict_gate conflict_desa {
    di as text _newline _dup(70) "="
    di as text "OUTCOME = `y'   (province x wave FE)"
    di as text _dup(70) "="

    reghdfe `y' `ORDER', absorb(village_code prov#wave_num) vce(cluster village_code)

    matrix bfull = e(b)
    matrix Vfull = e(V)
    local K : word count `ORDER'

    matrix bx = J(1, `K', .)
    matrix Vx = J(`K', `K', .)
    forvalues i = 1/`K' {
        local vi : word `i' of `ORDER'
        matrix bx[1,`i'] = bfull[1, colnumb(bfull, "`vi'")]
        forvalues j = 1/`K' {
            local vj : word `j' of `ORDER'
            matrix Vx[`i',`j'] = Vfull[colnumb(Vfull,"`vi'"), colnumb(Vfull,"`vj'")]
        }
    }

    preserve
        clear
        svmat bx, names(b)
        export delimited using "3. temp/honest_provwave_b_`y'.csv", replace novarnames
    restore
    preserve
        clear
        svmat Vx, names(v)
        export delimited using "3. temp/honest_provwave_V_`y'.csv", replace novarnames
    restore

    di as text "  exported: b and V (`K' terms, numPre=3 numPost=5), N=" e(N)
    forvalues i = 1/`K' {
        local vi : word `i' of `ORDER'
        di as text "    " %-8s "`vi'" " b=" %10.6f bx[1,`i'] " se=" %9.6f sqrt(Vx[`i',`i'])
    }
}

log close
