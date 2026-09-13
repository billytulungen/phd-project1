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
keep event_id id_parent_2003 d_epi_km d_opp_km cal30 cal20 cal10 sector45 dbin10 dbin20 cell25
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
* [2026-09-11] Populasi dasar 2005, DIHITUNG SEBELUM JENDELA DIPOTONG.
*
* BPS berhenti menyebarkan populasi desa sesudah PODES 2011, jadi `pop` kosong
* secara struktural dari 2014. Untuk gempa dengan e_onset >= 6, rel = -1 jatuh di
* 2014 atau sesudahnya, sehingga base_pop kosong, pop_t kosong, `egen group()`
* mengembalikan mcell KOSONG, dan `bysort mcell` memperlakukan SELURUH baris
* ber-mcell-kosong sebagai SATU kelompok. Tiap desa di kohort 2018, 2021, dan
* 2024 lalu otomatis "lolos common support" tanpa pernah dipadankan.
*
* Nilai ini WAJIB dihitung sebelum `keep if inrange(rel, ...)`: sesudah jendela
* dipotong, gelombang 2005 sudah tidak ada lagi untuk kohort akhir dan cacatnya
* terulang. Dikunci ke village_code karena populasi atribut desa, bukan gempa.
gen double _p05 = pop if wave_num == 2
bysort village_code: egen base_pop05 = max(_p05)
drop _p05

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
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
egen mcell = group(stack_id pre_conf_m1 everpre_conflict_any pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)
qui count if missing(mcell)
di as text "  baris sel kosong (mcell) = " r(N)
replace matched = 0 if missing(mcell)

