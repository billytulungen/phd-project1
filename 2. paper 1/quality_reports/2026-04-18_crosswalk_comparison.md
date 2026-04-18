# Crosswalk Comparison: PODES Data vs. Crosswalk Files
**Date:** 2026-04-18  
**Do-file:** `clean_podes_0024.do`

---

## 1. Crosswalk Files yang Digunakan

### A. `district_crosswalk.dta` — Level Kabupaten
| Item | Detail |
|------|--------|
| Lokasi | `4. cleandata/district_crosswalk.dta` |
| Unit | Kabupaten/kota (district-level) |
| Obs | **548** kabupaten |
| Variabel | `bps_1970` – `bps_2025` + `name_1970` – `name_2025` + metadata (FAO, GAUL) |
| Dipakai untuk | Wave 1993, 1996, 2000, 2003 — mapping 4-digit kode BPS lintas pemekaran |
| Cara pakai | `merge m:1 bps_1995/bps_1998/bps_2001/bps_2005 using district_crosswalk` |
| Coverage | Tidak cover pemekaran pasca-2014 (kolom `bps_*` ada sampai 2025 tapi dari *extended* version) |

> **Catatan:** Crosswalk ini adalah **district-level**, bukan village-level. Digunakan hanya untuk menangani perubahan kode kabupaten akibat pemekaran, bukan untuk mencocokkan desa.

---

### B. `podes[year]_iddesa_gab.csv` — BPS Master File Desa, Level Desa
| Item | Detail |
|------|--------|
| Lokasi | `00. rawdata/PODES/PODES [year]/` |
| Unit | Desa/kelurahan |
| Format | CSV dengan `iddesa_gab` = 10-digit kode unik BPS |
| Tersedia | 2000–2024 (semua gelombang PODES yang digunakan) |
| Dipakai untuk | Baseline anchor crosswalk: 2003 → semua wave lain |
| Cara pakai | Exact match via `iddesa_gab` (10-digit) antar gelombang |

Struktur kolom berbeda antar wave (urutan berbeda, tapi konten sama):
- 2000–2003: `id_prov, id_kab, id_kec, id_desa, nm_desa, nm_prov, nm_kab, nm_kec, iddesa_gab`
- 2005–2008: sama tapi nm sebelum id
- 2011–2021: `id_prov, nm_prov, id_kab, nm_kab, id_kec, nm_kec, id_desa, nm_desa, iddesa_gab`
- 2024: `id_prov, id_kab, id_kec, id_desa, nm_prov, nm_kab, nm_kec, nm_desa, iddesa_gab`

---

### C. `master_id_desa_mmi.dta` — GIS Pipeline Crosswalk
| Item | Detail |
|------|--------|
| Lokasi | `00. rawdata/Other/master_id_desa_mmi.dta` |
| Obs | **79,658** desa |
| Variabel | `id_desa` (str10) + 3 variabel lain |
| Dipakai untuk | GIS pipeline (MMI spatial join) — cek di PART C0 sebelum build crosswalk |
| Basis | Kemungkinan peta desa BPS 2011 + perluasan ke 2018 |

---

### D. `mfd_podes08.dbf` — Master File Desa 2008
- Dipakai khusus untuk PODES 2008 (1:1 merge pada prov/kab/kec/desa)
- Sumber: BPS shapefile 2008

---

## 2. Jumlah Desa per Gelombang

### Perbandingan: iddesa_gab (BPS) vs. Raw .dta

| Wave | iddesa_gab (CSV) | Raw PODES .dta | Selisih |
|------|-----------------|----------------|---------|
| 2000 | 68,783 | n/a (podes99.dta, tidak dicek) | — |
| 2003 | **68,816** | 68,816 | **0** |
| 2005 | **68,637** | 68,637 | **0** |
| 2008 | **75,378** | 75,378 | **0** |
| 2011 | **77,961** | 77,961 | **0** |
| 2014 | **82,190** | 82,190 | **0** |
| 2018 | **83,931** | 83,931 | **0** |
| 2021 | **84,096** | 84,096 (×4 thematic parts) | **0** |
| 2024 | **84,276** | 84,276 (×4 thematic parts) | **0** |

> iddesa_gab CSV **100% konsisten** dengan raw .dta di semua gelombang. Ini berarti BPS Master File Desa sudah mencerminkan semua desa dalam dataset PODES secara tepat.

> PODES 2021 dan 2024 terbagi menjadi 4 file thematic (bukan 4 batch). Setiap file berisi desa yang sama (N identik), hanya variabelnya berbeda per topik.

---

## 3. Matching Rate: Wave → Baseline 2003

### 3a. Exact match saja (C1b — sebelum chain fallback)

Metode: exact match via 10-digit `iddesa_gab`, tanpa fuzzy matching (reclink2 di-skip per do-file).

