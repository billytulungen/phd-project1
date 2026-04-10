# GIS Pipeline: MMI Overlay + KRB Overlay + Panel Merge

**Paper 1 — "Crack Beneath and Between: Earthquakes and Communal Conflict in Indonesia's Seismic Zone"**

Root: `/Users/billytulungen/Downloads/PhD Project/2. paper 1`

---

## Overview

Pipeline ini membangun variabel treatment (MMI) dan sample restriction (KRB) untuk estimasi TWFE,
lalu menggabungkannya dengan balanced panel PODES ke dalam `analysis_panel.dta`.

```
peta_desa_2003.gpkg ──┬──→ 04a_mmi_spatial_join.py ──→ mmi_panel_raw.csv
                      │         (Python, ~10–30 menit)
                      │
                      └──→ 04b_krb_spatial_join.py  ──→ krb_desa_raw.csv
                                (Python, ~2–5 menit)

mmi_panel_raw.csv ──→ 04a_mmi_overlay.do ──→ mmi_panel.dta
krb_desa_raw.csv  ──→ 04b_krb_overlay.do ──→ krb_desa.dta

podes_panel_harmonized.dta ──┐
mmi_panel.dta               ──┼──→ 05_merge_panel_mmi_krb.do ──→ analysis_panel.dta
krb_desa.dta                ──┘
```

**Output akhir:** `4. cleandata/analysis_panel.dta` — dataset siap estimasi TWFE.

---

## Prerequisites

### Python packages

```bash
pip install geopandas pandas numpy pyreadstat shapely
```

Versi yang direkomendasikan:
- `geopandas >= 0.13`
- `shapely >= 2.0`
- `pyreadstat >= 1.2` (untuk membaca `.dta`)

### Stata packages

Sudah pre-installed (per CLAUDE.md):
- `reghdfe`, `ftools`, `estout`, `distinct`

### Input files yang harus ada SEBELUM pipeline dijalankan

| File | Lokasi | Dibuat oleh |
|------|--------|-------------|
| `peta_desa_2003.gpkg` | `3. temp/` | `build_peta_2003.py` |
| `earthquake > MMI 5 (2000-2024).dta` | `0. dataset/gis/gempa bumi/gempa bumi exposure/` | Manual (USGS) |
| ShakeMap `mi.shp` per event | `0. dataset/gis/gempa bumi/gempa bumi exposure/[decade]/[year]/[event_id]/mi.shp` | Manual (USGS) |
| `00. INDONESIA_kelas.gpkg` | `0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/` | Manual (PVMBG) |
| `podes_panel_harmonized.dta` | `4. cleandata/` | `clean_podes_0024.do` |

> **Penting:** `peta_desa_2003.gpkg` harus sudah dibuat via `build_peta_2003.py` sebelum
> menjalankan pipeline ini. File ini berisi 68,816 polygon desa 2003 dengan kolom `id_parent_2003`
> (10-digit string).

---

## Step 1 — Python: MMI Spatial Join

**Script:** `1. dofiles/gis/04a_mmi_spatial_join.py`
**Runtime:** ~10–30 menit (tergantung jumlah events dan kecepatan disk)
**Output:** `4. cleandata/mmi_panel_raw.csv`

### Jalankan dari terminal:

```bash
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
python3 "1. dofiles/gis/04a_mmi_spatial_join.py"
```

### Apa yang dilakukan script ini:

1. **Load peta desa 2003** dari `3. temp/peta_desa_2003.gpkg` (68,816 polygon, layer `peta_desa_2003`)
2. **Load earthquake metadata** dari `earthquake > MMI 5 (2000-2024).dta`
3. **Filter events per conflict window** — 8 windows sesuai PODES wave:

   | PODES Wave | Field Date | Conflict Window |
   |-----------|------------|-----------------|
   | 2003 | Agt 2002 | 2001-08-01 – 2002-07-31 |
   | 2005 | Apr 2005 | 2004-05-01 – 2005-04-30 |
   | 2008 | Mei 2008 | 2007-06-01 – 2008-05-31 |
   | 2011 | Mei 2011 | 2010-06-01 – 2011-05-31 |
   | 2014 | Mei 2014 | 2013-06-01 – 2014-05-31 |
   | 2018 | Mei 2018 | 2017-06-01 – 2018-05-31 |
   | 2021 | Mei 2021 | 2020-06-01 – 2021-05-31 |
   | 2024 | Mei 2024 | 2023-06-01 – 2024-05-31 |

4. **Per event:** load `mi.shp` dari folder event → spatial join (`intersects`) ke peta desa →
   hitung **MEAN** `PARAMVALUE` (MMI) per desa (Step 1 agregasi per CLAUDE.md)