* [2026-09-13] PENJAGA SEL KOSONG. `egen group()` mengembalikan MISSING kalau
* salah satu komponen kosong, dan `bysort` lalu memperlakukan SELURUH baris
* ber-sel-kosong sebagai SATU kelompok lintas gempa, yang otomatis memuat
* treated dan kontrol sehingga lolos common support tanpa pernah dipadankan.
* Asersi pop_t hanya menutup populasi; road_b dan pol_b didefinisikan
* `if !missing(...)` sehingga tetap bisa kosong. Ini menutup sisanya.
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
    capture drop _ts
    capture drop tsup
    gen byte _ts = (treated == 1 & cal`k' == 1)
    bysort sv: egen tsup = max(_ts)

    quietly reghdfe conflict_any D if `base' & (tsup == 1 | treated == 0), ///
        absorb(sv sw) vce(cluster village_code)
    local bB`k' = _b[D]
    local sB`k' = _se[D]
    local pB`k' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local nB`k' = e(N)

    quietly reghdfe conflict_any D if `base' & ((tsup == 1 & treated == 1) | (treated == 0 & cal`k' == 1)), ///
        absorb(sv sw) vce(cluster village_code)
    local bC`k' = _b[D]
    local sC`k' = _se[D]
    local pC`k' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local nC`k' = e(N)

    di as text _n "  --- caliper `k' km ---"
    di as text "  RESULT B`k' terpapar berdukungan, pembanding penuh = " %8.5f `bB`k'' " (" %7.5f `sB`k'' ")  p=" %6.4f `pB`k'' "  N=" `nB`k''
    di as text "  RESULT C`k' terpapar berdukungan, pembanding lokal = " %8.5f `bC`k'' " (" %7.5f `sC`k'' ")  p=" %6.4f `pC`k'' "  N=" `nC`k''
    local dAB`k' = `bA' - `bB`k''
    local dBC`k' = `bB`k'' - `bC`k''
    di as text "  RESULT `k' A-B komposisi estimand      = " %8.5f `dAB`k''
    di as text "  RESULT `k' B-C lokalisasi counterfactual = " %8.5f `dBC`k''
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
qui count if missing(mcellw)
di as text "  baris sel kosong (mcellw) = " r(N)
replace matchedw = 0 if missing(mcellw)
quietly reghdfe conflict_warga D if matchedw == 1 & everpre_conflict_warga == 0, ///
    absorb(sv sw) vce(cluster village_code)
local bw_full = _b[D]
local sw_full = _se[D]
local pw_full = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
di as text "  RESULT warga onset, tanpa caliper = " %8.5f `bw_full' " (" %7.5f `sw_full' ")  p=" %6.4f `pw_full'
foreach k in 30 20 {
    quietly reghdfe conflict_warga D if matchedw == 1 & everpre_conflict_warga == 0 & cal`k' == 1, ///
        absorb(sv sw) vce(cluster village_code)
    local bw`k' = _b[D]
    local sw`k' = _se[D]
    local pw`k' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    di as text "  RESULT warga onset, caliper `k' km = " %8.5f `bw`k'' " (" %7.5f `sw`k'' ")  p=" %6.4f `pw`k'' "  N=" e(N)
}
gen byte band_lo = (treated == 1 & mmi >= 6 & mmi < 7) | (treated == 0 & mmi >= 5 & mmi < 6)
quietly reghdfe conflict_any D if `base' & band_lo == 1, absorb(sv sw) vce(cluster village_code)
local bband = _b[D]
local sband = _se[D]
local pband = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
di as text "  RESULT pita [6,7) vs [5,6), tanpa caliper = " %8.5f `bband' " (" %7.5f `sband' ")  p=" %6.4f `pband' "  N=" e(N)
foreach k in 30 20 {
    capture quietly reghdfe conflict_any D if `base' & band_lo == 1 & cal`k' == 1, ///
        absorb(sv sw) vce(cluster village_code)
    if !_rc {
        local bbd`k' = _b[D]
        local sbd`k' = _se[D]
        local pbd`k' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
        di as text "  RESULT pita sempit, caliper `k' km = " %8.5f `bbd`k'' " (" %7.5f `sbd`k'' ")  p=" %6.4f `pbd`k'' "  N=" e(N)
    }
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
        local b_`f' = _b[D]
        local s_`f' = _se[D]
        local p_`f' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
        local n_`f' = e(N)
        di as text "  RESULT absorb(sv `f') = " %8.5f `b_`f'' " (" %7.5f `s_`f'' ")  p=" %6.4f `p_`f'' "  N=" `n_`f''
    }
    else di as error "  absorb(sv `f') gagal, rc=" _rc
}

*-------------------------------------------------------------------------------
* SPESIFIKASI TAMBAHAN yang ada di 80 tetapi belum di sini, supaya seluruh batere
* spasial muat dalam satu tabel sebagaimana diminta.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "SPESIFIKASI PELENGKAP"
di _dup(78) "="
egen spw = group(stack_id prov_id wave_num)
capture drop cellid
capture drop scw
egen cellid = group(stack_id cell25)
egen scw = group(cellid wave_num)

* provinsi sama: sel padanan dibangun ulang dengan provinsi
capture drop mcellp
capture drop htp
capture drop hcp
capture drop matchedp
egen mcellp = group(stack_id prov_id pre_conf_m1 everpre_conflict_any pop_t road_b pol_b)
bysort mcellp: egen htp = max(treated == 1)
bysort mcellp: egen hcp = max(treated == 0)
gen byte matchedp = (htp == 1 & hcp == 1)
qui count if missing(mcellp)
di as text "  baris sel kosong (mcellp) = " r(N)
replace matchedp = 0 if missing(mcellp)
quietly reghdfe conflict_any D if matchedp == 1 & everpre_conflict_any == 0, ///
    absorb(sv sw) vce(cluster village_code)
