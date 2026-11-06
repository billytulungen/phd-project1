# GIS PIPELINE: MMI × Peta Desa Spatial Join
**Software:** QGIS (primary) | **Output:** Village-year MMI panel (CSV) → merge ke Stata

---

## Overview Alur Kerja

```
Peta Desa 2011 (.shp)
      │
      │  + id_b{year} dari crosswalk_protocol (panel_b{year}.dta)
      │    (id_b2003, id_b2005, id_b2008 — via attribute join)
      │
      ▼
QGIS: Dissolve by id_b{year}
      │
      ├── Peta Desa 2003 (dissolved)   ← baseline utama
      ├── Peta Desa 2005 (dissolved)   ← robustness
      ├── Peta Desa 2008 (dissolved)   ← robustness
      └── Peta Desa 2011 (as-is)       ← robustness; tidak perlu dissolve
      │
      ▼
QGIS: Spatial Join (per ShakeMap event)
      MMI ShakeMap × Peta Desa {year}
      → mean MMI per desa × event
      │
      ▼
QGIS/Python: Agregasi temporal per PODES wave
      → max MMI antar events dalam conflict window
      → output: mmi_panel_b{year}.csv
      │
      ▼
Stata 04_mmi_merge.do
      merge ke panel_b{year}.dta by id_b{year} × podes_wave
      → podes_mmi_b{year}.dta (siap regresi)
```

**Prinsip kunci:**
- Peta Desa 2011 adalah satu-satunya layer spasial yang digunakan
- Dissolve dilakukan SEBELUM spatial join — bukan sebaliknya
- `id_b{year}` bersumber dari output `02_harmonize_podes.do` (lihat `crosswalk_protocol.md`)
- Satu set ShakeMap events dipakai untuk semua skenario — hanya geometry basisnya yang berbeda

---

## BAGIAN A: Persiapan Data Input

### A1. USGS ShakeMap MMI (.shp)
- **Sumber:** USGS ShakeMap per event (`00. rawdata/mmi/shakemap_raw/`)
- **Format:** Shapefile polygon, atribut nilai MMI: `PARAMVALUE`
- **Skala:** I–XII; threshold analisis = VI ("Strong")
- **Aggregation rule (WAJIB ikuti urutan ini):**
  1. **Per event:** mean MMI lintas semua polygon MMI yang beririsan dengan desa
     → satu nilai `mmi_event` per desa per event
  2. **Per PODES wave:** max dari semua events dalam conflict window wave tersebut
     → satu nilai `mmi_wave` per desa per wave (worst shock)

### A2. Peta Desa 2011 (BPS)
- **Lokasi:** `00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011/`
- **Field ID:** `KODE_DESA` (kode 10 digit)
- **CRS:** Pastikan WGS84 / EPSG:4326 (sama dengan ShakeMap)
- **Catatan:** Ini satu-satunya peta desa yang digunakan. Peta Desa 2003/2005/2008
  akan dibuat dari dissolve layer ini (lihat Bagian B).

