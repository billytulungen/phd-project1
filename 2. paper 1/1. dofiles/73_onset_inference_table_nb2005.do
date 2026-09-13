********************************************************************************
* 73_onset_inference_table_nb2005.do
*
* Margin konflik pertama kali: seluruh pilihan inferensi dan definisi sampel
* dalam satu tabel, termasuk yang tidak menguntungkan.
*
* Latar. Paper melaporkan margin ini dengan dua angka: estimasi terkumpul
* terpadan +0,0070 (klaster desa) dan agregasi tingkat gempa +0,0078 dengan
* block bootstrap. Dua hal belum dilaporkan dan keduanya akan diminta referee.
* Pertama, wild cluster bootstrap pada klaster gempa, permintaan default begitu
* jumlah klaster hanya 24. Kedua, definisi himpunan berisiko: spesifikasi
* sekarang mengunci riwayat konflik pada tingkat desa dari dua gelombang
* pra-paparan lalu mempertahankan seluruh gelombang, sehingga gelombang
* kelanjutan pasca-konflik-pertama ikut masuk. Bazzi & Blattman (2014)
* mendefinisikannya pada tingkat observasi: semua gelombang damai plus gelombang
* konflik pertama.
*
* Tabel ini melaporkan keduanya secara bersilang, ditambah uji selisih antara
* margin pertama kali dan margin kelanjutan yang selama ini tidak pernah
* diuji formal, dan versi tanpa pemadanan pada outcome pra-perlakuan.
*
* Catatan definisi pemadanan. Panel A, C, dan D memakai sel halus
* (gempa x konflik gelombang terakhir x riwayat x tersil populasi x jalan x pos
* polisi), sama seperti 72. Panel B memakai sel kasar (gempa x konflik gelombang
* terakhir), sama seperti 70, supaya sebanding dengan angka yang sudah tercetak.
*
* Output: 5. output/tables/tab_onset_inference_nb2005.tex (disalin ke 6. paper)
*         2. log/73_onset_inference_table_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/73_onset_inference_table_nb2005.log", replace text
di _dup(78) "="
di "73_onset_inference_table_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*===============================================================================
* 0. PANEL DASAR
*===============================================================================
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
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
keep id_parent_2003 village_code wave_num conflict_any pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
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

gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}

* himpunan berisiko: belum ada konflik pada gelombang mana pun sebelumnya
sort sv rel
by sv: gen int cum_prior = sum(conflict_any) - conflict_any
gen byte atrisk = (cum_prior == 0)

* sel kasar (Panel B, seperti 70)
egen cellB = group(stack_id pre_conf_m1)
bysort cellB: egen hasB_t = max(treated)
bysort cellB: egen hasB_c = max(1 - treated)
gen byte matchedB = (hasB_t == 1 & hasB_c == 1)
qui count if missing(cellB)
di as text "  baris sel kosong (cellB) = " r(N)
replace matchedB = 0 if missing(cellB)

* sel halus (Panel A/C/D, seperti 72)
gen byte isbase = (rel == -1)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
gen byte hasfine = !missing(pre_conf_m1)
egen cellA = group(stack_id pre_conf_m1 ever_pre pop_t road_b pol_b)
bysort cellA: egen hasA_t = max(treated == 1)
bysort cellA: egen hasA_c = max(treated == 0)
gen byte matchedA = (hasA_t == 1 & hasA_c == 1) & hasfine == 1
qui count if missing(cellA)
di as text "  baris sel kosong (cellA) = " r(N)
replace matchedA = 0 if missing(cellA)
gen byte grp = ever_pre
egen gsw = group(grp sw)