5. **Output satu baris per desa × event** yang ter-cover ShakeMap

### Output CSV — kolom:

| Kolom | Deskripsi |
|-------|-----------|
| `id_parent_2003` | 10-digit string, kode desa 2003 |
| `year_podes` | Tahun PODES wave (2003, 2005, ..., 2024) |
| `event_id` | USGS event ID |
| `event_date` | Tanggal gempa (YYYY-MM-DD) |
| `event_year` | Tahun gempa |
| `event_month` | Bulan gempa |
| `mag` | Magnitudo gempa |
| `lat_eq`, `lon_eq` | Koordinat episenter |
| `mmi_mean_event` | Mean MMI polygons yang intersect desa (Step 1) |
| `n_poly` | Jumlah MMI polygon yang intersect |
| `window_start`, `window_end` | Batas conflict window |
| `field_date` | Tanggal field PODES wave |

### Log file:

```
2. log/mmi_spatial_join.log
```

### Troubleshooting Step 1:

- **"layer peta_desa_2003 not found"** → pastikan `build_peta_2003.py` sudah dijalankan
- **"No MMI data processed"** → cek path folder event: `0. dataset/.../[decade]/[year]/[event_id]/mi.shp`
- **"PARAMVALUE not in columns"** → beberapa ShakeMap lama menggunakan nama kolom berbeda; cek log

---

## Step 2 — Stata: MMI Panel Construction

**Do-file:** `1. dofiles/gis/04a_mmi_overlay.do`
**Runtime:** ~2–5 menit
**Output:** `4. cleandata/mmi_panel.dta`

### Jalankan dari Stata:

```stata
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
do "1. dofiles/gis/04a_mmi_overlay.do"
```

### Apa yang dilakukan do-file ini:

1. **Jalankan Python** (Step 1) jika `mmi_panel_raw.csv` belum ada, atau jika `force_rerun 1`
2. **Load `mmi_panel_raw.csv`** — satu baris per desa × event
3. **Buat variabel waktu presisi:**
   - `event_datetime %tc` — tanggal-jam gempa
   - `field_date %td` — tanggal field PODES wave
   - `days_before_field` — selisih hari antara gempa dan field date (verifikasi window)
4. **Step 2 agregasi (per CLAUDE.md):** `collapse (max) mmi_mean = mmi_mean_event` — MAX across events per desa × wave
5. **Buat treatment variables:**
   - `mmi_mean` — MMI kontinu (mean-then-max)
   - `D_mmi6 = 1` jika `mmi_mean >= 6` (threshold utama, ≥ VI "Strong")
   - `D_mmi5 = 1` jika `mmi_mean >= 5` (robustness)
   - `D_mmi7 = 1` jika `mmi_mean >= 7` (robustness)
6. **Buat lagged treatment** via Stata 19 `frames` (penting: panel tidak equally-spaced):
   - `L_mmi_mean` — lagged mmi_mean (wave t-1)
   - `L_D_mmi6` — lagged D_mmi6 (wave t-1)
   - Wave 2003 tidak punya lag → `L_mmi_mean = .` untuk 2003
7. **Simpan** `4. cleandata/mmi_panel.dta`

### Variabel output `mmi_panel.dta`:

| Variabel | Label |
|----------|-------|
| `id_parent_2003` | Panel ID desa 2003 |
| `year_podes` | PODES wave year |
| `mmi_mean` | MMI: mean per event → max dalam conflict window |
| `D_mmi6` | =1 jika mmi_mean ≥ VI (treatment dummy utama) |
| `D_mmi5` | =1 jika mmi_mean ≥ V (robustness) |
| `D_mmi7` | =1 jika mmi_mean ≥ VII (robustness) |
| `L_mmi_mean` | Lagged mmi_mean — GUNAKAN DI REGRESI |
| `L_D_mmi6` | Lagged D_mmi6 — GUNAKAN DI REGRESI |
| `n_events` | Jumlah events gempa dalam conflict window |
| `mag_max` | Magnitudo maksimum dalam window |
| `no_shakemap` | =1 jika tidak ada ShakeMap (mmi=0 by imputation) |
| `window_start_num`, `window_end_num` | Conflict window boundaries (%td) |
| `field_date` | Field date PODES wave (%td) |

### Log file:

```
2. log/04a_mmi_overlay.log
```

---

## Step 3 — Python: KRB Spatial Join

**Script:** `1. dofiles/gis/04b_krb_spatial_join.py`
**Runtime:** ~2–5 menit
**Output:** `4. cleandata/krb_desa_raw.csv`

