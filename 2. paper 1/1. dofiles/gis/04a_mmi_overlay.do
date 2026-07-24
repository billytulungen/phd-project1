********************************************************************************
* DEPRECATED / ORPHAN -- DO NOT RUN (flagged 2026-07-24 pipeline audit)
* Not called by any master; only reachable from the orphaned
* 05_merge_panel_mmi_krb.do, which itself has no caller. The LIVE MMI overlay is
* gis/04a_mmi_spatial_join.py (b2003) / gis/04a_mmi_spatial_join_native.py
* (nb2005), both verified mean-then-max. Kept for history only.
********************************************************************************
di as error "DEPRECATED orphan (04a_mmi_overlay.do) -- see header. Do not run."
error 9999

********************************************************************************
* 04a_mmi_overlay.do
* Tujuan : Spatial overlay MMI ShakeMap → peta desa 2003
*          Menghasilkan mmi_panel.dta: id_parent_2003 × year_podes × mmi_mean
*
* Pipeline:
*   (1) Shell → Python: mmi_spatial_join.py
*       → baca usgs_earthquakes_combined.csv (~43,882 events)
*       → PRIMARY  : zonal statistics pada mmi_mean.flt (raster ~1km)
*       → FALLBACK : spatial join pada mi.shp jika raster tidak ada
*       → spatial join ke peta_desa_2003.gpkg
*       → agregasi: mean MMI within event → max across events per wave window
*       → output: 4. cleandata/mmi_panel_raw.csv
*   (2) Stata: load CSV → clean → label → save DTA
*
* Definisi conflict window (presisi) per wave PODES:
*   Wave 2003 → field Agustus 2002   → window: 1 Aug 2001 – 31 Jul 2002
*   Wave 2005 → field April 2005     → window: 1 May 2004 – 30 Apr 2005
*   Wave 2008 → field Mei 2008       → window: 1 Jun 2007 – 31 May 2008
*   Wave 2011 → field Mei 2011       → window: 1 Jun 2010 – 31 May 2011
*   Wave 2014 → field Mei 2014       → window: 1 Jun 2013 – 31 May 2014
*   Wave 2018 → field Mei 2018       → window: 1 Jun 2017 – 31 May 2018
*   Wave 2021 → field Mei 2021       → window: 1 Jun 2020 – 31 May 2021
*   Wave 2024 → field Mei 2024       → window: 1 Jun 2023 – 31 May 2024
*
* Agregasi dua langkah (per CLAUDE.md):
*   Step 1 → per event  : MEAN MMI across polygon yang intersect desa
*   Step 2 → per window : MAX across all events dalam conflict window
*
* Input:
*   3. temp/peta_desa_2003.gpkg
*   0. dataset/gis/gempa bumi/gempa bumi exposure/{decade}/{year}/{event_id}/mmi_mean.flt  [primary]
*   0. dataset/gis/gempa bumi/gempa bumi exposure/{decade}/{year}/{event_id}/mi.shp        [fallback]
*   00. rawdata/Earthquake/usgs_earthquakes_combined.csv  (~43,882 events, 2001-2024)
*
* Output:
*   4. cleandata/mmi_panel.dta         ← panel id_parent_2003 × year_podes
*   4. cleandata/mmi_panel_raw.csv     ← raw output dari Python (simpan untuk audit)
*
* Referensi: CLAUDE.md – Treatment Variable: MMI
********************************************************************************

version 19
clear all
unicode encoding set utf-8
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"

capture log close
log using "2. log/04a_mmi_overlay.log", replace text

local py_script "1. dofiles/gis/04a_mmi_spatial_join.py"
local raw_csv   "4. cleandata/mmi_panel_raw.csv"
local out_dta   "4. cleandata/mmi_panel.dta"

di as text _newline(2) "{hline 70}"
di as text "04a_mmi_overlay.do  START  $S_DATE  $S_TIME"
di as text "{hline 70}"


********************************************************************************
* STEP 1 — Jalankan Python spatial join (hanya jika raw CSV belum ada / force)
********************************************************************************
di _newline as text "--- STEP 1: Python MMI Spatial Join ---"

* Cek apakah raw CSV sudah ada (skip jika sudah ada, kecuali paksa ulang)
local force_rerun 0    // ganti ke 1 untuk paksa re-run Python

