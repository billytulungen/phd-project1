********************************************************************************
* DEPRECATED / ORPHAN -- DO NOT RUN (flagged 2026-07-24 pipeline audit)
* Not called by any master. Chains the orphaned 04a_mmi_overlay.do and
* 04b_krb_overlay.do and inherits the latter's in_sample_krb = (kelas_num>=2)
* bug (wrongly includes KRB "Rendah"). The LIVE estimation panel is built by
* the b2003 path (06_krb_join / 06b_krb_convert / 07_merge_b2003.do, kelas_num>=3)
* and the nb2005 path (07b_merge_nb2005.do + gis native joins). History only.
********************************************************************************
di as error "DEPRECATED orphan (05_merge_panel_mmi_krb.do) -- see header."
error 9999

********************************************************************************
* 05_merge_panel_mmi_krb.do
* Tujuan : Gabungkan panel balanced PODES + MMI + KRB → dataset estimasi final
*
* Input:
*   4. cleandata/podes_panel_harmonized.dta   ← balanced panel PODES 2003-2024
*   4. cleandata/mmi_panel.dta                ← output 04a_mmi_overlay.do
*   4. cleandata/krb_desa.dta                 ← output 04b_krb_overlay.do
*
* Output:
*   4. cleandata/analysis_panel.dta           ← dataset final untuk estimasi TWFE
*
* Rules (per CLAUDE.md):
*   - Drop obs yang ada di peta tapi TIDAK di balanced panel
*   - Isi mmi_mean = 0 dan D_mmi6 = 0 untuk desa yang tidak ter-cover ShakeMap
*     (interpretasi: tidak ada gempa kuat dalam window → shaking = 0)
*   - Sample restriction: in_sample_krb == 1 (KRB kelas >= 2 = Rendah s.d. Tinggi)
*   - Lagged treatment: L_mmi_mean, L_D_mmi6 (sudah dikonstruksi di 04a)
*   - Lagged covariates: L_* sudah ada di podes_panel_harmonized.dta (dari Stage 2)
*   - Panel identifier: village_code (sequential int) × year_podes
*
* Catatan:
*   - Balanced panel = desa yang muncul di SEMUA 8 waves (n_waves == 8)
*   - Obs wave 2003 tidak punya L_mmi_mean (first period) → drop dari regresi
*     tapi SIMPAN di dataset untuk referensi
********************************************************************************

version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/05_merge_panel_mmi_krb.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

local podes_dta "4. cleandata/podes_panel_harmonized.dta"
local mmi_dta   "4. cleandata/mmi_panel.dta"
local krb_dta   "4. cleandata/krb_desa.dta"
local out_dta   "4. cleandata/analysis_panel.dta"

di as text _newline(2) _dup(70) "="
di as text "05_merge_panel_mmi_krb.do  START  $S_DATE  $S_TIME"
di as text _dup(70) "="

* Cek semua input ada
foreach f in `podes_dta' `mmi_dta' `krb_dta' {
    capture confirm file "`f'"
    if _rc != 0 {
        di as error "ERROR: File tidak ditemukan: `f'"
        di as error "  Pastikan do-file sebelumnya sudah dijalankan:"
        di as error "  → clean_podes_0024.do  (untuk podes_panel_harmonized.dta)"
        di as error "  → 04a_mmi_overlay.do   (untuk mmi_panel.dta)"
        di as error "  → 04b_krb_overlay.do   (untuk krb_desa.dta)"
        exit 198
    }
}


********************************************************************************
* STEP 1 — Load PODES balanced panel
********************************************************************************
di _newline as text "--- STEP 1: Load PODES balanced panel ---"

use "`podes_dta'", clear
count
di as text "  Balanced panel PODES: " r(N) " obs"

* Pastikan id_parent_2003 adalah string 10-digit
tostring id_parent_2003, replace format(%010.0f) usedisplayformat
replace  id_parent_2003 = string(real(id_parent_2003), "%010.0f") ///
    if !missing(real(id_parent_2003))
assert length(id_parent_2003) == 10

* Hitung n_waves per desa (verifikasi balanced)
bysort id_parent_2003: gen int n_waves_check = _N
assert n_waves_check == 8, rc0   // balanced = 8 waves
drop n_waves_check

* Catat jumlah desa dan waves
quietly {
    distinct id_parent_2003
    local n_desa   = r(ndistinct)
    distinct year_podes
    local n_waves  = r(ndistinct)
}
di as text "  Desa unik   : `n_desa'"
di as text "  Waves unik  : `n_waves'"
tab year_podes


********************************************************************************
* STEP 2 — Drop obs di peta tapi TIDAK di balanced panel
*          (peta punya 68,816 desa; balanced panel hanya ~57,989 desa)
********************************************************************************
di _newline as text "--- STEP 2: Drop obs di peta tapi tidak di balanced panel ---"

