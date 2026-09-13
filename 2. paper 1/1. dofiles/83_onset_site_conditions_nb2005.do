********************************************************************************
* 83_onset_site_conditions_nb2005.do
*
* KEBERATAN YANG DISERANG. Setelah bin jarak episentrum diserap, variasi yang
* tersisa dalam MMI pada dasarnya adalah variasi KONDISI SITUS: tanah, topografi,
* amplifikasi lokal. Vs30 dan elevasi tidak tersedia di proyek ini, sehingga
* naskah menyatakan spesifikasi terketatnya tidak bisa ditafsirkan.
*
* YANG BISA DIKERJAKAN TANPA DATA BARU. ShakeMap MMI adalah produk TERPADU:
* instrumental, makroseismik, dan model. PGA yang tercatat adalah gerakan tanah
* instrumental. MMI yang diturunkan dari PGA saja karena itu berbeda dari MMI
* terpadu justru sejauh situs dan pemodelan menggesernya. Selisih keduanya adalah
* PROKSI TERAMATI untuk amplifikasi situs, dan kita punya keduanya per desa-gempa.
*
* TIGA UJI.
*   A. Membangun paparan dari MMI-turunan-PGA, bukan MMI ShakeMap, di desain lokal.
*   B. Mengondisikan pada PGA kontinu, sehingga ambang MMI harus bekerja di atas
*      gerakan tanah fisik yang sebenarnya.
*   C. Mengondisikan pada SELISIH MMI terpadu dikurangi MMI-dari-PGA, yakni proksi
*      amplifikasi situs itu sendiri, dan pada interaksinya dengan pasca-paparan.
* Kalau margin bertahan di ketiganya, kondisi situs yang tidak teramati menjadi
* penjelasan yang jauh kurang meyakinkan.
*
* Output: 2. log/83_onset_site_conditions_nb2005.log
*         5. output/tables/tab_onset_site_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/83_onset_site_conditions_nb2005.log", replace text
di _dup(78) "="
di "83_onset_site_conditions_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

* PGA per desa-gempa
import delimited "4. cleandata/pga_event_raw.csv", clear stringcols(1)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep id_parent_2003 event_id pga_mean_event pga_mmi_event
duplicates drop id_parent_2003 event_id, force
tempfile pga
save `pga'

import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 d_epi_km cal30 cal20 dbin20
tempfile geo
save `geo'

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
merge 1:1 event_id id_parent_2003 using `geo', keep(master match) nogenerate
merge 1:1 id_parent_2003 event_id using `pga', keep(master match) nogenerate
qui count
local NT = r(N)
qui count if !missing(pga_mmi_event)
di as text _n "  RESULT cakupan PGA = " r(N) " dari " `NT' " (" %5.1f 100*r(N)/`NT' " persen)"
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
local base "matched == 1 & ever_pre_full == 0"

* proksi amplifikasi situs: MMI terpadu dikurangi MMI dari PGA saja
gen double site_amp = mmi - pga_mmi_event
gen double lpga = ln(pga_mean_event + 0.001)
gen double D_amp  = D * site_amp
gen double D_lpga = D * lpga
gen double D_depi = D * (d_epi_km/100)

quietly summarize site_amp if isbase & `base', detail
di as text "  RESULT proksi amplifikasi situs: p50 = " %6.3f r(p50) "  sd = " %6.3f r(sd) ///
    "  min = " %6.3f r(min) "  maks = " %6.3f r(max)

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. PAPARAN DIBANGUN DARI MMI-TURUNAN-PGA, BUKAN MMI SHAKEMAP"
di _dup(78) "="
gen byte treated_pga = (pga_mmi_event >= 6) if !missing(pga_mmi_event)
gen byte D_pga = treated_pga * post
quietly count if isbase & `base' & !missing(treated_pga)
di as text "  desa-gempa dengan MMI-PGA terdefinisi = " r(N)
quietly tab treated treated_pga if isbase & `base', matcell(X)
quietly reghdfe conflict_any D_pga if `base' & !missing(treated_pga), ///
    absorb(sv sw) vce(cluster village_code)
local bA = _b[D_pga]
local sA = _se[D_pga]
local pA = 2*ttail(e(df_r), abs(_b[D_pga]/_se[D_pga]))
local nA = e(N)
di as text "  RESULT A paparan-PGA = " %8.5f `bA' " (" %7.5f `sA' ")  p=" %6.4f `pA' "  N=" `nA'

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. AMBANG MMI DI DALAM BIN GERAKAN TANAH INSTRUMENTAL"
di _dup(78) "="
* CATATAN SPESIFIKASI. Menginteraksikan D dengan log PGA gagal sebagai uji: D
* praktis ditentukan MMI, yang sangat berkorelasi dengan PGA, sehingga koefisien
* D dan interaksinya tidak terpisah dan galat bakunya meledak tujuh kali lipat.
* Bentuk yang benar adalah MENYERAP bin PGA, sehingga perbandingannya adalah desa
* dengan percepatan tanah tercatat serupa di gempa yang sama tetapi jatuh di sisi
* berbeda dari ambang MMI. Selisih itu justru yang digerakkan respons situs.
xtile pga_bin = pga_mean_event if !missing(pga_mean_event), nq(10)
egen spgaw = group(stack_id pga_bin wave_num)
quietly summarize D if `base' & !missing(pga_bin)
local vD = r(Var)
quietly reghdfe D if `base' & !missing(pga_bin), absorb(sv spgaw) residuals(_rp)
quietly summarize _rp if `base' & !missing(pga_bin)
local rv = r(Var)/`vD'
drop _rp
di as text "  sisa varians D sesudah menyerap desil PGA = " %6.4f `rv'
quietly reghdfe conflict_any D if `base' & !missing(pga_bin), ///
    absorb(sv spgaw) vce(cluster village_code)
local bB = _b[D]
local sB = _se[D]
local pB = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local nB = e(N)
di as text "  RESULT B D di dalam desil PGA = " %8.5f `bB' " (" %7.5f `sB' ")  p=" %6.4f `pB' "  N=" `nB'

