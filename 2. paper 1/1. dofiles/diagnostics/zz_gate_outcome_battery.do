********************************************************************************
* zz_gate_outcome_battery.do
* Battery diagnostik untuk outcome GATE ("perkelahian massal apa pun jenisnya")
* dan residual non-komunal, dibangun 2026-08-09.
*
* MENGAPA OUTCOME INI ADA
* conflict_any (outcome primer paper) berlabel "APAPUN jenisnya" tetapi
* sebenarnya max(conflict_intergroup, warga, desa, suku). Di 2008+
* conflict_intergroup sendiri sudah union sub-tipe KOMUNAL, sedangkan di 2005
* ia adalah gate telanjang (r1202a==1). Jadi outcome primer LUAS di gelombang
* penjangkar dan SEMPIT sesudahnya. Wedge terukur: 0% (2005) -> 33,7% (2024).
* conflict_gate memperbaiki itu: ya/tidak murni, definisi sama 2005-2024.
*
* DESAIN
* Grid mengikuti zz_pretrend_drop_wave2005.do (full vs drop-wave-2005) supaya
* hasilnya sebanding dengan diagnostik yang sudah ada, BUKAN desain baru.
* conflict_any dan conflict_ws ikut dijalankan ulang di panel yang sama agar
* seluruh pembanding satu vintage; log lama bertanggal 6 Agustus dan mendahului
* rebuild 9 Agustus.
*
* BATAS KESAHIHAN
* conflict_gate      : sah 2005-2024.
* conflict_noncom    : sah 2008-2024 SAJA. Di 2005 r1203a mencatat jenis PALING
*                      SERING (pilihan tunggal) sedangkan 2008+ mencatat hitungan
*                      per jenis, jadi tidak sebanding. Karena itu setiap sel
*                      residual WAJIB memakai drop wave 2005.
* conflict_gate_only : idem.
*
* Output: log only (2. log/zz_gate_outcome_battery.log)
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
log using "2. log/zz_gate_outcome_battery.log", replace text

di as text _dup(78) "="
di as text "Gate outcome battery   $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

********************************************************************************
* BAGIAN 0 — deskriptif: laju per gelombang dan wedge
********************************************************************************
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1

di as text _newline "== Laju per gelombang (in_sample) =="
di as text "wave   gate     any      wedge%   noncom   gate_only"
foreach y in 2005 2008 2011 2014 2018 2021 2024 {
    quietly summarize conflict_gate if year_podes==`y', meanonly
    local g = r(mean)
    quietly summarize conflict_any if year_podes==`y', meanonly
    local a = r(mean)
    quietly summarize conflict_noncom if year_podes==`y', meanonly
    local nc = r(mean)
    quietly summarize conflict_gate_only if year_podes==`y', meanonly
    local go = r(mean)
    di as text "`y'  " %7.4f `g' "  " %7.4f `a' "  " %6.1f 100*(`g'-`a')/`g' "  " ///
       %7.4f `nc' "  " %7.4f `go'
}

* Temuan sampingan yang harus dicek, bukan diperbaiki diam-diam:
* clean_podes_0024.do menyatakan conflict_suku "stays missing" untuk 2021/2024
* padahal blok wave-nya membangunnya. Kalau benar missing, conflict_ws
* (warga|suku) ikut cacat di dua gelombang terakhir.
di as text _newline "== Cek conflict_suku per gelombang (temuan sampingan) =="
di as text "wave   N non-missing   mean"
foreach y in 2005 2008 2011 2014 2018 2021 2024 {
    quietly summarize conflict_suku if year_podes==`y', meanonly
    di as text "`y'   " %8.0f r(N) "   " %7.5f r(mean)
}

********************************************************************************
* BAGIAN 1 — grid spesifikasi
********************************************************************************
capture program drop _run
program define _run
    args tag outcome dropw

    di as text _newline(2) _dup(78) "="
    di as text "[`tag'] outcome=`outcome'   `dropw'"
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
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
    gen g_wave_cs = g_wave

    * conflict_ws: komposit definition-consistent yang dipakai diagnostik lama
    capture confirm variable conflict_suku
    if !_rc {
        gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) ///
            if !missing(conflict_warga)
    }

    if "`dropw'" != "" {
        `dropw'
        * kohort 2 tidak lagi ada begitu satu-satunya pre-period-nya hilang
        replace g_wave_cs = 0 if g_wave_cs == 2
    }

    quietly count
    di as text "  rows = " r(N)
    quietly count if !mi(`outcome')
    di as text "  outcome non-missing = " r(N)
    if r(N) == 0 {
        di as error "  OUTCOME ALL-MISSING — sel dilewati"
        exit
    }
    quietly summarize `outcome', meanonly
    di as text "  baseline mean = " %8.5f r(mean)

    * ---- TWFE (kontrol baseline x wave) --------------------------------------
    * $ctrl_bxw dibangun di sini, bukan diasumsikan: nama globalnya berbeda-beda
    * antar do-file dan $ctrl_base di file csdid justru berisi kovariat LEVEL.
    quietly ds bxw_*
    local bxw `r(varlist)'
    capture noisily reghdfe `outcome' D_treat `bxw', ///
        absorb(village_code wave_num) vce(cluster village_code)
    if !_rc {
        di as text "  TWFE D_treat = " %10.6f _b[D_treat] "  se=" %9.6f _se[D_treat] ///
           "  N=" e(N)
    }
    else di as error "  reghdfe FAILED rc=" _rc

    * ---- CS(2021) ------------------------------------------------------------
    set seed 42
    capture noisily csdid `outcome' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        exit
    }
    di as text "  CS N = " e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  CS ATT    = " %10.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    di as text "  Pre_avg   = " %10.6f E[1,1] "  p=" %6.4f E[4,1]
    quietly estat pretrend
    di as text "  jointWald = " %9.4f r(chi2) "  df=" r(df) "  p=" %6.4f r(pchi2)
end

* -- Outcome baru --------------------------------------------------------------
_run "G1" conflict_gate      ""
_run "G2" conflict_gate      "drop if wave_num == 2"

* Residual WAJIB drop wave 2005: tidak sebanding di gelombang itu (lihat header)
_run "N1" conflict_noncom    "drop if wave_num == 2"
_run "O1" conflict_gate_only "drop if wave_num == 2"

* -- Pembanding, dijalankan ulang di panel yang sama ---------------------------
_run "A1" conflict_any       ""
_run "A2" conflict_any       "drop if wave_num == 2"
_run "W1" conflict_ws        ""
_run "W2" conflict_ws        "drop if wave_num == 2"

di as text _newline(2) _dup(78) "="
di as text "CARA BACA"
di as text "G vs A  : gate vs komposit sempit. Kalau gate ikut turun sekuat A,"
di as text "          yang tertekan adalah kekacauan sosial UMUM, bukan spesifik"
di as text "          antar-kelompok, dan klaim spesifisitas paper melemah."
di as text "N1, O1  : residual non-komunal. Kalau ini TIDAK bergerak sementara"
di as text "          komunal turun, spesifisitas antar-kelompok justru menguat."
di as text "1 vs 2  : menghapus wave 2005. jointWald yang runtuh berarti penolakan"
di as text "          pre-trend adalah artefak pengukuran gelombang itu."
di as text _dup(78) "="

log close
