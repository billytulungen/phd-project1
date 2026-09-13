********************************************************************************
* 84_onset_placebo_timing_nb2005.do
*
* CELAH YANG DITUTUP. Semua plasebo di paper menguji LEVEL atau menguji kebetulan:
* lead ke depan, relokasi tapak, permutasi dalam gempa. Tidak satu pun menguji
* konfonding pada perbandingan ONSET itu sendiri. Itu masalah, karena pada lengan
* onset luaran pra-perlakuan nol menurut konstruksi, sehingga desainnya mendekati
* lintas-seksi dan justru di situ konfonding paling mungkin masuk.
*
* UJINYA. Geser paparan mundur satu gelombang dan jalankan desain yang sama
* SELURUHNYA DI DALAM periode pra-paparan. Desa dihitung tanpa riwayat kalau tidak
* melaporkan konflik sampai rel = -2, lalu "onset" diukur pada rel = -1, yaitu
* gelombang terakhir SEBELUM gempa. Kalau desa yang kelak terpapar sudah lebih
* mungkin memulai konflik sebelum gempanya datang, koefisien ini positif dan
* margin utamanya tercemar. Nol di sini adalah bagian yang selama ini hilang.
*
* Dijalankan pada tiga himpunan pembanding yang sama dengan tabel utama: seluruh
* sampel terpadan, provinsi sama, dan caliper 30 km.
*
* Output: 2. log/84_onset_placebo_timing_nb2005.log
*         5. output/tables/tab_onset_placebo_timing_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/84_onset_placebo_timing_nb2005.log", replace text
di _dup(78) "="
di "84_onset_placebo_timing_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 cal30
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
keep id_parent_2003 village_code wave_num conflict_any pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset

*-------------------------------------------------------------------------------
* JENDELA PLASEBO: seluruhnya sebelum gempa. rel = -3, -2 pra; rel = -1 pasca.
*-------------------------------------------------------------------------------
egen sv_all = group(event_id village_code)
gen _pp = conflict_any if rel <= -2
bysort sv_all: egen everpre_placebo = max(_pp)
replace everpre_placebo = 0 if missing(everpre_placebo)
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


keep if inrange(rel, -3, -1)
gen byte post_p = (rel >= -1)
gen byte Dp = treated * post_p
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen str2 prov2 = substr(id_parent_2003, 1, 2)
egen prov_id = group(prov2)

* pemadanan pada gelombang pra terakhir dalam jendela plasebo, yaitu rel = -2
gen _pc = conflict_any if rel == -2
bysort sv: egen pre_conf_m1 = mean(_pc)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -2
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -2)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)

egen mcell = group(stack_id pre_conf_m1 everpre_placebo pop_t road_b pol_b)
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
egen mcellp = group(stack_id prov_id pre_conf_m1 everpre_placebo pop_t road_b pol_b)
bysort mcellp: egen htp = max(treated == 1)
bysort mcellp: egen hcp = max(treated == 0)
gen byte matchedp = (htp == 1 & hcp == 1)
qui count if missing(mcellp)
di as text "  baris sel kosong (mcellp) = " r(N)
replace matchedp = 0 if missing(mcellp)

quietly count if isbase & matched == 1 & everpre_placebo == 0 & treated == 1
di as text _n "  RESULT desa terpapar di lengan onset plasebo = " r(N)
quietly summarize conflict_any if matched == 1 & everpre_placebo == 0 & treated == 0 & post_p == 1
di as text "  RESULT laju onset pembanding pada rel=-1 = " %6.4f r(mean)

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "PLASEBO TIMING: 'ONSET' SEBELUM GEMPA DATANG"
di _dup(78) "="
local k = 0
foreach spec in all prov cal {
    local ++k
    if "`spec'" == "all"  local cond "matched == 1 & everpre_placebo == 0"
    if "`spec'" == "prov" local cond "matchedp == 1 & everpre_placebo == 0"
    if "`spec'" == "cal"  local cond "matched == 1 & everpre_placebo == 0 & cal30 == 1"
    quietly reghdfe conflict_any Dp if `cond', absorb(sv sw) vce(cluster village_code)
    local b`k'  = _b[Dp]
    local s`k'  = _se[Dp]
    local p`k'  = 2*ttail(e(df_r), abs(_b[Dp]/_se[Dp]))
    local n`k'  = e(N)
    quietly reghdfe conflict_any Dp if `cond', absorb(sv sw) vce(cluster stack_id)
    local sq`k' = _se[Dp]
    local pq`k' = 2*ttail(e(df_r), abs(_b[Dp]/_se[Dp]))
    di as text "  RESULT plasebo `spec' = " %8.5f `b`k'' " (" %7.5f `s`k'' ")  p=" %6.4f `p`k'' ///
        "   klaster gempa SE=" %7.5f `sq`k'' " p=" %6.4f `pq`k'' "   N=" `n`k''
}