local b_prov = _b[D]
local s_prov = _se[D]
local p_prov = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local n_prov = e(N)
di as text "  RESULT provinsi sama = " %8.5f `b_prov' " (" %7.5f `s_prov' ")  p=" %6.4f `p_prov' "  N=" `n_prov'

foreach f in spw scw {
    quietly reghdfe conflict_any D if `base', absorb(sv `f') vce(cluster village_code)
    local b_`f' = _b[D]
    local s_`f' = _se[D]
    local p_`f' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local n_`f' = e(N)
    di as text "  RESULT absorb(sv `f') = " %8.5f `b_`f'' " (" %7.5f `s_`f'' ")  p=" %6.4f `p_`f'' "  N=" `n_`f''
}

* sisa varians perlakuan untuk tiap penyerapan
quietly summarize D if `base'
local vD = r(Var)
foreach f in sw spw scw edw20 edw10 epdw edsw {
    quietly reghdfe D if `base', absorb(sv `f') residuals(_rr)
    quietly summarize _rr if `base'
    local rv_`f' = r(Var)/`vD'
    drop _rr
}
* untuk kolom caliper, sisa varians dihitung pada subsampelnya
foreach k in 30 20 10 {
    quietly summarize D if `base' & cal`k' == 1
    local vk = r(Var)
    quietly reghdfe D if `base' & cal`k' == 1, absorb(sv sw) residuals(_rr)
    quietly summarize _rr if `base' & cal`k' == 1
    local rv_cal`k' = r(Var)/`vk'
    drop _rr
}

*-------------------------------------------------------------------------------
* TABEL
*-------------------------------------------------------------------------------
capture program drop _st
program define _st, rclass
    args p
    local s ""
    if `p' < 0.10 local s "*"
    if `p' < 0.05 local s "**"
    if `p' < 0.01 local s "***"
    return local s "`s'"
end

