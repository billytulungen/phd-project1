# `clean_podes_0024.do` — Documentation

**Do-file:** `1. dofiles/clean_raw/clean_podes_0024.do`
**Tujuan:** Membersihkan, mengharmonisasi, dan membangun panel longitudinal desa dari semua wave PODES (2003–2024) menggunakan batas administrasi desa 2003 sebagai anchor unit analisis.

---

## 1. Input

### 1.1 Data PODES Mentah (`00. rawdata/PODES/`)

| Wave | File | Format |
|------|------|--------|
| PODES 2003 | `PODES 2003/podes03.dta` | Stata |
| PODES 2003 (nama kab/kec) | `PODES 2003/KABPOD03`, `KCPOD03` | DBF |
| PODES 2003 (ID komposit) | `PODES 2003/podes2003_iddesa_gab.csv` | CSV |
| PODES 2005 | `PODES 2005/podes05.dta` | Stata |
| PODES 2005 (MFD) | `PODES 2005/MFD_PODES06-FIN` | DBF |
| PODES 2008 | `PODES 2008/podes08.dta` | Stata |
| PODES 2008 (MFD) | `PODES 2008/mfd_podes08.dbf` | DBF |
| PODES 2011 | `PODES 2011/podes11.dta` | Stata |
| PODES 2011 (Jorong) | `PODES 2011/PODES 2011 Jorong/DATA/*.dbf` | DBF |
| PODES 2011 (Nagari) | `PODES 2011/PODES 2011 Nagari/DATA/*.dbf` | DBF |
| PODES 2011 (Infrastruktur) | `PODES 2011/PODES 2011 INFRA/*.dta` | Stata |
| PODES 2014 | `PODES 2014/podes14.dta` | Stata |
| PODES 2018 | `PODES 2018/podes18.dta` | Stata |
| PODES 2021 | `PODES 2021/podes21_desa_1.dta` | Stata |
| PODES 2024 | `PODES 2024/podes2024_desa_01.dta` | Stata |

### 1.2 Crosswalk Administratif (`00. rawdata/Crosswalks/`)

| File | Isi |
|------|-----|
| `village_crosswalk_1998_2013/*.dbf` | 35 province DBFs — ID2003↔ID2005↔ID2008↔ID2011↔ID2013 |
| `village_crosswalk_2010_2015/*.dbf` | 35 province DBFs — ID2011 suplemen + ID2014 |
| `village_crosswalk_2014_2021/Histori desa 2014 2021/` | Histori pemekaran desa 2014–2021 |
| `village_crosswalk_2014_2021/hirarki_desa_2021.dbf` | Hirarki desa 2021 |
| `village_crosswalk_2020_2024/mfd_namexw_2024_to_stable.csv` | MFD name-bridge 2024→pre-2022 stable ID |
| `village_crosswalk_2020_2024/mfd_namexw_2021_to_stable.csv` | MFD name-bridge 2021→stable |
| `3. temp/chain_crosswalk_to_2003.csv` | Chain crosswalk lengkap (dari `build_chain_crosswalk.do`) |

### 1.3 Data Pendukung

| File | Isi |
|------|-----|
| `00. rawdata/Other/master_id_desa_mmi.dta` | Treatment panel MMI (cek apakah crosswalk sudah ada) |
| Sensus 2010 (`pop_village_2010_part1–5.xlsx`) | Populasi desa 2010 untuk imputasi PODES 2011 |

---

## 2. Proses

Do-file ini terdiri dari **4 bagian utama**, dijalankan secara berurutan.

### BAGIAN 1–3: Cleaning Per-Wave (PODES 2003–2024)

Setiap wave PODES dibersihkan secara terpisah menghasilkan tempfile `podes[year]`.

**Yang dilakukan per wave:**

```
Untuk setiap wave (2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024):
  1. Load data mentah dari 00. rawdata/PODES/
  2. Standarisasi nama variabel (crosswalk nama antar wave)
  3. Buat ID desa 10-digit komposit (id[year] atau id[year]_1)
  4. Harmonisasi variabel outcome konflik → conflict_intergroup,
     conflict_warga, conflict_desa, conflict_suku
  5. Harmonisasi covariate → pop, n_hh, n_puskesmas, n_schl_prm,
     n_schl_sec, any_hh_elec, rd_asph, internet, mblphn, police,
     dist_district_cap, dist_nearest_district_cap
  6. Tambah year_podes = [tahun wave]
  7. Simpan sebagai tempfile podes[year]
```

