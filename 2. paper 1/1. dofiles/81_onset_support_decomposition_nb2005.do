********************************************************************************
* 81_onset_support_decomposition_nb2005.do
*
* PERTANYAAN. Caliper lokal menurunkan estimasi onset dari +0,0067 ke sekitar
* +0,0035 sampai +0,0044. Caliper melakukan DUA hal sekaligus: mengganti kelompok
* pembanding, dan mengubah populasi desa terpapar yang masuk estimand, karena 36
* persen desa terpapar kehilangan dukungan lokal. Keduanya harus dipisahkan sebelum
* atenuasi itu ditafsirkan sebagai konfonding geografis.
*
* DEKOMPOSISI.
*   A = baseline, seluruh sampel terpapar
*   B = estimator baseline, tetapi HANYA desa terpapar yang punya dukungan lokal;
*       pembandingnya masih seluruh pembanding
*   C = sampel terpapar sama dengan B, tetapi pembandingnya hanya yang lokal
*   A - B = perubahan karena komposisi estimand
*   B - C = perubahan karena melokalkan counterfactual
*
* JUGA. Silang caliper dengan dua keberhasilan yang sudah ada, luaran warga dan
* pita MMI sempit; desain efek tetap gempa x bin jarak episentrum x gelombang,
* dengan varian provinsi dan sektor arah; dan diagnostik geometri untuk sampel
* pita sempit.
*
* Output: 2. log/81_onset_support_decomposition_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/81_onset_support_decomposition_nb2005.log", replace text
di _dup(78) "="
di "81_onset_support_decomposition_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 d_epi_km d_opp_km cal30 cal20 cal10 sector45 dbin10 dbin20
tempfile geo
save `geo'

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
merge 1:1 event_id id_parent_2003 using `geo', keep(master match) nogenerate
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any conflict_warga pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
egen sv_all = group(event_id village_code)
foreach y in conflict_any conflict_warga {
    gen _pre_`y' = `y' if rel < 0
    bysort sv_all: egen everpre_`y' = max(_pre_`y')
    replace everpre_`y' = 0 if missing(everpre_`y')
}
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen str2 prov2 = substr(id_parent_2003, 1, 2)
egen prov_id = group(prov2)
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
egen mcell = group(stack_id pre_conf_m1 everpre_conflict_any pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)
local base "matched == 1 & everpre_conflict_any == 0"


*-------------------------------------------------------------------------------
* Makro pembantu ditulis langsung, tanpa program: parsing opsi bernama `if'/`fe'
* bentrok dengan kata kunci Stata dan membuat sisa baris diurai sebagai bobot.
*-------------------------------------------------------------------------------
local base "matched == 1 & everpre_conflict_any == 0"

di _n _dup(78) "="
di "A/B/C: KOMPOSISI ESTIMAND LAWAN LOKALISASI COUNTERFACTUAL"
di _dup(78) "="

quietly reghdfe conflict_any D if `base', absorb(sv sw) vce(cluster village_code)
local bA = _b[D]
local sA = _se[D]
local pA = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local nA = e(N)
di as text "  RESULT A baseline penuh = " %8.5f `bA' " (" %7.5f `sA' ")  p=" %6.4f `pA' "  N=" `nA'