capture confirm file "`raw_csv'"
if _rc != 0 | `force_rerun' == 1 {
    di as text "  Menjalankan Python: `py_script'"
    di as text "  (proses ini bisa memakan waktu tergantung jumlah events dalam window...)"
    shell python3 "`py_script'"
    capture confirm file "`raw_csv'"
    if _rc != 0 {
        di as error "ERROR: Python tidak menghasilkan `raw_csv'"
        di as error "  Cek log Python di 2. log/mmi_spatial_join.log"
        exit 198
    }
    di as text "  Python selesai. Raw CSV tersedia."
}
else {
    di as text "  Raw CSV sudah ada — skip Python (set force_rerun=1 untuk ulang)"
}


********************************************************************************
* STEP 2 — Load raw CSV output dari Python
********************************************************************************
di _newline as text "--- STEP 2: Load raw CSV ---"

/*
Kolom dari Python output (urutan kolom dalam CSV):
  col 1  id_parent_2003  : string 10-digit, kode desa 2003
  col 2  mmi_mean_event  : float, mean MMI per event per desa (Step 1 agregasi)
  col 3  n_poly          : int, jumlah pixel/polygon yang berkontribusi
  col 4  mmi_source      : string, "raster" | "shp" (sumber ShakeMap yg dipakai)
  col 5  year_podes      : int, tahun wave PODES (2003/2005/2008/2011/2014/2018/2021/2024)
  col 6  event_id        : string, USGS event ID (misal: us2000x123)
  col 7  event_time      : string ISO 8601 (misal: 2007-09-12T11:10:26.650Z)
  col 8  event_date      : string YYYY-MM-DD
  col 9  event_year      : int, tahun kalender kejadian gempa
  col 10 mag             : float, magnitudo gempa
  col 11 lat_eq          : float, latitude episenter
  col 12 lon_eq          : float, longitude episenter
  col 13 window_start    : string YYYY-MM-DD, awal conflict window
  col 14 window_end      : string YYYY-MM-DD, akhir conflict window
*/

import delimited "`raw_csv'", clear varnames(1) stringcols(1 4 6 7 8 13 14) ///
    encoding("utf-8")

* Cek kolom wajib ada
foreach v in id_parent_2003 year_podes event_id event_time mag ///
             mmi_mean_event mmi_source window_start window_end {
    capture confirm variable `v'
    if _rc != 0 {
        di as error "ERROR: kolom '`v'' tidak ditemukan di raw CSV"
        exit 198
    }
}

* Diagnostik sumber ShakeMap (raster vs shp)
di as text _newline "  Distribusi mmi_source (sumber ShakeMap per desa-event):"
tab mmi_source, missing

* Normalise ID
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") ///
    if !missing(real(id_parent_2003))

count
di as text "  Rows loaded: " r(N)

* event_year dari Python redundant — Stata akan recompute dari event_time (lebih presisi)
capture drop event_year


********************************************************************************
* STEP 3 — Buat variabel tahun dan waktu yang presisi
********************************************************************************
di _newline as text "--- STEP 3: Variabel tahun & waktu presisi ---"

* --- 3a. Tanggal event (dari event_time ISO 8601) ---
gen str10 event_date_str = substr(event_time, 1, 10)   // "YYYY-MM-DD"
gen int   event_year_v   = real(substr(event_time, 1, 4))
gen int   event_month_v  = real(substr(event_time, 6, 2))
gen int   event_day_v    = real(substr(event_time, 9, 2))

* Stata internal date
gen double event_date_num = mdy(event_month_v, event_day_v, event_year_v)
format event_date_num %td
label var event_date_num "Tanggal event gempa (Stata date)"

* Waktu presisi (Stata datetime) — untuk audit
gen str4  ev_hour = substr(event_time, 12, 2)
gen str2  ev_min  = substr(event_time, 15, 2)
gen str2  ev_sec  = substr(event_time, 18, 2)
gen double event_datetime = mdyhms( ///
    event_month_v, event_day_v, event_year_v, ///
    real(ev_hour), real(ev_min), int(real(ev_sec)) )
format event_datetime %tc
label var event_datetime "Timestamp event gempa (Stata tc — UTC)"
drop ev_hour ev_min ev_sec

* --- 3b. Window start/end sebagai Stata date ---
gen str4  ws_yr  = substr(window_start, 1, 4)
gen str2  ws_mo  = substr(window_start, 6, 2)
gen str2  ws_dy  = substr(window_start, 9, 2)
gen double window_start_num = mdy(real(ws_mo), real(ws_dy), real(ws_yr))
format window_start_num %td
label var window_start_num "Awal conflict window (Stata date)"
drop ws_yr ws_mo ws_dy