### Jalankan dari terminal:

```bash
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
python3 "1. dofiles/gis/04b_krb_spatial_join.py"
```

### Apa yang dilakukan script ini:

1. **Load KRB vector** dari `00. INDONESIA_kelas.gpkg` (PVMBG polygon)
2. **Load peta desa 2003** dari `3. temp/peta_desa_2003.gpkg`
3. **Proyeksikan ke UTM EPSG:32749** untuk kalkulasi area akurat (dalam meter²)
4. **Spatial overlay intersection** — setiap fragment desa × KRB polygon
5. **Hitung kelas dominan per desa** — kelas dengan intersection area terbesar
   (area-weighted majority)
6. **Flag desa tanpa KRB coverage** — `no_krb_cover = 1`
7. **Hitung `krb_area_frac`** — fraksi area desa yang ter-cover polygon KRB

### KRB kelas_num mapping:

| kelas_num | Label | Perkiraan MMI | KRBID |
|-----------|-------|---------------|-------|
| 1 | Sangat Rendah | < V | 205 |
| 2 | Rendah | V–VI | 204 |
| 3 | Menengah | VII–VIII | 203 |
| 4 | Tinggi | > VIII | 202 |
| 0 | Tidak tercover | — | — |

### Output CSV — kolom:

| Kolom | Deskripsi |
|-------|-----------|
| `id_parent_2003` | 10-digit string, kode desa 2003 |
| `krb_kelas_num` | Kelas dominan (1–4), missing jika tidak ter-cover |
| `krb_kelas` | Label kelas (string) |
| `krb_area_frac` | Fraksi area desa yang ter-cover KRB (0–1) |
| `no_krb_cover` | =1 jika desa di luar semua polygon KRB |
| `prov_kode` | Kode provinsi (2-digit) |
| `kab_kode` | Kode kabupaten (4-digit) |

### Log file:

```
2. log/krb_spatial_join.log
```

### Troubleshooting Step 3:

- **"kelas_num tidak ditemukan di KRB GPKG"** → pastikan file `00. INDONESIA_kelas.gpkg` berisi kolom `kelas_num`; buka di QGIS untuk verifikasi
- **Fallback ke sjoin centroid** → jika overlay intersection gagal (RAM tidak cukup), script
  otomatis fallback ke centroid-based join; akurasi berkurang tapi tetap bisa digunakan
- **CRS mismatch** → script otomatis reproject ke EPSG:4326 dulu, lalu UTM

---

## Step 4 — Stata: KRB Panel Construction

**Do-file:** `1. dofiles/gis/04b_krb_overlay.do`
**Runtime:** < 1 menit
**Output:** `4. cleandata/krb_desa.dta`

### Jalankan dari Stata:

```stata
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
do "1. dofiles/gis/04b_krb_overlay.do"
```

### Apa yang dilakukan do-file ini:

1. **Jalankan Python** (Step 3) jika `krb_desa_raw.csv` belum ada
2. **Load `krb_desa_raw.csv`**
3. **Label variabel** dan buat value labels untuk `krb_kelas_num`
4. **Buat dummy flags:**
   - `D_krb_rendah = 1` jika `kelas_num >= 2` (Rendah + Menengah + Tinggi)
   - `D_krb_medium = 1` jika `kelas_num >= 3` (Menengah + Tinggi)
   - `D_krb_tinggi = 1` jika `kelas_num == 4` (Tinggi saja)
5. **Sample restriction flag:**
   - `in_sample_krb = 1` jika `D_krb_rendah == 1` (per CLAUDE.md)
   - Desa tidak ter-cover KRB: `in_sample_krb = 0` (konservatif)
6. **Simpan** `4. cleandata/krb_desa.dta`

### Variabel output `krb_desa.dta`:

| Variabel | Label |
|----------|-------|
| `id_parent_2003` | Panel ID desa 2003 (cross-section, 1 baris per desa) |
| `krb_kelas_num` | KRB kelas dominan (0=tidak tercover, 1–4) |
| `krb_kelas` | Label kelas (string) |
| `krb_area_frac` | Fraksi area ter-cover KRB |
| `D_krb_rendah` | =1 jika KRB ≥ Rendah (kelas≥2) |
| `D_krb_medium` | =1 jika KRB ≥ Menengah (kelas≥3) |
| `D_krb_tinggi` | =1 jika KRB Tinggi (kelas=4) |
| `in_sample_krb` | =1 jika masuk estimation sample (KRB≥Rendah) |
| `no_krb_cover` | =1 jika desa di luar polygon KRB |

### Log file:

```
2. log/04b_krb_overlay.log
```

---

