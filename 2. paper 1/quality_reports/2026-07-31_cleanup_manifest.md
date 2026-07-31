# Manifest penghapusan file sementara

Tanggal: 2026-07-31

Tier ORPHAN = tidak dirujuk oleh SATU PUN skrip, baik di `1. dofiles/`
(termasuk `_archive/`), `replication_package/`, maupun
`replication-template-master/`. `3. temp/` dan `4. cleandata/` keduanya
gitignored, jadi penghapusan tidak bisa dibatalkan lewat git; setiap file
di bawah hanya bisa kembali dengan menjalankan ulang pipeline dari mentah.

## 3. temp  (19 file, 313 MB)

| MB | file | mtime |
|---|---|---|
| 144.0 | `podes_mmi_native_b2005_OLDpeta.dta.bak` | 2026-07-02 |
| 92.8 | `_VERIF_panel.dta` | 2026-07-27 |
| 33.1 | `mmi_annual_raster_native_b2005.csv.OLDpeta.bak` | 2026-07-02 |
| 23.7 | `chain_crosswalk_to_2003_STALE_20260427.csv.bak` | 2026-07-02 |
| 18.0 | `_mmi_monthly_temp.dta` | 2026-05-08 |
| 0.8 | `analysis_village_ids_b2003.csv` | 2026-07-22 |
| 0.2 | `kab_welfare_thr25.dta` | 2026-07-08 |
| 0.2 | `kab_welfare_thr0.dta` | 2026-07-08 |
| 0.0 | `bazzi_polar_2010.csv` | 2026-07-08 |
| 0.0 | `bazzi_polar_2000.csv` | 2026-07-08 |
| 0.0 | `csdid_agg_nb2005.dta` | 2026-07-03 |
| 0.0 | `pchet_0.dta` | 2026-07-30 |
| 0.0 | `pchet_1.dta` | 2026-07-30 |
| 0.0 | `_panelvars.txt` | 2026-07-28 |
| 0.0 | `volcano_coords_magma.csv` | 2026-07-04 |
| 0.0 | `cs_es_sigma_warga_nb2005.csv` | 2026-07-25 |
| 0.0 | `cs_es_sigma_any_nb2005.csv` | 2026-07-25 |
| 0.0 | `cs_es_beta_any_nb2005.csv` | 2026-07-25 |
| 0.0 | `cs_es_beta_warga_nb2005.csv` | 2026-07-25 |

## 4. cleandata  (5 file, 247 MB)

| MB | file | mtime |
|---|---|---|
| 94.8 | `podes_panel_b2005_unbalanced.dta` | 2026-07-27 |
| 81.7 | `podes_panel_b2008_unbalanced.dta` | 2026-07-27 |
| 68.2 | `podes_panel_b2011_unbalanced.dta` | 2026-07-27 |
| 1.1 | `district_crosswalk_extended2025.dta` | 2026-03-01 |
| 1.1 | `district_crosswalk.dta` | 2026-03-01 |

## Cara memulihkan

Tidak ada yang memproduksi file-file ini lagi. Yang berawalan `_VERIF`,
`pchet`, `cs_es_*` adalah keluaran sekali-jalan dari do-file yang kini
pensiun; yang berakhiran `.OLDpeta.bak` / `STALE` adalah vintage batas
desa lama yang sudah digantikan `peta_desa_2005.gpkg` vintage 2 Juli 2026.

---

## Tier ARCHIVE-ONLY dihapus 2026-07-31

File-file ini hanya dirujuk do-file yang sudah dipensiunkan ke
`1. dofiles/_archive/` pada konsolidasi 2026-07-30 (vintage b2003 dan
kerabatnya). **255 do-file pensiun itu sendiri terlacak di git**, jadi
keluarannya bisa dibuat ulang dengan menjalankan skrip yang bersangkutan.
Penghapusan ini reversibel lewat komputasi ulang, bukan kehilangan permanen.

Total: 24 file, 1495 MB

| MB | folder | file |
|---|---|---|
| 286.0 | `3. temp` | `map_all_villages_with_flags.gpkg` |
| 268.3 | `3. temp` | `spatial_placebo_assignments_b2000.csv` |
| 268.2 | `3. temp` | `map_baseline_2005.gpkg` |
| 263.4 | `3. temp` | `map_baseline_2003.gpkg` |
| 184.2 | `3. temp` | `mmi_event_altconstructions.csv` |
| 11.8 | `3. temp` | `map2011_xwalk_to_2003.dta` |
| 10.0 | `3. temp` | `placebo_admin_nb2005.csv` |
| 7.8 | `3. temp` | `_VERIF_cs_panel.dta` |
| 3.5 | `3. temp` | `village_centroids_2008.csv` |
| 2.1 | `3. temp` | `village_area_2003.csv` |
| 1.2 | `3. temp` | `analysis_village_ids_nb2005.csv` |
| 145.5 | `4. cleandata` | `panel_with_map2011.dta` |
| 42.2 | `4. cleandata` | `mmi_panel_raw.csv` |
| <1 | (campur) | +11 file kecil |
