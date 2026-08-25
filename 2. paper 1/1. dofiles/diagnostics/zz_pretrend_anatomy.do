********************************************************************************
* zz_pretrend_anatomy.do
* Anatomi penolakan pre-trend: tren sistematis atau sel berisik?  2026-08-09
*
* MASALAHNYA
* `estat pretrend` menguji nullity GABUNGAN seluruh sel ATT(g,t) pra-perlakuan.
* Uji itu menolak karena DUA sebab yang implikasinya sangat berbeda:
*   (a) tren sistematis menuju penurunan pasca-perlakuan  -> desain terancam;
*   (b) beberapa sel berisik dengan tanda berosilasi        -> presisi, bukan bias.
* Joint Wald tidak bisa membedakan keduanya. Karena itu paper tidak boleh
* menyimpulkan apa pun dari p-value-nya saja.
*
* YANG DIUJI DI SINI
* 1. Koefisien lead individual + SE, supaya polanya terlihat (osilasi vs tren).
* 2. Uji TREN LINEAR satu-derajat-bebas: c'b dengan c_k = indeks lead.
*    Ini punya daya tinggi terhadap tren sistematis dan daya rendah terhadap
*    derau, persis pembedaan yang kita butuhkan. Joint Wald kebalikannya.
* 3. Apakah penolakan digerakkan kohort tertentu: G5 hanya 37 desa, G6 adalah
*    Aceh Pidie Jaya yang ATT-nya positif (floor effect pasca-konflik).
*
* Output: log only (2. log/zz_pretrend_anatomy.log)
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
log using "2. log/zz_pretrend_anatomy.log", replace text

di as text _dup(78) "="
di as text "Anatomi pre-trend   $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

