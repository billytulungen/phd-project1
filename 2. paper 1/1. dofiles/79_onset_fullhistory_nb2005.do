********************************************************************************
* 79_onset_fullhistory_nb2005.do
*
* KEBERATAN YANG DIJAWAB. Klasifikasi "pertama kali" selama ini memakai gelombang
* pra-paparan DI DALAM jendela pemadanan saja, paling banyak dua gelombang atau
* sekitar enam tahun. Karena judul paper adalah onset, itu keberatan termudah yang
* bisa diajukan referee: desa yang pernah berkonflik pada 2005 tetapi tenang pada
* dua gelombang sebelum gempa akan salah masuk lengan "pertama kali".
*
* YANG DIKERJAKAN. Bendera riwayat konflik dibangun dari SELURUH gelombang PODES
* yang teramati sebelum gempa, bukan hanya yang di dalam jendela, lalu pemadanan
* dan estimasi diulang dari awal dengan bendera itu. Untuk kohort akhir ini
* memperpanjang look-back dari enam tahun menjadi sampai sembilan belas tahun.
*
* BATAS YANG HARUS DINYATAKAN. PODES mulai 2005, jadi ini riwayat penuh yang
* TERAMATI, bukan riwayat lengkap. Konflik sebelum 2005 tidak terlihat oleh data
* mana pun yang tersedia, dan itu dilaporkan apa adanya, bukan diklaim selesai.
*
* Output: 2. log/79_onset_fullhistory_nb2005.log
*         5. output/tables/tab_onset_fullhistory_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/79_onset_fullhistory_nb2005.log", replace text
di _dup(78) "="
di "79_onset_fullhistory_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel dibangun persis seperti 74 supaya baseline sebanding baris demi baris.
*-------------------------------------------------------------------------------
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

*-------------------------------------------------------------------------------
* BENDERA RIWAYAT. Dihitung SEBELUM jendela dipotong, itu inti perubahannya.
*   ever_pre_full   : konflik di gelombang mana pun yang teramati sebelum gempa
*   ever_pre_window : konflik di dalam jendela pemadanan saja (definisi lama)
*-------------------------------------------------------------------------------
egen sv_all = group(event_id village_code)

gen _fullpre = conflict_any if rel < 0
bysort sv_all: egen ever_pre_full = max(_fullpre)
replace ever_pre_full = 0 if missing(ever_pre_full)

gen _npre = (rel < 0) & !missing(conflict_any)
bysort sv_all: egen n_pre_waves = total(_npre)

gen _winpre = conflict_any if inrange(rel, -2, -1)
bysort sv_all: egen ever_pre_window = max(_winpre)
replace ever_pre_window = 0 if missing(ever_pre_window)

di _n _dup(78) "="
di "A. SEBERAPA BANYAK LOOK-BACK YANG DITAMBAHKAN"
di _dup(78) "="
preserve
    keep if rel == -1
    qui summarize n_pre_waves, detail
    di as text "  gelombang pra-paparan teramati per desa-gempa:"
    di as text "    min = " r(min) "  p50 = " r(p50) "  rata-rata = " %5.2f r(mean) "  maks = " r(max)
    qui count
    local NT = r(N)
    qui count if ever_pre_window == 0 & ever_pre_full == 1
    di as text "  RESULT reclassified = " r(N) " dari " `NT' ///
        " (" %5.2f 100*r(N)/`NT' " persen) tampak 'pertama kali' di jendela tetapi TIDAK di riwayat penuh"
    qui count if ever_pre_full == 0
    di as text "  RESULT n_onset_arm_full = " r(N)
    qui count if ever_pre_window == 0
    di as text "  RESULT n_onset_arm_window = " r(N)
restore

* jendela estimasi, sama seperti 74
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

gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv_all: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)

gen str2 prov2 = substr(id_parent_2003, 1, 2)
egen prov_id = group(prov2)

