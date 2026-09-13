*===============================================================================
* 70_onset_shocklevel_nb2005.do
* Referee prioritas #1: bawa hasil ONSET ke tingkat gempa, setara dengan analisis
* komposisi di 25_composition_shocklevel. Onset kini memimpin abstrak, jadi
* inferensinya harus berdiri di unit penugasan sebenarnya: gempa, bukan desa.
* Menghasilkan: estimasi per gempa, rata-rata tertimbang desa terpapar,
* rata-rata equal-event, bootstrap blok gempa, dan rentang leave-one-event-out.
*===============================================================================
version 19
set more off
capture log close
* [2026-09-13] cd dilepas dari patokan keras, mengikuti konvensi berkas lain:
* PROJECT_ROOT dari environment kalau ada, jatuh ke path absolut kalau tidak.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/70_onset_shocklevel_nb2005.log", replace text
di _dup(70) "="
di "70_onset_shocklevel_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

*── desain tercocokkan dalam-gempa, replika 22_local_matched ──────────────────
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
keep id_parent_2003 village_code wave_num conflict_any pop rd_asph police dist_district_cap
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

* riwayat konflik pra-paparan, pra-determinasi dalam sel
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)

* pencocokan eksak dalam gempa, seperti 22_local_matched
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
egen cell = group(stack_id pre_conf_m1)
bysort cell: egen has_t = max(treated)
bysort cell: egen has_c = max(1 - treated)
gen byte matched = (has_t == 1 & has_c == 1)
qui count if missing(cell)
di as text "  baris sel kosong (cell) = " r(N)
replace matched = 0 if missing(cell)
keep if matched == 1

* margin ONSET: desa tanpa riwayat konflik pra-paparan
keep if ever_pre == 0
qui count
di as text "  baris margin onset (tercocokkan) = " r(N)
qui levelsof stack_id, local(SL)
local nev0 : word count `SL'
di as text "  gempa dalam desain = `nev0'"

tempfile MD
save `MD', replace

*── estimasi per gempa ───────────────────────────────────────────────────────
tempname EB
postfile `EB' double sid double b_e double n_treat using "3. temp/onset_event.dta", replace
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

use "3. temp/onset_event.dta", clear
qui count
local nev = r(N)
di _n as text "  gempa dengan estimasi = `nev'"

qui summ b_e [aw=n_treat]
local wtd = r(mean)
di as text "  RESULT onset treated-wtd mean = " %8.5f `wtd'
qui summ b_e
local eq = r(mean)
local eqsd = r(sd)
* [2026-09-13] Presisi dinaikkan ke tujuh desimal. build_onset_table.py memparsing
* baris ini lalu membulatkannya lagi ke empat desimal, jadi lima desimal di sini
* membuat pembulatan kedua itu bisa berbeda dari pembulatan Stata atas nilai
* presisi penuh. Akibatnya tab_onset mencetak +0.0102 untuk besaran yang
* tab_onset_inference, yang ditulis Stata langsung, cetak sebagai 0.0101.
di as text "  RESULT onset equal-event mean = " %10.7f `eq'
qui ttest b_e == 0
di as text "  RESULT onset equal-event p = " %6.4f r(p) "   (sd " %7.5f `eqsd' ")"
qui count if b_e > 0
di as text "  gempa dengan efek onset positif = " r(N) "/" `nev'

* leave-one-earthquake-out pada rata-rata tertimbang
local lomin = 99
local lomax = -99
forvalues i = 1/`nev' {
    qui summ b_e [aw=n_treat] if _n != `i'
    if r(mean) < `lomin' local lomin = r(mean)
    if r(mean) > `lomax' local lomax = r(mean)
}
di as text "  RESULT onset leave-one-out range = [" %8.5f `lomin' ", " %8.5f `lomax' "]"

* bootstrap blok gempa pada rata-rata tertimbang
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
di as text "  RESULT onset bootstrap SE = " %8.5f r(sd) "   (B=`B')"
_pctile tb, p(2.5 97.5)
di as text "  RESULT onset bootstrap 95% CI = [" %8.5f r(r1) ", " %8.5f r(r2) "]"
qui count if tb <= 0
local pb = 2*min(r(N)/`B', 1 - r(N)/`B')
di as text "  RESULT onset bootstrap two-sided p = " %6.4f `pb'

di _n _dup(70) "="
di "70_onset_shocklevel_nb2005.do  DONE  $S_DATE $S_TIME"
log close
