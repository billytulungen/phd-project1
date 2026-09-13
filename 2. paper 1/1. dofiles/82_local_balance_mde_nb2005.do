********************************************************************************
* 82_local_balance_mde_nb2005.do
*
* DUA CELAH YANG DITUTUP, keduanya diminta referee dan keduanya belum ada.
*
* (1) TABEL KESEIMBANGAN pada sampel lokal. Naskah mengklaim pembanding yang makin
*     lokal memperbaiki komparabilitas, tetapi tidak pernah menunjukkannya. Kalau
*     caliper memang bekerja, ketimpangan pada geografi pra-paparan harus MENGECIL
*     dari sampel penuh ke provinsi sama ke caliper 30 km. Kalau tidak mengecil,
*     itu harus dilaporkan juga.
*
* (2) EFEK TERKECIL YANG TERDETEKSI. Spesifikasi lokal tidak signifikan, dan paper
*     berargumen itu ketidakpresisian bukan ketiadaan. Argumen itu baru berdiri
*     kalau dinyatakan berapa besar efek yang SEBENARNYA bisa dideteksi masing-
*     masing spesifikasi. MDE = (1,96 + 0,84) x SE pada daya 80 persen.
*
* Output: 2. log/82_local_balance_mde_nb2005.log
*         5. output/tables/tab_local_balance_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/82_local_balance_mde_nb2005.log", replace text
di _dup(78) "="
di "82_local_balance_mde_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

import delimited "3. temp/local_calipers_nb2005.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id id_parent_2003 d_epi_km d_opp_km cal30 cal20 cal10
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
egen mcellp = group(stack_id prov_id pre_conf_m1 ever_pre_full pop_t road_b pol_b)
bysort mcellp: egen htp = max(treated == 1)
bysort mcellp: egen hcp = max(treated == 0)
gen byte matchedp = (htp == 1 & hcp == 1)
qui count if missing(mcellp)
di as text "  baris sel kosong (mcellp) = " r(N)
replace matchedp = 0 if missing(mcellp)

* [2026-09-13] base_pop05, bukan base_pop. `base_pop` diambil dari rel = -1
* (baris 91-94), dan BPS berhenti menyebarkan populasi desa sesudah PODES 2011,
* jadi untuk kohort akhir nilainya kosong: log run sebelumnya mencetak 57,474
* nilai kosong di baris ini. Akibatnya baris "Log population" pada tabel
* keseimbangan hanya dievaluasi pada kohort 2008 dan 2011, sementara jumlah desa
* terpapar yang dicetak di bawahnya berlaku untuk SEMUA kohort. base_pop05 sudah
* dihitung di baris 78 dari gelombang 2005 dan terdefinisi untuk semua kohort.
gen double lpop = ln(base_pop05 + 1)
qui count if missing(lpop)
di as text "  baris tanpa log populasi dasar = " r(N) "  (harus 0)"
assert r(N) == 0

*-------------------------------------------------------------------------------
* (1) KESEIMBANGAN. Selisih baku (standardised difference) terpapar lawan
*     pembanding pada baris baseline, di tiga sampel yang makin lokal.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "A. KESEIMBANGAN PADA GEOGRAFI DAN KOVARIAT PRA-PAPARAN"
di _dup(78) "="

local VARS lpop road_b pol_b base_dist_district_cap d_epi_km mmi
local LAB1 "Log population"
local LAB2 "Paved road"
local LAB3 "Police post"
local LAB4 "Distance to district capital (km)"
local LAB5 "Distance to epicentre (km)"
local LAB6 "Mean MMI"

local S1 "matched == 1 & ever_pre_full == 0"
local S2 "matchedp == 1 & ever_pre_full == 0"
local S3 "matched == 1 & ever_pre_full == 0 & cal30 == 1"
local SN1 "matched, same earthquake"
local SN2 "and same province"
local SN3 "and within 30 km"

