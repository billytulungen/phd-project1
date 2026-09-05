# Pipeline: Raw Data → Analysis Panel
# Paper: "Motive Without Mobilization: Earthquakes and Communal Conflict in Indonesia"

Root: `/Users/billytulungen/PhD Project/2. paper 1`

---

## Master Kanonik

Satu-satunya entry point pipeline Paper 1:

```stata
cd "/Users/billytulungen/PhD Project/2. paper 1"
do "1. dofiles/00_master_paper1_nb2005.do"
```

Baseline primer adalah **nb2005 / p2005** (`id_parent_2005`). Vintage **b2003 sudah
pensiun**: uji pre-trend-nya gagal dan naskah jurnal tidak menyebutnya sama sekali. Do-file
b2003 ada di `1. dofiles/_archive/b2003_retired/`.

Toggle blok Tier A / Tier B lewat flag `run_*` di bagian atas master. Setiap step
di-`capture`, jadi satu kegagalan tidak membatalkan seluruh run; `$FAILED` yang kosong di
ringkasan akhir adalah satu-satunya hasil yang bisa diterima.

Struktur `1. dofiles/` setelah konsolidasi 2026-07-30 (134 script live):

| Lokasi | Isi |
|---|---|
| `1. dofiles/*.do` | 85 do-file analisis (Tier B) |
| `auxiliary/` | 13 helper cleaning; dipanggil `clean_podes_0024.do` **tanpa ekstensi** (`do "\`dodir'/standardize_nm1993"`) — jangan pindahkan |
| `clean_raw/` | 2 file cleaning PODES mentah |
| `gis/` | 26 script spatial join MMI/PGA/KRB |
| `12_reanchor2005/` | 8 file panel `id_parent_2005` |
| `diagnostics/` | 10 skrip audit `zz_*` (match rate, crosswalk, validasi IPE); tidak dipanggil master |
| `promoter_report/` | 34 script `stage1`–`stage8`, deliverable laporan promotor (terpisah dari paper) |
| `_archive/` | 254 do-file pensiun; lihat `_archive/README.md` |

---

## Manajemen `3. temp/` (DURABLE vs SCRATCH)

**`3. temp/` bukan folder scratch meski namanya begitu.** Isinya dua jenis file
yang tercampur, dan membedakannya penting karena folder ini `.gitignore`-d,
sehingga penghapusan tidak bisa dibatalkan lewat git.

| Kelas | Isi | Boleh dihapus? |
|---|---|---|
| **DURABLE** | Keluaran Tier A yang mahal dan dipakai lintas sesi: `peta_desa_*.gpkg`, `podes_full_preaggregate.dta`, `chain_crosswalk_*`, `mmi_annual_raster_native_b2005.csv`, `mmi_event_native_b2005.csv`, input + guard M1 | **Tidak pernah otomatis.** Membangun ulang berarti menjalankan `clean_podes_0024.do` (~45 mnt) atau spatial join ShakeMap (~47 mnt) |
| **SCRATCH** | Ditulis satu step, dibaca step berikutnya dalam run yang sama. Dibangun ulang oleh run master penuh | Ya |

Jebakan yang sudah menelan korban: **`peta_desa_2005_OLD_2011shp.gpkg.bak`
berakhiran `.bak` tetapi merupakan input hidup** (sumber lapis L2 di
`build_peta_2005_from2014.py`), dan `exposure_windowed_nb2005_B2003BAK.csv`
serta `mech_fresh_nb2005_B2003BAK.csv` dipakai `confirm file` di
`M1_dropin_2005_inputs.do`, jadi M1 gagal kalau file itu hilang. Jangan pernah
menghapus berdasarkan pola nama.

### Pembersih

```bash
source /Users/billytulungen/gis-env/bin/activate
python3 "1. dofiles/99_cleanup_temp.py"                    # laporan saja (default)
python3 "1. dofiles/99_cleanup_temp.py" --apply            # buang scratch regenerable
python3 "1. dofiles/99_cleanup_temp.py" --apply --include-archive
```

