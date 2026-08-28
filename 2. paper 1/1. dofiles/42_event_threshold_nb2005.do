********************************************************************************
* 42_event_threshold_nb2005.do
*
* PERTANYAAN. Referee berulang kali menahan nilai inferensi dengan alasan
* "hanya 19 guncangan". Angka 19 bukan batas data melainkan pilihan ambang:
* 13_stacked_event memakai `keep if n_treat >= 20`. Katalog memuat 64 event
* dengan onset 2008-2024. Do-file ini menguji apakah kesimpulan tingkat gempa
* bergantung pada ambang tersebut.
*
* DESAIN. Setiap stack dibangun independen (treated = desa yang event
* pertamanya e; kontrol = never-treated atau not-yet-treated), sehingga ATT
* per-event TIDAK bergantung pada event mana lagi yang ikut. Karena itu kita
* estimasi SEKALI pada ambang terendah (>=2 desa), lalu menghitung agregat di
* tiap ambang dengan menyaring hasil per-event. Ekuivalen persis dengan
* menjalankan ulang tiap ambang, tetapi jauh lebih cepat.
*
* TIDAK MENGUBAH apa pun yang sudah ada. Semua keluaran memakai nama baru.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/event_assignment_nb2005.csv
* Output: 3. temp/stacked_event_specific_lowthr.dta
*         5. output/event_threshold_sensitivity.csv
*         2. log/42_event_threshold_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/42_event_threshold_nb2005.log", replace text

di as text "==== Sensitivitas ambang ukuran event — $S_DATE $S_TIME ===="

local THRMIN = 2          // ambang terendah yang diestimasi
local BREPS  = 9999       // draw bootstrap blok event
set seed 42

* ---------------------------------------------------------------- penugasan --
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using `assign', keep(master match) nogenerate
gen own_onset = onset_wave
replace own_onset = 99 if missing(own_onset)
keep id_parent_2003 village_code wave_num conflict_any own_onset ev_id
tempfile base
save `base'

* --------------------------------------------- daftar event di ambang bawah --
preserve
    keep if own_onset >= 3 & own_onset <= 8
    bysort ev_id id_parent_2003: keep if _n == 1
    contract ev_id own_onset, freq(n_treat)
    keep if n_treat >= `THRMIN'
    sort own_onset n_treat
    tempfile events
    save `events'
    local NEV = _N
restore
di as text "  event dengan >=`THRMIN' desa first-treated: `NEV'"

* ----------------------------------------------- DiD per event, satu per satu --
tempname EB
postfile `EB' str24 evid double b_event double se_event double n_treat_event ///
    double onset_wave using "3. temp/stacked_event_specific_lowthr.dta", replace

quietly levelsof ev_id if own_onset >= 3 & own_onset <= 8, local(evlist)
local k = 0
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        if _N == 0 continue
        local oe = own_onset[1]
        local nt = n_treat[1]
    }
    quietly {
        use `base', clear
        gen byte treated = (ev_id == "`e'") & !missing(ev_id)
        keep if treated == 1 | own_onset == 99 | own_onset > `oe'
        drop if treated == 0 & wave_num >= own_onset
        gen rel = wave_num - `oe'
        keep if inrange(rel, -2, 2)
        gen byte post = (wave_num >= `oe')
        gen byte D = treated * post
    }
    * butuh variasi di kedua sisi; lewati stack degenerate
    quietly count if treated == 1 & post == 1
    if r(N) == 0 continue
    quietly count if treated == 1 & post == 0
    if r(N) == 0 continue

    capture quietly reghdfe conflict_any D, absorb(village_code wave_num) vce(cluster village_code)
    if _rc | missing(_se[D]) | _se[D] == 0 continue
    post `EB' ("`e'") (_b[D]) (_se[D]) (`nt') (`oe')
    local ++k
}
postclose `EB'
di as text "  event dengan estimasi valid: `k'"

* ------------------------------------------------ agregat di setiap ambang --
use "3. temp/stacked_event_specific_lowthr.dta", clear
tempfile perevent
save `perevent'

tempname RES
postfile `RES' double thr double n_events double tvw double eqmean double eq_p ///
    double boot_se double ci_lo double ci_hi double boot_p double n_villages ///
    using "3. temp/_thrres.dta", replace

foreach T in 2 5 10 20 {
    use `perevent', clear
    keep if n_treat_event >= `T'
    local NE = _N
    if `NE' < 3 continue

    quietly summ n_treat_event
    local nv = r(sum)

    * (i) rata-rata terbobot jumlah desa terpapar
    quietly summ b_event [aw=n_treat_event]
    local tvw = r(mean)

    * (ii) rata-rata equal-event + uji t
    quietly ttest b_event == 0
    local eqm = r(mu_1)
    local eqp = r(p)

    * (iii) bootstrap blok event atas rata-rata terbobot
    tempfile draws
    tempname bpf
    postfile `bpf' double th using `draws', replace
    forvalues r = 1/`BREPS' {
        preserve
            bsample
            quietly summ b_event [aw=n_treat_event]
            post `bpf' (r(mean))
        restore
    }
    postclose `bpf'
    preserve
        use `draws', clear
        quietly summ th, detail
        local bse = r(sd)
        _pctile th, p(2.5 97.5)
        local lo = r(r1)
        local hi = r(r2)
        quietly count if th <= 0
        local pneg = r(N)/_N
        local bp = 2*min(`pneg', 1-`pneg')
    restore

    post `RES' (`T') (`NE') (`tvw') (`eqm') (`eqp') (`bse') (`lo') (`hi') (`bp') (`nv')
    di as text ""
    di as text "  ---- ambang >=`T' desa ----"
    di as text "    event = `NE'   desa terpapar = `nv'"
    di as text "    treated-village-weighted = " %8.4f `tvw' ///
               "   boot SE = " %6.4f `bse' "   95% CI [" %6.4f `lo' ", " %6.4f `hi' "]   p = " %6.4f `bp'
    di as text "    equal-event mean         = " %8.4f `eqm' "   p = " %6.4f `eqp'
}
postclose `RES'

use "3. temp/_thrres.dta", clear
gsort -thr
list, noobs sep(0)
export delimited "5. output/event_threshold_sensitivity.csv", replace

di as text ""
di as text "==== selesai — $S_DATE $S_TIME ===="
log close
