*===============================================================================
* 60_dose_robust_nb2005.do
* Ketahanan dose-response CGBS. EKSPLORASI: TIDAK dimasukkan ke paper.
*   (1) FE provinsi x sel + kovariat baseline 2005
*   (2) Uji pre-trend untuk spesifikasi DOSIS itu sendiri (sel plasebo g-2 -> g-1)
*   (3) Spline linear sepotong-sepotong, menggantikan kuadratik
* Dosis D = first_mmi - 6 ; d=1 berarti MMI VII.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/60_dose_robust_nb2005.log", replace text
di _dup(70) "="
di "60_dose_robust_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
keep id_parent_2005 year_podes conflict_any conflict_warga prov_id ///
     any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap

gen byte wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
drop if mi(wave_num)

preserve
    import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1) varnames(1)
    keep id_parent_2005 onset_wave first_mmi
    keep if inrange(onset_wave, 2, 8)
    duplicates drop id_parent_2005, force
    tempfile E
    save `E'
restore
merge m:1 id_parent_2005 using `E', keep(master match) nogen

gen byte G = cond(mi(onset_wave), 0, onset_wave)
gen double D = cond(mi(first_mmi), 0, first_mmi - 6)
drop if G == 2
egen long vid = group(id_parent_2005)

* kovariat baseline = nilai gelombang 2 (2005), tetap per desa
local XV any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap
foreach v of local XV {
    gen double _b_`v' = `v' if wave_num == 2
    bysort vid (wave_num): egen double b_`v' = max(_b_`v')
    drop _b_`v'
}
local XB
foreach v of local XV {
    local XB `XB' b_`v'
}