capture program drop _anat
program define _anat
    args tag outcome dropc

    di as text _newline(2) _dup(78) "="
    di as text "[`tag'] outcome=`outcome'   `dropc'"
    di as text _dup(78) "="

    use "4. cleandata/analysis_panel_nb2005.dta", clear
    keep if in_sample == 1
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2005
    replace wave_num = 3 if year_podes == 2008
    replace wave_num = 4 if year_podes == 2011
    replace wave_num = 5 if year_podes == 2014
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024
    replace g_wave = 0 if missing(g_wave)
    gen g_wave_cs = g_wave

    capture confirm variable conflict_suku
    if !_rc gen byte conflict_ws = (conflict_warga==1 | conflict_suku==1) if !mi(conflict_warga)

    * Menjatuhkan kohort berarti membuang DESA-nya, bukan menjadikannya kontrol:
    * kohort yang sudah terpapar tidak sah sebagai kontrol not-yet-treated.
    if "`dropc'" != "" {
        `dropc'
    }

    quietly count
    di as text "  rows = " r(N)

    set seed 42
    capture noisily csdid `outcome' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        exit
    }
    di as text "  N = " e(N)

    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT = " %10.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1]

    quietly estat pretrend
    di as text "  jointWald = " %9.4f r(chi2) "  df=" r(df) "  p=" %6.4f r(pchi2)

    * ---- lead individual + uji tren linear ----------------------------------
    quietly csdid_estat event
    matrix E  = r(table)
    matrix bb = r(bb)
    matrix vv = r(vv)
    local cn : colnames E

    * Cetak lead dari r(table) -- posisi diambil dari colnames r(table).
    di as text "  lead   koef        se        t"
    local j = 1
    foreach c of local cn {
        if substr("`c'",1,2) == "Tm" {
            local k = real(substr("`c'",3,.))
            di as text "  t-`k'  " %10.6f E[1,`j'] "  " %9.6f E[2,`j'] "  " %6.2f E[3,`j']
        }
        local ++j
    }

    * [KOREKSI 2026-08-10] Kontras HARUS dibangun dari colnames r(bb), BUKAN
    * r(table). Keduanya TIDAK sejajar: r(table) punya 13 kolom karena memuat
    * Pre_avg dan Post_avg di depan, r(bb) hanya 11 (Tm6..Tp5). Versi pertama
    * memakai posisi r(table) pada r(bb), sehingga bobot jatuh di
    * Tm4 Tm3 Tm2 Tp0 Tp1 -- mencampur dua lead dengan dua koefisien PASCA
    * perlakuan, dan hasilnya tampak signifikan justru karena koefisien pasca
    * besar dan negatif. Seluruh angka tren dari versi itu batal.
    local cbb : colnames bb
    local pos ""
    local idx ""
    local j = 1
    foreach c of local cbb {
        if substr("`c'",1,2) == "Tm" {
            local kk = real(substr("`c'",3,.))
            local pos "`pos' `j'"
            local idx "`idx' `kk'"
        }
        local ++j
    }
    * Penjaga: kontras tidak boleh menyentuh satu pun kolom Tp*.
    foreach p of local pos {
        local nm : word `p' of `cbb'
        if substr("`nm'",1,2) != "Tm" {
            di as error "  KONTRAS SALAH SASARAN: posisi `p' = `nm'"
            exit 459
        }
    }

    local nlead : word count `pos'
    if `nlead' < 2 {
        di as text "  (lead < 2, uji tren dilewati)"
        exit
    }

    * Uji tren linear: c'b dengan bobot = indeks lead (dipusatkan).
    * bb/vv dari csdid_estat event memuat SELURUH term event study, jadi
    * kontras dibangun pada dimensi penuh lalu di-nol-kan di luar lead.
    local K = colsof(bb)
    matrix C = J(1, `K', 0)
    local m = 0
    foreach k of local idx {
        local m = `m' + `k'
    }
    local mbar = `m' / `nlead'
    local q = 1
    foreach p of local pos {
        local k : word `q' of `idx'
        matrix C[1, `p'] = `k' - `mbar'
        local ++q
    }
    matrix num = C * bb'
    matrix den = C * vv * C'
    scalar _b_tr = num[1,1]
    scalar _v_tr = den[1,1]
    if _v_tr <= 0 {
        di as error "  varian kontras <= 0, uji tren tidak sah"
        exit
    }
    scalar _se_tr = sqrt(_v_tr)
    scalar _z_tr  = _b_tr / _se_tr
    scalar _p_tr  = 2*normal(-abs(_z_tr))
    di as text "  TREN LINEAR pada lead: b=" %10.6f _b_tr "  se=" %9.6f _se_tr ///
       "  z=" %6.2f _z_tr "  p=" %6.4f _p_tr
end

* ---- outcome primer, lima sel ------------------------------------------------
_anat "P1" conflict_any ""
_anat "P2" conflict_any "drop if g_wave_cs == 5"
_anat "P3" conflict_any "drop if g_wave_cs == 6"
_anat "P4" conflict_any "drop if inlist(g_wave_cs, 5, 6)"
_anat "P5" conflict_any "drop if wave_num == 2"

* ---- outcome definition-stable ----------------------------------------------
_anat "G1" conflict_gate ""
_anat "G4" conflict_gate "drop if inlist(g_wave_cs, 5, 6)"
_anat "W1" conflict_ws   ""
_anat "W4" conflict_ws   "drop if inlist(g_wave_cs, 5, 6)"

* [2026-08-10] Sel penentu: apakah tren sistematis itu memang milik gelombang
* 2005? P5 sudah menunjukkan tren runtuh untuk conflict_any. Kalau gate dan ws
* juga runtuh, penyebabnya wave 2005, bukan outcome atau kohort.
_anat "G5" conflict_gate "drop if wave_num == 2"
_anat "W5" conflict_ws   "drop if wave_num == 2"

di as text _newline(2) _dup(78) "="
di as text "CARA BACA"
di as text "Joint Wald menolak + tren linear TIDAK menolak = sel pra-perlakuan"
di as text "  berisik, bukan tren sistematis. Ancaman ke desain kecil; yang"
di as text "  hilang presisi, bukan identifikasi."
di as text "Joint Wald menolak + tren linear MENOLAK = tren sistematis. Desain"
di as text "  benar-benar terancam dan harus dinyatakan begitu."
di as text "P4 vs P1: kalau penolakan runtuh setelah G5 (37 desa) dan G6 (Aceh)"
di as text "  dibuang, penolakan itu soal dua kohort kecil, bukan sampel."
di as text _dup(78) "="

log close
