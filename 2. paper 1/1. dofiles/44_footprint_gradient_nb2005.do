********************************************************************************
* 44_footprint_gradient_nb2005.do
*
* PERTANYAAN. Seksi 5.7.1 melaporkan bahwa enam gempa berjejak terluas punya
* efek rata-rata -0.038 sementara tiga belas gempa kecil mendekati nol, lalu
* menandai bacaan itu sebagai POST HOC. Kalau jejak benar-benar memprediksi
* efek per gempa secara KONTINU, kegagalan estimand equal-event berubah dari
* konsesi menjadi temuan yang dijelaskan: efek berskala dengan seberapa besar
* jaringan aksi kolektif yang dilumpuhkan.
*
* CATATAN PENTING. Paper mendefinisikan jejak sebagai "the number of villages it
* shakes at MMI>=VI", tetapi 13_stacked_event mengoperasionalkannya sebagai
* n_treat_event >= 150, yaitu jumlah desa yang PERTAMA KALI terpapar pada event
* itu. Keduanya berbeda: desa yang sudah terpapar gempa sebelumnya tidak masuk
* hitungan first-treated. Do-file ini menghitung jejak SEBENARNYA dari
* mmi_event_native_b2005 dan menguji keduanya berdampingan.
*
* DESAIN. Meta-regresi tingkat gempa: ATT per event (dari 42_event_threshold)
* diregresikan pada log jejak, ditimbang presisi (1/se^2). Magnitudo dimasukkan
* sebagai pesaing, karena klaim paper adalah jejak yang menentukan, bukan
* magnitudo. Dengan n gempa kecil, inferensi utama memakai bootstrap event.
*
* Input:  3. temp/mmi_event_native_b2005.csv
*         3. temp/stacked_event_specific_lowthr.dta   (dari 42)
*         4. cleandata/analysis_panel_nb2005.dta      (untuk pembatasan in-sample)
* Output: 2. log/44_footprint_gradient_nb2005.log
*         3. temp/event_footprint_nb2005.dta
*         5. output/footprint_gradient.csv
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/44_footprint_gradient_nb2005.log", replace text

di _dup(78) "="
di "44_footprint_gradient_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(78) "="

set seed 42
local BREPS 9999

* ------------------------------------------------ desa in-sample (nb2005) ----
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
bysort id_parent_2003: keep if _n == 1
keep id_parent_2003
rename id_parent_2003 id_parent_2005
* Normalisasi ke 10 digit berpadding nol, persis seperti 42_event_threshold.
* Tanpa ini merge gagal diam-diam untuk kode desa yang berawalan nol.
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile insample
save `insample'
di as text "  desa in-sample = " _N

* ---------------------------------------------- jejak sebenarnya per gempa ---
* Jejak = jumlah desa in-sample yang diguncang MMI >= VI oleh event tersebut,
* TERMASUK desa yang sudah terpapar gempa lain sebelumnya.
import delimited "3. temp/mmi_event_native_b2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep if mmi_mean_event >= 6
di as text "  baris MMI>=VI seluruh Indonesia = " _N
quietly levelsof id_parent_2005 if _n<=0, local(_dummy)
preserve
    bysort id_parent_2005: keep if _n==1
    di as text "  desa berbeda dengan MMI>=VI (semua) = " _N
restore
merge m:1 id_parent_2005 using `insample', keep(master match)
di as text ""
di as text "  ==== merge desa MMI>=VI ke sampel analisis ===="
tab _merge
keep if _merge == 3
drop _merge
di as text "  baris MMI>=VI di desa in-sample = " _N
preserve
    bysort id_parent_2005: keep if _n==1
    di as text "  desa in-sample yang pernah MMI>=VI = " _N
    di as text "  (bandingkan 3.207 desa ever-treated di paper)"
restore

preserve
    contract event_id, freq(footprint)
    label var footprint "desa in-sample diguncang MMI>=VI oleh event ini"
    tempfile fp
    save `fp'
    di as text "  event dengan minimal satu desa MMI>=VI = " _N
restore

* MMI puncak per event, untuk deskripsi. event_date bertipe string, jadi
* dipakai firstnm bukan min.
collapse (max) max_mmi = mmi_mean_event (firstnm) event_date, by(event_id)
merge 1:1 event_id using `fp', nogenerate
save "3. temp/event_footprint_nb2005.dta", replace

* ------------------------------------------------ gabung dengan ATT per event -
use "3. temp/stacked_event_specific_lowthr.dta", clear
rename evid event_id
merge 1:1 event_id using "3. temp/event_footprint_nb2005.dta", keep(master match)
di as text ""
di as text "  ==== hasil merge ATT x jejak ===="
tab _merge
keep if _merge == 3
drop _merge
di as text "  event dengan ATT dan jejak = " _N

* magnitudo dari katalog, kalau tersedia di berkas event lama
capture confirm file "4. cleandata/mmi_event_level.dta"
if _rc == 0 {
    preserve
        use "4. cleandata/mmi_event_level.dta", clear
        bysort event_id: keep if _n == 1
        keep event_id mag
        tempfile magf
        save `magf'
    restore
    merge 1:1 event_id using `magf', keep(master match) nogenerate
    quietly count if !missing(mag)
    di as text "  event dengan magnitudo tersedia = " r(N) " dari " _N
}

gen double prec  = 1/(se_event^2)
gen double lfoot = ln(footprint)
gen double lntre = ln(n_treat_event)
label var lfoot "ln(jejak MMI>=VI)"
label var lntre "ln(desa first-treated)"

