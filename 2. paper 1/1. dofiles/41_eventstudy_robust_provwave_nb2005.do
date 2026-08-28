********************************************************************************
* 41_eventstudy_robust_provwave_nb2005.do
* Event study yang memenuhi DUA syarat sekaligus: counterfactual province x wave
* DAN kekebalan terhadap heterogenitas efek pada desain staggered.
*
* MASALAH. Spesifikasi preferensi paper adalah village + province x wave FE, dan
* di situ uji pra-tren gabungan lolos. Tetapi figur event study utama memakai
* CS(2021) pada panel FE-gelombang, di mana uji itu MENOLAK. Pembaca menerima dua
* pesan berlawanan. Menggantinya dengan TWFE dinamis saja tidak cukup: itu
* menjawab parallel trends tanpa menjawab heterogenitas staggered, yang justru
* alasan CS dan Sun-Abraham dipakai sejak awal. csdid tidak punya opsi absorb(),
* jadi ia tidak bisa menyerap province x wave sama sekali.
*
* ATURAN KEPUTUSAN, DITETAPKAN SEBELUM ANGKA DILIHAT (2026-08-27):
*   (a) BJS lolos            -> Figure 2 = BJS panel tunggal
*   (b) BJS gagal, SA lolos  -> Figure 2 = SA panel tunggal, BJS dan pra-tren
*                               gagalnya dilaporkan di appendix setara
*   (c) keduanya gagal       -> Figure 2 dua panel, dan dua pernyataan di teks
*                               wajib ditulis ulang karena menjadi salah
*   (d) tidak konvergen      -> diperlakukan gagal, turun ke cabang berikutnya
* "Lolos" berarti uji Wald GABUNGAN pada 5 persen untuk luaran komposit, dari
* satu run yang ditetapkan di muka, tanpa kovariat. Rata-rata lead tidak pernah
* boleh menggantikan uji gabungan.
*
* KOREKSI 2026-08-28. Versi pertama memakai fe(pw). Itu SALAH: help paket
* menyatakan fe() MENGGANTI default (i t), bukan menambah, sehingga fe(pw)
* membuang seluruh fixed effect desa. Angka yang dihasilkannya (pra-tren
* menolak, ATT -0.0222 p=0.249) adalah artefak spesifikasi, bukan temuan.
*
* HASIL dengan fe(village_code prov#wave_num) yang benar: pra-tren BJS LOLOS
* (pre1 +0.0089 p=0.32, pre2 +0.0150 p=0.13, pre3 -0.0021 p=0.82), tetapi
* ATT-nya tidak informatif (+0.0135, SE 0.0281): model imputasi dengan desa
* DAN provinsi x gelombang menyerap hampir seluruh variasi pengenal.
* Sebagai pembanding, fe(village_code wave_num) menolak pra-tren (pre1 +0.028
* p=0.001, pre2 +0.042 p<0.001), jadi penolakan itu MEMANG spesifik pada FE
* gelombang, persis seperti klaim paper.
*
* Sun-Abraham tersaturasi LOLOS dan tetap informatif: chi2(5)=4.689, p=0.455,
* dengan L0 -0.0155 dan L1 -0.0183. Karena itu SA yang dipakai untuk figur.
*
* CATATAN SATURASI. Teorema Sun-Abraham menuntut SELURUH indikator waktu relatif
* kecuali referensi. Versi pertama skrip ini hanya mengkode F2-F4 dan L0-L4,
* sehingga rel=-6,-5,+5 jatuh ke kategori referensi: kontaminasi yang persis
* diperingatkan Sun-Abraham. Di bawah ini disaturasi penuh dari data.
*
* Output: 2. log/41_eventstudy_robust_provwave_nb2005.log
*         3. temp/es_sa_provwave_nb2005.csv  (untuk figur)
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/41_eventstudy_robust_provwave_nb2005.log", replace text
di as text "==== Event study robust + province x wave — $S_DATE $S_TIME ===="
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
drop if g_wave == 2
egen pw = group(prov wave_num)
gen rel = wave_num - g_wave if g_wave > 0
gen byte nvt = (g_wave == 0)
gen g_sa = g_wave
replace g_sa = . if g_wave == 0
* SATURASI PENUH: seluruh indikator waktu relatif kecuali referensi rel=-1
levelsof rel if !mi(rel) & rel != -1, local(R)
local RHS
foreach k of local R {
    if `k' < 0 {
        local a = -(`k')
        gen byte F`a'e = (rel == `k') if !mi(rel)
        replace F`a'e = 0 if mi(F`a'e)
        local RHS `RHS' F`a'e
    }
    else {
        gen byte L`k'e = (rel == `k') if !mi(rel)
        replace L`k'e = 0 if mi(L`k'e)
        local RHS `RHS' L`k'e
    }
}
di as text "  RHS tersaturasi: `RHS'"

* ---------- (A) BJS imputation, province x wave ----------
di as text _newline "  ---- (A) BJS imputation, fe(village_code prov#wave_num) ----"
gen ei = g_wave
replace ei = . if g_wave == 0
xtset village_code wave_num
capture noisily did_imputation conflict_any village_code wave_num ei, ///
    fe(village_code prov#wave_num) autosample pretrends(3)
di as text "  RESULT BJS rc=" _rc

* ---------- (B) Sun-Abraham IW tersaturasi, province x wave ----------
di as text _newline "  ---- (B) Sun-Abraham IW tersaturasi, absorb(village_code pw) ----"
capture noisily eventstudyinteract conflict_any `RHS', absorb(village_code pw) ///
    cohort(g_sa) control_cohort(nvt) vce(cluster village_code)
if _rc {
    di as error "  RESULT SA FAILED rc=" _rc
    log close
    exit
}
matrix b = e(b_iw)
matrix V = e(V_iw)
local names : colnames b
local k = 0
local PRE
foreach nm of local names {
    local ++k
    if substr("`nm'",1,1) == "F" local PRE `PRE' `k'
}
local np : word count `PRE'
matrix R = J(`np', colsof(b), 0)
local r = 0
foreach i of local PRE {
    local ++r
    matrix R[`r', `i'] = 1
}
matrix Rb  = R * b'
matrix RVR = R * V * R'
matrix Wd  = Rb' * invsym(RVR) * Rb
scalar W  = Wd[1,1]
scalar pW = chi2tail(`np', W)
di as text "  RESULT SA provwave joint pretrend: chi2(" `np' ")=" %8.3f W "  p=" %6.4f pW

* ekspor jalur event study untuk figur
tempname fh
file open `fh' using "3. temp/es_sa_provwave_nb2005.csv", write replace
file write `fh' "term,coef,se" _n
local j = 0
foreach nm of local names {
    local ++j
    file write `fh' "`nm'," (b[1,`j']) "," (sqrt(V[`j',`j'])) _n
}
file close `fh'
di as text "  ditulis: 3. temp/es_sa_provwave_nb2005.csv"

di as text _newline "==== DONE ===="
log close