### A3. id_parent dari Crosswalk (output Stata)
- **Sumber:** `4. cleandata/id_universe_{year}.dta` — output `02_harmonize_podes.do`
- Ekspor ke CSV sebelum masuk QGIS:
  ```stata
  // Di Stata: ekspor tabel crosswalk untuk setiap baseline
  foreach base_year in 2003 2005 2008 {
      use "4. cleandata/id_universe_`base_year'.dta", clear
      // Variabel yang diperlukan: desa_id_2011, id_b`base_year'
      keep desa_id_2011 id_b`base_year'
      export delimited using "3. temp/crosswalk_b`base_year'.csv", replace
  }
  // Untuk 2011: tidak perlu dissolve — Peta Desa 2011 langsung dipakai
  ```
- **Output:** `3. temp/crosswalk_b2003.csv`, `crosswalk_b2005.csv`, `crosswalk_b2008.csv`

### A4. KRB Map (PVMBG)
- **Lokasi:** `00. rawdata/gis/gempa bumi/kawasan rawan gempa/`
  - Raster: `.../raster/`
  - Vector: `.../vector/`
- **Field:** Tingkat bahaya gempa (Very Low / Low / Medium / High)
- **Fungsi:** Sample restriction — hanya desa di zona Medium dan High
- **Diterapkan setelah dissolve:** join KRB ke Peta Desa {year} hasil dissolve

---

## BAGIAN B: Buat Peta Desa per Baseline (QGIS Dissolve)

Lakukan untuk tiga baseline (2003, 2005, 2008). Baseline 2011 = Peta Desa 2011 langsung.

### B1. Join id_parent ke Peta Desa 2011

**Per baseline year (ulangi tiga kali: 2003, 2005, 2008):**

1. Load `peta_desa_2011.shp` ke QGIS
2. Load `crosswalk_b{year}.csv` ke QGIS (sebagai layer tabel, bukan spasial)
3. **Join atribut:** klik kanan `peta_desa_2011` → Properties → Joins → Add (+)
   - Join layer: `crosswalk_b{year}`
   - Join field: `desa_id_2011`
   - Target field: `KODE_DESA`
   - Pilih field: centang hanya `id_b{year}`
   - OK
4. Setelah join, layer peta desa memiliki kolom baru `id_b{year}`
5. Export sebagai layer baru: klik kanan → Export → Save Features As
   - Format: GeoPackage atau Shapefile
   - Output: `peta_desa_2011_with_b{year}.gpkg`

**Cek sebelum lanjut:**
- Field `id_b{year}` harus terisi untuk ≥ 98% fitur (sesuai match rate crosswalk)
- Desa 2011 yang tidak punya id_parent (unmatched crosswalk) → log, jangan drop dulu

### B2. Dissolve: Buat Peta Desa {year}

**Tujuan:** Gabungkan semua polygon 2011 yang berbagi `id_b{year}` yang sama
→ menghasilkan boundary desa level tahun baseline

1. Menu: **Vector → Geoprocessing Tools → Dissolve**
   - Input layer: `peta_desa_2011_with_b{year}.gpkg`
   - Dissolve field(s): `id_b{year}`
   - Output: `peta_desa_b{year}_dissolved.gpkg`
2. Klik Run

**Hasil yang diharapkan:**

| Baseline | N polygon Peta Desa 2011 | N polygon setelah dissolve | Keterangan |
|----------|--------------------------|---------------------------|------------|
| 2003 | ~80.000 | ~70.000 (perkiraan) | Lebih kecil karena banyak split 2003→2011 |
| 2005 | ~80.000 | ~73.000 (perkiraan) | Lebih kecil dari 2011, lebih besar dari 2003 |
| 2008 | ~80.000 | ~76.000 (perkiraan) | Mendekati 2011 |
| 2011 | ~80.000 | ~80.000 | Tidak dissolve, langsung pakai |

**Cek kualitas dissolve:**
- N polygon setelah dissolve harus ≈ N desa di PODES {year}
- Tidak boleh ada multipart polygon yang tidak diinginkan (jalankan
  Vector → Geometry Tools → Multipart to Singleparts jika perlu)
- Tidak ada gap atau overlap besar antar polygon

### B3. Join KRB Map ke Peta Desa {year}

1. Menu: **Vector → Data Management Tools → Join Attributes by Location**
   - Input: `peta_desa_b{year}_dissolved.gpkg`
   - Join: `krb_gempa.shp` (atau raster — konversi ke vektor jika perlu)
   - Predicate: `intersects` (atau `largest overlap` jika tersedia)
   - Fields: `KRB_LEVEL`
   - Output: `peta_desa_b{year}_krb.gpkg`
2. Filter: simpan semua desa, tapi tambahkan flag `krb_medium_high = 1`
   (jangan drop di sini — sample restriction diterapkan di Stata, bukan di GIS)

---

## BAGIAN C: Spatial Join MMI × Peta Desa (per Event)

Lakukan per ShakeMap event. Jalankan untuk keempat peta desa (b2003, b2005, b2008, b2011).

### C1. Spatial Join per Event

1. Load ShakeMap untuk satu event: `mmi_{event_id}.shp`
2. Menu: **Vector → Data Management Tools → Join Attributes by Location (Summary)**
   - Input layer: `peta_desa_b{year}_krb.gpkg` ← basis geometry
   - Join layer: `mmi_{event_id}.shp` ← sumber nilai MMI
   - Geometric predicate: `intersects`
   - Fields to summarize: `PARAMVALUE`
   - Summaries: **mean** (dan max sebagai diagnostik)
   - Output: `mmi_event_{event_id}_b{year}.gpkg`
3. Kolom yang dihasilkan: `PARAMVALUE_mean` = mean MMI per desa per event

### C2. Automasi via Python/QGIS Batch Processing (direkomendasikan)

Karena event gempa banyak, gunakan QGIS Processing Toolbox → Batch Processing:

```python
# Script QGIS Python Console — batch spatial join semua events
import os
import processing

