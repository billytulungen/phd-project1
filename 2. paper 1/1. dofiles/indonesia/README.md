# Rantai data desa Indonesia (G1)

Pindahan rantai data proyek 12 (`15. gempa konflik (gabungan)/12. paper 1 baru`, versi crosswalk CW2 "induk2005") ke Paper 1. Skrip disalin dengan nama asli. Yang diubah hanya path, dan tiap skrip mencatat asalnya di baris pertama. Hasil perbandingan dengan arsip ada di `quality_reports/qa/g1_indonesia_replikasi.md`. Catatan kerja ada di `quality_reports/session_logs/2026-11-07_G1_indonesia.md`.

Rantai berhenti di 04d. Tidak ada langkah yang memasangkan luaran konflik PODES dengan paparan gempa. Panel luaran PODES (`podes_*`) dan berkas paparan (`mmi_*`, `episode`, `satuan_episode`, `satuan_gelombang_paparan`) tetap terpisah.

## Menjalankan

```bash
bash "1. dofiles/indonesia/00_jalankan_indonesia.sh"            # seluruh rantai
bash "1. dofiles/indonesia/00_jalankan_indonesia.sh" 02c_bersih_podes_tambahan   # lanjut dari satu langkah
```

Python `~/gis-env/bin/python3 -I` (3.11; geopandas 1.1.3, rasterio 1.4.4, shapely 2.1.2, pandas 3.0.2, dbfread, rapidfuzz) dijalankan dari `/private/tmp`. Langkah 01f0 memakai `pdftotext -layout` (poppler). Log per langkah ada di `2. log/<langkah>.{stdout,stderr}` dan log skripnya sendiri di `2. log/`. Ringkasan waktu ada di `2. log/00_jalankan_indonesia.log`.

## Urutan, masukan, keluaran

| Langkah | Skrip | Masukan utama | Keluaran |
|---|---|---|---|
| 01a | `01_crosswalk/01a_graf_garis_keturunan.py` | `00. input/Crosswalks` (riwayat kode desa BPS 1998–2021) | `3. temp/cw/nodes, edges` |
| 01b | `01b_kunci_podes_vintage.py` | `00. input/PODES` (berkas desa 2000–2024, MFD) | `4. cleandata/podes_keys`, `3. temp/cw/wave_vintage_match.csv` |
| 01f0 | (di runner) | PDF lampiran B Kepmendagri 050-145/2022 di `00. input/wilayah_ref` | `3. temp/wref/*.txt` |
| 01c → 01f → 01c → 01f | `01c_satuan_stabil.py`, `01f_uji_induk_kemendagri.py` (saling membaca; urutan ini mereproduksi arsip) | 01a, 01b, `Crosswalks/village_crosswalk_2020_2024`, `Kode Relasi BPS Kemendagri` | `4. cleandata/crosswalk_unit, units`, `3. temp/cw/node_unit`, `3. temp/wref/induk_kemendagri_2022` |
| 01d, 01e | QA saja | 01c, crosswalk a3 lama (arsip) | `quality_reports/qa/01d_*, 01e_*` |
| 02a | `02_podes/02a_bersih_podes.py` (+ `podes2011_nagari.py`) | `00. input/PODES`, 01b | `4. cleandata/podes_desa_gelombang` |
| 01g | **disalin dari arsip** (lihat di bawah) | | `4. cleandata/crosswalk_unit_2000_2003, podes_satuan_2000_2003` |
| 01h, 01h2 | `01h_isi_celah.py`, `01h2_kemendagri_mutu.py` (+ `01k_sumber.py`, `cw_util.py`) | 01c, 01b, PODES 2005/2008, **crosswalk proyek 13, 14, Cassidy, a3 dari arsip** | `3. temp/cw/crosswalk_unit_isi*, unit_map_isi*` |
| 01i | `01i_dua_versi_induk.py` | 01h2, 01g, Cassidy (arsip) | `4. cleandata/crosswalk_induk2005, crosswalk_induk2003` (.parquet, .dta) |
| 01j | `01j_crosswalk_analisis.py` | 01i, 02a | `4. cleandata/crosswalk_unit_induk2005, units_induk2005, podes_satuan_2000_2003_induk2005` |
| 02c | `02c_bersih_podes_tambahan.py` | `00. input/PODES`, 01b | `4. cleandata/podes_desa_tambahan` |
| 02b | `02b_agregasi_satuan.py` | 02a, 02c, 01j | `4. cleandata/podes_satuan_gelombang` |
| 03a, 03b | `03_peta/03a_peta_satuan.py`, `03b_validasi_bps2014.py` | `00. input/hdx_cod_ab`, `Map Indonesia (village)/Batas Desa BPS 2014`, 01j | `4. cleandata/units_peta.gpkg, units_titik, hdx_desa_satuan` |
| 04b | `04_paparan/04b_mmi_satuan.py` | `00. input/usgs_shakemap` (2.114 ShakeMap ComCat 1990–2024), 03a | `4. cleandata/mmi_satuan_gempa, mmi_gempa_ringkas` |
| 04d | `04d_episode_waktu.py` | 04b, 03a | `4. cleandata/episode, satuan_episode, satuan_gelombang_paparan, jadwal_pencacahan.csv` |
| 99 | `99_banding_arsip.py` (baru) | keluaran di atas dan arsip | `quality_reports/qa/g1_indonesia_banding.csv` |

## Dua masukan yang belum dibangun dari data mentah

1. **Suara crosswalk lain di 01h, 01h2, 01i.** Skrip membaca berkas proyek 14 (`panel_units`, `lineage_members_v1`, `relasi`, `kepmendagri2025_desa`, `village_locations`), Cassidy repro (`cassidy_links_ids.dta`, `podes{w}_village.dta`), proyek 13 (`lineage.parquet`), dan a3 (`crosswalk_trace2005_a3.csv`, `chain_crosswalk_to_2005.csv`). Sejak 8 Nov 2026 dibaca dari salinan beku `00. input/hulu_crosswalk_beku` (SHA-256 identik dengan arsip; keputusan 13). Rantai pembuat proyek 13, 14, dan Cassidy bisa dibangun dari `0. dataset`. Rantai a3 butuh drive BILLY.
2. **01g (tautan PODES 2000/2003).** CW2 di arsip memakai keluaran 01g tanggal 28 Okt 2026, dibuat sebelum `podes05_gab` (5 Nov). Jalan ulang 01g pada 5 Nov dua kali kehabisan memori. Runner menyalin kedua berkas 28 Okt dari arsip (2,8 MB dan 0,6 MB). Skrip 01g ikut dipindah tetapi tidak dijalankan.

## Waktu jalan dan memori (Mac 8 GB, 7 Nov 2026)

Lihat `2. log/00_jalankan_indonesia.log` dan tabel waktu di `quality_reports/qa/g1_indonesia_replikasi.md`. Rantai penuh ±45–55 mnt. 01a ±6,5 mnt (puncak 3,8 GB). 01c memakai ±13 GB memori di tahap fallback nama, sehingga tiap lintasan butuh 7–13 mnt karena swap, ditambah beberapa menit untuk keluar sesudah semua keluaran tertulis. Tutup aplikasi lain sebelum menjalankan 01c. 04b ±5,5 mnt.

## Hasil replikasi

34 dari 35 berkas identik sel demi sel dengan arsip, termasuk seluruh keluaran hilir. `crosswalk_induk2003` (tidak dipakai hilir) punya partisi sama tetapi label T berbeda, karena urutan iterasi set di 01i bergantung pada PYTHONHASHSEED.