**Penanganan khusus per wave:**

| Wave | Catatan |
|------|---------|
| 2003 | Suffix variabel `_2002` (tahun pencacahan Agustus 2002) — di-strip menjadi nama dasar |
| 2005 | `nm_desa`, `nm_kec`, `nm_kab`, `nm_prov` SEMUA KOSONG di CSV — fuzzy matching tidak bisa pakai nama |
| 2008 | MFD DBF sebagai sumber nama desa/kec tambahan |
| 2011 | Data Jorong (Sumatera Barat) dan Nagari di-merge; data infrastruktur dari file terpisah |
| 2021 | Nama geografis dari `geo_names_2021` (dua file PODES 2021) |
| 2024 | Papua pemekaran 2022/2023: prov 92/95/96/97 di-recode ke kode 2003-era sebelum merge |

---

### BAGIAN 4, CROSS 2018–2024: Crosswalk Wave Baru → 2003

**Metode:**
1. Load `podes2003_iddesa_gab.csv` sebagai baseline 2003
2. Exact match: ID 2018/2021/2024 langsung ke ID 2003 via komposit 10-digit
3. Fallback: `reclink2` (fuzzy nama desa + kecamatan + kabupaten) untuk yang tidak exact-match

**Output sementara:** `3. temp/crosswalk_2018_2024_to_2003.dta`

---

### BAGIAN 4, CROSS 2003–2014: Crosswalk Wave Lama → 2003

**Metode:**
1. Load `chain_crosswalk_to_2003.csv` (dari `build_chain_crosswalk.do`)
2. Exact match: ID 2005/2008/2011/2014 ke ID 2003
3. Fallback: `reclink2` untuk yang tidak exact-match

**Output sementara:** `3. temp/crosswalk_2005_2014_to_2003.dta`

---

### BAGIAN 4, CROSS COMBINE: Unifikasi Crosswalk

Gabungkan semua crosswalk → satu file referensi lengkap.

```
chain_crosswalk_to_2003.csv  (MFD chain — primary)
  + cw_exact_late            (exact match 2018–2024)
  + cw_exact_early           (exact match 2005–2014)
  → deduplicate (chain_bps diutamakan)
  → drop: non-10-digit, kec-aggregate, missing id_parent_2003
  → save: 3. temp/crosswalk_all_waves_to_2003.dta
```

---

### BAGIAN 4, STAGE 1: Panel Pre-Aggregate

**Untuk setiap wave dalam loop `foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024`:**

```
1. Load tempfile podes[year]
2. Generate id_raw_str (10-digit string, format seragam)
3. Tipe A recode:
   - KalTara (prov 65): recode ke kode Kaltim 2003-era (untuk PODES 2014+)
   - Papua baru (prov 92/95/96/97): recode ke prov 91/94 (untuk PODES 2024)
4. [MATCH RATE] Hitung total_ids sebelum merge
5. Tier 1+2 — Exact merge ke crosswalk_all_waves_to_2003.dta
6. Tier 3   — reclink2: nama desa + kecamatan (score >= 0.92)
7. Tier 4   — reclink2: nama desa + kabupaten (score >= 0.92)
8. Tier 5   — reclink2: nama desa saja (score >= 0.95)
9. Tier 6   — Export unmatched ke Excel untuk manual review
10. [MATCH RATE] Hitung unmatched_final, cetak match rate ke log
11. Pastikan semua variabel inti ada (cap gen untuk yang missing per wave)
12. Simpan sebagai tempfile stage1_[year]
```

**Setelah loop:**

```
- Bangun tabel match rate (9 baris: 8 wave + TOTAL)
- Simpan ke 5. output/tables/matchrate_stage1.csv + .dta
- Append semua stage1_[year] → podes_full_preaggregate.dta
```

---

### BAGIAN 4, STAGE 2: Aggregate + Balanced Panel + Lag