base_year = "2003"  # ganti untuk setiap baseline
desa_layer = f"peta_desa_b{base_year}_krb.gpkg"
shakemap_dir = "00. rawdata/mmi/shakemap_raw/"
output_dir = f"3. temp/mmi_events_b{base_year}/"
os.makedirs(output_dir, exist_ok=True)

for shp_file in os.listdir(shakemap_dir):
    if not shp_file.endswith(".shp"):
        continue
    event_id = shp_file.replace("mmi_", "").replace(".shp", "")
    result = processing.run("qgis:joinattributesbylocation", {
        'INPUT': desa_layer,
        'JOIN': os.path.join(shakemap_dir, shp_file),
        'PREDICATE': [0],        # 0 = intersects
        'JOIN_FIELDS': ['PARAMVALUE'],
        'SUMMARIES': [6],        # 6 = mean
        'DISCARD_NONMATCHING': False,
        'OUTPUT': os.path.join(output_dir, f"mmi_{event_id}_b{base_year}.gpkg")
    })

print(f"Selesai: {len(os.listdir(output_dir))} events diproses")
```

### C3. Export Atribut per Event ke CSV

Setelah semua event selesai, export atribut (tanpa geometri) ke CSV:

```python
import geopandas as gpd
import pandas as pd

base_year = "2003"
output_dir = f"3. temp/mmi_events_b{base_year}/"
all_events = []

for gpkg_file in os.listdir(output_dir):
    if not gpkg_file.endswith(".gpkg"):
        continue
    # Ekstrak event_id dan tahun dari nama file
    event_id = gpkg_file.replace(f"mmi_", "").replace(f"_b{base_year}.gpkg", "")
    gdf = gpd.read_file(os.path.join(output_dir, gpkg_file))
    df = gdf[["id_b" + base_year, "PARAMVALUE_mean"]].copy()
    df.columns = [f"id_b{base_year}", "mmi_event"]
    df["event_id"] = event_id
    df["event_date"] = pd.to_datetime(event_id[:10])  # asumsi format YYYY-MM-DD_xxx
    all_events.append(df)

panel_events = pd.concat(all_events, ignore_index=True)
panel_events.to_csv(f"3. temp/mmi_events_long_b{base_year}.csv", index=False)
```

---

## BAGIAN D: Agregasi Temporal per PODES Wave

### D1. Definisi Conflict Window per Wave

Sesuai tabel field month PODES (dari CLAUDE.md):

| PODES Wave | Conflict Window (past 12 months) | Events yang masuk |
|------------|----------------------------------|-------------------|
| 2003 | ~Agt 2001 – Agt 2002 | events Aug 2001 – Aug 2002 |
| 2005 | ~Apr 2004 – Mei 2005 | events Apr 2004 – May 2005 |
| 2008 | ~Mei 2007 – Mei 2008 | events May 2007 – May 2008 |
| 2011 | ~Mei 2010 – Mei 2011 | events May 2010 – May 2011 |
| 2014 | ~Mei 2013 – Mei 2014 | events May 2013 – May 2014 |
| 2018 | ~Mei 2017 – Mei 2018 | events May 2017 – May 2018 |
| 2021 | ~Mei 2020 – Mei 2021 | events May 2020 – May 2021 |
| 2024 | ~Mei 2023 – Mei 2024 | events May 2023 – May 2024 |

### D2. Agregasi Python: max antar events dalam window

```python
import pandas as pd

# Definisi conflict windows per wave
conflict_windows = {
    2003: ("2001-08-01", "2002-08-31"),
    2005: ("2004-04-01", "2005-05-31"),
    2008: ("2007-05-01", "2008-05-31"),
    2011: ("2010-05-01", "2011-05-31"),
    2014: ("2013-05-01", "2014-05-31"),
    2018: ("2017-05-01", "2018-05-31"),
    2021: ("2020-05-01", "2021-05-31"),
    2024: ("2023-05-01", "2024-05-31"),
}