Skrip ini tidak menebak. DURABLE adalah whitelist terkurasi; sisanya
diklasifikasi dengan memindai seluruh korpus skrip (`1. dofiles/` non-arsip,
`replication_package/`, `replication-template-master/`) untuk nama file
tersebut. Keluarga shapefile dilindungi utuh, jadi sidecar `.dbf`/`.shx` tidak
ikut terhapus ketika `.shp`-nya dipakai.

- `regenerable` — ada skrip live yang membuatnya → aman dibuang
- `archive-only` — hanya do-file pensiun yang membuatnya → butuh `--include-archive`
- `orphan` — tidak dirujuk apa pun → butuh `--include-archive`

Master memanggilnya sebagai langkah **Z.2** dalam mode dry-run. Setelah
`--apply`, run Tier B berikutnya wajib mulai dari **B0.0**
(`M1_dropin_2005_inputs.do`) supaya input drop-in ditulis ulang.

Pembersihan 2026-07-31 membebaskan **2,06 GB** (`3. temp/` 4,2 → 2,7 GB;
`4. cleandata/` 3,1 → 2,7 GB). Daftar lengkap file yang dihapus beserta alasan
dan cara memulihkannya ada di
`quality_reports/2026-07-31_cleanup_manifest.md`.

## Cara Menjalankan Manual Per Step

Hanya untuk debugging satu tahap. Untuk run penuh, pakai master kanonik di atas.

Urutan di bawah adalah Tier A master (tag step `A.*`), disalin dari
`00_master_paper1_nb2005.do` baris 128-141. Tier B (analisis, robustness, mekanisme,
tabel, figur) hanya dijalankan lewat master, karena banyak step Stata bergantung pada
output step Python sebelumnya.

Prasyarat sekali saja, di luar master:

```bash
cd "/Users/billytulungen/PhD Project/2. paper 1"
python3 "00. rawdata/Earthquake/fetch_usgs_catalog.py"    # katalog USGS, ~5 menit
python3 "00. rawdata/Earthquake/download_shakemap.py"     # raster ShakeMap, berjam-jam, bisa dilanjutkan
```

Tier A, urut:

```stata
* Stata 19 — jalankan dari root paper
cd "/Users/billytulungen/PhD Project/2. paper 1"

do "1. dofiles/clean_raw/clean_podes_0024.do"                    // A.1  PODES mentah -> panel harmonized, ~45 menit
do "1. dofiles/02_build_crosswalk_nb2005.do"                     // A.2  chain_crosswalk_to_2005.csv
do "1. dofiles/03_clean_podes_nb2005.do"                         // A.3  panel outcome + kovariat
do "1. dofiles/04b_build_peta_nb2005.do"                         // A.4  poligon batas desa
```

```bash
# A.5a — MMI raster -> desa (butuh gis-env)
source /Users/billytulungen/gis-env/bin/activate
python3 "1. dofiles/gis/04a_mmi_spatial_join_native.py"
```

```stata
do "1. dofiles/05c_mmi_join_nb2005.do"                           // A.5b mean-then-max -> MMI desa-tahun
```

```bash
python3 "1. dofiles/gis/04b_krb_spatial_join_native.py"          # A.6a zona KRB -> desa
```

```stata
do "1. dofiles/06c_krb_join_nb2005.do"                           // A.6b flag in_sample (KRB Med/High)
do "1. dofiles/07b_merge_nb2005.do"                              // A.7  -> podes_mmi_native_b2005.dta
```

```bash
python3 "1. dofiles/gis/10_build_event_assignment.py"            # A.8  assignment event-desa
```