tempfile BASE
save `BASE', replace

*===============================================================================
* PANEL A. Estimasi terkumpul terpadan, tiga pilihan inferensi, dua sampel
*===============================================================================
di _n _dup(78) "="
di "PANEL A"
di _dup(78) "="
foreach v in 1 2 {
    use `BASE', clear
    keep if matchedA == 1 & ever_pre == 0
    if `v' == 2 keep if atrisk == 1

    qui reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
    local A_b`v'  = _b[D]
    local A_sev`v' = _se[D]
    local A_pv`v' = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local A_N`v'  = e(N)
    di as text "  A`v' village  = " %9.5f `A_b`v'' " (" %8.5f `A_sev`v'' ") p=" %6.4f `A_pv`v'' " N=" `A_N`v''

    qui reghdfe conflict_any D, absorb(sv sw) vce(cluster stack_id)
    local A_seq`v' = _se[D]
    local A_pq`v'  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local A_ncl`v' = e(N_clust)
    di as text "  A`v' quake    = " %9.5f _b[D] " (" %8.5f `A_seq`v'' ") p=" %6.4f `A_pq`v'' " G=" `A_ncl`v''

    qui areg conflict_any D i.sw, absorb(sv) cluster(stack_id)
    capture noisily boottest (D = 0), reps(9999) weighttype(webb) nograph seed(20260906)
    if !_rc {
        local A_pw`v' = r(p)
        matrix CIW = r(CI)
        local A_wlo`v' = CIW[1,1]
        local A_whi`v' = CIW[1,2]
        di as text "  A`v' wild     = p " %6.4f `A_pw`v'' "  CI [" %8.5f `A_wlo`v'' ", " %8.5f `A_whi`v'' "]"
    }
    else {
        local A_pw`v' = .
        local A_wlo`v' = .
        local A_whi`v' = .
        di as error "  A`v' boottest gagal rc=" _rc
    }
}

*===============================================================================
* PANEL A (lanjutan). Uji randomisasi dalam-gempa, dibaca dari berkas draw yang
* dihasilkan 74_onset_randomization_inference, supaya tabel ini tidak menjalankan
* ulang 500 regresi.
*===============================================================================
local RI_p   = .
local RI_p95 = .
capture confirm file "3. temp/onset_ri_draws.dta"
if _rc {
    di as error "  onset_ri_draws.dta tidak ada; jalankan 74 lebih dulu."
}
else {
    preserve
        use "3. temp/onset_ri_draws.dta", clear
        qui count
        local RI_nd = r(N)
        qui count if bdraw >= `A_b1'
        local RI_ge = r(N)
        local RI_p  = max(`RI_ge'/`RI_nd', 1/`RI_nd')
        _pctile bdraw, p(95)
        local RI_p95 = r(r1)
        di as text "  RI: draw = `RI_nd'  draw>=aktual = `RI_ge'  p (batas 1/B) = " %6.4f `RI_p' ///
            "   persentil 95 null = " %8.5f `RI_p95'
    restore
}

*===============================================================================
* PANEL B. Agregasi tingkat gempa, block bootstrap, dua sampel
*===============================================================================
di _n _dup(78) "="
di "PANEL B"
di _dup(78) "="
foreach v in 1 2 {
    use `BASE', clear
    keep if matchedB == 1 & ever_pre == 0
    if `v' == 2 keep if atrisk == 1
    qui levelsof stack_id, local(SL)
    tempfile MD
    save `MD', replace
    tempname EB
    postfile `EB' double sid double b_e double n_treat using "3. temp/onset_ev_t73_`v'.dta", replace
    foreach s of local SL {
        use `MD', clear
        keep if stack_id == `s'
        qui count if treated == 1 & post == 0
        local nt = r(N)
        if `nt' < 10 continue
        capture reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
        if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
            di as error "  gempa dilewati, rc=" _rc
            continue
        }
        post `EB' (`s') (_b[D]) (`nt')
    }
    postclose `EB'

    use "3. temp/onset_ev_t73_`v'.dta", clear
    qui count
    local B_nev`v' = r(N)
    qui summ b_e [aw=n_treat]
    local B_wtd`v' = r(mean)
    qui summ b_e
    local B_eq`v' = r(mean)
    qui ttest b_e == 0
    local B_eqp`v' = r(p)
    qui count if b_e > 0
    local B_pos`v' = r(N)

    local lomin = 99
    local lomax = -99
    forvalues i = 1/`B_nev`v'' {
        qui summ b_e [aw=n_treat] if _n != `i'
        if r(mean) < `lomin' local lomin = r(mean)
        if r(mean) > `lomax' local lomax = r(mean)
    }
    local B_lo`v' = `lomin'
    local B_hi`v' = `lomax'

    tempfile bd
    tempname bpf
    postfile `bpf' double tb using `bd', replace
    set seed 42
    local B = 2000
    forvalues b = 1/`B' {
        preserve
            bsample
            qui summ b_e [aw=n_treat]
            post `bpf' (r(mean))
        restore
    }
    postclose `bpf'
    use `bd', clear
    qui summ tb
    local B_se`v' = r(sd)
    _pctile tb, p(2.5 97.5)
    local B_cl`v' = r(r1)
    local B_ch`v' = r(r2)
    qui count if tb <= 0
    local B_p`v' = 2*min(r(N)/`B', 1 - r(N)/`B')
    di as text "  B`v' wtd=" %8.5f `B_wtd`v'' " se=" %8.5f `B_se`v'' " p=" %6.4f `B_p`v'' ///
        " CI[" %8.5f `B_cl`v'' "," %8.5f `B_ch`v'' "] LOO[" %8.5f `B_lo`v'' "," %8.5f `B_hi`v'' "]" ///
        " eq=" %8.5f `B_eq`v'' " eqp=" %6.4f `B_eqp`v'' " pos=" `B_pos`v'' "/" `B_nev`v''
}