## Step 5 — Stata: Merge Panel Final

**Do-file:** `1. dofiles/gis/05_merge_panel_mmi_krb.do`
**Runtime:** ~1–2 menit
**Output:** `4. cleandata/analysis_panel.dta`

### Jalankan dari Stata:

```stata
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
do "1. dofiles/gis/05_merge_panel_mmi_krb.do"
```

### Apa yang dilakukan do-file ini:

1. **Load balanced panel PODES** dari `4. cleandata/podes_panel_harmonized.dta`
   - Verifikasi: setiap `id_parent_2003` harus muncul tepat 8 kali
   - Drop jika ada `id_parent_2003` yang tidak balanced (peringatan jika ditemukan)

2. **Merge MMI panel** (`m:1 id_parent_2003 year_podes`)
   - `_m_mmi == 2` (di MMI tapi tidak di balanced panel) → DROP
   - `_m_mmi == 1` (di PODES tapi tidak di MMI = tidak ada ShakeMap) → `mmi_mean = 0`
     *(interpretasi: tidak ada gempa kuat dalam window → shaking = 0)*

3. **Merge KRB** (`m:1 id_parent_2003`)
   - `_m_krb == 2` (di KRB tapi tidak di balanced panel) → DROP
   - `_m_krb == 1` (di PODES tapi tidak di KRB) → `in_sample_krb = 0`

4. **Sample restriction flag:**
   - `in_sample = in_sample_krb` (KRB kelas ≥ Rendah)
   - Untuk estimasi regresi: gunakan `if in_sample == 1 & year_podes != 2003`

5. **Composite outcome:**
   - `any_conflict = 1` jika ada salah satu: `conflict_intergroup`, `conflict_warga`,
     `conflict_desa`, `conflict_suku`

6. **Panel setup:** `xtset village_code year_podes`

7. **Simpan** `4. cleandata/analysis_panel.dta`

### Variabel utama `analysis_panel.dta`:

| Variabel | Tipe | Label |
|----------|------|-------|
| `village_code` | int | Sequential panel ID (untuk xtset) |
| `id_parent_2003` | str10 | BPS village code 2003 |
| `year_podes` | int | PODES wave year |
| `any_conflict` | byte | =1 jika ada konflik antar-kelompok (outcome utama) |
| `conflict_intergroup` | byte | Konflik antar-kelompok (PODES self-report) |
| `conflict_warga` | byte | Konflik antar-warga |
| `conflict_desa` | byte | Konflik antar-desa |
| `conflict_suku` | byte | Konflik antar-suku |
| **`L_mmi_mean`** | float | **Lagged MMI kontinu — GUNAKAN DI REGRESI** |
| **`L_D_mmi6`** | byte | **Lagged treatment dummy (≥VI) — GUNAKAN DI REGRESI** |
| `mmi_mean` | float | MMI raw (tidak dilag) |
| `D_mmi6` | byte | =1 jika mmi_mean ≥ VI |
| `D_mmi5` | byte | =1 jika mmi_mean ≥ V |
| `D_mmi7` | byte | =1 jika mmi_mean ≥ VII |
| `n_events` | int | Jumlah events dalam conflict window |
| `mag_max` | float | Magnitudo max dalam window |
| `no_shakemap` | byte | =1 jika tidak ada ShakeMap (mmi=0 by imputation) |
| `krb_kelas_num` | byte | KRB kelas (0–4) |
| `D_krb_rendah` | byte | =1 jika KRB ≥ Rendah |
| `D_krb_medium` | byte | =1 jika KRB ≥ Menengah |
| `D_krb_tinggi` | byte | =1 jika KRB Tinggi |
| **`in_sample`** | byte | **=1 jika masuk estimation sample** |
| `in_sample_krb` | byte | =1 jika KRB ≥ Rendah |
| `drop_missing_lag` | byte | =1 jika L_mmi_mean missing (non-2003) |
| `window_start_num` | double | Conflict window start (%td) |
| `window_end_num` | double | Conflict window end (%td) |
| `field_date` | double | Field date PODES wave (%td) |

### Log file:

```
2. log/05_merge_panel_mmi_krb.log
```

---

## Menjalankan Pipeline Lengkap

### Opsi A — Manual (step by step)

```bash
# Terminal
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
python3 "1. dofiles/gis/04a_mmi_spatial_join.py"  # ~10-30 menit
python3 "1. dofiles/gis/04b_krb_spatial_join.py"  # ~2-5 menit
```

```stata
// Stata
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
do "1. dofiles/gis/04a_mmi_overlay.do"
do "1. dofiles/gis/04b_krb_overlay.do"
do "1. dofiles/gis/05_merge_panel_mmi_krb.do"
```