```
1. Load podes_full_preaggregate.dta
2. Unmatched villages → pakai id_raw_str sendiri sebagai parent
   (masuk unbalanced panel, tidak masuk balanced)
3. Collapse ke id_parent_2003 × year_podes:
   - (sum)     pop, n_hh, n_puskesmas, n_schl_prm, n_schl_sec
   - (max)     conflict_*, any_hh_elec, rd_asph, internet, mblphn,
               police, type, bps
   - (firstnm) province, region, kec, desa, *_id
   - (min)     dist_district_cap, dist_nearest_district_cap
4. Generate conflict_any = max(conflict_intergroup, conflict_warga,
                               conflict_desa, conflict_suku)
   - Missing jika conflict_intergroup missing (pertanyaan induk)
5. Generate conflict = conflict_any  (alias untuk downstream do-files)
6. Generate conflict_start/conflict_end (window pencacahan per wave)
7. Flag Nias 2005 missing (nias2005_missing = 1)
8. Hitung n_waves per id_parent_2003
9. Simpan UNBALANCED panel → 4. cleandata/podes_panel_unbalanced.dta
10. Enforce BALANCED (keep only n_waves == 8)
11. Generate lagged covariates (L_*):
    L_pop, L_n_hh, L_n_puskesmas, L_n_schl_prm, L_n_schl_sec,
    L_any_hh_elec, L_rd_asph, L_internet, L_mblphn, L_police,
    L_dist_district_cap, L_dist_nearest_district_cap,
    L_conflict_intergroup, L_conflict
12. xtset village_code year_podes
13. Quality checks (assertions)
14. Simpan BALANCED panel → 4. cleandata/podes_panel_harmonized.dta
```

**STAGE 2 Robustness Baselines** (loop `foreach base_year in 2005 2008 2011`):

Ulangi collapse + balanced + lag menggunakan starting wave berbeda:
- `b2005` = 7 wave (2005–2024)
- `b2008` = 6 wave (2008–2024)
- `b2011` = 5 wave (2011–2024)

---

## 3. Output

### 3.1 Panel Utama (`4. cleandata/`) — **Dipakai oleh do-file analisis**

| File | Deskripsi | Obs (estimasi) |
|------|-----------|---------------|
| **`podes_panel_harmonized.dta`** | Panel BALANCED 8 wave — unit analisis utama regresi | ~57,924 desa × 8 wave ≈ 463,392 obs |
| **`podes_panel_unbalanced.dta`** | Panel UNBALANCED — semua desa termasuk yang <8 wave | ~84,000+ obs |
| `podes_panel_b2005_harmonized.dta` | Balanced 7 wave, robustness baseline 2005 | — |
| `podes_panel_b2005_unbalanced.dta` | Unbalanced, baseline 2005 | — |
| `podes_panel_b2008_harmonized.dta` | Balanced 6 wave, robustness baseline 2008 | — |
| `podes_panel_b2008_unbalanced.dta` | Unbalanced, baseline 2008 | — |
| `podes_panel_b2011_harmonized.dta` | Balanced 5 wave, robustness baseline 2011 | — |
| `podes_panel_b2011_unbalanced.dta` | Unbalanced, baseline 2011 | — |

**Variabel kunci di panel output:**

| Variabel | Tipe | Deskripsi |
|----------|------|-----------|
| `id_parent_2003` | str10 | ID desa 2003 — unit analisis tetap (anchor) |
| `village_code` | long | Numeric ID untuk `xtset` |
| `year_podes` | int | Tahun wave PODES (2003, 2005, …, 2024) |
| `conflict_any` | byte | **=1 jika ada konflik/perkelahian massal APAPUN** (union semua tipe) |
| `conflict` | byte | Alias `conflict_any` (untuk backward compatibility) |
| `conflict_intergroup` | byte | Pertanyaan induk PODES "ada konflik antar kelompok?" |
| `conflict_warga` | byte | Konflik antar warga/kelompok masyarakat |
| `conflict_desa` | byte | Konflik antar desa/kelurahan (2008–2024; missing 2003/2005) |
| `conflict_suku` | byte | Konflik antar suku/etnis (2003–2018; missing 2021/2024) |
| `L_*` | — | Semua covariate di-lag 1 period — **siap langsung masuk regresi** |
| `conflict_start` | double | Tanggal mulai window pencacahan konflik (Stata date) |
| `conflict_end` | double | Tanggal akhir window pencacahan konflik (Stata date) |
| `n_waves` | byte | Jumlah wave desa ini muncul (8 = balanced) |
| `nias2005_missing` | byte | =1 untuk desa Nias (PODES 2005 tidak ada) |