gen str4  we_yr  = substr(window_end, 1, 4)
gen str2  we_mo  = substr(window_end, 6, 2)
gen str2  we_dy  = substr(window_end, 9, 2)
gen double window_end_num = mdy(real(we_mo), real(we_dy), real(we_yr))
format window_end_num %td
label var window_end_num "Akhir conflict window (Stata date)"
drop we_yr we_mo we_dy

* Validasi: event_date harus dalam window
assert event_date_num >= window_start_num & event_date_num <= window_end_num ///
    if !missing(event_date_num) & !missing(window_start_num)

* --- 3c. Label wave & field date ---
* Field date per PODES wave (Stata date)
capture drop field_date   // may already exist as string from Python CSV
gen double field_date = .
replace field_date = mdy(8, 1, 2002) if year_podes == 2003   // Agustus 2002
replace field_date = mdy(4, 1, 2005) if year_podes == 2005   // April 2005
replace field_date = mdy(5, 1, 2008) if year_podes == 2008   // Mei 2008
replace field_date = mdy(5, 1, 2011) if year_podes == 2011   // Mei 2011
replace field_date = mdy(5, 1, 2014) if year_podes == 2014   // Mei 2014
replace field_date = mdy(5, 1, 2018) if year_podes == 2018   // Mei 2018
replace field_date = mdy(5, 1, 2021) if year_podes == 2021   // Mei 2021
replace field_date = mdy(5, 1, 2024) if year_podes == 2024   // Mei 2024
format field_date %td
label var field_date "Tanggal pencacahan PODES (field date)"

* Hitung jarak hari antara event dan field date
gen int days_before_field = field_date - event_date_num
label var days_before_field "Hari sebelum pencacahan PODES"

label var event_year_v  "Tahun kalender kejadian gempa"
label var event_month_v "Bulan kalender kejadian gempa (1-12)"
label var event_day_v   "Tanggal kejadian gempa"
label var event_date_str "Tanggal event (string YYYY-MM-DD)"
label var mmi_mean_event "MMI rata-rata per event per desa (Step 1 agregasi)"
label var mag            "Magnitudo gempa"


********************************************************************************
* STEP 4 — Agregasi Step 2: MAX mmi_mean_event per desa × wave
********************************************************************************
di _newline as text "--- STEP 4: Agregasi Step 2 (max across events per wave) ---"

* Hitung jumlah event per desa per wave (sebelum collapse)
bysort id_parent_2003 year_podes: gen int n_events_wave = _N
label var n_events_wave "Jumlah event gempa dalam conflict window desa ini"

* Collapse: ambil MAX mmi_mean_event sebagai mmi_mean untuk wave
preserve
    * Simpan event-level untuk audit
    save "4. cleandata/mmi_event_level.dta", replace
restore

* Collapse ke desa × wave level
collapse ///
    (max)    mmi_mean     = mmi_mean_event   /// Step 2: max across events
    (max)    mmi_max_raw  = mmi_mean_event   /// identik, eksplisit untuk clarity
    (count)  n_events     = mag               /// jumlah events dalam window
    (max)    mag_max      = mag              /// magnitudo terbesar dalam window
    (min)    window_start_num                ///
    (min)    window_end_num                  ///
    (min)    field_date                      ///
    , by(id_parent_2003 year_podes)

* Variabel panel tahun (numerik presisi)
label var mmi_mean    "MMI: mean per event → max across events dalam conflict window"
label var n_events    "Jumlah event MMI dalam conflict window"
label var mag_max     "Magnitudo terbesar dalam conflict window"
label var year_podes  "Tahun wave PODES"

* Isi 0 untuk desa yang tidak terkena gempa (akan di-merge nanti)
* Biarkan mmi_mean = . untuk desa tidak ter-cover ShakeMap (beda dari 0!)


********************************************************************************
* STEP 5 — Buat variabel treatment utama
********************************************************************************
di _newline as text "--- STEP 5: Treatment variables ---"

* Dummy treatment: D_mmi6 = 1 jika mmi_mean >= 6 (Modified Mercalli VI = "Strong")
gen byte D_mmi6 = (mmi_mean >= 6) if !missing(mmi_mean)
label var D_mmi6 "=1 jika mmi_mean >= VI (Strong); treatment dummy utama"