### Opsi B — Dari Stata sepenuhnya

```stata
// Stata memanggil Python via shell (sudah terintegrasi di masing-masing do-file)
cd "/Users/billytulungen/Downloads/PhD Project/2. paper 1"
do "1. dofiles/gis/04a_mmi_overlay.do"   // otomatis call Python jika CSV belum ada
do "1. dofiles/gis/04b_krb_overlay.do"   // otomatis call Python jika CSV belum ada
do "1. dofiles/gis/05_merge_panel_mmi_krb.do"
```

### Force re-run Python (jika ingin proses ulang dari scratch)

Di `04a_mmi_overlay.do` dan `04b_krb_overlay.do`, ubah:
```stata
local force_rerun 0   // → ganti ke 1
```

---

## Verifikasi Output

Setelah pipeline selesai, jalankan diagnostik berikut di Stata:

```stata
use "4. cleandata/analysis_panel.dta", clear

// 1. Cek struktur panel
xtdescribe
// Harusnya: balanced, N=57,989 desa, T=8 waves

// 2. Cek treatment distribution
tab year_podes D_mmi6 if in_sample == 1, row nofreq
// Pastikan ada variasi treatment di setiap wave

// 3. Cek outcome
sum any_conflict if in_sample == 1 & year_podes != 2003
// Mean outcome ~3-8% wajar untuk binary conflict

// 4. Cek missing
count if missing(L_mmi_mean) & in_sample == 1 & year_podes != 2003
// Harusnya = 0 (sudah diisi 0 untuk no-ShakeMap desa)

// 5. Cek estimation sample
count if in_sample == 1 & year_podes != 2003
// ~250,000–320,000 obs (57,989 desa × 7 waves × fraksi KRB in-sample)
```

---

## Sample yang Digunakan dalam Regresi

Sesuai CLAUDE.md, estimasi utama menggunakan:

```stata
reghdfe any_conflict L_mmi_mean L_D_mmi6 [covariates] ///
    if in_sample == 1 & year_podes != 2003,            ///
    absorb(village_code year_podes) cluster(village_code)
```

- **`in_sample == 1`**: Hanya desa di zona seismik KRB ≥ Rendah
- **`year_podes != 2003`**: Exclude wave 2003 (tidak ada L_mmi_mean = first period)
- **Treatment:** `L_mmi_mean` (kontinu) atau `L_D_mmi6` (dummy ≥ VI)
- **SE:** Cluster at `village_code` (per Abadie et al. 2023)

---

## Catatan Metodologis

### MMI Aggregation (dua langkah)

Per CLAUDE.md — urutan ini **wajib** diikuti:

1. **Within event:** MEAN MMI polygon intersect → satu nilai per desa per event
   *(dilakukan di Python: `04a_mmi_spatial_join.py`)*
2. **Within wave:** MAX across events → satu nilai per desa per wave
   *(dilakukan di Stata: `04a_mmi_overlay.do`, via `collapse (max)`)*

### Lagged Treatment

Treatment selalu di-lag satu periode karena:
- Menghindari simultaneous causality (gempa dan konflik terjadi dalam window yang sama)
- Conflict window sudah dirancang untuk menangkap gempa SEBELUM field date
- Wave 2003 tidak punya lag (first period) → excluded dari regresi

### Desa Tanpa ShakeMap

Desa yang tidak ter-cover oleh ShakeMap manapun dalam conflict window mendapat `mmi_mean = 0`.
Interpretasi: tidak ada gempa kuat yang mengguncang desa tersebut dalam window.
Flag `no_shakemap = 1` tersedia untuk sensitivity analysis.

### KRB Sample Restriction

Hanya desa di zona `kelas_num >= 2` (Rendah + Menengah + Tinggi) yang masuk estimasi.
Tujuan: memastikan treated dan control villages berbagi baseline seismic risk yang serupa,
bukan membandingkan zona aktif dengan zona aman secara geologi.

---

*Dibuat untuk Paper 1 PhD Dissertation — last updated 2026-03-28*



5 langkah pipeline:

Step	Tool	File	Output	Runtime
1	Python	04a_mmi_spatial_join.py	mmi_panel_raw.csv	~10–30 menit
2	Stata	04a_mmi_overlay.do	mmi_panel.dta	~2–5 menit
3	Python	04b_krb_spatial_join.py	krb_desa_raw.csv	~2–5 menit
4	Stata	04b_krb_overlay.do	krb_desa.dta	< 1 menit
5	Stata	05_merge_panel_mmi_krb.do	analysis_panel.dta	~1–2 menit
