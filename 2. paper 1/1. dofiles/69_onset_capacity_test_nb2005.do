*===============================================================================
* 69_onset_capacity_test_nb2005.do
* PREDIKSI BERISIKO dari kerangka yang direstrukturisasi.
* Kerangka menyatakan: kelanjutan bersifat capacity-elastic dan trigger-inelastic;
* onset kebalikannya. Implikasinya bisa gagal:
*   moderator KAPASITAS pra-paparan seharusnya menggigit pada margin kelanjutan
*   (desa berriwayat konflik) TETAPI TIDAK pada margin onset (desa damai).
* Moderator: sinyal seluler 2005, pra-determinasi, dipakai paper sbg bukti
* mekanisme terkuatnya (interaksi -0.0201 pada level).
* Kalau interaksi sinyal juga menggigit pada onset, kerangka ini SALAH.
* EKSPLORASI: belum masuk paper.
*===============================================================================
version 19
set more off
capture log close
* [2026-09-13] cd dilepas dari patokan keras, mengikuti konvensi berkas lain:
* PROJECT_ROOT dari environment kalau ada, jatuh ke path absolut kalau tidak.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/69_onset_capacity_test_nb2005.log", replace text
di _dup(70) "="
di "69_onset_capacity_test_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any mblphn
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)

* riwayat konflik pra-paparan (pra-determinasi dalam stack)
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)

* moderator kapasitas: sinyal seluler pada gelombang 2005, tetap per desa
gen byte _s05 = mblphn if wave_num == 2
bysort id_parent_2003: egen sig05 = max(_s05)
qui su sig05
di as text "  pangsa desa dengan sinyal 2005 = " %5.3f r(mean) "   N=" r(N)

* common support: butuh kedua nilai moderator dalam sel
qui count if !mi(sig05)
di as text "  baris dengan moderator terdefinisi = " r(N)

di _n _dup(70) "="
di "  UJI: apakah moderator KAPASITAS menggigit di kedua margin?"
di _dup(70) "="
foreach g in 0 1 {
    local lab = cond(`g'==0, "ONSET (tanpa riwayat konflik)", "KELANJUTAN (ada riwayat konflik)")
    di _n as text "  --- `lab' ---"
    qui count if ever_pre == `g' & treated == 1 & post == 0
    di as text "    sel terpapar-pra = " r(N)
    * efek utama
    capture noisily reghdfe conflict_any D if ever_pre == `g', absorb(sv sw) vce(cluster village_code)
    if !_rc {
        di as text "    RESULT g`g' utama : D=" %9.5f _b[D] " (SE " %8.5f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
    }
    * interaksi dengan moderator kapasitas
    capture noisily reghdfe conflict_any c.D##c.sig05 if ever_pre == `g', absorb(sv sw) vce(cluster village_code)
    if !_rc {
        di as text "    RESULT g`g' interaksi sinyal = " %9.5f _b[c.D#c.sig05] " (SE " %8.5f _se[c.D#c.sig05] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[c.D#c.sig05]/_se[c.D#c.sig05])) " N=" e(N)
        di as text "      efek pada desa TANPA sinyal = " %9.5f _b[D]
        qui lincom D + c.D#c.sig05
        di as text "      efek pada desa DENGAN sinyal = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p)
    }
}

di _n _dup(70) "="
di "69_onset_capacity_test_nb2005.do  DONE  $S_DATE $S_TIME"
log close
