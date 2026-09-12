********************************************************************************
* 38_eventstudy_provwave_nb2005.do
* Event study yang memenuhi DUA syarat sekaligus: counterfactual province x wave
* DAN kekebalan terhadap heterogenitas efek pada desain staggered.
*
* MASALAH. Spesifikasi preferensi paper adalah village + province x wave FE, dan
* di situ uji pra-tren gabungan lolos (p=0,46 komposit; p=0,71 warga). Tetapi
* figur event study utama memakai CS(2021) pada panel FE-gelombang, di mana uji
* itu MENOLAK (p<0,001 dan p=0,014). Pembaca menerima dua pesan berlawanan.
* Menggantinya dengan TWFE dinamis saja tidak cukup: itu menjawab parallel trends
* tanpa menjawab heterogenitas staggered, yang justru alasan CS dan Sun-Abraham
* dipakai sejak awal.
*
* YANG DIUJI DI SINI. Dua estimator heterogeneity-robust yang bisa menyerap
* province x wave:
*   (A) BJS imputation (did_imputation, opsi fe()) dengan pretrends();
*   (B) Sun-Abraham interaction-weighted (eventstudyinteract, opsi absorb()).
* Untuk masing-masing dilaporkan jalur event study dan uji pra-tren gabungan,
* sehingga bisa dibandingkan langsung dengan p=0,46 milik TWFE dinamis.
*
* Skrip ini bisa mengembalikan jawaban yang TIDAK menyenangkan: kalau pra-tren
* tetap menolak setelah province x wave diserap, itu temuan, bukan kegagalan.
*
* Output: 2. log/38_eventstudy_provwave_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/38_eventstudy_provwave_nb2005.log", replace text

di as text "==== Event study heterogeneity-robust + province x wave ===="
di as text " Date: $S_DATE $S_TIME"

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
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
drop if g_wave == 2                      // always-treated, tanpa pra-periode
egen pw = group(prov wave_num)           // province x wave sebagai satu id FE
gen g_bjs = g_wave
replace g_bjs = . if g_wave == 0         // BJS: never-treated harus missing

