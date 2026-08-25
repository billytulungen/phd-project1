********************************************************************************
* 30_pretreat_growth_nb2005.do   (baru, 2026-08-24)
* Pertumbuhan ln(pop) dan ln(hh) pra-perlakuan 2005-2008 menurut status kohort.
* MENGGANTIKAN pengelompokan `ever = (g_wave > 2)` yang dipakai
* 08_slopebalance_nb2005.do: definisi itu memasukkan 9.856 desa always-treated
* (g_wave==2) ke dalam kelompok "never treated", dan justru kelompok itulah yang
* tumbuh paling cepat -- sehingga selisihnya terbaca terbalik.
* Di sini ketiga kelompok dipisah: never (g=0), staggered (g>=3), always (g=2).
* Catatan: pop/n_hh hanya tersedia s/d gelombang 2011, jadi jendela 2005-2008.
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/30_pretreat_growth_nb2005.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen double _p05 = ln(1+pop) if wave_num==2
gen double _p08 = ln(1+pop) if wave_num==3
gen double _h05 = ln(1+n_hh) if wave_num==2
gen double _h08 = ln(1+n_hh) if wave_num==3
bysort village_code: egen double lp05 = max(_p05)
bysort village_code: egen double lp08 = max(_p08)
bysort village_code: egen double lh05 = max(_h05)
bysort village_code: egen double lh08 = max(_h08)
gen double g_lnpop = lp08 - lp05
gen double g_lnhh  = lh08 - lh05
gen byte grp = .
replace grp = 0 if g_wave == 0
replace grp = 1 if g_wave > 2 & !mi(g_wave)
replace grp = 2 if g_wave == 2
label define G 0 "Never treated" 1 "Staggered treated (g>=3)" 2 "Always treated (g=2)"
label values grp G
di as text "==== pertumbuhan pra-perlakuan 2005-2008, per kelompok ===="
tabstat g_lnpop g_lnhh if wave_num == 2, by(grp) stat(mean sd n) format(%9.4f)
di as text ""
di as text "==== uji beda: staggered-treated vs never-treated ===="
ttest g_lnpop if wave_num==2 & inlist(grp,0,1), by(grp)
ttest g_lnhh  if wave_num==2 & inlist(grp,0,1), by(grp)
log close