* Panel PODES sudah merupakan balanced panel — tidak perlu drop.
* Yang dimaksud user: pastikan semua id_parent_2003 di dataset ini
* BENAR-BENAR ada di balanced panel (bukan desa unbalanced yang nyasar).
*
* Verifikasi: setiap id_parent_2003 harus muncul tepat 8 kali
bysort id_parent_2003: gen int _nwave = _N
count if _nwave != 8
if r(N) > 0 {
    di as error "  WARNING: " r(N) " obs dengan id_parent_2003 muncul ≠ 8 kali"
    di as error "  Menghapus id_parent_2003 yang tidak balanced..."
    drop if _nwave != 8
    di as text "  Setelah drop: " _N " obs"
}
else {
    di as text "  Verifikasi OK — semua id_parent_2003 muncul tepat 8 kali"
}
drop _nwave


********************************************************************************
* STEP 3 — Merge MMI panel
********************************************************************************
di _newline as text "--- STEP 3: Merge MMI treatment ---"

merge m:1 id_parent_2003 year_podes using "`mmi_dta'", ///
    keepusing(mmi_mean D_mmi6 D_mmi5 D_mmi7 ///
              L_mmi_mean L_D_mmi6 ///
              n_events mag_max no_shakemap ///
              window_start_num window_end_num field_date) ///
    gen(_m_mmi)

* _m_mmi == 1: di PODES tapi tidak di MMI (desa tidak punya ShakeMap coverage)
* _m_mmi == 2: di MMI tapi tidak di PODES (desa tidak masuk balanced panel)
* _m_mmi == 3: match

tab _m_mmi
count if _m_mmi == 2
if r(N) > 0 {
    di as text "  " r(N) " obs di MMI tapi tidak di balanced panel → DROP"
    drop if _m_mmi == 2
}

* Desa tanpa ShakeMap: isi 0 (tidak ada gempa kuat dalam window)
replace mmi_mean    = 0 if _m_mmi == 1
replace D_mmi6      = 0 if _m_mmi == 1
replace D_mmi5      = 0 if _m_mmi == 1
replace D_mmi7      = 0 if _m_mmi == 1
replace no_shakemap = 1 if _m_mmi == 1

* L_mmi_mean untuk desa tanpa ShakeMap juga perlu di-lag-kan
* → akan di-lag-kan via frame di bawah jika belum ada
replace L_mmi_mean  = 0 if _m_mmi == 1 & year_podes != 2003
replace L_D_mmi6    = 0 if _m_mmi == 1 & year_podes != 2003

drop _m_mmi

label var mmi_mean    "MMI: mean per event → max dalam conflict window"
label var D_mmi6      "=1 jika mmi_mean >= VI (treatment dummy)"
label var L_mmi_mean  "Lagged mmi_mean (wave t-1) — GUNAKAN DI REGRESI"
label var L_D_mmi6    "Lagged D_mmi6 (wave t-1) — GUNAKAN DI REGRESI"
label var no_shakemap "=1 jika tidak ada ShakeMap (mmi=0 by imputation)"
label var n_events    "Jumlah events gempa dalam conflict window"

* Diagnostik setelah merge
di as text "  mmi_mean summary:"
sum mmi_mean, d
di as text "  D_mmi6 per wave:"
tab year_podes D_mmi6, row nofreq


********************************************************************************
* STEP 4 — Merge KRB
********************************************************************************
di _newline as text "--- STEP 4: Merge KRB seismic hazard ---"

merge m:1 id_parent_2003 using "`krb_dta'", ///
    keepusing(krb_kelas_num krb_kelas krb_area_frac ///
              D_krb_rendah D_krb_medium D_krb_tinggi ///
              in_sample_krb no_krb_cover) ///
    gen(_m_krb)

tab _m_krb
count if _m_krb == 2
if r(N) > 0 {
    di as text "  " r(N) " obs di KRB tapi tidak di balanced panel → DROP"
    drop if _m_krb == 2
}

* Desa tanpa KRB coverage: konservatif → bukan in_sample
replace in_sample_krb = 0 if _m_krb == 1
replace no_krb_cover  = 1 if _m_krb == 1
replace krb_kelas_num = 0 if _m_krb == 1

drop _m_krb

* Diagnostik KRB
tab krb_kelas_num, missing
count if in_sample_krb == 1
di as text "  Desa-wave in sample (KRB >= Rendah): " r(N) " / " _N


********************************************************************************
* STEP 5 — Sample restriction flag
********************************************************************************
di _newline as text "--- STEP 5: Sample restriction ---"