```stata
do "1. dofiles/12_reanchor2005/12a_collapse_podes_p2005.do"      // A.9  collapse ke id_parent_2005
do "1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do"           // A.10 -> podes_mmi_p2005_b2005.dta
do "1. dofiles/12_reanchor2005/12d_build_firstexp_p2005.do"      // A.11 first exposure windowed
```

---

## Prerequisites

### Software

| Software | Versi | Peran |
|---|---|---|
| Python | ≥ 3.10 | Fetch catalog, download rasters, spatial join |
| Stata | 19 | PODES cleaning, panel, merge, regresi |
| QGIS | ≥ 3.28 | KRB spatial join (opsional — sudah ada `04b_krb_spatial_join.py`) |

### Python Packages

```bash
pip install geopandas pandas numpy rasterio rasterstats requests shapely fiona
```

### Input Files yang Harus Sudah Ada

| File | Lokasi | Sumber |
|---|---|---|
| PODES wave `.dta` | `00. rawdata/PODES/PODES [year]/` | BPS |
| BPS crosswalk DBF | `00. rawdata/Crosswalks/` | BPS |
| `manual_corrections_to_2003.csv` | `3. temp/` | Manual review crosswalk |
| `00. INDONESIA_kelas.gpkg` | `~/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/` | PVMBG |

---

## Run Order (Lengkap, Berurutan)

```
Step 1  fetch_usgs_catalog.py        → usgs_earthquakes_indonesia.csv
Step 2  download_shakemap.py         → {ShakeMap rasters per event}
Step 3  [manual/existing]            → peta_desa_2003.gpkg
Step 4  04a_mmi_spatial_join.py      → mmi_annual_raster_only.csv
Step 5  04_mmi_merge.do              → podes_mmi_b{year}.dta
Step 6  06_analysis_main.do          → hasil regresi
```

---

## Stage 0 — Raw Data Sources

```
00. rawdata/
├── Earthquake/
│   ├── fetch_usgs_catalog.py              ← Step 1: fetch dari USGS API
│   ├── usgs_earthquakes_indonesia.csv     ← output Step 1 (43k+ events, M≥4.0, 2000–2024)
│   │   Columns: time, latitude, longitude, depth, mag, id, ..., fetch_date
│   └── download_shakemap.py               ← Step 2: download ShakeMap rasters
│
├── PODES/                                 ← survei desa BPS (wave 2003–2024)
│
└── Map Indonesia (village)/
    └── Admin_Desa_Indonesia_BPS_2011/     ← peta desa BPS 2011 (dasar geometri)

0. dataset/gis/gempa bumi/
├── gempa bumi exposure/
│   └── {2000an|2010an|2020an}/{year}/{event_id}/
│       ├── mmi_mean.flt    ← raster Float32, ~1km pixel  [PRIMARY]
│       ├── mmi_mean.hdr
│       └── mi.shp          ← polygon fallback             [SECONDARY]
└── kawasan rawan gempa/
    ├── raster/             ← KRB raster PVMBG 2010
    └── vector/             ← KRB polygon PVMBG 2010
```

---

## Step 1 — Fetch Earthquake Catalog

**Script:** `00. rawdata/Earthquake/fetch_usgs_catalog.py`

```
USGS ComCat API
  endpoint : earthquake.usgs.gov/fdsnws/event/1/query
  bbox     : lat [-15, 10]  lon [90, 145]  (Indonesia + buffer)
  mag      : M >= 4.0
  years    : 2000–2024  (fetch per tahun, hindari limit 20,000 rows)
        │
        ▼ fetch_year() × 25 tahun → concat → dedup by id → sort
        ▼
usgs_earthquakes_indonesia.csv   (00. rawdata/Earthquake/)
  Columns: time, latitude, longitude, depth, mag, id, place, ..., fetch_date
  fetch_date: tanggal script dijalankan (untuk audit reprodusibilitas)
```