*-------------------------------------------------------------------------------
* B. ESTIMASI. Pemadanan DIULANG untuk tiap definisi, supaya sel padanannya
*    konsisten dengan bendera yang dipakai membelah sampel.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. MARGIN PERTAMA KALI DI BAWAH DUA DEFINISI RIWAYAT"
di _dup(78) "="

foreach def in window full {
    di as text _n "  ================ definisi: `def' ================"
    capture drop mcell
    capture drop has_t
    capture drop has_c
    capture drop matched
    egen mcell = group(stack_id pre_conf_m1 ever_pre_`def' pop_t road_b pol_b)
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

    * lengan pertama kali
    quietly reghdfe conflict_any D if matched == 1 & ever_pre_`def' == 0, ///
        absorb(sv sw) vce(cluster village_code)
    local b_`def'   = _b[D]
    local se_`def'  = _se[D]
    local p_`def'   = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local N_`def'   = e(N)
    di as text "    RESULT `def' onset  = " %8.5f `b_`def'' " (" %7.5f `se_`def'' ")  p = " %6.4f `p_`def'' "  N = " `N_`def''

    * inferensi tingkat gempa
    quietly reghdfe conflict_any D if matched == 1 & ever_pre_`def' == 0, ///
        absorb(sv sw) vce(cluster stack_id)
    local seq_`def' = _se[D]
    local pq_`def'  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    di as text "    RESULT `def' onset, klaster gempa: SE = " %7.5f `seq_`def'' "  p = " %6.4f `pq_`def''

    * laju dasar pembanding pasca
    quietly summarize conflict_any if matched == 1 & ever_pre_`def' == 0 & treated == 0 & post == 1
    local base_`def' = r(mean)
    di as text "    RESULT `def' base rate pembanding pasca = " %6.4f `base_`def''

    * lengan kelanjutan
    quietly reghdfe conflict_any D if matched == 1 & ever_pre_`def' == 1, ///
        absorb(sv sw) vce(cluster village_code)
    local c_`def'   = _b[D]
    local cse_`def' = _se[D]
    local cp_`def'  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    local cN_`def'  = e(N)
    di as text "    RESULT `def' continuation = " %8.5f `c_`def'' " (" %7.5f `cse_`def'' ")  p = " %6.4f `cp_`def'' "  N = " `cN_`def''
}

*-------------------------------------------------------------------------------
* C. PADANAN PROVINSI YANG SAMA, di bawah definisi riwayat penuh.
*    Ini counterfactual yang paper utamakan, jadi harus diuji pada definisi baru.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. GEMPA SAMA x PROVINSI SAMA, DEFINISI RIWAYAT PENUH"
di _dup(78) "="
capture drop mcell
capture drop has_t
capture drop has_c
capture drop matched
egen mcell = group(stack_id prov_id pre_conf_m1 ever_pre_full pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)
quietly reghdfe conflict_any D if matched == 1 & ever_pre_full == 0, ///
    absorb(sv sw) vce(cluster village_code)
local b_prov  = _b[D]
local se_prov = _se[D]
local p_prov  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local N_prov  = e(N)
di as text "    RESULT fullhist same-province onset = " %8.5f `b_prov' " (" %7.5f `se_prov' ")  p = " %6.4f `p_prov' "  N = " `N_prov'
quietly reghdfe conflict_any D if matched == 1 & ever_pre_full == 0, ///
    absorb(sv sw) vce(cluster stack_id)
local seq_prov = _se[D]
local pq_prov  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
di as text "    RESULT fullhist same-province, klaster gempa: SE = " %7.5f `seq_prov' "  p = " %6.4f `pq_prov'

*-------------------------------------------------------------------------------
* D. SELISIH ANTARLENGAN di bawah definisi riwayat penuh.
*    Ini bukan robustness tambahan melainkan klaim inti paper: apakah kedua margin
*    benar-benar berbeda, bukan sekadar dua estimasi yang kebetulan berlawanan.
*    Efek tetap dijaga spesifik-lengan supaya tiap lengan punya counterfactualnya.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "D. UJI SELISIH ANTARLENGAN, DEFINISI RIWAYAT PENUH"
di _dup(78) "="
capture drop mcell
capture drop has_t
capture drop has_c
capture drop matched
egen mcell = group(stack_id pre_conf_m1 ever_pre_full pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)

capture drop grp
capture drop gsw
gen byte grp = ever_pre_full
egen gsw = group(grp sw)
quietly reghdfe conflict_any i.grp#c.D if matched == 1, absorb(sv gsw) ///
    vce(cluster village_code)
local arm0 = _b[0.grp#c.D]
local arm1 = _b[1.grp#c.D]
di as text "    RESULT fullhist arm0 (onset)        = " %8.5f `arm0'
di as text "    RESULT fullhist arm1 (continuation) = " %8.5f `arm1'
quietly lincom _b[1.grp#c.D] - _b[0.grp#c.D]
local dif   = r(estimate)
local difse = r(se)
local difp  = r(p)
di as text "    RESULT fullhist arm_diff = " %8.5f `dif' " (" %7.5f `difse' ")  p = " %6.4f `difp'
quietly reghdfe conflict_any i.grp#c.D if matched == 1, absorb(sv gsw) ///
    vce(cluster stack_id)
quietly lincom _b[1.grp#c.D] - _b[0.grp#c.D]
local difseq = r(se)
local difpq  = r(p)
di as text "    RESULT fullhist arm_diff, klaster gempa: SE = " %7.5f `difseq' "  p = " %6.4f `difpq'

*-------------------------------------------------------------------------------
* Ea. AGREGASI TINGKAT GEMPA pada definisi riwayat penuh.
*     Kalau riwayat penuh menjadi spesifikasi utama, angka inferensi headline
*     harus ada pada definisi itu juga, bukan campuran definisi. Prosedurnya
*     identik dengan Panel B di 73: estimasi per gempa, lalu rata-rata berbobot
*     desa terpapar dengan block bootstrap atas gempa.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "Ea. AGREGASI TINGKAT GEMPA, RIWAYAT PENUH"
di _dup(78) "="
tempfile ANALYSIS79
quietly save `ANALYSIS79', replace
quietly {
    keep if matched == 1 & ever_pre_full == 0
    levelsof stack_id, local(SL)
}
tempfile MD
quietly save `MD', replace
    tempname EB
    postfile `EB' double sid double b_e double n_treat using "3. temp/onset_ev_fullhist.dta", replace
    foreach st of local SL {
        use `MD', clear
        keep if stack_id == `st'
        quietly count if treated == 1 & post == 0
        local nt = r(N)
        if `nt' < 10 continue
        capture quietly reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
        if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
            di as error "  gempa dilewati, rc=" _rc
            continue
        }
        post `EB' (`st') (_b[D]) (`nt')
    }
    postclose `EB'

    use "3. temp/onset_ev_fullhist.dta", clear
    quietly count
    local AG_nev = r(N)
    quietly summarize b_e [aw=n_treat]
    local AG_wtd = r(mean)
    quietly count if b_e > 0
    local AG_pos = r(N)
    tempfile bd
    tempname bpf
    postfile `bpf' double tb using `bd', replace
    set seed 42
    local B = 2000
    forvalues b = 1/`B' {
        preserve
            bsample
            quietly summarize b_e [aw=n_treat]
            post `bpf' (r(mean))
        restore
    }
    postclose `bpf'
    use `bd', clear
    quietly summarize tb
    local AG_se = r(sd)
    quietly count if tb <= 0
    local AG_p = 2*min(r(N)/`B', 1 - r(N)/`B')
    di as text "    RESULT fullhist agg_wtd = " %8.5f `AG_wtd' " (block bootstrap SE " %8.5f `AG_se' ")  p = " %6.4f `AG_p'
    di as text "    RESULT fullhist agg_events = " `AG_nev' "  positif = " `AG_pos'
use `ANALYSIS79', clear

*-------------------------------------------------------------------------------
* E. WILD CLUSTER BOOTSTRAP pada selisih antarlengan, definisi riwayat penuh.
*    Ini uji yang SAMA dengan AUDIT_20, bukan uji baru: di bawah definisi jendela
*    ia memberi p = 0,141 dan itulah yang membuat paper menahan klaimnya. Kalau
*    standarnya mau dipertahankan, definisi baru harus dihadapkan pada uji yang
*    sama. boottest tidak mendukung reghdfe dua efek tetap, jadi dipakai areg
*    dengan dummy gsw eksplisit, persis seperti AUDIT_20.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "E. WILD CLUSTER BOOTSTRAP PADA SELISIH, RIWAYAT PENUH"
di _dup(78) "="
capture which boottest
if _rc {
    di as error "  boottest tidak tersedia, rc = " _rc
    local wildp = .
}
else {
    preserve
        sort sv rel
        by sv: gen int cum_prior = sum(conflict_any) - conflict_any
        gen byte atrisk = (cum_prior == 0)
        keep if matched == 1 & (grp == 1 | atrisk == 1)
        gen D0 = D * (grp == 0)
        gen D1 = D * (grp == 1)
        quietly areg conflict_any D0 D1 i.gsw, absorb(sv) cluster(stack_id)
        * [2026-09-13] Nilai-nilai ini dulu ditulis tangan ke dalam catatan tabel
        * (-0.0648, p 0.015, bootstrap 0.21, lengan onset +0.0070/0.0044) dan tidak
        * ikut berubah ketika panel dibangun ulang. Sekarang ditampung dan dipakai.
        global AR_ARM0   = _b[D0]
        global AR_ARM0SE = _se[D0]
        di as text "    RESULT areg arm0 = " %9.5f _b[D0] " (" %8.5f _se[D0] ")"
        di as text "    RESULT areg arm1 = " %9.5f _b[D1] " (" %8.5f _se[D1] ")"
        quietly lincom D1 - D0
        global AR_DIF  = r(estimate)
        global AR_DIFP = r(p)
        di as text "    RESULT areg selisih = " %9.5f r(estimate) " (" %8.5f r(se) ")  p = " %6.4f r(p) "   klaster = " e(N_clust)
        capture noisily boottest (D1 - D0 = 0), reps(9999) weighttype(webb) nograph seed(20260908)
        if !_rc {
            global WILDP = r(p)
            local wildp = r(p)
            di as text "    RESULT wild_p_selisih_fullhist = " %6.4f `wildp'
        }
        else {
            local wildp = .
            di as error "    boottest gagal pada selisih, rc = " _rc
        }
        capture noisily boottest (D0 = 0), reps(9999) weighttype(webb) nograph seed(20260908)
        if !_rc {
            global WP_ONSET = r(p)
            di as text "    RESULT wild_p_onset_fullhist = " %6.4f r(p)
        }
        else global WP_ONSET = .
    restore
}