for base_year in [2003, 2005, 2008, 2011]:
    id_col = f"id_b{base_year}"
    df = pd.read_csv(f"3. temp/mmi_events_long_b{base_year}.csv",
                     parse_dates=["event_date"])

    results = []
    for wave, (start, end) in conflict_windows.items():
        # Hanya wave >= base_year masuk panel ini
        if wave < base_year:
            continue
        mask = (df["event_date"] >= start) & (df["event_date"] <= end)
        wave_df = df[mask].copy()
        if wave_df.empty:
            continue
        # Agregasi: max antar events (worst shock dalam window)
        agg = wave_df.groupby(id_col)["mmi_event"].max().reset_index()
        agg.columns = [id_col, "mmi_wave"]
        agg["podes_wave"] = wave
        results.append(agg)

    panel = pd.concat(results, ignore_index=True)
    panel["D_mmi6"] = (panel["mmi_wave"] >= 6).astype(int)

    # Desa yang tidak ada gempa dalam window → mmi_wave = 0, D_mmi6 = 0
    # PENTING: bedakan "tidak ada gempa" (benar = 0) vs "tidak ada data ShakeMap"
    # Flag desa yang memang tidak punya observasi di ShakeMap (lihat D3)
    panel.to_csv(f"4. cleandata/mmi_panel_b{base_year}.csv", index=False)
    print(f"baseline {base_year}: {len(panel)} obs ({panel[id_col].nunique()} desa × "
          f"{panel['podes_wave'].nunique()} waves)")
```

### D3. Flag: Tidak Ada Gempa vs Tidak Ada Coverage ShakeMap

```python
# Desa yang tidak muncul di panel events = tidak ada gempa di window → MMI = 0
# Tapi desa yang benar-benar di luar coverage ShakeMap harus di-flag berbeda
# (USGS ShakeMap hanya ada jika ada gempa signifikan — desa tanpa coverage = aman)
# Tambahkan kolom flag:
panel["no_shakemap"] = 0   # default: coverage ada, tidak ada gempa = MMI 0
# Jika ada desa yang konsisten tidak pernah muncul di semua events → periksa manual
```

---

## BAGIAN E: Merge ke PODES Panel (Stata)

### E1. `04_mmi_merge.do`

```stata
// file: 04_mmi_merge.do
// Tujuan: Merge MMI panel ke PODES panel untuk setiap baseline

version 19
unicode encoding utf-8
set more off
capture log close
log using "2. log/04_mmi_merge.log", replace text

foreach base_year in 2003 2005 2008 2011 {

    di as text _newline "==================================="
    di as text "Merging MMI ke panel_b`base_year'.dta"
    di as text "==================================="

    // Load PODES panel baseline ini (output 02_harmonize_podes.do)
    use "4. cleandata/panel_b`base_year'.dta", clear

    // Import MMI panel (output Python D2)
    import delimited "4. cleandata/mmi_panel_b`base_year'.csv", ///
        clear varnames(1)
    rename mmi_wave   mmi_mean
    save "3. temp/mmi_b`base_year'_temp.dta", replace

    // Kembali ke PODES panel dan merge
    use "4. cleandata/panel_b`base_year'.dta", clear
    merge m:1 id_b`base_year' podes_wave ///
        using "3. temp/mmi_b`base_year'_temp.dta", ///
        keepusing(mmi_mean D_mmi6) gen(_m_mmi)

    // Diagnostik merge
    tab _m_mmi
    // _m_mmi == 1: desa ada di PODES tapi tidak di MMI panel
    //   → bisa berarti tidak ada gempa (isi 0) atau gap ShakeMap coverage
    // _m_mmi == 2: ada di MMI tapi tidak di PODES → investigasi
    // _m_mmi == 3: matched ✓

    // Desa tanpa entry MMI = tidak ada gempa signifikan dalam window → nilai 0
    // TAPI: harus konfirmasi ini bukan gap coverage terlebih dahulu
    replace mmi_mean = 0 if _m_mmi == 1
    replace D_mmi6   = 0 if _m_mmi == 1
    drop _m_mmi

    // Label variabel
    label var mmi_mean  "MMI: mean per event, max across events in conflict window"
    label var D_mmi6    "=1 jika mmi_mean ≥ VI (threshold: Strong shaking)"

    // Lag treatment — t-1 (WAJIB: MMI harus lagged sebelum masuk regresi)
    xtset id_b`base_year' podes_wave
    gen L_mmi_mean = L.mmi_mean
    gen L_D_mmi6   = L.D_mmi6
    label var L_mmi_mean "Lagged MMI mean (t-1)"
    label var L_D_mmi6   "Lagged MMI dummy ≥ VI (t-1)"

    // Sample restriction: hanya desa di KRB Medium + High
    // (flag krb_medium_high sudah ada dari GIS step B3)
    gen in_sample = (krb_medium_high == 1)
    label var in_sample "=1 jika desa dalam KRB Medium atau High (sample utama)"

    // Cek distribusi treatment
    tab D_mmi6 podes_wave if in_sample == 1
    sum mmi_mean if in_sample == 1, d

    save "4. cleandata/podes_mmi_b`base_year'.dta", replace
    di as text "Selesai: `=_N' obs, panel_b`base_year' + MMI merged"
}