tempname fh
file open `fh' using "5. output/tables/tab_onset_spatial_nb2005.tex", write replace text
file write `fh' "% tab_onset_spatial_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/81_onset_support_decomposition_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\setlength{\tabcolsep}{4pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.46\textwidth}cccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' " & Estimate & (SE) & \$p\$ & Residual \\" _n
file write `fh' " & & & & \$D\$ variance \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel A. First-time margin under increasingly local comparison sets}} \\" _n

_st `pA'
file write `fh' "Baseline: same earthquake \$\times\$ wave & " %7.4f (`bA') "\$^{`r(s)'}\$ & (" %6.4f (`sA') ") & " %5.3f (`pA') " & " %5.3f (`rv_sw') " \\" _n
_st `p_prov'
file write `fh' "\quad and same province & " %7.4f (`b_prov') "\$^{`r(s)'}\$ & (" %6.4f (`s_prov') ") & " %5.3f (`p_prov') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{5}{l}{\quad\textit{Nearest opposite-status village within}} \\" _n
foreach k in 30 20 10 {
    _st `pC`k''
    file write `fh' "\quad\quad `k' km & " %7.4f (`bC`k'') "\$^{`r(s)'}\$ & (" %6.4f (`sC`k'') ") & " %5.3f (`pC`k'') " & " %5.3f (`rv_cal`k'') " \\" _n
}
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{5}{l}{\quad\textit{Absorbing local geography instead of restricting the sample}} \\" _n
_st `p_spw'
file write `fh' "\quad\quad Earthquake \$\times\$ province & " %7.4f (`b_spw') "\$^{`r(s)'}\$ & (" %6.4f (`s_spw') ") & " %5.3f (`p_spw') " & " %5.3f (`rv_spw') " \\" _n
_st `p_scw'
file write `fh' "\quad\quad Earthquake \$\times\$ 25 km cell & " %7.4f (`b_scw') "\$^{`r(s)'}\$ & (" %6.4f (`s_scw') ") & " %5.3f (`p_scw') " & " %5.3f (`rv_scw') " \\" _n
_st `p_edw20'
file write `fh' "\quad\quad Earthquake \$\times\$ 20 km distance bin & " %7.4f (`b_edw20') "\$^{`r(s)'}\$ & (" %6.4f (`s_edw20') ") & " %5.3f (`p_edw20') " & " %5.3f (`rv_edw20') " \\" _n
_st `p_epdw'
file write `fh' "\quad\quad \quad and province & " %7.4f (`b_epdw') "\$^{`r(s)'}\$ & (" %6.4f (`s_epdw') ") & " %5.3f (`p_epdw') " & " %5.3f (`rv_epdw') " \\" _n
_st `p_edsw'
file write `fh' "\quad\quad \quad and 45\$^\circ\$ bearing sector & " %7.4f (`b_edsw') "\$^{`r(s)'}\$ & (" %6.4f (`s_edsw') ") & " %5.3f (`p_edsw') " & " %5.3f (`rv_edsw') " \\" _n
file write `fh' "\addlinespace" _n

file write `fh' "\multicolumn{5}{l}{\textit{Panel B. What the caliper changes: estimand composition or counterfactual}} \\" _n
foreach k in 30 20 10 {
    file write `fh' "\quad `k' km: (A) full sample & " %7.4f (`bA') " & & & \\" _n
    file write `fh' "\quad\quad (B) local support, all controls & " %7.4f (`bB`k'') " & (" %6.4f (`sB`k'') ") & " %5.3f (`pB`k'') " & \\" _n
    file write `fh' "\quad\quad (C) same treated, local controls & " %7.4f (`bC`k'') " & (" %6.4f (`sC`k'') ") & " %5.3f (`pC`k'') " & \\" _n
    file write `fh' "\quad\quad A \$-\$ B, estimand composition & " %7.4f (`dAB`k'') " & & & \\" _n
    file write `fh' "\quad\quad B \$-\$ C, localising the counterfactual & " %7.4f (`dBC`k'') " & & & \\" _n
    file write `fh' "\addlinespace" _n
}

file write `fh' "\multicolumn{5}{l}{\textit{Panel C. The same restrictions on cleaner objects}} \\" _n
_st `pw_full'
file write `fh' "\emph{Warga} onset, no caliper & " %7.4f (`bw_full') "\$^{`r(s)'}\$ & (" %6.4f (`sw_full') ") & " %5.3f (`pw_full') " & \\" _n
foreach k in 30 20 {
    _st `pw`k''
    file write `fh' "\quad within `k' km & " %7.4f (`bw`k'') "\$^{`r(s)'}\$ & (" %6.4f (`sw`k'') ") & " %5.3f (`pw`k'') " & \\" _n
}
_st `pband'
file write `fh' "MMI \$[6,7)\$ against \$[5,6)\$, no caliper & " %7.4f (`bband') "\$^{`r(s)'}\$ & (" %6.4f (`sband') ") & " %5.3f (`pband') " & \\" _n
foreach k in 30 20 {
    if "`bbd`k''" != "" {
        _st `pbd`k''
        file write `fh' "\quad within `k' km & " %7.4f (`bbd`k'') "\$^{`r(s)'}\$ & (" %6.4f (`sbd`k'') ") & " %5.3f (`pbd`k'') " & \\" _n
    }
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.86\textwidth}}{\footnotesize All rows estimate the effect of first exposure on villages with no conflict recorded in any earlier observed wave, absorbing stack-by-village effects and clustering at the village. The last column reports the share of treatment variance surviving the stated absorption, relative to the same sample under village and stack-by-wave effects: it is the power cost of each restriction. Panel B separates the two things a distance caliper does at once. Row (B) keeps only treated villages that have a comparison village within the stated distance but leaves the comparison set unrestricted, so B against A isolates the change in which treated villages enter. Row (C) then restricts the comparison set as well, so C against B isolates the change in counterfactual. Panel C repeats the exercise on the definition-stable \emph{warga} outcome and on the narrow intensity contrast. Geophysical site conditions (Vs30, elevation, slope) are not observed in this project, so the local comparison here is geometric rather than fully geophysical. \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di _n "  tabel ditulis ke 5. output/tables/tab_onset_spatial_nb2005.tex"

di _n _dup(78) "="
di "81_onset_support_decomposition_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