* Dummy alternatif untuk robustness
gen byte D_mmi5 = (mmi_mean >= 5) if !missing(mmi_mean)
gen byte D_mmi7 = (mmi_mean >= 7) if !missing(mmi_mean)
label var D_mmi5 "=1 jika mmi_mean >= V  (robustness: threshold lebih rendah)"
label var D_mmi7 "=1 jika mmi_mean >= VII (robustness: threshold lebih tinggi)"

* Flag: tidak ada ShakeMap coverage
gen byte no_shakemap = missing(mmi_mean)
label var no_shakemap "=1 jika tidak ada ShakeMap coverage untuk desa-wave ini"

* Distribusi
di as text _newline "  Distribusi mmi_mean:"
sum mmi_mean, d
di as text "  Distribusi D_mmi6:"
tab D_mmi6 year_podes, missing col


********************************************************************************
* STEP 6 — Buat lagged treatment (L_mmi_mean, L_D_mmi6)
*
* Catatan: PODES tidak equally spaced → tidak bisa pakai L.var
* Gunakan Stata 19 frames untuk konstruksi lag manual
********************************************************************************
di _newline as text "--- STEP 6: Lagged treatment (t-1 wave) ---"

* Urutan wave numerik
gen byte wave_order = .
replace wave_order = 1 if year_podes == 2003
replace wave_order = 2 if year_podes == 2005
replace wave_order = 3 if year_podes == 2008
replace wave_order = 4 if year_podes == 2011
replace wave_order = 5 if year_podes == 2014
replace wave_order = 6 if year_podes == 2018
replace wave_order = 7 if year_podes == 2021
replace wave_order = 8 if year_podes == 2024
label var wave_order "Urutan wave (1=2003 ... 8=2024)"

* Lag via frame
frame copy default mmi_lag
frame mmi_lag {
    keep id_parent_2003 year_podes wave_order mmi_mean D_mmi6
    rename mmi_mean   L_mmi_mean
    rename D_mmi6     L_D_mmi6
    rename wave_order wave_order_lag
    gen byte wave_order = wave_order_lag + 1   // tempel ke wave berikutnya
    drop wave_order_lag
}

frlink m:1 id_parent_2003 wave_order, frame(mmi_lag)
frget L_mmi_mean L_D_mmi6, from(mmi_lag)
drop mmi_lag

label var L_mmi_mean "Lagged MMI mean (wave t-1) — GUNAKAN INI di regresi"
label var L_D_mmi6   "Lagged D_mmi6 (wave t-1) — GUNAKAN INI di regresi"

* Peringatan: wave pertama (2003) tidak punya lag → missing by design
count if missing(L_mmi_mean) & year_podes != 2003
if r(N) > 0 {
    di as error "  WARNING: " r(N) " obs non-2003 punya L_mmi_mean missing"
    di as error "  Cek gap coverage ShakeMap"
}

drop wave_order


********************************************************************************
* STEP 7 — Diagnostik akhir
********************************************************************************
di _newline as text "--- STEP 7: Diagnostik ---"

tab year_podes, missing
di as text _newline "  D_mmi6 per wave (% terkena MMI >= VI):"
tab year_podes D_mmi6, row nofreq

di as text _newline "  mmi_mean summary per wave:"
table year_podes, statistic(mean mmi_mean) statistic(sd mmi_mean) ///
      statistic(min mmi_mean) statistic(max mmi_mean)

count
di as text "  Total desa-wave observations: " r(N)
di as text "  Unique desa (id_parent_2003): " `: di %8.0fc `:di scalar(`=r(N)'/8)''

drop mmi_max_raw   // alias dari mmi_mean, tidak perlu disimpan


********************************************************************************
* STEP 8 — Save
********************************************************************************
di _newline as text "--- STEP 8: Save ---"

compress
order id_parent_2003 year_podes mmi_mean D_mmi6 D_mmi5 D_mmi7 ///
      L_mmi_mean L_D_mmi6 n_events mag_max no_shakemap ///
      window_start_num window_end_num field_date

sort id_parent_2003 year_podes
save "`out_dta'", replace

di as text "  Saved: `out_dta'"
di as text "  Obs  : " _N
di as text "  Vars : " c(k)

di _newline as text "{hline 70}"
di as text "04a_mmi_overlay.do  DONE  $S_DATE  $S_TIME"
di as text "{hline 70}"

log close