log close
```

---

## BAGIAN F: Quality Checks

### F1. Di QGIS — setelah dissolve, sebelum spatial join
- [ ] CRS Peta Desa 2011 = CRS ShakeMap = **EPSG:4326**
- [ ] N polygon setelah dissolve ≈ N desa di PODES {year} (toleransi ±2%)
- [ ] Tidak ada polygon dengan `id_b{year}` kosong/null
- [ ] Tidak ada multipart polygon yang tidak diinginkan
- [ ] Visual check: boundary 2003 harus lebih kasar (lebih sedikit polygon) dari 2011

### F2. Di Python — setelah agregasi temporal
```python
# Cek per baseline
for base_year in [2003, 2005, 2008, 2011]:
    df = pd.read_csv(f"4. cleandata/mmi_panel_b{base_year}.csv")
    print(f"\n--- baseline {base_year} ---")
    print(f"N desa: {df[f'id_b{base_year}'].nunique()}")
    print(f"N waves: {df['podes_wave'].nunique()}")
    print(f"MMI > 0: {(df['mmi_wave'] > 0).mean():.1%}")
    print(f"D_mmi6 == 1: {df['D_mmi6'].mean():.1%}")
    print(df.groupby('podes_wave')['D_mmi6'].mean())  # variasi treatment per wave
```

### F3. Di Stata — setelah merge
```stata
// Jalankan untuk setiap baseline
foreach base_year in 2003 2005 2008 2011 {
    use "4. cleandata/podes_mmi_b`base_year'.dta", clear

    // Coverage
    count if missing(L_mmi_mean)
    di "Baseline `base_year': " r(N) " obs dengan L_mmi_mean missing"

    // Distribusi MMI
    sum mmi_mean if in_sample == 1, d
    tab D_mmi6 podes_wave if in_sample == 1

    // Balance: apakah treated & control serupa di pre-period?
    // (formal test: event study di 07_analysis_staggered.do)
}
```

---

## Output Files Pipeline Ini

| File | Lokasi | Deskripsi |
|------|--------|-----------|
| `peta_desa_b{year}_dissolved.gpkg` | `3. temp/gis/` | Peta Desa dissolved per baseline |
| `peta_desa_b{year}_krb.gpkg` | `3. temp/gis/` | + flag KRB level |
| `mmi_events_long_b{year}.csv` | `3. temp/` | Long format: desa × event × mmi_event |
| `mmi_panel_b{year}.csv` | `4. cleandata/` | Agregasi: desa × podes_wave × mmi_mean |
| `podes_mmi_b{year}.dta` | `4. cleandata/` | Final panel: PODES + MMI, siap regresi |

---

## Alur Integrasi dengan Do-File

```
QGIS
  ├── B2: Dissolve → peta_desa_b{year}_dissolved.gpkg
  ├── B3: KRB join → peta_desa_b{year}_krb.gpkg
  └── C: Spatial join × ShakeMap → mmi_events_long_b{year}.csv
        │
Python D: Agregasi temporal per conflict window
        → mmi_panel_b{year}.csv
        │
Stata 04_mmi_merge.do (per baseline)
        → podes_mmi_b{year}.dta
        │
Stata 06_analysis_main.do  → pakai podes_mmi_b2003.dta (utama)
Stata 08_robustness.do     → pakai podes_mmi_b2005/b2008/b2011.dta
```

---

## Referensi Teknis
- Wald, D.J. et al. (1999). "Relationships between Peak Ground Acceleration,
  Peak Ground Velocity, and Modified Mercalli Intensity in California." *Earthquake Spectra*.
- Worden, C.B. et al. (2012). "Probabilistic relationships between ground-motion
  parameters and Modified Mercalli Intensity in California." *Bulletin of the SSA*.
- USGS ShakeMap documentation: https://earthquake.usgs.gov/data/shakemap/
