********************************************************************************
* 35_guardianship_het_nb2005.do
* UJI PEMBEDA: apakah kenaikan pencurian terkonsentrasi di desa yang PUNYA
* ronda untuk hilang?
*
* Dua penjelasan menghasilkan empat tanda yang sama:
*   (A) kapasitas aksi kolektif rusak -> ronda lapse -> pencurian naik
*   (B) motif naik + pengungsian fisik -> rumah kosong -> pencurian naik
* Keduanya hanya berpisah pada satu margin: (A) memprediksi kenaikan pencurian
* terkonsentrasi di desa yang punya pos kamling PRA-perlakuan; (B) memprediksi
* kenaikan kira-kira seragam, karena rumah kosong dan motif tidak peduli apakah
* ronda pernah ada.
*
* Moderator = keberadaan pos kamling pada gelombang PRA-paparan terakhir, jadi
* pre-determined dan bukan bad control.
* Output: 2. log/35_guardianship_het_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/35_guardianship_het_nb2005.log", replace text

di as text "==== Heterogenitas penjagaan: pencurian x pos kamling pra-perlakuan ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
keep id_parent_2003 year_podes siskam_build crime_theft crime_robbery
tempfile mech
save `mech'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `mech', keep(master match) nogenerate

* moderator: pos kamling di gelombang pra-paparan TERAKHIR (pre-determined)
gen byte pre_cell = (g_wave > 0 & wave_num == g_wave - 1)
gen byte sk_pre_tmp = siskam_build if pre_cell == 1
bysort village_code: egen byte sk_pre = max(sk_pre_tmp)
drop sk_pre_tmp

quietly count if !missing(sk_pre)
di as text "  desa dgn moderator terdefinisi (baris): " r(N)
quietly summarize sk_pre
di as text "  pangsa punya pos kamling pra-paparan: " %6.3f r(mean)

di as text " "
di as text "==== Pencurian: D_treat x pos kamling pra-paparan ===="
reghdfe crime_theft c.D_treat##i.sk_pre, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT theft main (sk_pre=0): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
di as text "  RESULT theft interaction:     b=" %8.4f _b[1.sk_pre#c.D_treat] "  SE=" %7.4f _se[1.sk_pre#c.D_treat] "  t=" %6.2f _b[1.sk_pre#c.D_treat]/_se[1.sk_pre#c.D_treat]
test 1.sk_pre#c.D_treat
di as text "  RESULT theft interaction p = " %6.4f r(p)

di as text " "
di as text "==== Perbandingan: konflik komunal (kontrol) ===="
reghdfe conflict_any c.D_treat##i.sk_pre, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT conflict main (sk_pre=0): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
di as text "  RESULT conflict interaction:     b=" %8.4f _b[1.sk_pre#c.D_treat] "  SE=" %7.4f _se[1.sk_pre#c.D_treat]
test 1.sk_pre#c.D_treat
di as text "  RESULT conflict interaction p = " %6.4f r(p)

di as text " "
di as text "==== DONE ===="
log close