*-------------------------------------------------------------------------------
* UJI YANG BENAR: apakah selisih MELEBAR pada saat paparan?
*
* Plasebo di atas dan margin utama diukur pada sampel dengan seleksi berbeda, jadi
* besarannya tidak sebanding langsung. Yang bisa dibandingkan adalah selisih
* terpapar-pembanding SEBELUM gempa lawan SESUDAHNYA, di dalam satu sampel dan satu
* regresi. Bangun ulang dengan jendela rel = -3..+2 pada desa yang tidak melaporkan
* konflik sampai rel <= -2, lalu bandingkan selisih pada rel = -1 (pra) dengan
* selisih pada rel >= 0 (pasca). Kalau efek gempa nyata, selisih pasca harus LEBIH
* BESAR daripada selisih pra. Kalau keduanya sama, yang kita lihat hanya perbedaan
* bawaan yang sudah ada sebelum gempa.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "UJI PELEBARAN: SELISIH PRA LAWAN SELISIH PASCA DALAM SATU REGRESI"
di _dup(78) "="
preserve
    use `mem', clear
    joinby id_parent_2003 using `panel'
    gen rel = wave_num - e_onset
    egen sv_all2 = group(event_id village_code)
    gen _q = conflict_any if rel <= -2
    bysort sv_all2: egen everpre2 = max(_q)
    replace everpre2 = 0 if missing(everpre2)
    * [2026-09-13] Populasi dasar 2005, DIHITUNG SEBELUM JENDELA DIPOTONG.
    *
    * Panel B ini membangun selnya pada rel = -2, jadi ia mengulang cacat yang
    * sudah ditutup di blok utama: BPS berhenti menyebarkan populasi desa sesudah
    * PODES 2011, sehingga untuk kohort 2021 dan 2024 rel = -2 jatuh di 2014 atau
    * 2018 dan `pop` kosong secara struktural. Akibatnya popt2 kosong, mc2 kosong,
    * dan `bysort mc2` memperlakukan seluruh baris ber-sel-kosong sebagai SATU
    * kelompok lintas gempa. Nilai ini wajib dihitung sebelum `keep if inrange`,
    * karena sesudah jendela dipotong gelombang 2005 sudah tidak ada lagi untuk
    * kohort akhir. Dikunci ke village_code karena populasi atribut desa.
    gen double _p05b = pop if wave_num == 2
    bysort village_code: egen base_pop05 = max(_p05b)
    drop _p05b
    keep if inrange(rel, -3, 2)
    keep if everpre2 == 0
    egen stack_id2 = group(event_id)
    egen sv2 = group(stack_id2 village_code)
    egen sw2 = group(stack_id2 wave_num)
    gen str2 pv = substr(id_parent_2003, 1, 2)
    egen prov2 = group(pv)

    * sel padanan dibangun pada rel = -2, gelombang terakhir sebelum jendela plasebo
    gen _b2 = conflict_any if rel == -2
    bysort sv2: egen pcm = mean(_b2)
    foreach c in pop rd_asph police {
        gen _z`c' = `c' if rel == -2
        bysort sv2: egen bz_`c' = mean(_z`c')
    }
    drop if missing(pcm)
    gen byte isb = (rel == -2)
    xtile _q3 = base_pop05 if isb, nq(3)
    bysort sv2: egen popt2 = max(_q3)
    qui count if missing(popt2)
    di as text "  Panel B: desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
    assert r(N) == 0
    gen byte rd2 = (bz_rd_asph > 0) if !missing(bz_rd_asph)
    gen byte pl2 = (bz_police > 0) if !missing(bz_police)
    egen mc2 = group(stack_id2 pcm popt2 rd2 pl2)
    bysort mc2: egen ht2 = max(treated == 1)
    bysort mc2: egen hc2 = max(treated == 0)
    gen byte mt2 = (ht2 == 1 & hc2 == 1)
    qui count if missing(mc2)
    di as text "  Panel B: baris sel kosong (mc2) = " r(N)
    replace mt2 = 0 if missing(mc2)

    * dua indikator periode: pra-plasebo (rel=-1) dan pasca sebenarnya (rel>=0)
    gen byte per_pre  = (rel == -1)
    gen byte per_post = (rel >= 0)
    gen byte T_pre  = treated * per_pre
    gen byte T_post = treated * per_post

    * profil gelombang per gelombang: selisih pada t-1, t0, t+1, t+2
    forvalues r = -1/2 {
        local nm = cond(`r'<0, "m1", "p`r'")
        gen byte TT`nm' = treated * (rel == `r')
    }
    quietly reghdfe conflict_any TTm1 TTp0 TTp1 TTp2 if mt2 == 1, absorb(sv2 sw2) vce(cluster village_code)
    foreach v in TTm1 TTp0 TTp1 TTp2 {
        local g_`v' = _b[`v']
        local e_`v' = _se[`v']
        local q_`v' = 2*ttail(e(df_r), abs(_b[`v']/_se[`v']))
        di as text "  RESULT gap `v' = " %8.5f `g_`v'' " (" %7.5f `e_`v'' ")  p=" %6.4f `q_`v''
    }
    quietly lincom TTp0 - TTm1
    local wid0 = r(estimate)
    local wse0 = r(se)
    local wp0  = r(p)
    di as text "  RESULT pelebaran t0 lawan t-1 = " %8.5f `wid0' " (" %7.5f `wse0' ")  p=" %6.4f `wp0'
    global GM1 = `g_TTm1'
    global GP0 = `g_TTp0'
    global GP1 = `g_TTp1'
    global GP2 = `g_TTp2'
    global EM1 = `e_TTm1'
    global EP0 = `e_TTp0'
    global EP1 = `e_TTp1'
    global EP2 = `e_TTp2'
    global QM1 = `q_TTm1'
    global QP0 = `q_TTp0'
    global QP1 = `q_TTp1'
    global QP2 = `q_TTp2'
    global WID = `wid0'
    global WSE = `wse0'
    global WP  = `wp0'

    quietly reghdfe conflict_any T_pre T_post if mt2 == 1, absorb(sv2 sw2) vce(cluster village_code)
    local gpre  = _b[T_pre]
    local spre  = _se[T_pre]
    local gpost = _b[T_post]
    local spost = _se[T_post]
    local NW    = e(N)
    di as text "  RESULT selisih pra  (rel=-1)  = " %8.5f `gpre'  " (" %7.5f `spre'  ")"
    di as text "  RESULT selisih pasca (rel>=0) = " %8.5f `gpost' " (" %7.5f `spost' ")"
    quietly lincom T_post - T_pre
    local gwid = r(estimate)
    local swid = r(se)
    local pwid = r(p)
    di as text "  RESULT PELEBARAN pasca-pra = " %8.5f `gwid' " (" %7.5f `swid' ")  p=" %6.4f `pwid' "  N=" `NW'
    quietly reghdfe conflict_any T_pre T_post if mt2 == 1, absorb(sv2 sw2) vce(cluster stack_id2)
    quietly lincom T_post - T_pre
    di as text "  RESULT PELEBARAN, klaster gempa: SE=" %7.5f r(se) "  p=" %6.4f r(p)
    * dan di dalam caliper 30 km
    capture quietly reghdfe conflict_any T_pre T_post if mt2 == 1 & cal30 == 1, ///
        absorb(sv2 sw2) vce(cluster village_code)
    if !_rc {
        quietly lincom T_post - T_pre
        di as text "  RESULT PELEBARAN, dalam 30 km = " %8.5f r(estimate) " (" %7.5f r(se) ")  p=" %6.4f r(p)
    }
restore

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
file open `fh' using "5. output/tables/tab_onset_placebo_timing_nb2005.tex", write replace text
file write `fh' "% tab_onset_placebo_timing_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/84_onset_placebo_timing_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\setlength{\tabcolsep}{5pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.40\textwidth}cccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' "Comparison set & Estimate & (SE) & \$p\$ & \$p\$, quake \\" _n
file write `fh' "\midrule" _n
local NM1 "Same earthquake"
local NM2 "\quad and same province"
local NM3 "\quad and within 30 km"
forvalues k = 1/3 {
    _st `p`k''
    file write `fh' "`NM`k'' & " %7.4f (`b`k'') "\$^{`r(s)'}\$ & (" %6.4f (`s`k'') ") & " %5.3f (`p`k'') " & " %5.3f (`pq`k'') " \\" _n
}
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel B. Treated-minus-comparison gap, wave by wave}} \\" _n
file write `fh' "One wave before the earthquake (\$t_{-1}\$) & " %7.4f ($GM1) " & (" %6.4f ($EM1) ") & " %5.3f ($QM1) " & \\" _n
file write `fh' "Wave of exposure (\$t_{0}\$) & " %7.4f ($GP0) " & (" %6.4f ($EP0) ") & " %5.3f ($QP0) " & \\" _n
file write `fh' "\quad \$t_{+1}\$ & " %7.4f ($GP1) " & (" %6.4f ($EP1) ") & " %5.3f ($QP1) " & \\" _n
file write `fh' "\quad \$t_{+2}\$ & " %7.4f ($GP2) " & (" %6.4f ($EP2) ") & " %5.3f ($QP2) " & \\" _n
file write `fh' "Change from \$t_{-1}\$ to \$t_{0}\$ & " %7.4f ($WID) " & (" %6.4f ($WSE) ") & " %5.3f ($WP) " & \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.88\textwidth}}{\footnotesize The same-earthquake matched design run entirely inside the pre-exposure period: exposure is moved back one wave, a village counts as previously peaceful if it reports no conflict through two waves before its earthquake, and the outcome is first recorded conflict in the last wave \emph{before} the earthquake arrives. A positive coefficient would mean villages about to be shaken were already starting conflict sooner than their comparison villages, which is the confounding the onset design cannot rule out from its own pre-period. Panel B places that gap wave by wave on one sample and one regression, so the pre-exposure and post-exposure gaps are directly comparable: the last row asks whether the earthquake widens the gap it inherits. Stack-by-village and stack-by-wave effects throughout; the last column clusters on the earthquake. \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di _n "  tabel ditulis"
di _n _dup(78) "="
di "84_onset_placebo_timing_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
