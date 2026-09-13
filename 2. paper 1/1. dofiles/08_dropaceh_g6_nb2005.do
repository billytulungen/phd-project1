********************************************************************************
* 08_dropaceh_g6_nb2005.do
* ROBUSTNESS (referee): is the headline ATT driven by the positive-outlier G6
* cohort (Aceh Pidie Jaya, floor effect) or by Aceh province more broadly?
* Re-estimates the primary CS(2021) spec (dripw, notyet, $ctrl_base) dropping:
*   (1) main (reference, full sample)
*   (2) drop G6 cohort (g_wave==6 treated villages)
*   (3) drop Aceh province (id_parent_2003 begins "11")
*   (4) drop Aceh + G6
* Province derived from id_parent_2003 first 2 digits (BPS: Aceh = 11).
* Outcomes: conflict_any (composite) and conflict_warga.
* (Brace-free.) Output: 2. log/08_dropaceh_g6_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
* [2026-09-13] Nama log ikut $DA_ONLY, kalau tidak invokasi kedua menimpa log
* invokasi pertama dan separuh hasilnya hilang dari jejak.
local _lgsuf = ""
if "$DA_ONLY" != "" local _lgsuf "_$DA_ONLY"
log using "2. log/08_dropaceh_g6_nb2005`_lgsuf'.log", replace text

di as text "==== Drop-Aceh / Drop-G6 robustness ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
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

* province from id_parent_2003 (str10); Aceh = "11"
gen str2 prov2 = substr(id_parent_2003, 1, 2)
gen byte aceh = (prov2 == "11")
di as text "  Aceh villages (village-waves) in sample: "
count if aceh == 1
di as text "  G6 cohort village-waves: "
count if g_wave == 6
di as text "  Aceh share of G6: "
count if g_wave == 6 & aceh == 1

* [2026-09-13] DIPECAH PER LUARAN. Delapan panggilan csdid dengan long2 memakan
* sekitar enam menit masing-masing, jadi satu invokasi menembus batas satu jam
* sesi server Stata dan dibunuh di tengah jalan. Itu terjadi tiga kali hari ini,
* berhenti di 5, 3, dan 7 hasil dari 8, tiap kali meninggalkan log terpotong dan
* sekali meninggalkan CSV tergandakan. Sekarang tiap luaran dijalankan terpisah
* lewat global $DA_ONLY dan menulis ke berkasnya sendiri, sehingga tidak ada dua
* penulis yang berbagi satu jalur postfile dan tiap invokasi selesai jauh di
* dalam batas waktu. Tanpa $DA_ONLY, berkas ini berjalan seperti semula.
local OUTC "conflict_any conflict_warga"
if "$DA_ONLY" != "" local OUTC "$DA_ONLY"
local dtapath "3. temp/dropaceh_g6_nb2005.dta"
if "$DA_ONLY" != "" local dtapath "3. temp/dropaceh_g6_$DA_ONLY.dta"
di as text "  luaran dijalankan : `OUTC'"
di as text "  postfile menulis ke: `dtapath'"

tempname pf
postfile `pf' str14 outcome str12 spec double att se p pre pre_p n ///
    using "`dtapath'", replace

foreach y of local OUTC {
    * ---- (1) main ----
    * ---- (2) drop G6 / (3) drop Aceh / (4) drop both ----
    foreach s in main dropG6 dropAceh dropboth {
        preserve
        if "`s'" == "dropG6"   drop if g_wave == 6
        if "`s'" == "dropAceh" drop if aceh == 1
        if "`s'" == "dropboth" drop if aceh == 1 | g_wave == 6
        di as text " "
        di as text "==== `y' | `s' ===="
        set seed 42
        * [2026-09-13] long2 DITAMBAHKAN. Header berkas ini mengaku mereplikasi
        * spesifikasi CS(2021) primer, tetapi 08_analysis_csdid_nb2005.do memakai
        * long2 dan berkas ini tidak. Tanpa long2 basisnya berjalan, sehingga
        * Pre_avg yang dilaporkan bukan besaran yang sama: run tanpa long2 memberi
        * Pre_avg +0.0149 untuk komposit sementara spesifikasi primer memberi
        * -0.0077. Kolom pra-tren tabel ini karena itu tidak sebanding dengan
        * yang dikutip di mana pun lagi sampai opsi ini dipasang.
        capture noisily csdid `y' $ctrl_base, ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
        if _rc {
            di as error "  csdid `y' `s' FAILED rc=" _rc
            restore
            continue
        }
        local N = e(N)
        csdid_estat simple
        matrix S = r(table)
        csdid_estat event
        matrix E = r(table)
        di as text "  RESULT `y' `s': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] ///
            "  Pre_avg=" %8.4f E[1,1] " p=" %6.4f E[4,1] "  N=" `N'
        post `pf' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (S[4,1]) (E[1,1]) (E[4,1]) (`N')
        restore
    }
}
postclose `pf'

use "`dtapath'", clear
* [2026-09-13] Penjaga jumlah baris. `postfile` memotong berkasnya saat DIBUKA dan
* baru commit saat `postclose`, sehingga dua sesi yang tumpang tindih MENYAMBUNG
* hasilnya, bukan saling menimpa. Terukur hari ini: 16 baris dengan paruh pertama
* sama persis dengan paruh kedua, dua kali berturut-turut, karena sesi lain
* menjalankan berkas ini bersamaan. Kerusakan itu tidak terlihat dari tabelnya,
* sebab build_dropaceh_table.py mengunci baris pada kunci (outcome, spec) dan
* karena itu mendeduplikasi diam-diam; hanya check_postfile_outputs.py yang
* menangkapnya, dan itu pun sesudah berkasnya terlanjur dipakai. Asersi ini
* membuat run yang terkena bentrok gagal di tempat. 8 = 2 luaran x 4 spesifikasi.
* 4 baris kalau dijalankan per luaran, 8 kalau sekaligus.
local nexp = cond("$DA_ONLY" == "", 8, 4)
assert _N == `nexp'
list, sepby(outcome) noobs
if "$DA_ONLY" == "" {
    export delimited using "5. output/tables/tab_dropaceh_g6_nb2005.csv", replace
}
else di as text "  (per luaran: CSV ditulis oleh _combine_dropaceh.do)"

di as text " "
di as text "==== DONE ===="
log close
