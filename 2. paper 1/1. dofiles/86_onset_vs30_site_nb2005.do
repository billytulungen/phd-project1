********************************************************************************
* 86_onset_vs30_site_nb2005.do
*
* KENAPA ADA. Do-file 83 menguji kondisi tapak lewat selisih MMI terpadu dikurangi
* MMI-turunan-PGA di dalam produk ShakeMap. Itu BUKAN amplifikasi tapak. Grid PGA
* ShakeMap sendiri sudah dikoreksi Vs30 oleh USGS, dan MMI diturunkan dari PGV
* lewat GMICE ditambah laporan DYFI, sehingga selisihnya adalah residu KONVERSI
* dan laporan, bukan tanah. Uji itu karena itu menguji konsistensi internal
* produk USGS terhadap dirinya sendiri, bukan kondisi tapak.
*
* YANG BARU. 0. dataset/VS30_PROVINCIAL_GRD_2022 memberi Vs30 dari sumber yang
* INDEPENDEN dari ShakeMap: 47 grid provinsi, resolusi sekitar 247 m, di-join ke
* poligon desa oleh gis/13_vs30_village_join.py dengan cakupan 99,6 persen dari
* desa dalam berkas paparan. Sebarannya lebar, p10 141 dan p90 419 m/s, jadi ia
* benar-benar membedakan tanah lunak dari tanah keras.
*
* EMPAT UJI.
*   A. KESEIMBANGAN. Apakah desa terpapar duduk di tanah yang lebih lunak
*      daripada pembandingnya di dalam gempa yang sama? Kalau ya, ambang MMI VI
*      sebagian mencerminkan tanah, bukan hanya jarak dan magnitudo.
*   B. Efek onset dengan desil Vs30 DISERAP di dalam gempa-gelombang.
*   C. Efek onset diinteraksikan dengan indikator tanah lunak.
*   D. Sama untuk kontras komposisi pencurian dikurangi konflik komunal.
*
* Kalau margin bertahan sesudah tanah diserap, kondisi tapak berhenti menjadi
* penjelasan tandingan. Kalau tidak bertahan, itu temuan yang harus dilaporkan.
*
* Output: 2. log/86_onset_vs30_site_nb2005.log
*         5. output/tables/tab_onset_vs30_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/86_onset_vs30_site_nb2005.log", replace text
di _dup(78) "="
di "86_onset_vs30_site_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Vs30 per desa. Kunci di-rename mengikuti konvensi drop-in M1.
*-------------------------------------------------------------------------------
capture confirm file "4. cleandata/vs30_village.csv"
if _rc {
    di as error "ERROR: 4. cleandata/vs30_village.csv tidak ada."
    di as error "  Jalankan dulu: 1. dofiles/gis/13_vs30_village_join.py"
    di as error "  (butuh drive BILLY ter-mount untuk grid Vs30 dan poligon desa)"
    log close
    exit 601
}
import delimited "4. cleandata/vs30_village.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 vs30_mean
duplicates drop id_parent_2003, force
tempfile vs30
save `vs30'

*-------------------------------------------------------------------------------
* Desain gempa-yang-sama terpadan, konstruksi identik dengan 79/83.
*-------------------------------------------------------------------------------
import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 d_epi_km cal30
tempfile geo
save `geo'

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
merge 1:1 event_id id_parent_2003 using `geo', keep(master match) nogenerate
merge m:1 id_parent_2003 using `vs30', keep(master match) nogenerate
qui count
local NT = r(N)
qui count if !missing(vs30_mean)
di as text _n "  RESULT cakupan_vs30 = " r(N) " dari " `NT' " (" %5.1f 100*r(N)/`NT' " persen)"
* [2026-09-13] Cakupan ditampung supaya catatan tabel tidak lagi menulis 99,6
* persen sementara log berkas yang sama melaporkan 99,9 persen.
local cov_vs30 : display %4.1f 100*r(N)/`NT'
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

* Riwayat konflik penuh HARUS dibangun sebelum jendela dipotong. Versi pertama
* membangunnya sesudah `keep if inrange(rel, -2, 2)`, sehingga `rel < 0` hanya
* melihat dua gelombang dan flagnya menjadi definisi JENDELA, bukan riwayat
* penuh. Itu diam-diam mengubah sampel menjadi kolom (1) do-file 79, bukan
* kolom (2) yang dipakai seluruh bagian ini. Urutannya kini mengikuti 79.
egen sv_all = group(event_id village_code)
gen _fullpre = conflict_any if rel < 0
bysort sv_all: egen ever_pre_full = max(_fullpre)
replace ever_pre_full = 0 if missing(ever_pre_full)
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
egen mcell = group(stack_id pre_conf_m1 ever_pre_full pop_t road_b pol_b)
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
local base "matched == 1 & ever_pre_full == 0 & !missing(vs30_mean)"

*-------------------------------------------------------------------------------
* A. KESEIMBANGAN TANAH
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. APAKAH DESA TERPAPAR DUDUK DI TANAH LEBIH LUNAK?"
di _dup(78) "="
quietly summarize vs30_mean if isbase & `base' & treated == 1
local m1 = r(mean)
local s1 = r(sd)
local n1 = r(N)
quietly summarize vs30_mean if isbase & `base' & treated == 0
local m0 = r(mean)
local s0 = r(sd)
local n0 = r(N)
local sp = sqrt((`s1'^2 + `s0'^2)/2)
local sd_diff = (`m1' - `m0')/`sp'
di as text "  terpapar   : mean " %7.1f `m1' "  sd " %6.1f `s1' "  N " `n1'
di as text "  pembanding : mean " %7.1f `m0' "  sd " %6.1f `s0' "  N " `n0'
di as text "  RESULT vs30_std_diff = " %7.3f `sd_diff' "   (negatif = terpapar lebih lunak)"
quietly reghdfe vs30_mean treated if isbase & `base', absorb(stack_id) vce(cluster village_code)
local gap_b = _b[treated]
local gap_s = _se[treated]
local gap_p = 2*ttail(e(df_r), abs(_b[treated]/_se[treated]))
di as text "  RESULT vs30_within_quake_gap = " %8.2f `gap_b' " (SE " %7.2f `gap_s' ")  p = " %6.4f `gap_p'

*-------------------------------------------------------------------------------
* B. EFEK ONSET DENGAN TANAH DISERAP
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. ONSET, DESIL Vs30 DISERAP DI DALAM GEMPA-GELOMBANG"
di _dup(78) "="
xtile vs_bin = vs30_mean if `base' & isbase, nq(10)
bysort sv: egen vs_d = max(vs_bin)
egen svsw = group(stack_id vs_d wave_num)

quietly reghdfe conflict_any D if `base', absorb(sv sw) vce(cluster village_code)
local b0 = _b[D]
local s0b = _se[D]
local p0 = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local n0b = e(N)
di as text "  RESULT base_noVs30  = " %9.5f `b0' " (SE " %8.5f `s0b' ")  p = " %6.4f `p0' "  N = " `n0b'

quietly reghdfe conflict_any D if `base', absorb(sv svsw) vce(cluster village_code)
local b1 = _b[D]
local s1b = _se[D]
local p1 = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local n1b = e(N)
di as text "  RESULT absorb_vs30d = " %9.5f `b1' " (SE " %8.5f `s1b' ")  p = " %6.4f `p1' "  N = " `n1b'

* sisa varians perlakuan sesudah tanah diserap (tanpa vce: SE tidak dipakai)
quietly summarize D if `base'
local vD = r(Var)
quietly reghdfe D if `base', absorb(sv svsw) residuals(_rv)
quietly summarize _rv if `base'
di as text "  sisa varians D sesudah desil Vs30 diserap = " %6.4f r(Var)/`vD'
drop _rv

*-------------------------------------------------------------------------------
* C. INTERAKSI TANAH LUNAK
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. INTERAKSI DENGAN TANAH LUNAK (Vs30 di bawah median sampel)"
di _dup(78) "="
quietly summarize vs30_mean if isbase & `base', detail
local vmed = r(p50)
gen byte soft = (vs30_mean < `vmed') if !missing(vs30_mean)
di as text "  median Vs30 sampel = " %7.1f `vmed' " m/s"
* `post'#`soft' wajib ada. Tanpa itu, `D'#`soft' mencampur "efek perlakuan
* berbeda menurut tanah" dengan "desa tanah lunak bergerak beda sesudah gempa,
* terpapar maupun tidak", karena tanpa suku itu pembanding tanah lunak dan keras
* dipaksa berbagi lintasan pasca yang sama.
quietly reghdfe conflict_any c.D##c.soft c.post#c.soft if `base', absorb(sv sw) vce(cluster village_code)
local bi = _b[c.D#c.soft]
local si = _se[c.D#c.soft]
local pi = 2*ttail(e(df_r), abs(_b[c.D#c.soft]/_se[c.D#c.soft]))
di as text "  RESULT D_main       = " %9.5f _b[D] " (SE " %8.5f _se[D] ")"
di as text "  RESULT D_x_soft     = " %9.5f `bi' " (SE " %8.5f `si' ")  p = " %6.4f `pi'
quietly lincom D + c.D#c.soft
di as text "  RESULT efek_di_tanah_lunak = " %9.5f r(estimate) " (SE " %8.5f r(se) ")  p = " %6.4f r(p)

*-------------------------------------------------------------------------------
* TABEL
*-------------------------------------------------------------------------------
tempname fh
file open `fh' using "5. output/tables/tab_onset_vs30_nb2005.tex", write replace text
file write `fh' "% tab_onset_vs30_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/86_onset_vs30_site_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Estimate & (SE) & \$p\$ & \$N\$ \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel A. Is exposure confounded with soil?}} \\" _n
file write `fh' "Standardised difference in Vs30 & " %7.3f (`sd_diff') " & & & \\" _n
file write `fh' "Within-earthquake gap (m/s) & " %8.2f (`gap_b') " & (" %7.2f (`gap_s') ") & " %5.3f (`gap_p') " & \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel B. First-time margin, soil absorbed}} \\" _n
file write `fh' "Baseline (earthquake \$\times\$ wave) & " %9.5f (`b0') " & (" %7.5f (`s0b') ") & " %5.3f (`p0') " & " %9.0fc (`n0b') " \\" _n
file write `fh' "Within Vs30 deciles & " %9.5f (`b1') " & (" %7.5f (`s1b') ") & " %5.3f (`p1') " & " %9.0fc (`n1b') " \\" _n
file write `fh' "\addlinespace" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel C. Does the effect differ by soil?}} \\" _n
file write `fh' "Exposure \$\times\$ soft soil & " %9.5f (`bi') " & (" %7.5f (`si') ") & " %5.3f (`pi') " & \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.88\textwidth}}{\footnotesize Vs30 is taken from the 2022 provincial" _n
file write `fh' "grids, a source independent of ShakeMap, joined to village polygons by area-weighted" _n
file write `fh' "zonal statistics; coverage is `=trim("`cov_vs30'")' percent of villages in the exposure file. Soft soil is" _n
file write `fh' "Vs30 below the sample median. Panel A compares treated and comparison villages within the" _n
file write `fh' "same earthquake. Panel B absorbs Vs30 deciles interacted with earthquake and wave, so the" _n
file write `fh' "estimate uses only variation between villages on comparable ground. Standard errors are" _n
file write `fh' "clustered at the village level.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di as text _n "  tabel ditulis: 5. output/tables/tab_onset_vs30_nb2005.tex"

di _n _dup(78) "="
di "86_onset_vs30_site_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