* in_sample = masuk KRB medium+high (per CLAUDE.md: Rendah + Menengah + Tinggi)
gen byte in_sample = in_sample_krb
label var in_sample "=1 jika masuk estimation sample (KRB >= Rendah, tidak missing MMI)"

* Tambahan restriction: drop jika L_mmi_mean missing dan bukan wave pertama
* (ini berarti ShakeMap benar-benar tidak tersedia untuk wave sebelumnya)
gen byte drop_missing_lag = (missing(L_mmi_mean) & year_podes != 2003)
count if drop_missing_lag == 1
if r(N) > 0 {
    di as text "  " r(N) " obs punya L_mmi_mean missing (non-2003) — bukan di-drop"
    di as text "  → tandai dengan flag drop_missing_lag=1, biarkan peneliti decide"
}
label var drop_missing_lag "=1 jika L_mmi_mean missing (non-first wave) — pertimbangkan drop"


********************************************************************************
* STEP 6 — Conflict variables
********************************************************************************
di _newline as text "--- STEP 6: Outcome variables ---"

* Variabel konflik utama (sudah ada dari PODES panel)
* Standardisasi nama
foreach v in conflict_intergroup conflict_warga conflict_desa ///
             conflict_suku {
    capture confirm variable `v'
    if _rc == 0 {
        label var `v' "Konflik: `v' (binary, PODES self-report)"
    }
}

* Composite outcome: any conflict = max dari semua jenis konflik
capture drop any_conflict
gen byte any_conflict = 0
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku {
    capture replace any_conflict = 1 if `v' == 1
}
replace any_conflict = . if ///
    missing(conflict_intergroup) & missing(conflict_warga) & ///
    missing(conflict_desa) & missing(conflict_suku)
label var any_conflict "=1 jika ada konflik antar-kelompok (outcome utama)"


********************************************************************************
* STEP 7 — Panel setup & final checks
********************************************************************************
di _newline as text "--- STEP 7: Panel setup ---"

* Panel ID: village_code (sequential int, sudah ada dari podes_panel)
capture confirm variable village_code
if _rc != 0 {
    di as text "  village_code tidak ada — membuat sequential ID..."
    egen long village_code = group(id_parent_2003), label
}

xtset village_code year_podes
xtdescribe

* Distribusi final
di as text _newline "  Ringkasan panel:"
di as text "  Total obs         : " _N
count if in_sample == 1
di as text "  In sample (KRB)   : " r(N)
count if in_sample == 1 & year_podes != 2003
di as text "  In sample non-2003: " r(N) " (estimable obs)"

di as text _newline "  Outcome any_conflict (in_sample, non-2003):"
sum any_conflict if in_sample == 1 & year_podes != 2003

di as text _newline "  L_mmi_mean (in_sample, non-2003):"
sum L_mmi_mean if in_sample == 1 & year_podes != 2003

di as text _newline "  D_mmi6 prevalence per wave (in_sample):"
tab year_podes D_mmi6 if in_sample == 1, row nofreq


********************************************************************************
* STEP 8 — Order variabel, compress, save
********************************************************************************
di _newline as text "--- STEP 8: Save ---"

* Urutan variabel: identifiers → outcome → treatment → controls → flags
order  ///
    village_code id_parent_2003 year_podes                    ///   identifiers
    any_conflict conflict_intergroup conflict_warga            ///   outcomes
    conflict_desa conflict_suku                                ///   outcomes lain
    L_mmi_mean L_D_mmi6                                       ///   treatment (LAGGED)
    mmi_mean D_mmi6 D_mmi5 D_mmi7                             ///   treatment (raw)
    n_events mag_max no_shakemap                               ///   treatment QC
    krb_kelas_num D_krb_rendah D_krb_medium D_krb_tinggi      ///   hazard zone
    in_sample in_sample_krb drop_missing_lag                   ///   flags
    window_start_num window_end_num field_date                 ///   timing

compress
save "`out_dta'", replace

di as text "  Saved: `out_dta'"
di as text "  Obs  : " _N
di as text "  Vars : " c(k)

* Export ringkasan ke log
di _newline as text "=== PANEL SUMMARY ==="
di as text "  Baseline: podes_panel_harmonized.dta"
di as text "  MMI     : mmi_panel.dta"
di as text "  KRB     : krb_desa.dta"
di as text "  Output  : analysis_panel.dta"
di as text ""
di as text "  Total desa (id_parent_2003) : `: di %8.0fc `n_desa''"
di as text "  Waves                       : 2003 2005 2008 2011 2014 2018 2021 2024"
count if in_sample == 1 & year_podes != 2003
di as text "  Estimable obs (in_sample, non-2003): " r(N)

di _newline as text _dup(70) "="
di as text "05_merge_panel_mmi_krb.do  DONE  $S_DATE  $S_TIME"
di as text _dup(70) "="

log close