*===============================================================================
* PANEL C. Selisih antara margin pertama kali dan margin kelanjutan.
* Efek tetap dijaga spesifik-lengan: sv sudah bersarang dalam lengan, sw dibuat
* per lengan. Koefisiennya karena itu identik dengan dua regresi terpisah.
*===============================================================================
di _n _dup(78) "="
di "PANEL C"
di _dup(78) "="
use `BASE', clear
keep if matchedA == 1 & (grp == 1 | atrisk == 1)

qui reghdfe conflict_any i.grp#c.D, absorb(sv gsw) vce(cluster village_code)
local C_a0 = _b[0.grp#c.D]
local C_a1 = _b[1.grp#c.D]
local C_s0 = _se[0.grp#c.D]
local C_s1 = _se[1.grp#c.D]
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
local C_d = r(estimate)
local C_dsev = r(se)
local C_dpv  = r(p)
di as text "  C village = " %9.5f `C_d' " (" %8.5f `C_dsev' ") p=" %6.4f `C_dpv'

qui reghdfe conflict_any i.grp#c.D, absorb(sv gsw) vce(cluster stack_id)
qui lincom _b[1.grp#c.D] - _b[0.grp#c.D]
local C_dseq = r(se)
local C_dpq  = r(p)
di as text "  C quake   = " %9.5f r(estimate) " (" %8.5f `C_dseq' ") p=" %6.4f `C_dpq'

gen D0 = D * (grp == 0)
gen D1 = D * (grp == 1)
qui areg conflict_any D0 D1 i.gsw, absorb(sv) cluster(stack_id)
capture noisily boottest (D1 - D0 = 0), reps(9999) weighttype(webb) nograph seed(20260906)
if !_rc {
    local C_dpw = r(p)
    matrix CIC = r(CI)
    local C_wlo = CIC[1,1]
    local C_whi = CIC[1,2]
    di as text "  C wild    = p " %6.4f `C_dpw' " CI [" %8.5f `C_wlo' "," %8.5f `C_whi' "]"
}
else {
    local C_dpw = .
    local C_wlo = .
    local C_whi = .
}

*===============================================================================
* PANEL D. TANPA pemadanan sama sekali, hanya dibelah menurut ever_pre
*===============================================================================
di _n _dup(78) "="
di "PANEL D"
di _dup(78) "="
use `BASE', clear
qui reghdfe conflict_any D if ever_pre == 0, absorb(sv sw) vce(cluster village_code)
local D_o = _b[D]
local D_ose = _se[D]
local D_op = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
qui reghdfe conflict_any D if ever_pre == 1, absorb(sv sw) vce(cluster village_code)
local D_c = _b[D]
local D_cse = _se[D]
local D_cp = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
di as text "  D onset=" %9.5f `D_o' " (" %8.5f `D_ose' ") p=" %6.4f `D_op' ///
    "  cont=" %9.5f `D_c' " (" %8.5f `D_cse' ") p=" %6.4f `D_cp'

* berapa besar masalah risk set
use `BASE', clear
qui count if matchedA == 1 & ever_pre == 0
local RS_all = r(N)
qui count if matchedA == 1 & ever_pre == 0 & atrisk == 0
local RS_drop = r(N)
local RS_sh = 100*`RS_drop'/`RS_all'
di as text "  risk set: " `RS_drop' " dari " `RS_all' " (" %4.2f `RS_sh' " persen) dibuang"

