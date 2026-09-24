********************************************************************************
* 36b_honestdid_targets_nb2005.do   (baru, 2026-09-24)
* Pendamping 36_honestdid_preferred. Rancangan identik (tanpa kontrol, bin ujung,
* always-treated dibuang), dijalankan pada DUA struktur FE (gelombang dan
* provinsi x gelombang), untuk komposit dan gate, dengan target lag0 dan lag1.
* Dibuat karena catatan Tabel E.1 dan paragraf penutup Lampiran E mengutip
* yardstick FE-gelombang 0,037 (2,2 x efek) dan efek lag1 -0,0173 yang tidak
* dapat direproduksi dari log mana pun. Sumber angka pengganti: log berkas ini.
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/36b_honestdid_targets_nb2005.log", replace text

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
gen byte always = (g_wave == 2)
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

matrix l0 = (1 \ 0 \ 0 \ 0 \ 0)
matrix l1 = (0 \ 1 \ 0 \ 0 \ 0)

foreach fe in "wave_num" "prov#wave_num" {
foreach y in conflict_any conflict_gate {
    di as text _n "################ `y' | absorb(village_code `fe') ################"
    qui reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar ///
        if always == 0, absorb(village_code `fe') vce(cluster village_code)
    foreach v in leadfar lead4 lead3 lead2 lag0 lag1 {
        di as text "  RES `v' = " %9.5f _b[`v'] "  p = " %6.4f 2*ttail(e(df_r), abs(_b[`v']/_se[`v']))
    }
    local d1 = abs(_b[lead3]-_b[lead4])
    local d2 = abs(_b[lead2]-_b[lead3])
    local d3 = abs(_b[lead2])
    local d0 = abs(_b[lead4]-_b[leadfar])
    local mx3 = max(`d1',`d2',`d3')
    local mx4 = max(`d0',`d1',`d2',`d3')
    di as text "  RES yardstick 3 leads  = " %7.5f `mx3' "  /|lag0| = " %6.3f `mx3'/abs(_b[lag0]) "  /|lag1| = " %6.3f `mx3'/abs(_b[lag1])
    di as text "  RES yardstick +leadfar = " %7.5f `mx4' "  /|lag0| = " %6.3f `mx4'/abs(_b[lag0]) "  /|lag1| = " %6.3f `mx4'/abs(_b[lag1])
    foreach t in 0 1 {
        di as text "  -- HonestDiD RM, target lag`t' --"
        capture noisily honestdid, pre(1/4) post(5/9) l_vec(l`t') mvec(0(0.05)0.5) delta(rm)
        di as text "  -- HonestDiD SD, target lag`t' --"
        capture noisily honestdid, pre(1/4) post(5/9) l_vec(l`t') mvec(0(0.0025)0.01) delta(sd)
    }
}
}
log close