di _n _dup(78) "-"
di "DESKRIPTIF"
di _dup(78) "-"
summarize footprint n_treat_event b_event se_event, detail sep(0)
di as text ""
di as text "  korelasi jejak vs first-treated:"
correlate footprint n_treat_event
di as text "  korelasi ln jejak vs ln first-treated:"
correlate lfoot lntre

* ================================ PART 1: gradien jejak (meta-regresi) ========
di _n _dup(78) "-"
di "PART 1: apakah efek per gempa berskala dengan jejaknya?"
di _dup(78) "-"

di as text ""
di as text "  (a) ATT pada ln(jejak), tertimbang presisi"
regress b_event lfoot [aw=prec], robust
local b_f  = _b[lfoot]
local se_f = _se[lfoot]
local p_f  = 2*ttail(e(df_r), abs(`b_f'/`se_f'))
di as text "  HASIL (a): slope = " %8.4f `b_f' " (" %6.4f `se_f' ")  p = " %6.4f `p_f'

di as text ""
di as text "  (b) sama, tanpa pembobotan (setiap gempa satu suara)"
quietly regress b_event lfoot, robust
di as text "  HASIL (b): slope = " %8.4f _b[lfoot] " (" %6.4f _se[lfoot] ")" ///
    "  p = " %6.4f (2*ttail(e(df_r), abs(_b[lfoot]/_se[lfoot])))

di as text ""
di as text "  (c) memakai definisi paper: ln(desa first-treated)"
quietly regress b_event lntre [aw=prec], robust
di as text "  HASIL (c): slope = " %8.4f _b[lntre] " (" %6.4f _se[lntre] ")" ///
    "  p = " %6.4f (2*ttail(e(df_r), abs(_b[lntre]/_se[lntre])))

* ================================ PART 2: jejak lawan magnitudo ==============
capture confirm variable mag
if _rc == 0 {
    di _n _dup(78) "-"
    di "PART 2: jejak lawan magnitudo. Klaim paper: jejak menang."
    di _dup(78) "-"
    quietly count if !missing(mag)
    if r(N) >= 10 {
        di as text ""
        di as text "  (a) magnitudo sendirian"
        quietly regress b_event mag [aw=prec], robust
        di as text "      slope = " %8.4f _b[mag] " (" %6.4f _se[mag] ")" ///
            "  p = " %6.4f (2*ttail(e(df_r), abs(_b[mag]/_se[mag]))) "  N = " e(N)
        di as text "  (b) keduanya bersama"
        quietly regress b_event lfoot mag [aw=prec], robust
        di as text "      ln(jejak) = " %8.4f _b[lfoot] " (" %6.4f _se[lfoot] ")" ///
            "  p = " %6.4f (2*ttail(e(df_r), abs(_b[lfoot]/_se[lfoot])))
        di as text "      magnitudo = " %8.4f _b[mag] " (" %6.4f _se[mag] ")" ///
            "  p = " %6.4f (2*ttail(e(df_r), abs(_b[mag]/_se[mag]))) "  N = " e(N)
    }
    else di as text "  magnitudo tersedia untuk " r(N) " event saja, dilewati."
}

* ================================ PART 3: bootstrap event ====================
di _n _dup(78) "-"
di "PART 3: bootstrap gempa. Dengan n sekecil ini, ini inferensi utamanya."
di _dup(78) "-"
tempfile draws
tempname bpf
postfile `bpf' double slope using `draws', replace
forvalues r = 1/`BREPS' {
    preserve
        bsample
        capture quietly regress b_event lfoot [aw=prec]
        if _rc == 0 post `bpf' (_b[lfoot])
        else post `bpf' (.)
    restore
}
postclose `bpf'
preserve
    use `draws', clear
    quietly drop if missing(slope)
    quietly summarize slope, detail
    local bse = r(sd)
    _pctile slope, p(2.5 97.5)
    local lo = r(r1)
    local hi = r(r2)
    quietly count if slope >= 0
    local ppos = r(N)/_N
    local bp = 2*min(`ppos', 1-`ppos')
    di as text "  slope bootstrap: SE = " %7.4f `bse' ///
        "   95% CI [" %7.4f `lo' ", " %7.4f `hi' "]   p = " %6.4f `bp'
restore

* ================================ PART 4: prediksi terukur ===================
di _n _dup(78) "-"
di "PART 4: apa artinya slope itu"
di _dup(78) "-"
quietly summarize footprint, detail
local p25 = r(p25)
local p75 = r(p75)
local dpred = `b_f'*(ln(`p75')-ln(`p25'))
di as text "  jejak persentil 25 = " %8.0f `p25' " desa"
di as text "  jejak persentil 75 = " %8.0f `p75' " desa"
di as text "  selisih efek yang diprediksi antara keduanya = " %8.4f `dpred' " poin"
di as text "  (bandingkan ATT headline sekitar -0.015 sampai -0.024)"

* ---------------------------------------------------------------- ringkasan --
preserve
    clear
    set obs 6
    gen str28 item = ""
    gen double value = .
    replace item = "n_events"          in 1
    replace item = "slope_lfoot_wtd"   in 2
    replace value = `b_f'              in 2
    replace item = "slope_p_analytic"  in 3
    replace value = `p_f'              in 3
    replace item = "slope_boot_lo"     in 4
    replace value = `lo'               in 4
    replace item = "slope_boot_hi"     in 5
    replace value = `hi'               in 5
    replace item = "slope_boot_p"      in 6
    replace value = `bp'               in 6
    export delimited "5. output/footprint_gradient.csv", replace
restore

di _n _dup(78) "="
di "44_footprint_gradient_nb2005.do  DONE  $S_DATE  $S_TIME"
di _dup(78) "="
log close