*===============================================================================
* TULIS TABEL
*===============================================================================
capture mkdir "5. output/tables"
tempname fh
file open `fh' using "5. output/tables/tab_onset_inference_nb2005.tex", write replace text
file write `fh' "% tab_onset_inference_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/73_onset_inference_table_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcc}" _n
file write `fh' "\toprule" _n
file write `fh' " & All pre-quake-peaceful & Risk set: waves \\" _n
file write `fh' " & village-waves & up to first episode \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{3}{l}{\textit{Panel A. Pooled matched estimate, alternative inference}} \\" _n
file write `fh' "Estimate & " %7.4f (`A_b1') " & " %7.4f (`A_b2') " \\" _n
file write `fh' "\quad Village clustered & (" %6.4f (`A_sev1') ") & (" %6.4f (`A_sev2') ") \\" _n
file write `fh' "\quad\quad \(p\) & " %5.3f (`A_pv1') " & " %5.3f (`A_pv2') " \\" _n
file write `fh' "\quad Earthquake clustered & (" %6.4f (`A_seq1') ") & (" %6.4f (`A_seq2') ") \\" _n
file write `fh' "\quad\quad \(p\) & " %5.3f (`A_pq1') " & " %5.3f (`A_pq2') " \\" _n
file write `fh' "\quad Wild cluster bootstrap \(p\) & " %5.3f (`A_pw1') " & " %5.3f (`A_pw2') " \\" _n
file write `fh' "\quad\quad 95\% CI & [" %6.4f (`A_wlo1') ", " %6.4f (`A_whi1') "] & [" %6.4f (`A_wlo2') ", " %6.4f (`A_whi2') "] \\" _n
file write `fh' "\quad Within-earthquake randomization \(p\) & \$<\$" %5.3f (`RI_p') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "\quad\quad null 95th percentile & " %7.4f (`RI_p95') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "Observations & " %9.0fc (`A_N1') " & " %9.0fc (`A_N2') " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{3}{l}{\textit{Panel B. Earthquake-level aggregation, block bootstrap}} \\" _n
file write `fh' "Treated-village-weighted mean & " %7.4f (`B_wtd1') " & " %7.4f (`B_wtd2') " \\" _n
file write `fh' "\quad Block bootstrap SE & (" %6.4f (`B_se1') ") & (" %6.4f (`B_se2') ") \\" _n
file write `fh' "\quad\quad \(p\) & " %5.3f (`B_p1') " & " %5.3f (`B_p2') " \\" _n
file write `fh' "\quad 95\% CI & [" %6.4f (`B_cl1') ", " %6.4f (`B_ch1') "] & [" %6.4f (`B_cl2') ", " %6.4f (`B_ch2') "] \\" _n
file write `fh' "\quad Leave-one-earthquake-out & [" %6.4f (`B_lo1') ", " %6.4f (`B_hi1') "] & [" %6.4f (`B_lo2') ", " %6.4f (`B_hi2') "] \\" _n
file write `fh' "Equal-event mean & " %7.4f (`B_eq1') " & " %7.4f (`B_eq2') " \\" _n
file write `fh' "\quad \(p\) & " %5.3f (`B_eqp1') " & " %5.3f (`B_eqp2') " \\" _n
file write `fh' "Earthquakes (positive) & " (`B_nev1') " (" (`B_pos1') ") & " (`B_nev2') " (" (`B_pos2') ") \\" _n
file write `fh' "\addlinespace" _n
* DITAMBAHKAN 2026-09-08. Nilai Panel C dan D dulu hanya ditulis ke tabel tanpa
* dicetak ke log, sehingga replikator tidak bisa memverifikasi tabelnya dari log.
* Ditemukan oleh coverage/verify_manuscript.py.
di as text _n "  TEXT panelC_first    = " %7.4f `C_a0' " (" %6.4f `C_s0' ")"
di as text "  TEXT panelC_cont     = " %7.4f `C_a1' " (" %6.4f `C_s1' ")"
di as text "  TEXT panelD_first    = " %7.4f `D_o' " (" %6.4f `D_ose' ")  p = " %5.3f `D_op'
di as text "  TEXT panelD_cont     = " %7.4f `D_c' " (" %6.4f `D_cse' ")  p = " %5.3f `D_cp'

file write `fh' "\multicolumn{3}{l}{\textit{Panel C. First-time versus continuation margin, difference}} \\" _n
file write `fh' "First-time margin & \multicolumn{2}{c}{" %7.4f (`C_a0') " (" %6.4f (`C_s0') ")} \\" _n
file write `fh' "Continuation margin & \multicolumn{2}{c}{" %7.4f (`C_a1') " (" %6.4f (`C_s1') ")} \\" _n
file write `fh' "Difference & \multicolumn{2}{c}{" %7.4f (`C_d') "} \\" _n
file write `fh' "\quad Village clustered \(p\) & \multicolumn{2}{c}{" %5.3f (`C_dpv') "} \\" _n
file write `fh' "\quad Earthquake clustered \(p\) & \multicolumn{2}{c}{" %5.3f (`C_dpq') "} \\" _n
file write `fh' "\quad Wild cluster bootstrap \(p\) & \multicolumn{2}{c}{" %5.3f (`C_dpw') "} \\" _n
file write `fh' "\addlinespace" _n
* [2026-09-13] Label Panel D diperbaiki. Blok ini tidak membuang pemadanan pada
* outcome pra-periode saja: ia tidak memakai matchedA sama sekali (baris 331),
* jadi sampelnya sepenuhnya TIDAK dipadankan, hanya dibelah menurut ever_pre.
* Menyebutnya "tanpa pemadanan pada outcome pra-perlakuan" menyiratkan sel padanan
* yang lain masih berlaku, dan itu tidak benar.
file write `fh' "\multicolumn{3}{l}{\textit{Panel D. No matching at all, split by pre-exposure conflict}} \\" _n
file write `fh' "First-time margin & \multicolumn{2}{c}{" %7.4f (`D_o') " (" %6.4f (`D_ose') "), \(p = \)" %5.3f (`D_op') "} \\" _n
file write `fh' "Continuation margin & \multicolumn{2}{c}{" %7.4f (`D_c') " (" %6.4f (`D_cse') "), \(p = \)" %5.3f (`D_cp') "} \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\end{tabular}" _n
file close `fh'

* Salinan ke "6. paper/tables/" dilakukan di luar Stata, mengikuti pipeline
* Stata -> 5. output/tables -> copy -> 6. paper/tables.

* nilai untuk teks naskah, supaya tidak ada angka yang diketik tangan
di _n _dup(78) "="
di "NILAI UNTUK TEKS"
di _dup(78) "="
di as text "  TEXT riskset_dropped_n     = " `RS_drop'
di as text "  TEXT riskset_total_n       = " `RS_all'
di as text "  TEXT riskset_dropped_pct   = " %4.2f `RS_sh'
di as text "  TEXT wild_p_current        = " %5.3f `A_pw1'
di as text "  TEXT wild_p_riskset        = " %5.3f `A_pw2'
di as text "  TEXT agg_p_current         = " %5.3f `B_p1'
di as text "  TEXT agg_p_riskset         = " %5.3f `B_p2'
di as text "  TEXT contrast              = " %7.4f `C_d'
di as text "  TEXT contrast_p_village    = " %5.3f `C_dpv'
di as text "  TEXT contrast_p_quake      = " %5.3f `C_dpq'
di as text "  TEXT contrast_p_wild       = " %5.3f `C_dpw'

di _n _dup(78) "="
di "73_onset_inference_table_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
