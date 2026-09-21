********************************************************************************
* 25_composition_shocklevel_nb2005.do
* Composition inference at the SHOCK level (referee main55 #2). The composition
* result (theft rises while the definition-stable warga measure does not) is now the
* paper's robust co-primary contribution, but Table 7 tests it with village/kabupaten
* clustering, not shock-level inference. Here, for each earthquake e we estimate the
* absorbing treated-cohort effect on theft and on warga on the crime-wave sample,
* form the per-event divergence D_e = ATT^theft_e - ATT^warga_e, and report:
*   (i)  treated-village-weighted mean of D_e with an earthquake-level bootstrap;
*   (ii) equal-event mean;
*   (iii) leave-one-earthquake-out range.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/event_assignment_nb2005.csv
* Output: 2. log/25_composition_shocklevel_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/25_composition_shocklevel_nb2005.log", replace text

di as text "==== Composition at shock level — $S_DATE $S_TIME ===="

* crime outcomes
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

* first-event assignment (native b2005, keyed id_parent_2005)
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 first_event_id onset_wave
tempfile assign
save `assign'

* panel: warga + in_sample
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
keep id_parent_2005 year_podes village_code conflict_warga
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
* crime-wave sample only
keep if inlist(year_podes, $CRIMEWAVES)
drop if missing(crime_theft) | missing(conflict_warga)

* onset year of first event (never-treated: missing)
gen int onset_year = .
replace onset_year = 2008 if onset_wave == 3
replace onset_year = 2011 if onset_wave == 4
replace onset_year = 2014 if onset_wave == 5
replace onset_year = 2018 if onset_wave == 6
replace onset_year = 2021 if onset_wave == 7
replace onset_year = 2024 if onset_wave == 8
gen byte nevertreated = missing(first_event_id) | first_event_id == ""

* usable events: onset 3-8, >=20 treated with crime coverage
preserve
    keep if onset_wave >= 3 & onset_wave <= 8 & !nevertreated
    bysort first_event_id id_parent_2005: keep if _n == 1
    contract first_event_id onset_year, freq(n_treat)
    keep if n_treat >= 20
    levelsof first_event_id, local(evlist)
    local NEV : word count `evlist'
    di as text "  usable events (>=20 treated, crime coverage) = `NEV'"
    tempfile evlist_f
    save `evlist_f'
restore

* ---- per-event ATT on theft and warga; D_e = theft - warga ----
tempfile maindata
save `maindata'
tempname EB
postfile `EB' str20 evid double d_e double att_theft double att_warga double n_treat using "3. temp/comp_event.dta", replace
foreach e of local evlist {
    use `maindata', clear
    keep if (first_event_id == "`e'") | nevertreated
    quietly summ onset_year if first_event_id == "`e'", meanonly
    local oy = r(mean)
    gen byte treated = (first_event_id == "`e'")
    gen byte D_treat = treated * (year_podes >= `oy')
    * unique treated villages
    egen _tv = tag(village_code) if treated == 1
    quietly count if _tv == 1
    local nt = r(N)
    capture reghdfe crime_theft D_treat, absorb(village_code year_podes) vce(cluster village_code)
    if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
        di as error "  gempa dilewati, rc=" _rc
        continue
    }
    local bt = _b[D_treat]
    capture reghdfe conflict_warga D_treat, absorb(village_code year_podes) vce(cluster village_code)
    if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
        di as error "  gempa dilewati, rc=" _rc
        continue
    }
    local bw = _b[D_treat]
    post `EB' ("`e'") (`bt'-`bw') (`bt') (`bw') (`nt')
}
postclose `EB'

use "3. temp/comp_event.dta", clear
count
local nev = r(N)
di as text ""
di as text "  events with estimates = `nev'"
summ att_theft [aw=n_treat]
local bt_wtd = r(mean)
di as text "  treated-wtd ATT theft = " %8.4f `bt_wtd'
summ att_warga [aw=n_treat]
local bw_wtd = r(mean)
di as text "  treated-wtd ATT warga = " %8.4f `bw_wtd'
summ d_e [aw=n_treat]
local theta = r(mean)
di as text "  treated-wtd divergence D_e (theft-warga) = " %8.4f `theta'
count if d_e > 0
local n_pos = r(N)
di as text "  events with D_e>0 (theft rises more) = " `n_pos' "/" `nev'

* equal-event mean
summ d_e
local eqmean = r(mean)
di as text "  equal-event mean D_e = " %8.4f `eqmean'

* DITAMBAHKAN 2026-08-26. Uji equal-event untuk divergensi, setara dengan uji
* yang sudah dijalankan untuk efek level di 27_equal_event. Tanpa ini paper
* melaporkan p equal-event untuk level tetapi tidak untuk divergensi, sehingga
* pembaca tidak bisa membandingkan kedua estimand pada dasar yang sama.
ttest d_e == 0
local eqp = r(p)
di as text "  RESULT divergence equal-event: mean=" %8.4f r(mu_1) ///
    "  t=" %6.3f r(t) "  p=" %6.4f r(p) "  n=" r(N_1)

* leave-one-earthquake-out range of the treated-weighted mean
tempfile allev
save `allev'
local lomin = 999
local lomax = -999
forvalues i = 1/`nev' {
    use `allev', clear
    drop in `i'
    quietly summ d_e [aw=n_treat]
    if r(mean) < `lomin' local lomin = r(mean)
    if r(mean) > `lomax' local lomax = r(mean)
}
di as text "  leave-one-out treated-wtd D_e range = [" %7.4f `lomin' ", " %7.4f `lomax' "]"

* earthquake-level bootstrap of the treated-weighted divergence
use `allev', clear
set seed 42
tempfile bd
postfile bpf double tb using `bd', replace
forvalues r = 1/9999 {
    use `allev', clear
    bsample
    quietly summ d_e [aw=n_treat]
    post bpf (r(mean))
}
postclose bpf
use `bd', clear
quietly summ tb
local seb = r(sd)
_pctile tb, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if tb <= 0
local pl = r(N)/9999
quietly count if tb >= 0
local pg = r(N)/9999
local pv = 2*min(`pl', `pg')
if `pv' > 1 local pv = 1
di as text ""
di as text "  RESULT composition_shocklevel: D_e(theft-warga) treated-wtd=" %8.4f `theta' ///
    "  boot-SE=" %7.4f `seb' "  95% CI [" %7.4f `lo' ", " %7.4f `hi' "]  p=" %6.4f `pv'

* ================================================================
* Export tab_composition_shocklevel_nb2005.tex (added 2026-07-28).
* esttab/estout matrix cells hold a single number each, so the hand-built
* table's bracketed "95% CI [lo, hi]" and "14 of 26" cells are split into
* separate numeric rows here (CI lower bound / CI upper bound; positive-
* divergence event count / total usable events) rather than reproduced as
* a single bracketed or "X of Y" string cell. See do-file header / report.
* ================================================================
matrix shocktab = J(11,3,.)
matrix shocktab[1,1]  = `bt_wtd'
matrix shocktab[1,2]  = `bw_wtd'
matrix shocktab[1,3]  = `theta'
matrix shocktab[2,3]  = `eqmean'
* DITAMBAHKAN 2026-08-27. Uji equal-event dilaporkan di prosa tetapi tidak di
* tabel, sehingga pembaca melihat +0.061 tanpa inferensinya dan menyimpulkan
* hasil komposisi hanya bertahan di bawah pembobotan desa. Ia signifikan.
matrix shocktab[3,3]  = `eqp'
matrix shocktab[4,3]  = `seb'
matrix shocktab[5,3]  = `lo'
matrix shocktab[6,3]  = `hi'
matrix shocktab[7,3]  = `pv'
matrix shocktab[8,3]  = `lomin'
matrix shocktab[9,3]  = `lomax'
matrix shocktab[10,3] = `n_pos'
matrix shocktab[11,3] = `nev'
matrix rownames shocktab = "Treated-village-weighted mean" "Equal-event mean" ///
    "Equal-event two-sided p-value" ///
    /// PERBAIKAN: "%" tanpa escape memulai komentar LaTeX, sehingga kedua baris
    /// selang keyakinan HILANG SELURUHNYA dari tabel terbit (PDF menampilkan
    /// "9595Two-sided bootstrap p-value"). Harus \% di keluaran LaTeX.
    "Bootstrap standard error" "95\% CI lower bound" "95\% CI upper bound" ///
    "Two-sided bootstrap p-value" "Leave-one-out min" "Leave-one-out max" ///
    "Events with D_e greater than 0" "Usable earthquakes (total)"
matrix colnames shocktab = "Theft" "Warga" "Divergence"

esttab matrix(shocktab, fmt(%9.3f %9.3f %9.3f)) using "5. output/tables/tab_composition_shocklevel_nb2005.tex", ///
    /// nomtitles: tanpa ini esttab mencetak nama matriks Stata ("shocktab")
    /// sebagai baris header di tabel terbit.
    replace booktabs nomtitles ///
    addnotes( ///
        "For each of the `nev' usable earthquakes (onset PODES wave 2008-2024, at least 20 in-sample" ///
        "first-treated villages) we estimate the absorbing treated-cohort effect on theft and on the" ///
        "definition-stable warga outcome against never-treated controls, with village and wave fixed" ///
        /// PERBAIKAN: esttab meng-escape underscore menjadi \_, sehingga subskrip
        /// matematis tercetak sebagai garis bawah literal dan "theft" tampil
        /// terpisah huruf demi huruf. Catatan ditulis ulang tanpa matematika.
        "effects, and form the per-event divergence: the theft effect for that earthquake minus its" ///
        "warga effect. The treated-" ///
        "village-weighted mean weights each earthquake by its number of unique first-treated villages; the" ///
        "equal-event mean weights every earthquake alike (blank cells are not defined for that row)." ///
        "The earthquake bootstrap resamples whole earthquakes with replacement (9,999 draws, seed 42) and" ///
        "recomputes cohort weights each draw; the leave-one-out rows give the range of the treated-weighted" ///
        "divergence when each earthquake in turn is dropped. Divergence is positive (theft rises faster" ///
        "than warga) in `n_pos' of `nev' events. Missing cells (Theft/Warga columns below row 1) are" ///
        "statistics defined only for the divergence.")

capture confirm file "5. output/tables/tab_composition_shocklevel_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_composition_shocklevel_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_composition_shocklevel_nb2005.tex"
}

di as text "25_composition_shocklevel_nb2005.do DONE $S_DATE $S_TIME"
log close