*-------------------------------------------------------------------------------
* Tabel.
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
file open `fh' using "5. output/tables/tab_onset_fullhistory_nb2005.tex", write replace text
file write `fh' "% tab_onset_fullhistory_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/79_onset_fullhistory_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Window history & Full observed & Full observed, \\" _n
file write `fh' " & (paper baseline) & history & same province \\" _n
file write `fh' " & (1) & (2) & (3) \\" _n
file write `fh' "\midrule" _n
_st `p_window'
local s1 "`r(s)'"
_st `p_full'
local s2 "`r(s)'"
_st `p_prov'
local s3 "`r(s)'"
file write `fh' "First exposure, no prior conflict & " %7.4f (`b_window') "\$^{`s1'}\$ & " %7.4f (`b_full') "\$^{`s2'}\$ & " %7.4f (`b_prov') "\$^{`s3'}\$ \\" _n
file write `fh' "\quad village clustered & (" %6.4f (`se_window') ") & (" %6.4f (`se_full') ") & (" %6.4f (`se_prov') ") \\" _n
file write `fh' "\quad\quad \(p\) & " %5.3f (`p_window') " & " %5.3f (`p_full') " & " %5.3f (`p_prov') " \\" _n
file write `fh' "\quad earthquake clustered & (" %6.4f (`seq_window') ") & (" %6.4f (`seq_full') ") & (" %6.4f (`seq_prov') ") \\" _n
file write `fh' "\quad\quad \(p\) & " %5.3f (`pq_window') " & " %5.3f (`pq_full') " & " %5.3f (`pq_prov') " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Earthquake-level aggregation & \multicolumn{1}{c}{---} & " %7.4f (`AG_wtd') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "\quad block bootstrap over events & & (" %6.4f (`AG_se') ") & \\" _n
file write `fh' "\quad\quad \(p\) & & " %5.3f (`AG_p') " & \\" _n
file write `fh' "\quad earthquakes (positive) & & " (`AG_nev') " (" (`AG_pos') ") & \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Counterfactual rate, post & " %6.4f (`base_window') " & " %6.4f (`base_full') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "Observations & " %9.0fc (`N_window') " & " %9.0fc (`N_full') " & " %9.0fc (`N_prov') " \\" _n
file write `fh' "\addlinespace" _n
_st `cp_window'
local c1 "`r(s)'"
_st `cp_full'
local c2 "`r(s)'"
file write `fh' "Memo: continuation arm & " %7.4f (`c_window') "\$^{`c1'}\$ & " %7.4f (`c_full') "\$^{`c2'}\$ & \multicolumn{1}{c}{---} \\" _n
file write `fh' " & (" %6.4f (`cse_window') ") & (" %6.4f (`cse_full') ") & \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "Difference, continuation \$-\$ onset & \multicolumn{1}{c}{---} & " %7.4f (`dif') " & \multicolumn{1}{c}{---} \\" _n
file write `fh' "\quad village clustered \(p\) & & " %5.3f (`difp') " & \\" _n
file write `fh' "\quad earthquake clustered \(p\) & & " %5.3f (`difpq') " & \\" _n
if "$WILDP" != "" file write `fh' "\quad wild cluster bootstrap \(p\) & & " %5.3f ($WILDP) " & \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.84\textwidth}}{\footnotesize Column (1) classifies a village as previously peaceful using only the pre-exposure waves inside the matching window, at most two waves. Columns (2) and (3) use every PODES wave observed before the earthquake, which for the later cohorts extends the look-back from six years to as much as nineteen. Matching cells are rebuilt under each definition so the split and the comparison set use the same history variable. PODES begins in 2005, so this is the full \emph{observed} history rather than a complete one: episodes before 2005 are unobserved in any available source. Column (3) additionally requires treated and comparison villages to share a province. The two clustered \$p\$-values on the difference come from the full matched sample; the wild cluster bootstrap is run on the risk-set-restricted stacked sample, because \texttt{boottest} cannot take two absorbed fixed effects, and on that sample the difference is \$" %7.4f ($AR_DIF) "\$ with an analytic earthquake-clustered \$p\$ of \$" %5.3f ($AR_DIFP) "\$. The onset level's own bootstrap \$p\$ of \$" %5.3f ($WP_ONSET) "\$ is from that same risk-set sample, where the onset arm is \$+" %6.4f ($AR_ARM0) "\$ (standard error \$" %6.4f ($AR_ARM0SE) "\$). \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di _n "  tabel ditulis ke 5. output/tables/tab_onset_fullhistory_nb2005.tex"
di _n _dup(78) "="
di "79_onset_fullhistory_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
