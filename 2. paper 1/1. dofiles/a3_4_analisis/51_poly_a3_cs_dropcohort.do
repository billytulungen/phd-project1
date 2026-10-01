********************************************************************************
* 51_poly_a3_cs_dropcohort.do   (2026-09-30)
* Diagnostik pra-tren CS: ulang csdid tanpa cohort 2014 (g=5) dan 2021 (g=7), satu per satu lalu sekaligus (dg = 57).
* Bagian 1-2 disalin dari 50_poly_a3_estimates.do.
* Estimasi first exposure di panel POLIGON desa 2005 hasil rekonstruksi (crosswalk a3,
* satuan lengkap: satu anak/pemekaran tak tertelusur -> induk dibuang; KRB; seimbang 7 gelombang).
* Spesifikasi = 20_firstexp_island_csdid.do (FE desa + pulau x gelombang; csdid reg notyet long2
* dengan kovariat pulau; SA eventstudyinteract kontrol tak-pernah-terpapar; BJS did_imputation),
* tetapi SE klaster KABUPATEN (kode 2005, 4 digit) + wild cluster bootstrap (Webb, 9999) untuk e0 TWFE.
* Paparan: peristiwa MMI>=VI pertama sejak 1990 dari poligon satuan (04a_mmi_unitpoly_a3.py).
* Cohort: gelombang pertama yang pencacahannya (1 Mei) sesudah peristiwa; g = 2 (<= Mei 2005) dibuang.
* Input : 4. cleandata/panel_poly2005_a3.dta, 3. temp/mmi_event_native_a3.csv
* Output: 3. temp/es_poly_a3.dta, 3. temp/agg_poly_a3.dta,
*         5. output/figures/fig_es_poly_a3_{conflict_gate,conflict_any}.pdf
*         2. log/51_poly_a3_cs_dropcohort_57.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/51_poly_a3_cs_dropcohort_57.log", replace text
set linesize 255
which csdid
which reghdfe
which eventstudyinteract
which did_imputation
which boottest

* ── 1. first exposure dari poligon satuan ────────────────────────────────────
import delimited "3. temp/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
* penjaga: run 04a 30-09 17:25 terputus (disk BILLY lepas) dan diam-diam berhenti di 2018-03-02
qui su ev
di as text "  peristiwa: " %td r(min) " s.d. " %td r(max) "; baris " _N
assert r(max) >= mdy(1, 1, 2024)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
gen double ev_hit = ev if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev_hit, by(unit_id2005)
format first_event %td
gen byte g_wave = 0
local i = 1
foreach w in 2005 2008 2011 2014 2018 2021 2024 {
    local ++i
    replace g_wave = `i' if g_wave == 0 & !missing(first_event) & first_event <= mdy(5, 1, `w')
}
rename unit_id2005 id_parent_2005
tempfile fx
save `fx'

* ── 2. panel ─────────────────────────────────────────────────────────────────
use "4. cleandata/panel_poly2005_a3.dta", clear
isid id_parent_2005 wave_num
merge m:1 id_parent_2005 using `fx'
count if _merge == 1
di as text "  RESULT satuan-gelombang panel tanpa berkas peristiwa = " r(N)
* 68 satuan (Kutai Kartanegara/Kutai Barat, Kaltim) tidak tersentuh jejak ShakeMap mana pun di katalog 1990-2024
* (dicek 2026-09-30: poligon valid, luas 2-840 km2): tak pernah terpapar, g_wave = 0
replace g_wave = 0 if _merge == 1
assert inlist(substr(id_parent_2005, 1, 4), "6402", "6403", "6404") if _merge == 1
count if _merge == 2
di as text "  satuan di berkas peristiwa di luar panel (dibuang) = " r(N)
drop if _merge == 2   // satuan di luar sampel panel
drop _merge
egen long village_code = group(id_parent_2005)
egen kab_g = group(kab4)
gen byte island = .
replace island = 1 if inrange(real(prov2), 11, 21)
replace island = 2 if inrange(real(prov2), 31, 36)
replace island = 3 if inrange(real(prov2), 51, 53)
replace island = 4 if inrange(real(prov2), 61, 65)
replace island = 5 if inrange(real(prov2), 71, 76)
replace island = 6 if inrange(real(prov2), 81, 82)
replace island = 7 if inrange(real(prov2), 91, 94)
assert !missing(island)
egen islandwave = group(island wave_num)
forvalues k = 2/7 {
    gen byte isl`k' = island == `k'
}
preserve
bysort village_code: keep if _n == 1
di as text "  Satuan per cohort (sebelum buang cohort 2005):"
tab g_wave
tab island g_wave
restore
egen byte _t2 = tag(village_code) if g_wave == 2
count if _t2 == 1
di as text "  RESULT cohort 2005 (terpapar <= Mei 2005) DIBUANG: satuan = " r(N)
drop _t2
drop if g_wave == 2   // tanpa pra-periode
gen byte D_post = g_wave > 0 & wave_num >= g_wave
gen int rel = wave_num - g_wave if g_wave > 0
forvalues k = 6(-1)2 {
    gen byte ev_m`k' = rel == -`k'
}
forvalues k = 0/5 {
    gen byte ev_p`k' = rel == `k'
}
gen int Ei = g_wave if g_wave > 0
egen byte _t = tag(village_code)
count if _t == 1
local nvil = r(N)
qui tab kab_g
di as text "  RESULT sampel: baris = " _N "; satuan = `nvil'; kabupaten = " r(r)
qui tab kab_g if g_wave > 0
di as text "  RESULT kabupaten dengan satuan terpapar = " r(r)
preserve
keep if _t == 1
tab g_wave
restore
drop _t
tempfile full
save `full'


foreach y in conflict_gate conflict_any {
    foreach dg in 57 {
        use `full', clear
        drop if inlist(g_wave, 5, 7)   // sensitivitas: buang cohort 2014 dan 2021 sekaligus
        qui csdid `y' isl2-isl7, ivar(village_code) time(wave_num) gvar(g_wave) method(reg) notyet long2 cluster(kab_g)
        qui csdid_estat simple
        matrix T = r(table)
        local bC = T[1,1]
        local sC = T[2,1]
        qui csdid_estat pretrend
        local chi = r(chi2)
        local df = r(df)
        local pp = r(pchi2)
        qui csdid_estat event
        matrix T = r(table)
        local cn : colnames T
        local j = 0
        foreach c of local cn {
            local ++j
            if "`c'" == "Tp0" local e0 = "e0 = " + string(T[1,`j'], "%9.5f") + " (" + string(T[2,`j'], "%8.5f") + ") p = " + string(T[4,`j'], "%6.4f")
            if "`c'" == "Pre_avg" local pa = "rata2 lead = " + string(T[1,`j'], "%9.5f") + " (" + string(T[2,`j'], "%8.5f") + ")"
        }
        di as text "  RESULT `y' CS tanpa g=`dg': `e0' | ATT = " %9.5f `bC' " (" %8.5f `sC' ") | pra-tren chi2(`df') = " %7.3f `chi' " p = " %6.4f `pp' " | `pa'"
    }
}
log close
