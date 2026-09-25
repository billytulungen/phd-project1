********************************************************************************
* 88_covariate_estimators_nb2005.do
*
* REGRESSION-ADJUSTMENT, IPW, DAN DOUBLY-ROBUST BERDAMPINGAN. [2026-09-14]
*
* Baker, Callaway, Cunningham, Goodman-Bacon dan Sant'Anna (2025), "Difference-in-
* Differences Designs: A Practitioner's Guide", Bagian 4.4 dan Tabel 7, melaporkan
* ketiga cara memasukkan kovariat berdampingan, bukan satu saja. Alasannya bukan
* kelengkapan: ketiganya bersandar pada model kerja yang BERBEDA, dan kalau
* ketiganya sepakat maka hasilnya tidak bergantung pada model kerja mana pun.
*   - regression adjustment (reg) memodelkan tren luaran untuk unit tak terpapar,
*     E[dY | X, D=0], dan bias kalau model itu salah spesifikasi.
*   - IPW memodelkan propensity score P(D=1 | X), dan bias kalau ITU yang salah.
*   - doubly robust menggabungkan keduanya dan konsisten kalau SALAH SATU benar.
*
* Paper ini selama ini hanya melaporkan dripw. Itu memang pilihan yang panduan
* rekomendasikan, tetapi melaporkannya sendirian membuat pembaca tidak bisa tahu
* apakah penyesuaian kovariatlah yang menghasilkan hasilnya. Berkas ini menjawab
* pertanyaan itu secara langsung, pada spesifikasi primer yang sama persis dengan
* 08_analysis_csdid_nb2005.do termasuk long2, untuk kedua luaran.
*
* Output: 2. log/88_covariate_estimators_nb2005.log
*         5. output/tables/tab_covariate_estimators_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/88_covariate_estimators_nb2005.log", replace text
di _dup(78) "="
di "88_covariate_estimators_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
qui count if missing(wave_num)
di as text "  baris tanpa wave_num = " r(N) "  (harus 0)"
assert r(N) == 0

tempname pf
postfile `pf' str16 outcome str8 method double att se p n ///
    using "3. temp/covariate_estimators_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach m in reg ipw dripw {
        di _n _dup(78) "-"
        di "`y'  |  method(`m')"
        di _dup(78) "-"
        set seed 42
        capture noisily csdid `y' $ctrl_base, ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(`m') notyet long2
        if _rc {
            di as error "  GAGAL `y' `m' rc=" _rc
            post `pf' ("`y'") ("`m'") (.) (.) (.) (.)
            continue
        }
        capture noisily csdid_estat simple
        if _rc {
            di as error "  csdid_estat simple gagal `y' `m' rc=" _rc
            post `pf' ("`y'") ("`m'") (.) (.) (.) (.)
            continue
        }
        matrix R = r(table)
        di as text "  RESULT `y' `m': ATT=" %9.5f R[1,1] " (SE " %8.5f R[2,1] ")" ///
            "  p=" %6.4f R[4,1] "  N=" e(N)
        post `pf' ("`y'") ("`m'") (R[1,1]) (R[2,1]) (R[4,1]) (e(N))
    }
}
postclose `pf'

use "3. temp/covariate_estimators_nb2005.dta", clear
qui count
di as text _n "  baris = " r(N) "  (harus 6: 2 luaran x 3 metode)"
assert _N == 6
qui count if missing(att)
di as text "  estimasi gagal = " r(N) "  (harus 0)"
assert r(N) == 0
list, noobs sepby(outcome)

*-------------------------------------------------------------------------------
* Tabel
*-------------------------------------------------------------------------------
capture file close fh
file open fh using "5. output/tables/tab_covariate_estimators_nb2005.tex", write replace
file write fh "% DIBANGKITKAN OTOMATIS oleh 88_covariate_estimators_nb2005.do" _n
file write fh "% JANGAN DIEDIT TANGAN." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lccc}" _n
file write fh "\toprule" _n
file write fh " & Regression & Inverse probability & Doubly \\" _n
file write fh " & adjustment & weighting & robust \\" _n
file write fh "\midrule" _n
foreach y in conflict_any conflict_warga {
    local lab = cond("`y'"=="conflict_any", "Any communal conflict", "\emph{Warga} conflict")
    local row "`lab'"
    local serow " "
    foreach m in reg ipw dripw {
        qui su att if outcome == "`y'" & method == "`m'", meanonly
        local b = r(mean)
        qui su se if outcome == "`y'" & method == "`m'", meanonly
        local s = r(mean)
        qui su p  if outcome == "`y'" & method == "`m'", meanonly
        local pp = r(mean)
        local st = cond(`pp'<0.01,"***",cond(`pp'<0.05,"**",cond(`pp'<0.1,"*","")))
        * [2026-09-14] Penggabungan string di Stata menuntut `local x = ...`.
        * Tanpa tanda sama dengan, `local row "..." + string(...)` adalah sintaks
        * tidak sah dan seluruh blok penulisan tabel mati rc=198, meninggalkan
        * berkas .tex berukuran nol sementara estimasinya sendiri sudah benar.
        local row = "`row' & \(" + string(`b', "%7.4f") + "\)\sym{`st'}"
        local serow = "`serow' & (\(" + string(`s', "%6.4f") + "\))"
    }
    file write fh "`row' \\" _n
    file write fh "`serow' \\" _n
}
qui su n if method == "dripw" & outcome == "conflict_any", meanonly
local NN = r(mean)
file write fh "\addlinespace" _n
file write fh "Observations & \multicolumn{3}{c}{" %9.0fc (`NN') "} \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{4}{p{0.90\textwidth}}{\footnotesize \textit{Notes:} Callaway--Sant'Anna" _n
file write fh " aggregate ATT on the preferred sample (always-treated cohort excluded; the estimator" _n
file write fh " cannot absorb province-by-wave effects), not-yet-treated controls, \texttt{long2}" _n
file write fh " base period, baseline covariates fixed at the 2005 wave. The three columns differ" _n
file write fh " only in how those covariates enter. Regression adjustment models the untreated" _n
file write fh " outcome trend given covariates and is biased if that working model is wrong;" _n
file write fh " inverse probability weighting models the propensity score instead and is biased" _n
file write fh " if \emph{that} model is wrong; the doubly robust estimator combines the two and" _n
file write fh " is consistent if either is correct. Reporting all three follows" _n
file write fh " \citet{baker_et_al2025}: agreement across the columns means the estimate does not" _n
file write fh " rest on any one working model. Standard errors are analytical, based on the" _n
file write fh " Callaway--Sant'Anna influence function and clustered at the village." _n
file write fh " \sym{*} p\(<\)0.1, \sym{**} p\(<\)0.05, \sym{***} p\(<\)0.01.}\\" _n
file write fh "\end{tabular}" _n
file close fh
di as text _n "  ditulis: 5. output/tables/tab_covariate_estimators_nb2005.tex"

di _n _dup(78) "="
di "88_covariate_estimators_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
