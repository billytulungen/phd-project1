*===============================================================================
* 62_dose_bins_nb2005.do
* Dose-response dengan BIN INTENSITAS, bukan turunan.
* Alasan: MMI ordinal dan log-linear terhadap guncangan fisik, sehingga ACRT
* sebagai turunan menuntut kardinalitas yang tidak dimiliki skalanya. Bin tidak
* menuntut asumsi itu, dan itu yang dipakai Gignoux & Menendez (2016, JDE) pada
* setting Indonesia yang sama.
* EKSPLORASI: TIDAK dimasukkan ke paper.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/62_dose_bins_nb2005.log", replace text
di _dup(70) "="
di "62_dose_bins_nb2005.do  START  $S_DATE $S_TIME"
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
drop if G == 2
egen long vid = group(id_parent_2005)

local XV any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap
local XB
foreach v of local XV {
    gen double _t = `v' if wave_num == 2
    bysort vid (wave_num): egen double b_`v' = max(_t)
    drop _t
    local XB `XB' b_`v'
}
tempfile PANEL
qui save `PANEL', replace

capture program drop mkstack
program define mkstack
    args mode panelfile out
    clear
    tempfile ACC
    qui save `ACC', replace emptyok
    forvalues g = 3/8 {
        if "`mode'" == "real" {
            local base = `g' - 1
            local tlo = `g'
            local thi = 8
        }
        else {
            local base = `g' - 2
            local tlo = `g' - 1
            local thi = `g' - 1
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
            gen byte treat = (G == `g')
            gen double mmi = cond(treat, first_mmi, .)
            gen int gg = `g'
            gen int tt = `t'
            keep vid prov_id gg tt treat mmi dY_any dY_warga b_*
            append using `ACC'
            qui save `ACC', replace
        }
    }
    use `ACC', clear
    egen long cell = group(gg tt)
    egen long cellprov = group(gg tt prov_id)
    * bin intensitas; rujukan = desa belum-terpapar
    gen byte bin1 = (treat == 1 & mmi <  6.5)
    gen byte bin2 = (treat == 1 & mmi >= 6.5 & mmi < 7.0)
    gen byte bin3 = (treat == 1 & mmi >= 7.0 & mmi < 7.5)
    gen byte bin4 = (treat == 1 & mmi >= 7.5)
    qui save "`out'", replace
end

tempfile SR SP
mkstack real    "`PANEL'" "`SR'"
mkstack placebo "`PANEL'" "`SP'"

use `SR', clear
di _n as text "  sebaran desa-sel menurut bin (terpapar):"
qui count if treat
di as text "    total sel terpapar = " r(N)
foreach b in 1 2 3 4 {
    qui count if bin`b'
    di as text "    bin`b' = " r(N)
}

di _n _dup(70) "="
di "  DOSE-RESPONSE BERBASIS BIN (rujukan: desa belum-terpapar)"
di _dup(70) "="
foreach y in dY_any dY_warga {
  foreach spec in cell provx {
    if "`spec'" == "cell" {
        local ABS cell
        local CTRL ""
        local LAB "FE sel saja"
    }
    else {
        local ABS cellprov
        local CTRL "`XB'"
        local LAB "FE provinsi x sel + kovariat"
    }
    qui reghdfe `y' bin1 bin2 bin3 bin4 `CTRL', absorb(`ABS') vce(cluster vid)
    di _n as text "  `y' | `LAB'"
    foreach b in 1 2 3 4 {
        local lb : word `b' of "MMI 6.0-6.5" "MMI 6.5-7.0" "MMI 7.0-7.5" "MMI 7.5+"
        di as text "     `lb' = " %9.5f _b[bin`b'] " (SE " %8.5f _se[bin`b'] ")  p=" %6.4f 2*normal(-abs(_b[bin`b']/_se[bin`b']))
    }
    qui test bin1 == bin2 == bin3 == bin4
    di as text "     uji kesamaan bin: F=" %7.3f r(F) "  p=" %6.4f r(p)
    qui test bin4 == bin1
    di as text "     bin tertinggi vs terendah: F=" %7.3f r(F) "  p=" %6.4f r(p)
  }
}

di _n _dup(70) "="
di "  PLASEBO PRA-PERLAKUAN UNTUK SPESIFIKASI BIN"
di _dup(70) "="
use `SP', clear
foreach y in dY_any dY_warga {
    qui reghdfe `y' bin1 bin2 bin3 bin4, absorb(cell) vce(cluster vid)
    qui test bin1 bin2 bin3 bin4
    di as text "  `y' plasebo, FE sel        : F=" %7.3f r(F) "  p=" %6.4f r(p)
    qui reghdfe `y' bin1 bin2 bin3 bin4, absorb(cellprov) vce(cluster vid)
    qui test bin1 bin2 bin3 bin4
    di as text "  `y' plasebo, FE prov x sel : F=" %7.3f r(F) "  p=" %6.4f r(p)
}
di _n _dup(70) "="
di "62_dose_bins_nb2005.do  DONE  $S_DATE $S_TIME"
log close