foreach y in conflict_any conflict_warga {
    di as text _newline(2) _dup(78) "="
    di as text "OUTCOME: `y'"
    di as text _dup(78) "="

    * ---------- (A) BJS imputation dengan province x wave ----------
    di as text _newline "  ---- (A) BJS imputation, fe(village_code pw) ----"
    * [2026-09-12] delta(1) DITAMBAHKAN. Tanpa itu did_imputation berhenti dengan
    * rc=198 ("A problem has occured with determining delta") untuk KEDUA luaran,
    * karena wave_num ordinal tidak memberinya jarak periode yang bisa disimpulkan.
    * Kegagalannya tertangkap `capture` dan hanya dicetak sebagai `di as error`,
    * sehingga master mencatat langkah ini rc=0 sementara blok (A) tidak
    * menghasilkan apa pun sejak lama.
    capture noisily did_imputation `y' village_code wave_num g_bjs, ///
        fe(village_code pw) autosample allhorizons pretrends(3) delta(1) ///
        cluster(village_code)
    if _rc {
        di as error "  RESULT `y' BJS FAILED rc=" _rc
    }
    else {
        matrix Bb = e(b)
        matrix Vb = e(V)
        local nm : colnames Bb
        di as text "  koefisien: `nm'"
        * uji gabungan atas lead pra-perlakuan yang tersedia
        capture test pre1 pre2 pre3
        if !_rc {
            * did_imputation memberi uji berbasis chi2, jadi r(F) kosong.
            if !missing(r(F)) local stat = "F=" + string(r(F), "%7.3f")
            else              local stat = "chi2(" + string(r(df),"%2.0f") + ")=" ///
                                           + string(r(chi2), "%8.3f")
            di as text "  RESULT `y' BJS joint pretrend: `stat'  p=" %6.4f r(p)
        }
    }

    * ---------- (B) Sun-Abraham dengan province x wave ----------
    di as text _newline "  ---- (B) Sun-Abraham IW, absorb(village_code pw) ----"
    capture drop nvt
    gen byte nvt = (g_wave == 0)
    capture drop rel
    gen rel = wave_num - g_wave if g_wave > 0
    capture drop g_sa
    gen g_sa = g_wave
    replace g_sa = . if g_wave == 0
    capture drop L*event F*event
    forvalues k = 2/4 {
        capture drop F`k'event
        gen byte F`k'event = (rel == -`k') if !mi(rel)
        replace F`k'event = 0 if mi(F`k'event)
    }
    forvalues k = 0/4 {
        capture drop L`k'event
        gen byte L`k'event = (rel == `k') if !mi(rel)
        replace L`k'event = 0 if mi(L`k'event)
    }
    * [2026-09-12] UJUNG DIBIN. rel berjalan dari -6 sampai +5, sedangkan hanya
    * F2-F4 dan L0-L4 yang dibangun, sehingga rel <= -5 dan rel = +5 jatuh ke
    * kategori acuan bersama rel = -1. Acuan campuran seperti itu tidak sah untuk
    * Sun-Abraham: acuannya harus rel = -1 sendirian. Konvensi bin yang dipakai
    * sama dengan AUDIT_05 dan 23.
    capture drop leadfar lagfar
    gen byte leadfar = (rel <= -5) if !mi(rel)
    replace leadfar = 0 if mi(leadfar)
    gen byte lagfar  = (rel >=  5) if !mi(rel)
    replace lagfar = 0 if mi(lagfar)
    qui count if leadfar == 1
    di as text "  baris leadfar = " r(N)
    qui count if lagfar == 1
    di as text "  baris lagfar  = " r(N)

    capture noisily eventstudyinteract `y' leadfar F4event F3event F2event ///
        L0event L1event L2event L3event L4event lagfar, ///
        absorb(village_code pw) cohort(g_sa) ///
        control_cohort(nvt) vce(cluster village_code)
    if _rc {
        di as error "  RESULT `y' SA FAILED rc=" _rc
    }
    else {
        matrix Bs = e(b_iw)
        matrix Vs = e(V_iw)
        di as text "  -- koefisien SA IW --"
        matrix list Bs

        * [2026-09-12] Uji gabungan pra-perlakuan, yang dijanjikan header berkas
        * ini tetapi tidak pernah dihitung. Wald atas seluruh lead, termasuk bin
        * leadfar, memakai b dan V yang dikembalikan eventstudyinteract.
        local cn : colnames Bs
        local idx ""
        local j = 0
        foreach nm of local cn {
            local ++j
            if strpos("`nm'", "F") == 1 | "`nm'" == "leadfar" local idx "`idx' `j'"
        }
        local df : word count `idx'
        if `df' > 0 {
            local firstc = 1
            foreach a of local idx {
                if `firstc' {
                    matrix _bl = Bs[1,`a']
                    local firstc = 0
                }
                else matrix _bl = _bl, Bs[1,`a']
            }
            local firstr = 1
            foreach a of local idx {
                local firstc = 1
                foreach b of local idx {
                    if `firstc' {
                        matrix _vr = Vs[`a',`b']
                        local firstc = 0
                    }
                    else matrix _vr = _vr, Vs[`a',`b']
                }
                if `firstr' {
                    matrix _Vl = _vr
                    local firstr = 0
                }
                else matrix _Vl = _Vl \ _vr
            }
            matrix _W = _bl * invsym(_Vl) * _bl'
            local wald = _W[1,1]
            di as text "  RESULT `y' SA joint pretrend: chi2(`df')=" %8.3f `wald' ///
                "  p=" %6.4f chi2tail(`df', `wald')
            capture matrix drop _bl _vr _Vl _W
        }
        else di as error "  tidak ada lead untuk diuji"
    }
}

di as text _newline "==== DONE ===="
log close
