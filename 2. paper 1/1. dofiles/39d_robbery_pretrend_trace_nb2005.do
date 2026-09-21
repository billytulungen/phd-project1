********************************************************************************
* 39d_robbery_pretrend_trace_nb2005.do
*
* MENELUSURI penolakan pra-tren yang ditemukan 39b/39c.
*
* Dugaan. Modul kejahatan hanya ada di ALL SEVEN waves 2005-2024 [comment corrected 2026-09-21; the old five-wave claim was an extraction bug, not a survey fact], dengan
* lubang sepuluh tahun. Karena rel = wave_num - g_wave, setiap sel lead terkunci
* pada kombinasi (gelombang kalender, kohort) yang sangat sempit. Kalau benar,
* "pra-tren" yang terdeteksi bisa jadi bukan tren diferensial melainkan pergeseran
* level antar gelombang kalender, misalnya perubahan kuesioner, yang kebetulan
* memetakan ke satu sel lead.
*
* YANG DITELUSURI.
*   (A) Isi tiap sel lead: gelombang kalender dan kohort apa saja.
*   (B) Rata-rata mentah tiap item kejahatan per gelombang kalender, untuk
*       melihat apakah ada patahan level antara blok 2005/2008 dan blok
*       2018/2021/2024.
*   (C) Uji pra-tren yang dijalankan ulang HANYA di dalam blok kalender yang
*       bersambung, 2018-2021-2024, tempat kuesionernya stabil.
*   (D) Pra-tren dengan FE gelombang-kalender kali kohort dilonggarkan, yaitu
*       menambahkan tren khusus per kohort, untuk memisahkan efek kalender dari
*       efek waktu-peristiwa.
*
* Output: 2. log/39d_robbery_pretrend_trace_nb2005.log
********************************************************************************
version 19
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/39d_robbery_pretrend_trace_nb2005.log", replace text
di as text "==== Menelusuri penolakan pra-tren ====  $S_DATE $S_TIME"

tempfile crime
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
drop if missing(conflict_any) | missing(crime_theft) | missing(conflict_warga)
drop if missing(crime_robbery) | missing(crime_assault)
gen str2 prov2 = substr(id_parent_2005,1,2)
egen prov = group(prov2)
drop if g_wave == 2
gen rel = wave_num - g_wave if g_wave > 0
gen d_tr = crime_theft - crime_robbery

*-------------------------------------------------------------------------------
di _n(2) _dup(78) "="
di "(A) ISI TIAP SEL LEAD: gelombang kalender x kohort"
di _dup(78) "="
*-------------------------------------------------------------------------------
forvalues L = 2/6 {
    local r = -`L'
    di as text _n "  --- lead `L' (rel = `r') ---"
    qui count if rel == `r'
    di as text "    N = " r(N)
    tab year_podes g_wave if rel == `r'
}

*-------------------------------------------------------------------------------
di _n(2) _dup(78) "="
di "(B) RATA-RATA MENTAH PER GELOMBANG KALENDER (patahan kuesioner?)"
di _dup(78) "="
*-------------------------------------------------------------------------------
foreach y in crime_theft crime_robbery crime_assault {
    di as text _n "  --- `y' ---"
    forvalues w = 2/8 {
        qui count if wave_num == `w'
        if r(N) > 0 {
            qui summarize `y' if wave_num == `w'
            local yr : word `=`w'-1' of 2005 2008 2011 2014 2018 2021 2024
            di as text "    RESULT rawmean `y' `yr' = " %7.4f r(mean) "   N = " r(N)
        }
    }
}
* rasio perampokan terhadap pencurian, indikator kasar perubahan definisi
di as text _n "  --- rasio perampokan/pencurian per gelombang ---"
forvalues w = 2/8 {
    qui count if wave_num == `w'
    if r(N) > 0 {
        qui summarize crime_robbery if wave_num == `w'
        local rb = r(mean)
        qui summarize crime_theft if wave_num == `w'
        local th = r(mean)
        local yr : word `=`w'-1' of 2005 2008 2011 2014 2018 2021 2024
        di as text "    RESULT ratio `yr' = " %6.4f `rb'/`th'
    }
}

*-------------------------------------------------------------------------------
di _n(2) _dup(78) "="
di "(C) PRA-TREN DI DALAM BLOK KALENDER BERSAMBUNG 2018-2021-2024"
di _dup(78) "="
*-------------------------------------------------------------------------------
preserve
    keep if inlist(year_podes, 2018, 2021, 2024)
    qui count
    di as text "  N baris blok 2018-2024 = " r(N)
    capture drop rel
    gen rel = wave_num - g_wave if g_wave > 0
    tab rel if rel < 0, missing
    quietly levelsof rel if rel < -1 & !mi(rel), local(PRE2)
    quietly levelsof rel if rel >= 0 & !mi(rel), local(POST2)
    di as text "  lead tersedia: `PRE2'   lag tersedia: `POST2'"
    if "`PRE2'" != "" {
        local rhs2
        local pre2
        foreach k of local PRE2 {
            local a = -(`k')
            gen byte L`a' = (rel == `k') if !mi(rel)
            replace L`a' = 0 if mi(L`a')
            local rhs2 `rhs2' L`a'
            local pre2 `pre2' L`a'
        }
        foreach k of local POST2 {
            gen byte G`k' = (rel == `k') if !mi(rel)
            replace G`k' = 0 if mi(G`k')
            local rhs2 `rhs2' G`k'
        }
        foreach y in d_tr crime_robbery crime_assault crime_theft {
            capture noisily reghdfe `y' `rhs2', absorb(village_code prov#wave_num) vce(cluster village_code)
            if !_rc {
                capture test `pre2'
                if !_rc di as text "    RESULT block1824 `y' joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
                foreach k of local PRE2 {
                    local a = -(`k')
                    di as text "      lead`a' = " %9.5f _b[L`a'] "  (se " %8.5f _se[L`a'] ")"
                }
            }
        }
    }
    else di as error "  tidak ada lead tersedia di blok ini"
restore

*-------------------------------------------------------------------------------
di _n(2) _dup(78) "="
di "(D) PRA-TREN JENDELA PENUH DENGAN TREN KHUSUS KOHORT"
di "    Kalau penolakan itu efek kalender yang menyamar sebagai waktu-peristiwa,"
di "    membiarkan tiap kohort punya lintasan sendiri seharusnya meredamnya."
di _dup(78) "="
*-------------------------------------------------------------------------------
quietly levelsof rel if rel < -1 & !mi(rel), local(PRE)
quietly levelsof rel if rel >= 0 & !mi(rel), local(POST)
local rhs
local pretest
foreach k of local PRE {
    local a = -(`k')
    gen byte lead`a' = (rel == `k') if !mi(rel)
    replace lead`a' = 0 if mi(lead`a')
    local rhs `rhs' lead`a'
    local pretest `pretest' lead`a'
}
foreach k of local POST {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
    local rhs `rhs' lag`k'
}
egen cohort = group(g_wave)
foreach y in d_tr crime_robbery crime_assault {
    capture noisily reghdfe `y' `rhs', absorb(village_code prov#wave_num cohort#wave_num) vce(cluster village_code)
    if !_rc {
        capture test `pretest'
        if !_rc di as text "    RESULT cohorttrend `y' joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
    }
    else di as error "    `y' gagal, rc=" _rc
}

di as text _newline "==== DONE ===="
log close