**Catatan:**
- `fetch_date` kolom dicatat agar replikator tahu vintage catalog
- Jika file sudah ada, Step 2 & 4 langsung pakai — tidak perlu re-fetch
- Fallback ke `usgs_earthquakes_combined.csv` (legacy) jika file baru belum ada, disertai WARNING di log

---

## Step 2 — Download ShakeMap Rasters

**Script:** `00. rawdata/Earthquake/download_shakemap.py`

```
usgs_earthquakes_indonesia.csv   (input dari Step 1)
        │
        ▼ per event_id: query API → download raster.zip + shape.zip
        ▼ rename format lama: mi.fit → mmi_mean.flt  (RASTER_RENAME mapping)
        ▼ paralel: 4 threads, rate limit 3 req/detik
        ▼
0. dataset/gis/gempa bumi/gempa bumi exposure/
    {decade}an/{year}/{event_id}/
        mmi_mean.flt   ← raster MMI (Float32, ~1km pixel, nodata=999.0)
        mmi_mean.hdr   ← header (nrows, ncols, cellsize, byteorder)
        mi.shp         ← polygon fallback (jika raster tidak ada)
        pga_mean.flt   ← PGA (untuk robustness check)
```

**Coverage terakhir (verified 2026-07-21, direct file count):** 1,672/1,679 events punya `mmi_mean.flt` (99.58%)
- 7 events permanently missing (USGS tidak punya ShakeMap)
- Resolusi: 82% pada ~1 km, 17% pada ~2 km, 1% pada ~3 km

**Cek skip:** event dianggap selesai jika `mmi_mean.flt` sudah ada → tidak download ulang

---

## Step 3 — Peta Desa 2003

**Input:** `3. temp/peta_desa_2003.gpkg` (sudah ada — dissolve dari BPS 2011)

```
Peta desa BPS 2011  ──► dissolve ke batas 2003 via chain_crosswalk_to_2003.csv
                         ▼
                    peta_desa_2003.gpkg   (3. temp/)
                      Layer : peta_desa_2003
                      CRS   : EPSG:4326
                      N     : 68,816 desa
                      ID    : id_parent_2003  (10-digit string, zero-padded)
```

---

## Step 4 — Spatial Join: ShakeMap Raster → Peta Desa

**Script:** `1. dofiles/gis/04a_mmi_spatial_join.py`

```
peta_desa_2003.gpkg              ──┐
usgs_earthquakes_indonesia.csv   ──┤
{event_id}/mmi_mean.flt          ──┘
        │
        ▼ Per event per desa:
        │   PRIMARY  → zonal_stats(mmi_mean.flt): mean MMI pixel per desa
        │   FALLBACK → sjoin(mi.shp): unweighted mean PARAMVALUE per desa
        │
        ▼ AGGREGASI (per CLAUDE.md):
        │   Step 1: MEAN MMI dalam event → mmi_mean_event  (dilakukan di atas)
        │   Step 2: MAX across events dalam tahun → mmi_mean  (aggregate_to_year)
        │
        ▼ Window: per calendar year, Jan 1 – Dec 31 (2000–2024)
        │   Lags di-assign di Stata (Step 5), bukan di sini
        ▼
4. cleandata/
├── mmi_annual_raster_only.csv   ← MAIN: 1 baris per desa × tahun  [PAKAI INI]
│   Columns: id_parent_2003, year, mmi_mean, D_mmi6,
│            n_events_with_mmi, window_start, window_end
├── mmi_annual_full.csv          ← semua source (raster + shp fallback)
├── mmi_event_raw.csv            ← event-level untuk audit/validasi
└── mmi_both_sources.csv         ← events dengan keduanya (validasi konsistensi)

2. log/mmi_spatial_join.log      ← progress per tahun + summary
```

**Catatan penting:**
- Hanya raster (`mmi_mean.flt`) yang masuk analisis utama
- Shp fallback dicatat tapi tidak dipakai di `mmi_annual_raster_only.csv`
- Villages tidak terkena gempa dalam suatu tahun → **tidak ada di CSV** (diisi 0 di Stata)

