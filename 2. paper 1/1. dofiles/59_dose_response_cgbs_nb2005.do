*===============================================================================
* 59_dose_response_cgbs_nb2005.do
* Dose-response intensitas guncangan, dua implementasi independen.
* EKSPLORASI: TIDAK dimasukkan ke paper.
*
* A. Estimand CGBS (Callaway-Goodman-Bacon-Sant'Anna) dibangun manual.
*    Untuk tiap kohort g dan periode pasca t>=g, ambil selisih panjang
*    dY = Y_t - Y_{g-1}, bandingkan desa terpapar (dosis d) dengan desa
*    belum-terpapar (dosis 0), lalu modelkan dY sebagai fungsi lentur dosis
*    dengan FE sel (g,t).  ATT(d) = f(d);  ACRT(d) = f'(d).
* B. de Chaisemartin-D'Haultfoeuille dengan treatment kontinu, sebagai
*    pembanding independen memakai paket yang sudah dipakai paper.
*
* dosis D = first_mmi - 6 (kelebihan intensitas di atas ambang kerusakan)
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/59_dose_response_cgbs_nb2005.log", replace text

di _dup(70) "="
di "59_dose_response_cgbs_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

*── panel ─────────────────────────────────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
keep id_parent_2005 year_podes conflict_any conflict_warga

gen byte wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if mi(wave_num)

*── kohort + dosis ────────────────────────────────────────────────────────────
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
drop if G == 2                       // selalu-terpapar: tidak punya pra-periode
egen long vid = group(id_parent_2005)
xtset vid wave_num

qui egen byte _tag = tag(vid)
qui count if _tag
di as text "  desa total = " r(N)
qui count if _tag & G > 0
di as text "  desa terpapar = " r(N)
drop _tag
qui sum D if G > 0, detail
di as text "  dosis terpapar: min=" %5.3f r(min) " p50=" %5.3f r(p50) " p90=" %5.3f r(p90) " maks=" %5.3f r(max)

*==============================================================================
* A. CGBS manual: susun sel (g,t) dengan selisih panjang dari periode dasar g-1
*==============================================================================
tempfile STACK
qui save `STACK', replace

clear
tempfile ACC
qui save `ACC', replace emptyok

forvalues g = 3/8 {
    forvalues t = `g'/8 {
        use `STACK', clear
        local base = `g' - 1
        * terpapar kohort g, dan belum-terpapar pada t (G==0 atau G>t)
        keep if (G == `g') | (G == 0) | (G > `t')
        keep if inlist(wave_num, `base', `t')
        * butuh dua-duanya terobservasi
        bysort vid (wave_num): keep if _N == 2
        bysort vid (wave_num): gen double dY_any   = conflict_any[2]   - conflict_any[1]
        bysort vid (wave_num): gen double dY_warga = conflict_warga[2] - conflict_warga[1]
        bysort vid (wave_num): keep if _n == 1
        gen byte  treat = (G == `g')
        gen double dose = treat * D
        gen int   gg = `g'
        gen int   tt = `t'
        keep vid gg tt treat dose dY_any dY_warga
        append using `ACC'
        qui save `ACC', replace
    }
}

use `ACC', clear
egen long cell = group(gg tt)
gen double dose2 = dose^2
qui count
di _n as text "  baris sel (g,t) tersusun = " r(N)
qui egen byte _tag2 = tag(vid)
qui count if _tag2
di as text "  desa unik dalam tumpukan  = " r(N)
drop _tag2

foreach y in dY_any dY_warga {
    di _n _dup(70) "-"
    di as text "  [A] CGBS manual — luaran `y'"

    * (i) tolok ukur biner: efek rata-rata tanpa memakai dosis
    qui reghdfe `y' treat, absorb(cell) vce(cluster vid)
    di as text "    biner  ATT      = " %9.5f _b[treat] "  (SE " %8.5f _se[treat] ")  p=" %6.4f 2*normal(-abs(_b[treat]/_se[treat]))

    * (ii) ATT(d) linear dalam dosis
    qui reghdfe `y' dose, absorb(cell) vce(cluster vid)
    local b1 = _b[dose]
    local s1 = _se[dose]
    di as text "    ACRT konstan    = " %9.5f `b1' "  (SE " %8.5f `s1' ")  p=" %6.4f 2*normal(-abs(`b1'/`s1'))

    * (iii) ATT(d) kuadratik: ACRT(d) = b1 + 2*b2*d
    qui reghdfe `y' dose dose2, absorb(cell) vce(cluster vid)
    local q1 = _b[dose]
    local q2 = _b[dose2]
    di as text "    kuadratik: dose = " %9.5f `q1' " (SE " %8.5f _se[dose] ")   dose^2 = " %9.5f `q2' " (SE " %8.5f _se[dose2] ")"
    foreach d in 0.25 0.50 0.75 1.00 1.50 {
        qui lincom `d'*dose + `d'*`d'*dose2
        di as text "      ATT(d=" %4.2f `d' ") = " %9.5f r(estimate) "  (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    }
    foreach d in 0.25 0.50 1.00 {
        qui lincom dose + 2*`d'*dose2
        di as text "      ACRT(d=" %4.2f `d' ") = " %9.5f r(estimate) "  (SE " %8.5f r(se) ")  p=" %6.4f r(p)
    }
}

*==============================================================================
* B. dCdH dengan treatment kontinu
*==============================================================================
use `STACK', clear
gen double Dpost = D * (wave_num >= G & G > 0)
di _n _dup(70) "-"
di as text "  [B] did_multiplegt_dyn, treatment kontinu (dosis x pasca)"
capture noisily did_multiplegt_dyn conflict_any vid wave_num Dpost, ///
    effects(3) placebo(2) cluster(vid) graph_off
if _rc di as error "    did_multiplegt_dyn rc=" _rc

di _n _dup(70) "="
di "59_dose_response_cgbs_nb2005.do  DONE  $S_DATE $S_TIME"
log close