tempfile PANEL
qui save `PANEL', replace

*------------------------------------------------------------------------------
* penyusun tumpukan sel (g,t): mode "real" (pasca) atau "placebo" (pra)
*------------------------------------------------------------------------------
capture program drop buildstack
program define buildstack
    args mode panelfile out
    clear
    tempfile ACC
    qui save `ACC', replace emptyok
    forvalues g = 3/8 {
        if "`mode'" == "real" {
            local base = `g' - 1
            local tlo  = `g'
            local thi  = 8
        }
        else {
            local base = `g' - 2
            local tlo  = `g' - 1
            local thi  = `g' - 1
        }
        if `base' < 2 continue
        forvalues t = `tlo'/`thi' {
            use "`panelfile'", clear
            keep if (G == `g') | (G == 0) | (G > `t')
            keep if inlist(wave_num, `base', `t')
            bysort vid (wave_num): keep if _N == 2
            bysort vid (wave_num): gen double dY_any   = conflict_any[2]   - conflict_any[1]
            bysort vid (wave_num): gen double dY_warga = conflict_warga[2] - conflict_warga[1]
            bysort vid (wave_num): keep if _n == 1
            gen byte   treat = (G == `g')
            gen double dose  = treat * D
            gen int    gg = `g'
            gen int    tt = `t'
            keep vid prov_id gg tt treat dose dY_any dY_warga b_*
            append using `ACC'
            qui save `ACC', replace
        }
    }
    use `ACC', clear
    egen long cell = group(gg tt)
    egen long cellprov = group(gg tt prov_id)
    gen double dose2 = dose^2
    qui save "`out'", replace
end

tempfile SREAL SPLAC
buildstack real    "`PANEL'" "`SREAL'"
buildstack placebo "`PANEL'" "`SPLAC'"

*==============================================================================
di _n _dup(70) "="
di "  (1) FE PROVINSI x SEL + KOVARIAT BASELINE 2005"
di _dup(70) "="
use `SREAL', clear
qui count
di as text "  baris tumpukan real = " r(N)

foreach y in dY_any dY_warga {
  foreach spec in plain prov provx {
    local ABS  cell
    local CTRL ""
    local LAB  "FE sel saja"
    if "`spec'" == "prov" {
        local ABS  cellprov
        local LAB  "FE provinsi x sel"
    }
    if "`spec'" == "provx" {
        local ABS  cellprov
        local CTRL "`XB'"
        local LAB  "FE provinsi x sel + kovariat"
    }
    qui reghdfe `y' treat `CTRL', absorb(`ABS') vce(cluster vid)
    local bT = _b[treat]
    local sT = _se[treat]
    qui reghdfe `y' dose dose2 `CTRL', absorb(`ABS') vce(cluster vid)
    di _n as text "  `y' | `LAB'"
    di as text "     biner ATT = " %9.5f `bT' " (SE " %8.5f `sT' ")  p=" %6.4f 2*normal(-abs(`bT'/`sT'))
    di as text "     dose = " %9.5f _b[dose] " (SE " %8.5f _se[dose] ")   dose^2 = " %9.5f _b[dose2] " (SE " %8.5f _se[dose2] ")"
    foreach d in 0.25 0.50 1.00 1.50 {
        qui lincom `d'*dose + `d'*`d'*dose2
        di as text "       ATT(d=" %4.2f `d' ")  = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    }
    foreach d in 0.25 1.00 {
        qui lincom dose + 2*`d'*dose2
        di as text "       ACRT(d=" %4.2f `d' ") = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    }
  }
}

*==============================================================================
di _n _dup(70) "="
di "  (2) UJI PRE-TREND UNTUK SPESIFIKASI DOSIS (sel plasebo g-2 -> g-1)"
di _dup(70) "="
use `SPLAC', clear
qui count
di as text "  baris tumpukan plasebo = " r(N)
foreach y in dY_any dY_warga {
    qui reghdfe `y' treat, absorb(cell) vce(cluster vid)
    di _n as text "  `y' plasebo biner = " %9.5f _b[treat] " (SE " %8.5f _se[treat] ")  p=" %6.4f 2*normal(-abs(_b[treat]/_se[treat]))
    qui reghdfe `y' dose dose2, absorb(cell) vce(cluster vid)
    di as text "  `y' plasebo dose  = " %9.5f _b[dose] " (SE " %8.5f _se[dose] ")   dose^2 = " %9.5f _b[dose2] " (SE " %8.5f _se[dose2] ")"
    qui test dose dose2
    di as text "     uji gabungan dosis: F=" %7.3f r(F) "  p=" %6.4f r(p)
    qui reghdfe `y' dose dose2, absorb(cellprov) vce(cluster vid)
    qui test dose dose2
    di as text "     idem, FE provinsi x sel: F=" %7.3f r(F) "  p=" %6.4f r(p)
}

*==============================================================================
di _n _dup(70) "="
di "  (3) SPLINE LINEAR SEPOTONG (knot d=0.5 dan d=1.0), bukan kuadratik"
di _dup(70) "="
use `SREAL', clear
mkspline ds1 0.5 ds2 1.0 ds3 = dose, marginal
foreach y in dY_any dY_warga {
    qui reghdfe `y' ds1 ds2 ds3, absorb(cell) vce(cluster vid)
    di _n as text "  `y' | spline, FE sel"
    di as text "     lereng d<0.5      = " %9.5f _b[ds1] " (SE " %8.5f _se[ds1] ")  p=" %6.4f 2*normal(-abs(_b[ds1]/_se[ds1]))
    qui lincom ds1 + ds2
    di as text "     lereng 0.5<=d<1.0 = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    qui lincom ds1 + ds2 + ds3
    di as text "     lereng d>=1.0     = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    qui test ds2 ds3
    di as text "     uji kelengkungan (ds2=ds3=0): F=" %7.3f r(F) "  p=" %6.4f r(p)

    qui reghdfe `y' ds1 ds2 ds3 `XB', absorb(cellprov) vce(cluster vid)
    di as text "     -- FE provinsi x sel + kovariat --"
    di as text "     lereng d<0.5      = " %9.5f _b[ds1] " (SE " %8.5f _se[ds1] ")"
    qui lincom ds1 + ds2 + ds3
    di as text "     lereng d>=1.0     = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    qui test ds2 ds3
    di as text "     uji kelengkungan: F=" %7.3f r(F) "  p=" %6.4f r(p)
}

di _n _dup(70) "="
di "60_dose_robust_nb2005.do  DONE  $S_DATE $S_TIME"
log close
