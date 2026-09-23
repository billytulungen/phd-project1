********************************************************************************
* 41_honest_contrast_export_nb2005.do   (baru, 2026-09-23)
*
* MENGAPA ADA. Naskah menyatakan kontras komposisi "does not inherit that bound"
* dan asumsinya "a weaker requirement" daripada asumsi level. Keduanya DINYATAKAN,
* tidak pernah DITUNJUKKAN: HonestDiD tidak pernah dijalankan pada luaran
* terdiferensiasi. Review independen menandainya, dan itu benar.
*
* Berkas ini mengekspor b dan V event-study untuk d_tc (pencurian - komunal) dan
* d_tw (pencurian - warga) di bawah FE provinsi x gelombang, supaya HonestDiD
* bisa dijalankan pada objek yang benar-benar dibawa paper.
*
* Konstruksi sampel MENIRU 85_composition_placebo_timing_nb2005.do baris per
* baris; kalau keduanya menyimpang, angka event-study-nya tidak akan cocok dan
* itu ketahuan saat dibandingkan.
*
* Keluaran: 3. temp/hdc_{b,V}_<outcome>.csv
********************************************************************************
version 19
clear all
set more off
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/41_honest_contrast_export_nb2005.log", replace text

* Modul kejahatan datang dari CSV, bukan dari panel .dta: variabel crime_* tidak
* ada di podes_mmi_p2005_b2005.dta. Persis seperti 85 baris 35-39.
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename conflict_warga y5
drop if missing(y1) | missing(y2) | missing(y5)
* panel sudah membawa prov_id; jangan dibuat ulang
capture confirm variable prov_id
if _rc {
    gen str2 prov2 = substr(id_parent_2005,1,2)
    egen prov_id = group(prov2)
}
gen rel = wave_num - g_wave if g_wave > 0
drop if g_wave == 2
di as text _n "  RESULT desa-gelombang sampel bersama = " _N

gen double d_tc = y2 - y1
gen double d_tw = y2 - y5

forvalues L = 2/4 {
    gen byte lead`L' = (rel == -`L') if !mi(rel)
    replace lead`L' = 0 if mi(lead`L')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
forvalues G = 0/3 {
    gen byte lag`G' = (rel == `G') if !mi(rel)
    replace lag`G' = 0 if mi(lag`G')
}
gen byte lagfar = (rel >= 4) if !mi(rel)
replace lagfar = 0 if mi(lagfar)
egen pw = group(prov_id wave_num)

* Urutan HonestDiD: PRA dulu dalam waktu-peristiwa, lalu PASCA. lagfar DIBUANG
* dari vektor karena sel ter-bin tidak punya posisi tunggal di waktu-peristiwa,
* tetapi TETAP di regresi supaya kategori referensi murni rel = -1.
local KEEP "leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3"

foreach y in d_tc d_tw {
    di as result _n "================ `y' , FE prov x gelombang ================"
    reghdfe `y' lead4 lead3 lead2 leadfar lag0 lag1 lag2 lag3 lagfar, ///
        absorb(village_code pw) vce(cluster village_code)
    di as text "  RESULT `y' N = " e(N)
    foreach v of local KEEP {
        di as text "  RESULT `y' `v' = " %9.6f _b[`v'] "  (" %9.6f _se[`v'] ")  p = " ///
            %6.4f 2*ttail(e(df_r), abs(_b[`v']/_se[`v']))
    }
    quietly test lead4 lead3 lead2
    di as text "  RESULT `y' joint interior leads F = " %7.3f r(F) "  p = " %6.4f r(p)

    matrix b8 = J(1,8,.)
    matrix V8 = J(8,8,.)
    local i = 0
    foreach v of local KEEP {
        local ++i
        matrix b8[1,`i'] = _b[`v']
        local j = 0
        foreach w of local KEEP {
            local ++j
            matrix V8[`i',`j'] = e(V)["`v'","`w'"]
        }
    }
    matrix colnames b8 = `KEEP'
    matrix colnames V8 = `KEEP'
    matrix rownames V8 = `KEEP'
    preserve
        clear
        svmat double b8, names(col)
        export delimited using "3. temp/hdc_b_`y'.csv", replace
    restore
    preserve
        clear
        svmat double V8, names(col)
        export delimited using "3. temp/hdc_V_`y'.csv", replace
    restore
    di as text "  Tersimpan: 3. temp/hdc_{b,V}_`y'.csv"
}
di as text _newline "41_honest_contrast_export_nb2005.do DONE $S_DATE $S_TIME"
log close