forvalues s = 1/3 {
    di as text _n "  --- sampel `s': `SN`s'' ---"
    quietly count if isbase & `S`s'' & treated == 1
    local nT`s' = r(N)
    quietly count if isbase & `S`s'' & treated == 0
    local nC`s' = r(N)
    di as text "    terpapar = `nT`s''   pembanding = `nC`s''"
    local j = 0
    foreach v of local VARS {
        local ++j
        quietly summarize `v' if isbase & `S`s'' & treated == 1
        local mT = r(mean)
        local vT = r(Var)
        quietly summarize `v' if isbase & `S`s'' & treated == 0
        local mC = r(mean)
        local vC = r(Var)
        local sd = sqrt((`vT' + `vC')/2)
        local d`j'_`s' = cond(`sd' > 0, (`mT' - `mC')/`sd', .)
        local mT`j'_`s' = `mT'
        local mC`j'_`s' = `mC'
        di as text "    RESULT s`s' `v': terpapar=" %9.3f `mT' "  pembanding=" %9.3f `mC' ///
            "  selisih baku=" %7.3f `d`j'_`s''
    }
}

*-------------------------------------------------------------------------------
* (2) EFEK TERKECIL YANG TERDETEKSI untuk tiap spesifikasi lokal.
*-------------------------------------------------------------------------------
di _n _dup(78) "="
di "B. EFEK TERKECIL YANG TERDETEKSI, DAYA 80 PERSEN, TARAF 5 PERSEN"
di _dup(78) "="
egen spw = group(stack_id prov_id wave_num)

local k = 0
foreach spec in "base" "prov" "c30" "c20" "c10" "spw" {
    local ++k
    if "`spec'" == "base" {
        quietly reghdfe conflict_any D if `S1', absorb(sv sw) vce(cluster village_code)
        local nm`k' "Same earthquake \$\times\$ wave"
    }
    else if "`spec'" == "prov" {
        quietly reghdfe conflict_any D if `S2', absorb(sv sw) vce(cluster village_code)
        local nm`k' "\quad and same province"
    }
    else if "`spec'" == "spw" {
        quietly reghdfe conflict_any D if `S1', absorb(sv spw) vce(cluster village_code)
        local nm`k' "Earthquake \$\times\$ province \$\times\$ wave"
    }
    else {
        local kk = subinstr("`spec'", "c", "", .)
        quietly reghdfe conflict_any D if `S1' & cal`kk' == 1, absorb(sv sw) vce(cluster village_code)
        local nm`k' "\quad within `kk' km"
    }
    local b`k'   = _b[D]
    local se`k'  = _se[D]
    local mde`k' = 2.802 * _se[D]
    quietly summarize conflict_any if e(sample) & treated == 0 & post == 1
    local base`k' = r(mean)
    di as text "  RESULT `spec': b=" %8.5f `b`k'' "  SE=" %7.5f `se`k'' ///
        "  MDE=" %7.5f `mde`k'' "  MDE/base=" %6.2f `mde`k''/`base`k''
}

*-------------------------------------------------------------------------------
* TABEL
*-------------------------------------------------------------------------------
tempname fh
file open `fh' using "5. output/tables/tab_local_balance_nb2005.tex", write replace text
file write `fh' "% tab_local_balance_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/82_local_balance_mde_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\setlength{\tabcolsep}{4pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.34\textwidth}cccccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' " & \multicolumn{2}{c}{Same earthquake} & \multicolumn{2}{c}{and same province} & \multicolumn{2}{c}{and within 30 km} \\" _n
file write `fh' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}" _n
file write `fh' " & Treated & Std.\ diff. & Treated & Std.\ diff. & Treated & Std.\ diff. \\" _n
file write `fh' "\midrule" _n
file write `fh' "\multicolumn{7}{l}{\textit{Panel A. Pre-exposure balance, treated against comparison}} \\" _n
forvalues j = 1/6 {
    file write `fh' "`LAB`j''"
    forvalues s = 1/3 {
        file write `fh' " & " %8.2f (`mT`j'_`s'') " & " %7.3f (`d`j'_`s'')
    }
    file write `fh' " \\" _n
}
file write `fh' "\addlinespace" _n
file write `fh' "Treated villages & " %6.0fc (`nT1') " & & " %6.0fc (`nT2') " & & " %6.0fc (`nT3') " & \\" _n
file write `fh' "Comparison villages & " %6.0fc (`nC1') " & & " %6.0fc (`nC2') " & & " %6.0fc (`nC3') " & \\" _n
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{7}{p{0.9\textwidth}}{\footnotesize Standardised difference is the treated-minus-comparison gap divided by the pooled standard deviation, evaluated at the last pre-exposure wave on villages with no conflict recorded in any earlier wave. Values below $0.10$ in absolute value are conventionally read as balanced. Distance to the epicentre and mean MMI are the two variables the matching does not target, so they show what the geographic restrictions actually buy.}\\" _n
file write `fh' "\end{tabular}" _n
file write `fh' _n
file write `fh' "\vspace{0.8em}" _n
file write `fh' _n
file write `fh' "\setlength{\tabcolsep}{5pt}\footnotesize" _n
file write `fh' "\begin{tabular}{@{}p{0.40\textwidth}cccc@{}}" _n
file write `fh' "\toprule" _n
file write `fh' "\multicolumn{5}{l}{\textit{Panel B. What each specification could detect, 80 percent power}} \\" _n
file write `fh' " & Estimate & (SE) & MDE & MDE \\" _n
file write `fh' " & & & & \$\div\$ base rate \\" _n
file write `fh' "\midrule" _n
forvalues k = 1/6 {
    file write `fh' "`nm`k''& " %7.4f (`b`k'') " & (" %6.4f (`se`k'') ") & " %6.4f (`mde`k'') " & " %5.2f (`mde`k''/`base`k'') " \\" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{5}{p{0.9\textwidth}}{\footnotesize The minimum detectable effect is $2.802$ times the standard error, the smallest true effect a two-sided $5$ percent test would reject the null against $80$ percent of the time. The last column expresses it as a multiple of the counterfactual onset rate in the same sample, so a value of $1$ means the specification could only detect an effect that doubles onset. It is the quantity that separates an imprecise estimate from an absent one.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

di _n "  tabel ditulis ke 5. output/tables/tab_local_balance_nb2005.tex"
di _n _dup(78) "="
di "82_local_balance_mde_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