---

## Step 5 — Merge ke PODES Panel + Konstruksi Lag

**Do-file:** `1. dofiles/gis/04_mmi_merge.do`

```
4. cleandata/podes_panel_harmonized.dta         ← baseline 2003 (8 waves)
4. cleandata/podes_panel_b{y}_harmonized.dta    ← baseline 2005/2008/2011
4. cleandata/mmi_annual_raster_only.csv         ← output Step 4 (load ONCE, reused)
4. cleandata/krb_flag_b{year}.csv               ← QGIS output (KRB hazard zone)
        │
        ▼ PART A: export crosswalk_b{year}.csv → untuk QGIS KRB join
        │
        ▼ PART B: per baseline (2003/2005/2008/2011):
        │   1. Load PODES panel
        │   2. field_year mapping:
        │        PODES 2003 → field_year 2002  (dicacah Agustus 2002)
        │        PODES lain → field_year = year_podes
        │   3. Konstruksi 3 lag via frlink ke _mmi_annual frame:
        │        L1_mmi_mean = max MMI di (field_year - 1)   ← short-term
        │        L2_mmi_mean = max MMI di (field_year - 2)   ← medium-term
        │        L3_mmi_mean = max MMI di (field_year - 3)   ← long-term
        │        L#_D_mmi6  = dummy ≥ VI untuk masing-masing lag
        │        L#_n_events = N events dengan ShakeMap per lag
        │   4. Fill MMI = 0 jika lookup year dalam coverage (2000–2024) tapi tidak ada gempa
        │      Leave MMI = . jika lookup year < 2000 (PODES 2003, L3 → lookup 1999)
        │   5. Merge KRB flag → in_sample (=1 jika KRB Medium/High)
        ▼
4. cleandata/podes_mmi_b{year}.dta   (year = 2003/2005/2008/2011)
  Unit  : id_parent_2003 × year_podes
  Key treatment vars:
    L1_mmi_mean   max MMI (field_year-1)    short-term
    L1_D_mmi6     dummy ≥ VI (field_year-1)
    L2_mmi_mean   max MMI (field_year-2)    medium-term
    L2_D_mmi6     dummy ≥ VI (field_year-2)
    L3_mmi_mean   max MMI (field_year-3)    long-term  (. jika lookup < 2000)
    L3_D_mmi6     dummy ≥ VI (field_year-3)
    in_sample     =1 jika KRB Medium/High (sample restriction)
```

**Lag matrix lengkap:**

| PODES Wave | field_year | L1 (short) | L2 (medium) | L3 (long) |
|---|---|---|---|---|
| 2003 | 2002 | 2001 ✓ | 2000 ✓ | 1999 **missing** |
| 2005 | 2005 | 2004 ✓ | 2003 ✓ | 2002 ✓ |
| 2008 | 2008 | 2007 ✓ | 2006 ✓ | 2005 ✓ |
| 2011 | 2011 | 2010 ✓ | 2009 ✓ | 2008 ✓ |
| 2014 | 2014 | 2013 ✓ | 2012 ✓ | 2011 ✓ |
| 2018 | 2018 | 2017 ✓ | 2016 ✓ | 2015 ✓ |
| 2021 | 2021 | 2020 ✓ | 2019 ✓ | 2018 ✓ |
| 2024 | 2024 | 2023 ✓ | 2022 ✓ | 2021 ✓ |

---

## Step 6 — Regresi Utama

**Do-file:** `1. dofiles/06_analysis_main.do`

```stata
use "4. cleandata/podes_mmi_b2003.dta", clear

* Main spec: LPM dengan village FE + wave FE
reghdfe conflict_intergroup L1_mmi_mean L2_mmi_mean L3_mmi_mean $controls ///
    if in_sample == 1, ///
    absorb(village_code year_podes) ///
    cluster(village_code)

* Dummy spec (parallel):
reghdfe conflict_intergroup L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 $controls ///
    if in_sample == 1, ///
    absorb(village_code year_podes) ///
    cluster(village_code)
```