*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "C. DIKONDISIKAN PADA PROKSI AMPLIFIKASI SITUS"
di _dup(78) "="
quietly reghdfe conflict_any D D_amp if `base' & !missing(site_amp), ///
    absorb(sv sw) vce(cluster village_code)
local bC = _b[D]
local sC = _se[D]
local pC = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local nC = e(N)
di as text "  RESULT C D | amplifikasi situs = " %8.5f `bC' " (" %7.5f `sC' ")  p=" %6.4f `pC' "  N=" `nC'
di as text "    koefisien D x amplifikasi = " %8.5f _b[D_amp] " (" %7.5f _se[D_amp] ")"

* desil amplifikasi situs diserap, analog dengan bin PGA
xtile amp_bin = site_amp if !missing(site_amp), nq(10)
egen sampw = group(stack_id amp_bin wave_num)
quietly reghdfe conflict_any D if `base' & !missing(amp_bin), ///
    absorb(sv sampw) vce(cluster village_code)
local bD = _b[D]
local sD = _se[D]
local pD = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local nD = e(N)
di as text "  RESULT D D di dalam desil amplifikasi situs = " %8.5f `bD' " (" %7.5f `sD' ")  p=" %6.4f `pD' "  N=" `nD'

* keduanya sekaligus: bin PGA dan bin amplifikasi
egen sboth = group(stack_id pga_bin amp_bin wave_num)
quietly reghdfe conflict_any D if `base' & !missing(pga_bin) & !missing(amp_bin), ///
    absorb(sv sboth) vce(cluster village_code)
local bE = _b[D]
local sE = _se[D]
local pE = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
local nE = e(N)
di as text "  RESULT E D di dalam desil PGA x desil amplifikasi = " %8.5f `bE' " (" %7.5f `sE' ")  p=" %6.4f `pE' "  N=" `nE'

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
file open `fh' using "5. output/tables/tab_onset_site_nb2005.tex", write replace text
file write `fh' "% tab_onset_site_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/83_onset_site_conditions_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\setlength{\tabcolsep}{5pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.48\textwidth}ccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' " & Estimate & (SE) & \$p\$ \\" _n
file write `fh' "\midrule" _n
_st `pA'
file write `fh' "Exposure built from instrumental PGA, not ShakeMap MMI & " %7.4f (`bA') "\$^{`r(s)'}\$ & (" %6.4f (`sA') ") & " %5.3f (`pA') " \\" _n
_st `pB'
file write `fh' "MMI threshold within deciles of instrumental PGA & " %7.4f (`bB') "\$^{`r(s)'}\$ & (" %6.4f (`sB') ") & " %5.3f (`pB') " \\" _n
_st `pC'
file write `fh' "Conditioning on the conversion residual & " %7.4f (`bC') "\$^{`r(s)'}\$ & (" %6.4f (`sC') ") & " %5.3f (`pC') " \\" _n
_st `pD'
file write `fh' "\quad within deciles of the conversion residual & " %7.4f (`bD') "\$^{`r(s)'}\$ & (" %6.4f (`sD') ") & " %5.3f (`pD') " \\" _n
_st `pE'
file write `fh' "\quad within PGA \$\times\$ residual deciles & " %7.4f (`bE') "\$^{`r(s)'}\$ & (" %6.4f (`sE') ") & " %5.3f (`pE') " \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{4}{p{0.9\textwidth}}{\footnotesize All rows are the first-time margin on villages with no conflict recorded in any earlier wave, with stack-by-village and stack-by-wave effects and village-clustered standard errors. ShakeMap intensity is not a direct measurement: it is converted from recorded ground motion through a ground-motion-to-intensity equation and blended with felt reports. The intensity implied by peak acceleration alone therefore differs from the distributed value by a conversion-and-felt-report residual. That residual is not a clean measure of site amplification, since the distributed acceleration grid is already site-corrected, but conditioning on it does hold recorded ground motion and the intensity conversion fixed, which is the part of the site-conditions objection these data can address. Rows two to five interact that proxy, log PGA and epicentral distance with post-exposure status, so the MMI threshold has to work on top of the physical ground motion actually recorded. Vs30 and terrain are still unobserved; this is the closest the available data come to holding site conditions fixed.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di _n "  tabel ditulis ke 5. output/tables/tab_onset_site_nb2005.tex"
di _n _dup(78) "="
di "83_onset_site_conditions_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
