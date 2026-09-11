********************************************************************************
* 29_covtrends_nb2005.do  (dipulihkan dari _archive 2026-08-24)
* Refresh ALL covariate CS pre/post aggregates with the EXACT tab:covtrends spec
* (in_sample, window-aligned, drop g_wave==2, no controls), including
* dist_district_cap (missing from the original producer). Gives current numbers
* to regenerate the stale appendix table.
* PERUBAHAN 2026-08-24: opsi long2 ditambahkan agar konvensi pre-trend sama
* dengan spesifikasi CS utama. Catatan: pop/n_hh hanya ada s/d gelombang 2011,
* sehingga ln_pop dan ln_hh bertumpu pada tiga gelombang awal saja.
* Output: 2. log/29_covtrends_nb2005.log, 3. temp/covtrends_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/29_covtrends_nb2005.log", replace text

di as text "==== COVTRENDS REFRESH (exact table spec) — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2

gen double ln_pop = ln(1 + pop)
gen double ln_hh  = ln(1 + n_hh)

tempname pf
postfile `pf' str24 var double pre pre_p post post_p using "3. temp/covtrends_nb2005.dta", replace

foreach v in ln_pop ln_hh any_hh_elec rd_asph internet police n_puskesmas pusk_avail n_schl_prm dist_district_cap {
    capture confirm variable `v'
    if _rc {
        di as error "  `v': missing, skipped"
        continue
    }
    capture noisily csdid `v', ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "  `v': csdid FAILED rc=" _rc
        continue
    }
    capture noisily csdid_estat event
    * Tanpa cek ini, kegagalan csdid_estat pada satu luaran membuat r(table)
    * tetap berisi matriks luaran SEBELUMNYA, dan nilainya ter-post dengan nama
    * luaran yang baru. Kegagalan nyata memang terjadi di sini: ln_pop dan ln_hh
    * mati di Mata karena pop dan n_hh berhenti di gelombang 4.
    if _rc {
        di as error "  csdid_estat `v' GAGAL rc=" _rc " -- diposting sebagai missing"
        post `pf' ("`v'") (.) (.) (.) (.)
        continue
    }
    matrix EV = r(table)
    di as result "  RESULT `v':  Pre_avg=" %8.4f EV[1,1] " (p=" %6.4f EV[4,1] ")   Post_avg=" %8.4f EV[1,2] " (p=" %6.4f EV[4,2] ")"
    post `pf' ("`v'") (EV[1,1]) (EV[4,1]) (EV[1,2]) (EV[4,2])
}

postclose `pf'
use "3. temp/covtrends_nb2005.dta", clear
list, noobs
export delimited using "3. temp/covtrends_nb2005.csv", replace

di as text ""
di as text "==== DONE $S_DATE $S_TIME ===="
log close