---

### 3.2 File Intermediate (`3. temp/`) — **Dipakai antar do-file**

| File | Deskripsi | Dipakai oleh |
|------|-----------|-------------|
| `crosswalk_2018_2024_to_2003.dta` | Crosswalk ID 2018/2021/2024 → ID 2003 | `04_mmi_merge.do` |
| `crosswalk_2005_2014_to_2003.dta` | Crosswalk ID 2005/2008/2011/2014 → ID 2003 | `04_mmi_merge.do` |
| `crosswalk_all_waves_to_2003.dta` | Unified crosswalk semua 8 wave → ID 2003 | Stage 1 loop |
| `podes_full_preaggregate.dta` | Long panel level child-desa sebelum collapse | Stage 2, robustness baselines |

---

### 3.3 Diagnostik (`5. output/tables/` + `2. log/`)

| File | Deskripsi |
|------|-----------|
| `5. output/tables/matchrate_stage1.csv` | Match rate per wave: total_ids, matched, unmatched, % — format CSV |
| `5. output/tables/matchrate_stage1.dta` | Sama, format Stata |
| `2. log/unmatched_tier6_wave[year].xlsx` | Desa yang gagal match semua tier — 1 file per wave — untuk manual review |

**Struktur `matchrate_stage1.csv`:**

```
wave, total_ids, matched, unmatched, match_pct
2003, 68816,     68816,   0,         100.00
2005, 68637,     ...,     ...,       ...
2008, 75378,     ...,     ...,       ...
2011, 77961,     ...,     ...,       ...
2014, 82190,     ...,     ...,       ...
2018, 83931,     ...,     ...,       ...
2021, 84096,     ...,     ...,       ...
2024, 84276,     ...,     ...,       ...
TOTAL, 625285,   ...,     ...,       ...
```

---

## 4. Alur Ringkas

```
00. rawdata/PODES/          00. rawdata/Crosswalks/
        |                           |
        v                           v
  [BAGIAN 1-3]              chain_crosswalk_to_2003.csv
  Cleaning per-wave              (dari build_chain_crosswalk.do)
  → tempfile podes[year]              |
        |                             |
        v                             v
  [CROSS 2018-2024]         [CROSS 2003-2014]
  Exact + reclink2           Exact + reclink2
        |                             |
        +----------+  +--------------+
                   |  |
                   v  v
             [CROSS COMBINE]
        crosswalk_all_waves_to_2003.dta
                   |
                   v
              [STAGE 1]
        Loop 8 wave: merge + Tier 1-6
        → Match rate tracking per wave
        → podes_full_preaggregate.dta
        → matchrate_stage1.csv (.dta)
        → unmatched_tier6_wave[yr].xlsx
                   |
                   v
              [STAGE 2]
        Collapse child → 2003 parent
        conflict_any = max(semua tipe)
        Lag semua covariate (L_*)
                   |
          +--------+--------+
          |                 |
          v                 v
  podes_panel_          podes_panel_
  unbalanced.dta        harmonized.dta
                              |
                    [STAGE 2 ROBUSTNESS]
                    b2005, b2008, b2011
                              |
                    podes_panel_b[year]_
                    harmonized/unbalanced.dta
```

---

## 5. Do-File Downstream yang Menggunakan Output Ini

| Do-file | Input dari sini |
|---------|-----------------|
| `04_mmi_merge.do` | `podes_panel_harmonized.dta` + crosswalk DTAs |
| `05_susenas_merge.do` | `podes_panel_harmonized.dta` |
| `06_analysis_main.do` | `podes_panel_harmonized.dta` (via `conflict`, `L_*`) |
| `07_analysis_staggered.do` | `podes_panel_harmonized.dta` |
| `08_robustness.do` | `podes_panel_harmonized.dta` + `podes_panel_b[year]_harmonized.dta` |
| `09_mechanisms.do` | `podes_panel_harmonized.dta` |

---

*Generated: 2026-03-27 | Paper 1 — "Crack Beneath and Between"*