---

## Ringkasan Alur

```
USGS ComCat API
    │ fetch_usgs_catalog.py  (Step 1)
    ▼
usgs_earthquakes_indonesia.csv
    │ download_shakemap.py   (Step 2)
    ▼
mmi_mean.flt  (per event, ~1,672 events)
    │ 04a_mmi_spatial_join.py  (Step 4)
    ├── peta_desa_2003.gpkg  (Step 3)
    ▼
mmi_annual_raster_only.csv  (1 baris per desa × tahun)
    │ 04_mmi_merge.do  (Step 5)
    ├── podes_panel_harmonized.dta
    ├── krb_flag_b{year}.csv
    ▼
podes_mmi_b{year}.dta  (final panel, siap regresi)
    │ 06_analysis_main.do  (Step 6)
    ▼
Tabel & Gambar → 5. output/
```

---

## File Index (Output per Step)

```
00. rawdata/Earthquake/
├── fetch_usgs_catalog.py           ← [0] script fetch catalog
├── download_shakemap.py            ← [1] script download rasters
└── usgs_earthquakes_indonesia.csv  ← [0] output

~/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure/
└── {decade}an/{year}/{event_id}/
    ├── mmi_mean.flt                ← [1] output (primary)
    ├── mmi_mean.hdr
    ├── mi.shp                      ← [1] output (fallback)
    └── pga_mean.flt                ← [1] output (robustness)

3. temp/
├── chain_crosswalk_to_2003.csv     ← [2] output
├── crosswalk_all_waves_to_2003.dta ← [3] output
├── peta_desa_2003.gpkg             ← [4] output
└── crosswalk_b{year}.csv           ← [7] output (untuk QGIS KRB)

4. cleandata/
├── podes_panel_harmonized.dta      ← [3] output (baseline 2003)
├── podes_panel_b{y}_harmonized.dta ← [3] output (baseline 2005/2008/2011)
├── mmi_annual_raster_only.csv      ← [5] output  ← MAIN MMI FILE
├── mmi_annual_full.csv             ← [5] output
├── mmi_event_raw.csv               ← [5] output (audit)
├── mmi_both_sources.csv            ← [5] output (validasi raster vs shp)
├── krb_desa_raw.csv                ← [6] output
├── krb_flag_b{year}.csv            ← [6b] output
└── podes_mmi_b{year}.dta           ← [7] output  ← FINAL PANEL
```

---

## Catatan Replikasi

1. **Catalog vintage:** `fetch_date` di `usgs_earthquakes_indonesia.csv` mencatat tanggal fetch — USGS dapat update event parameter seiring waktu. Untuk replikasi tepat, gunakan CSV yang ter-archive di data repository.
2. **ShakeMap coverage:** 5 events tidak punya ShakeMap di USGS — ini permanent, bukan error pipeline.
3. **L3 PODES 2003:** `L3_mmi_mean = .` by design (lookup tahun 1999, di luar coverage 2000–2024). Bukan bug.
4. **MMI = 0 vs missing:** desa tanpa gempa dalam suatu tahun → `mmi_mean = 0` (bukan missing). Desa di luar coverage tahun → `mmi_mean = .`.
5. **Sample restriction:** selalu gunakan `if in_sample == 1` di regresi — KRB Medium/High saja.
6. **Treatment harus di-lag:** gunakan `L1_mmi_mean`, `L2_mmi_mean`, `L3_mmi_mean` — **jangan** `mmi_mean` langsung.
7. **Deposit untuk replication package:** `usgs_earthquakes_indonesia.csv` + `mmi_annual_raster_only.csv` + `podes_panel_harmonized.dta` + semua script. Reviewer replikasi dari processed files, bukan re-download rasters.