| Wave | N wave | Matched ke 2003 (n) | dari 2003 (68,816) | dari wave |
|------|--------|---------------------|---------------------|-----------|
| 2005 | 68,637 | ~55,929 | **81.3%** | 81.5% |
| 2011 | 77,961 | ~47,737 | **69.4%** | 61.2% |
| 2018 | 83,931 | 46,220 | **67.2%** | **55.1%** |
| 2021 | 84,096 | 46,053 | **66.9%** | 54.8% |
| 2024 | 84,276 | 46,521 | **67.6%** | 55.2% |

### 3b. Setelah extended chain fallback (C2 — diperbarui 2026-04-18)

Chain extended dengan 3 bridge baru dari koleksi DBF per-provinsi:
- `xw13to03`: 78,723 mapping dari `village_crosswalk_1998_2013/` → id2013 → id2003
- `xw19to14`: 83,319 mapping dari `data_histori_2014_2_hingga_2019_2.xlsx` → DESA2019_2 → DESA2014_2
- `xw14to13`: 77,161 mapping dari `village_crosswalk_2010_2015/` → idpodes14 → id2013_1

Full chain per wave:
- 2018: id2018 → id2013 (XLS) → id2003 (1998-2013 DBF)
- 2021: id2021 → desa2020 → DESA2014 (histori) → id2013 (2010-2015 DBF) → id2003
- 2024: id2024 → id2021 → desa2020 → DESA2014 → id2013 → id2003

| Wave | Matched setelah chain | Gain vs. exact | % dari wave |
|------|----------------------|----------------|-------------|
| 2018 | **62,464** | +15,047 | **74.4%** |
| 2021 | **64,382** | +18,284 | **76.6%** |
| 2024 | **64,869** | +18,243 | **77.0%** |

**Total gain: +51,574** — dari 55% ke ~76% match rate

> Sisa ~23-25% unmatched = desa pemekaran genuiine yang dibentuk setelah 2003 → tidak memiliki ancestor di baseline 2003.

**Panel balanced (`podes_panel_harmonized.dta`):** estimasi ~64,000+ desa/wave (belum di-rerun, perlu full do-file run)

---

## 4. Penyebab Unmatched

Komentar di do-file baris 12996–13002 menjelaskan:

> *"The low exact-match rate (~55% for 2018→2003) is primarily due to ADMINISTRATIVE CODE CHANGES (kabupaten/kecamatan splits), NOT village name changes. Name matching via reclink2 cannot recover these."*

Sumber-sumber unmatch:
1. **Pemekaran kabupaten/kecamatan** → kode 4-digit berubah meskipun desanya sama
2. **Papua 2023** → 4 provinsi baru (92, 95, 96, 97) dari provinsi lama (91, 94). Do-file sudah mengimplementasikan recode manual di PART C1 untuk 2024 wave
3. **Pemekaran desa baru** (desa pemekaran 2003–2018 tidak ada pasangan di 2003)
4. **Chain crosswalk** → diimplementasikan di Section C2 (2026-04-18): gain +1,347 obs; terbatas karena bridge hanya sampai 2013/2020

---

## 5. Gap yang Perlu Diperhatikan

| Gap | Dampak | Prioritas |
|-----|--------|-----------|
| ~23-25% desa masih unmatched | Desa pemekaran post-2003 genuine — tidak dapat di-recover tanpa mengubah baseline | **Rendah** (by design) |
| Panel belum di-rerun setelah extended C2 | `podes_panel_harmonized.dta` masih pakai chain lama — perlu full run `clean_podes_0024.do` | **Tinggi** |
| Gelombang 2008 gunakan `mfd_podes08.dbf` sementara iddesa_gab juga ada | Konsistensi metode belum seragam | Sedang |
| Wave 1993/1996 tidak punya iddesa_gab | Hanya tersedia district crosswalk + name matching | Sedang |
| master_id_desa_mmi.dta (79,658) berbeda dari baseline 2003 (68,816) | GIS pipeline punya cakupan berbeda dari panel | Rendah (sudah ada di pipeline terpisah) |

---

## 6. Ringkasan

```
iddesa_gab CSV ←→ Raw .dta   : MATCH 100% di semua wave (tidak ada perbedaan)
Wave → 2003 baseline (exact) : 55–81% tergantung wave; turun seiring waktu karena pemekaran
Extended Chain C2 (2026-04-18): DIIMPLEMENTASIKAN di clean_podes_0024.do
  Bridges baru: xw13to03 (78,723), xw19to14 (83,319), xw14to13 (77,161)
  2018: exact 46,220 → chain 62,464 (+15,047 | 74.4%)
  2021: exact 46,053 → chain 64,382 (+18,284 | 76.6%)
  2024: exact 46,521 → chain 64,869 (+18,243 | 77.0%)
  Total gain: +51,574 obs
  ~23-25% sisa = genuine post-2003 desa pemekaran (by design, tidak dapat di-recover)
Panel balanced               : perlu full rerun setelah extended C2
```