foreach k in 30 20 10 {
    capture drop _ts tsup
    gen byte _ts = (treated == 1 & cal`k' == 1)
    bysort sv: egen tsup = max(_ts)

    quietly reghdfe conflict_any D if `base' & (tsup == 1 | treated == 0), ///
        absorb(sv sw) vce(cluster village_code)
    local bB = _b[D]
    local sB = _se[D]
    local pB = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local nB = e(N)

    quietly reghdfe conflict_any D if `base' & ((tsup == 1 & treated == 1) | (treated == 0 & cal`k' == 1)), ///
        absorb(sv sw) vce(cluster village_code)
    local bC = _b[D]
    local sC = _se[D]
    local pC = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local nC = e(N)

    di as text _n "  --- caliper `k' km ---"
    di as text "  RESULT B`k' terpapar berdukungan, pembanding penuh = " %8.5f `bB' " (" %7.5f `sB' ")  p=" %6.4f `pB' "  N=" `nB'
    di as text "  RESULT C`k' terpapar berdukungan, pembanding lokal = " %8.5f `bC' " (" %7.5f `sC' ")  p=" %6.4f `pC' "  N=" `nC'
    di as text "  RESULT `k' A-B komposisi estimand      = " %8.5f `bA'-`bB'
    di as text "  RESULT `k' B-C lokalisasi counterfactual = " %8.5f `bB'-`bC'
    drop _ts tsup
}

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "SILANG: CALIPER x LUARAN WARGA, DAN x PITA MMI SEMPIT"
di _dup(78) "="
egen mcellw = group(stack_id pre_conf_m1 everpre_conflict_warga pop_t road_b pol_b)
bysort mcellw: egen htw = max(treated == 1)
bysort mcellw: egen hcw = max(treated == 0)
gen byte matchedw = (htw == 1 & hcw == 1)
foreach k in 30 20 {
    quietly reghdfe conflict_warga D if matchedw == 1 & everpre_conflict_warga == 0 & cal`k' == 1, ///
        absorb(sv sw) vce(cluster village_code)
    di as text "  RESULT warga onset, caliper `k' km = " %8.5f _b[D] " (" %7.5f _se[D] ")  p=" ///
        %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N=" e(N)
}
gen byte band_lo = (treated == 1 & mmi >= 6 & mmi < 7) | (treated == 0 & mmi >= 5 & mmi < 6)
quietly reghdfe conflict_any D if `base' & band_lo == 1, absorb(sv sw) vce(cluster village_code)
di as text "  RESULT pita [6,7) vs [5,6), tanpa caliper = " %8.5f _b[D] " (" %7.5f _se[D] ")  p=" ///
    %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N=" e(N)
foreach k in 30 20 {
    capture quietly reghdfe conflict_any D if `base' & band_lo == 1 & cal`k' == 1, ///
        absorb(sv sw) vce(cluster village_code)
    if !_rc di as text "  RESULT pita sempit, caliper `k' km = " %8.5f _b[D] " (" %7.5f _se[D] ")  p=" ///
        %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N=" e(N)
    else di as error "  pita sempit caliper `k' km gagal, rc=" _rc
}

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "GEOMETRI SAMPEL PITA SEMPIT versus SAMPEL PENUH"
di _dup(78) "="
preserve
    keep if rel == -1 & matched == 1 & everpre_conflict_any == 0
    quietly summarize d_opp_km, detail
    di as text "  sampel penuh : jarak ke desa berlawanan terdekat p50 = " %6.1f r(p50) " km"
    quietly summarize d_opp_km if band_lo == 1, detail
    di as text "  pita sempit  : jarak ke desa berlawanan terdekat p50 = " %6.1f r(p50) " km"
    foreach g in 1 0 {
        quietly summarize d_epi_km if treated == `g'
        local f = r(mean)
        quietly summarize d_epi_km if treated == `g' & band_lo == 1
        di as text "  jarak episentrum, " cond(`g'==1,"terpapar  ","pembanding") ": penuh " %6.1f `f' " km, pita sempit " %6.1f r(mean) " km"
    }
restore

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "DESAIN BIN JARAK EPISENTRUM"
di _dup(78) "="
egen edw20 = group(stack_id dbin20 wave_num)
egen edw10 = group(stack_id dbin10 wave_num)
egen epdw  = group(stack_id prov_id dbin20 wave_num)
egen edsw  = group(stack_id dbin20 sector45 wave_num)
foreach f in edw20 edw10 epdw edsw {
    capture quietly reghdfe conflict_any D if `base', absorb(sv `f') vce(cluster village_code)
    if !_rc {
        di as text "  RESULT absorb(sv `f') = " %8.5f _b[D] " (" %7.5f _se[D] ")  p=" ///
            %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) "  N=" e(N)
    }
    else di as error "  absorb(sv `f') gagal, rc=" _rc
}
quietly summarize D if `base'
local vD = r(Var)
foreach f in sw edw20 edw10 epdw edsw {
    capture quietly reghdfe D if `base', absorb(sv `f') residuals(_r)
    if !_rc {
        quietly summarize _r if `base'
        di as text "    sisa varians D di bawah absorb(sv `f') = " %6.4f r(Var)/`vD'
        drop _r
    }
}

di _n _dup(78) "="
di "81_onset_support_decomposition_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
