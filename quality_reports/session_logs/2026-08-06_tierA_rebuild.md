# Session Log: Rebuild Tier-A Paper 1 (raw → clean data)
Date: 2026-08-06
Plan: `/Users/billytulungen/.claude/plans/eager-snuggling-starfish.md`

## Goal

Bangun ulang clean data Paper 1 dari raw data lewat Tier-A (`A.1`–`A.11` di
`00_master_paper1_nb2005.do`), verifikasi silang dengan R dan Python, dan bandingkan
hasilnya dengan clean data yang dipakai paper sekarang.

## Approach

Arsipkan output Tier-A lama via `mv` ke `_baseline_20260806/`, jalankan Tier-A ke
lokasi kanonik, lalu diff baru-vs-lama. Eksekusi didelegasikan ke subagent Fable 5
atas permintaan user; verifikasi log dan pelaporan angka tetap di tangan sesi utama.

### Alternatif yang ditolak

- **Edit path di 11 do-file agar menulis ke folder paralel.** Setiap do-file
  meng-hardcode `cd` absolut dan `save "4. cleandata/..."` literal. Sebelas suntingan
  pada master replikasi kanonik membawa risiko bug lebih besar daripada masalah yang
  dipecahkan. Arsip-lalu-jalankan memberi jaminan rollback yang sama dengan nol
  perubahan kode.
- **Timpa langsung tanpa arsip.** Ditolak user; juga akan menghapus satu-satunya
  pembanding untuk menilai apakah rebuild benar.
- **Reuse CSV raster Agustus, lewati leg GIS.** Ditolak user — leg raster→desa tidak
  akan benar-benar direproduksi dari raw.

## Key assumptions

- Panel referensi saat ini: 435.981 baris, 62.283 desa, `in_sample` = 299.201
  (sumber: `2. paper 1/CLAUDE.md` §8, run 2026-07-27). Ini yang akan dibandingkan.
- Raw data lengkap dan tidak berubah: PODES 2005–2024, 2.102 raster ShakeMap
  (17 GB), shapefile batas desa BPS 2011/2014, raster KRB per provinsi.

## Decisions Log

- [start] Scope ditetapkan lewat AskUserQuestion: Paper 1 Tier-A penuh; install paket
  GIS ke `gis-env` (Py 3.11); output ke folder paralel + diff; eksekusi oleh Fable 5.
- [start] Ditemukan sebelum eksekusi: **`geopandas`, `rasterio`, `rasterstats`,
  `affine` tidak ada di mesin ini sama sekali** (dicek `venv`, `gis-env`, conda, QGIS,
  plus `find` seluruh home dir). A.5a dan A.6a akan gagal di baris impor tanpa install.
- [start] Ditemukan: **do-file Tier-A punya skip-guard** (`02`, `03`, `04b`, `05c`,
  `06c`, `07b`). Selama output lama ada di tempatnya, Tier-A melewati semua langkah
  dan tampak "sukses" tanpa membangun apa pun. Mengarsipkan output lama jadi syarat
  teknis rebuild, bukan sekadar pengaman.
- [start] Ditemukan: **R tidak punya `fixest`/`lfe`/`plm`**. Verifikasi struktur panel
  bisa jalan dengan `haven` + `data.table`; cek regresi FE perlu install terpisah.
- [start] Disk hanya **15 GB bebas dari 228 GB (93% terpakai)**. Arsip pakai `mv`
  (nol byte tambahan), tapi output baru menambah ±5 GB. Perlu cek `df` sebelum tiap
  langkah berat.
- [start] Git bersih sebelum mulai: hanya `auto_commit.log` (M) dan submodule
  `my-academic-tools` (m). Branch `main`.
- [start] Dicurigai bug path KRB: `06c` menulis ke `3. temp/krb_flag_native_b2005.csv`
  tapi `07b:30` mensyaratkan `4. cleandata/krb_flag_native_b2005.csv`. Diserahkan ke
  agen peta dependensi untuk diputuskan dengan bukti nomor baris.

### KOREKSI — "blocker GIS" itu keliru, Tahap 1 tidak pernah dibutuhkan

- [Tahap 1] `gis-env` **sudah punya stack GIS lengkap sejak awal**: geopandas 1.1.3,
  rasterio 1.4.4, rasterstats 0.20.0, fiona 1.10.1, pyproj 3.7.2, affine 2.4.0,
  GDAL 3.10.3. Tidak ada yang kurang.
- [Tahap 1] Dua artefak independen menyesatkan ke arah yang sama, dan keduanya perlu
  diingat karena akan terulang:
  1. **`gis-env/bin/` tidak punya binary `pip`, hanya `pip3`.** Jadi `pip` di dalam
     env yang sudah aktif tetap jatuh ke `PhD Project/venv/bin/pip`. Akibatnya
     `pip list` melaporkan isi `venv`, bukan `gis-env`, meski `python3 -V` benar
     mencetak 3.11.15. **Selalu pakai `python3 -m pip`, jangan `pip`.**
  2. **Glob zsh yang tidak match membatalkan seluruh perintah.** `find /Users/... 
     /Applications/QGIS*.app -name geopandas` tidak pernah jalan karena pola QGIS
     tidak match dan zsh menggagalkan baris itu (`no matches found`); hasilnya kosong
     dan terbaca seolah geopandas tidak ada di mana pun.
- [Tahap 1] Akibat kekeliruan itu, 9 paket sempat terpasang ke `PhD Project/venv`
  (Python 3.14). Sudah di-uninstall; `venv` kembali ke keadaan semula (terverifikasi
  0 dari 9 paket tersisa).
- [Tahap 1] **`gis-env` sengaja TIDAK diubah.** Versi rasterio 1.4.4 / rasterstats
  0.20.0 adalah versi yang dipakai saat pipeline dijalankan 1 Agustus. Meng-upgrade
  bisa menggeser hasil zonal statistics dan mencemari perbandingan baru-vs-baseline.
  Freeze tercatat di `2. paper 1/quality_reports/2026-08-06_gis_env_freeze.txt`.
- [Tahap 1] Smoke test pada data asli lolos: 2.102 `mmi_mean.flt` ditemukan;
  `peta_desa_2005.gpkg` terbaca (EPSG:4326, kunci `id_parent_2005`); `zonal_stats`
  jalan pada 50 poligon. Raster ShakeMap tidak membawa CRS (`crs=None`) — perilaku
  normal grid `.flt`, ditangani skrip pipeline.

### Benchmark A.5a (zonal statistics) — angka terukur, bukan taksiran

- [Tahap 3 prep] Inventaris raster: **2.102 `mmi_mean.flt`**, hanya **0,9 GB**
  (folder 17 GB itu didominasi isi lain). Ukuran raster median 47.957 piksel,
  rata-rata 102.046, maks 410.877. Event per tahun 2004–2024 berkisar 35–140.
- [Tahap 3 prep] `peta_desa_2005.gpkg` memuat **72.744 poligon**, load penuh 3,8 detik.
- [Tahap 3 prep] Benchmark 12 event acak (seed 42), memakai prefilter spatial index
  lalu `zonal_stats`: rata-rata **4,12 detik/event**, 2.830 poligon/event.
  Sebarannya sangat lebar, 0,00 detik (nol poligon ber-irisan) sampai 18,19 detik
  (11.683 poligon).
- [Tahap 3 prep] **Ekstrapolasi A.5a: ±145 menit (2,4 jam).** Jadi bukan risiko
  "belasan jam" seperti dikhawatirkan di rencana. Perkiraan Tier-A utuh ±5 jam.

### Tahap 0 — peta dependensi: pipeline TIDAK bisa jalan dari nol

Agen Fable 5 memetakan A.1–A.11 + panggilan bersarang. Klaim kritisnya saya
verifikasi ulang sendiri (semua terbukti):

- **`4. cleandata/district_crosswalk.dta` HILANG dari disk**, padahal dibaca A.1
  tanpa guard di baris 6521, 8013, 9722 (ketiganya kode hidup, di dalam
  `preserve...restore`). Rebuild from-raw akan mati di 6521 dengan r(601).
  **Dipulihkan** dengan menjalankan `_archive/helpers_unused/clean_raw/
  clean_district_crosswalk.do` dari Excel mentah. Log bersih, 548 obs, dan
  bps_1998–bps_2005 + year_est **cocok persis** dengan
  `district_crosswalk_complete_2025.dta` (bps_1998=4457,533; bps_2005=4581,139;
  year_est=1976,776). Builder ini tidak ada di master mana pun — celah replikasi.
- **Dependensi melingkar di A.1.** Baris 17434 membaca
  `3. temp/chain_crosswalk_to_2003.csv` yang produsernya baru dipanggil di A.2
  (setelahnya); baris 13415 membaca `3. temp/crosswalk_all_waves_to_2003.dta`
  yang A.1 sendiri baru tulis di baris 17517. Jadi urutan master salah relatif
  terhadap dependensi data, dan A.1 diam-diam memakai hasil run sebelumnya.
  Analisis blok komentar sendiri: 9.723 dari 18.790 baris mati, tapi keempat
  baris ini hidup.
  **Ditangani** dengan langkah baru **A.0** = `auxiliary/build_chain_crosswalk.do`
  dijalankan sebelum A.1, sehingga chain crosswalk benar-benar dari DBF mentah.
  `crosswalk_all_waves_to_2003.dta` tetap diseed (tidak bisa diputus tanpa
  mengedit clean_podes_0024.do).
- **Bug path KRB terkonfirmasi dan ditambal.** `04b_krb_spatial_join_native.py:207`
  menulis ke `4. cleandata/`, tapi `06c` baris 21 dan 28 menjaga/mengkonfirmasi
  `3. temp/`. Guard tidak pernah cocok → Python KRB jalan ulang tiap pass lalu
  r(601), menandai A.6b FAILED palsu. Hilir aman (07b:30 dan 12b:32 memang baca
  path `4. cleandata`). Kedua baris diperbaiki, disertai komentar alasan.
- **Enam mata rantai lain tidak punya produser hidup** dan diseed, bukan dibangun
  ulang: `crosswalk_all_waves_to_2003.dta`, `manual_corrections_to_2003.csv`
  (dibaca dalam `cap{}` → hilang = crosswalk diam-diam kehilangan ±9.981 desa,
  tanpa error), `peta_desa_2003.gpkg`, `peta_desa_2005_OLD_2011shp.gpkg.bak`
  (tanpa produser sama sekali), `chain_crosswalk_to_2005.csv` (produsernya orphan),
  `podes_mmi_b2005.dta`. Semua dicatat di header master Tier-A.

### Tahap 2 — arsip baseline

- 22 file dipindah (10 di `4. cleandata`, 12 di `3. temp`, ±1,8 GB), sha256 dan
  ukuran tercatat di `2. paper 1/quality_reports/2026-08-06_baseline_manifest.csv`
  SEBELUM apa pun bergerak. Skrip menolak jalan kalau salah satu dari 15 file
  input wajib tidak ada.
- Keempat skip-guard terverifikasi kosong sesudahnya → Tier-A benar-benar
  membangun ulang, bukan melewati.
- Disk turun ke 13 GB bebas.

### Tahap 3 — eksekusi

- [10:07] Percobaan pertama gagal seketika: `stata-mp -b do "path dengan spasi"`
  — bash melepas kutip, Stata memecah di spasi (`file 1 not found`, r(601)).
  Kutip harus diteruskan literal: `-b do '"...path..."'`.
- [10:07] Dijalankan sebagai batch background, bukan satu panggilan MCP panjang.
  Alasan: [[project_stata_mcp_session_scoped]] — MCP terikat sesi dan run master
  multi-jam pernah mati karenanya. Verifikasi log tetap lewat MCP `read_log`.
- [10:09] **A.0 OK dalam 2 menit.** Hasilnya `chain_crosswalk_to_2003.csv`
  **byte-identical** dengan baseline: sha256 `d935a1ca5d7142eb…`, 621.925 baris,
  23.680.433 byte. Leg crosswalk tereproduksi sempurna dari DBF mentah.
- [10:09] A.1 (`clean_podes_0024.do`, ±45 mnt) mulai.

### TEMUAN BESAR — rebuild tidak mereproduksi baseline; 14,30% desa ter-permutasi

- [12:07] A.1 OK setelah 1 jam 58 menit (perkiraan komentar do-file ~45 mnt meleset
  jauh). A.2 OK 3 detik; A.3 instan (guard menemukan panel yang baru dibuat A.1 —
  perilaku benar). A.4 OK 12:09. A.5a jalan.
- [12:15] **`podes_panel_b2005_harmonized.dta`: N identik, isi berbeda.**
  439.621 baris, 62.803 desa, 62.803 per gelombang di ketujuh gelombang — persis
  sama dengan baseline. Vektor `village_code` dan `year_podes` identik setelah sort,
  kunci unik di kedua sisi, himpunan desa sama. Jadi perbandingan sejajar dan
  perbedaannya nyata.
- [12:15] **46 dari 50 variabel berbeda nilainya.** Terbesar: `desa` (82.030 baris),
  `desa_id` (81.263), **`id_parent_2003` (62.860 = 8.980 desa × 7 gelombang)**,
  `dist_district_cap` (54.647), `n_schl_prm` (43.755), `pop` (26.925),
  `conflict_intergroup` (2.075). Tidak ada perubahan storage type.
- [12:15] **Ini PERMUTASI, bukan perubahan level.** `conflict_intergroup`: 1.038
  baris 0→1 dan 1.037 baris 1→0; total `conflict==1` 11.130 vs 11.129 (selisih +1).
  Mean `pop` 3.494,9 vs 3.494,8. **100% baris yang outcome-nya berubah (2.074/2.075)
  milik desa yang `id_parent_2003`-nya bergeser**; untuk `pop` 99,9%. Nilai yang
  sama menempel ke desa yang berbeda.
- [12:15] Skala: **8.980 dari 62.803 desa = 14,30%**. Provinsi terdampak (kode
  `id_parent_2003` lama): 16 (2.374), 18 (2.122), 32 (1.337), 15 (1.173), 17 (1.061),
  14 (329), 19 (310), 31 (266). Bukan West Sumatra, jadi bukan efek perbaikan nagari.
- [12:15] Pola pergeserannya berbentuk indeks, bukan koreksi acak: desa 12071 →
  `1409040001` (baru) vs `1409030015` (lama); desa 12072 → `1409040002` vs
  `1409040001`, yaitu nilai yang di run baru jatuh ke 12071.
- [12:20] **Hipotesis tiebreaker diuji dan sebagian besar GUGUR.** `clean_podes_0024.do`
  memang punya 10+ pola `bys X: keep if _n == 1` (baris 2333, 4427, 5591, 5779, 6523,
  8015, 9723, 13228, 13238, 13247) yang hasilnya bergantung urutan baris. Dan
  `district_crosswalk.dta` punya tie: 103 nilai `bps_2001`, 58 nilai `bps_2005`.
  TAPI setelah diuji isi tie-nya: pada baris 8015 **nol** grup seri yang isinya beda;
  pada baris 6523 hanya **satu** grup, `bps_2001 = 9400` (Papua, `bps_1999` 9100 vs
  9300). Satu grup Papua tidak bisa menjelaskan 8.980 desa di Sumatra dan Jawa.
  **Penyebab 8.980 desa itu BELUM TERVERIFIKASI.** Tersangka utama tetap dependensi
  melingkar: `crosswalk_all_waves_to_2003.dta` diseed dari run sebelumnya lalu ditulis
  ulang di 17517, jadi ia satu-satunya input yang berbeda secara konstruksi antar run.
- [12:22] **Merambat ke rantai kanonik.** Dugaan awal saya bahwa kerusakan terbatas
  pada jalur native yang sudah dilabeli stale **SALAH**. `podes_full_preaggregate.dta`
  berukuran sama persis (153.368.328 byte) tetapi **sha256 berbeda**
  (`63b81269…` vs `0c6b7969…`). File itu input A.9 yang membangun panel p2005 kanonik.
  Pelajaran: **ukuran byte identik bukan bukti isi identik** — permutasi tidak
  mengubah ukuran. Semua klaim "byte-identical" harus pakai checksum.
- [12:22] Baseline `podes_panel_b2005_harmonized.dta` ternyata bertanggal **27 Juli
  15:39**, bukan 4 Agustus. Konsisten dengan skip-guard: A.1 belum benar-benar
  dijalankan sejak akhir Juli.

### Leg GIS/MMI tereproduksi SEMPURNA — masalah terkurung di leg PODES/crosswalk

- [12:42] A.5a selesai **33,5 menit**, jauh di bawah ekstrapolasi saya (145 mnt).
  Sebabnya benchmark mengasumsikan 2.102 event diproses; kenyataannya mayoritas
  dilewati karena raster tidak tersedia (mis. 2023: 3.369 event, 80 diproses,
  3.289 dilewati). Pelajaran: laju per-event bukan dasar yang benar untuk
  ekstrapolasi kalau tingkat skip tidak dimodelkan.
- [12:42] **`mmi_annual_raster_native_b2005.csv` BYTE-IDENTICAL** dengan baseline:
  sha256 `9dcd5040f36e6aa1…`, 966.200 baris. Ini MMI desa-tahun, input treatment.
- [12:42] `mmi_skipped_no_raster_b2005.csv` identik (7 event terunduh tanpa raster).
- [12:45] `mmi_event_native_b2005.csv` hash berbeda tapi **isinya identik**: setelah
  `sort`, checksum kedua sisi sama persis (`b53aa35ce581d18e76ac`). Hanya urutan
  baris yang berbeda. 2.068.048 baris di kedua sisi.
- [12:45] **Kesimpulan yang bisa dipegang: variabel treatment sepenuhnya
  reproducible.** Permutasi 14,30% desa berasal dari leg PODES/crosswalk (A.1),
  bukan dari GIS. Ini mempersempit ruang pencarian akar masalah secara drastis.

### Tier-A selesai + verifikasi

- [12:52] **TIER-A RUN COMPLETE. 11/11 langkah OK, 0 gagal, 0 `r(NNN)`.** Total
  2 jam 45 menit. Kesembilan output utama hadir.
- [13:05] **Panel kanonik `podes_mmi_p2005_b2005.dta` tereproduksi.** Seluruh 29
  metrik identik (441.805 baris, 63.115 desa, in_sample 303.457, mean
  conflict_intergroup 0,0250359321420636 sampai desimal terakhir). Perbandingan
  per baris atas 82 kolom: hanya 10 kolom label administratif yang beda, maksimal
  193 dari 441.805 baris (0,04%). **Nol beda di outcome, treatment, kontrol.**
- [13:05] `podes_mmi_native_b2005.dta` kembali dengan N=436.198 — persis yang
  diperingatkan `07b_merge_nb2005.do:20` untuk jalur `04_mmi_merge_native.do`.
  Terdokumentasi, bukan cacat baru; di run penuh B0.0/M1 menimpanya.
- [13:10] **Bug di skrip cross-check GIS saya sendiri.** Saya hard-code
  `nodata=-999`, padahal grid ShakeMap mendeklarasikan `nodata=999.0` (positif).
  Akibatnya piksel nodata ikut dirata-rata sebagai guncangan: satu probe
  mengembalikan mean MMI **667,108** padahal kebenarannya **3,324**. Pipeline tidak
  pernah terpengaruh — `04a_mmi_spatial_join_native.py:180` membaca nilainya dari
  raster. Setelah diperbaiki: maks selisih 663,78 → 2,38; rata-rata 12,02 → 0,0497;
  89 dari 93 pasangan cocok persis.
- [13:10] Kaveat cakupan yang harus dinyatakan: 4 sisa ketidakcocokan adalah poligon
  kecil, dan **tidak satu pun** dari dua metode itu adalah metode pipeline
  (`sample_raster_zonal_stats` ditulis ulang 2026-07-31 dengan supersampling +
  `all_touched=True` + fallback titik). Cross-check ini membandingkan dua
  implementasi sederhana; bukti sesungguhnya untuk leg MMI adalah reproduksi
  byte-identical dari raster mentah.
- [13:12] **Bug kedua di skrip saya:** cabang "REBUILD FILE ABSENT" di skrip R
  menyala setiap kali ADA metrik NA di satu sisi, yang terjadi kalau himpunan kolom
  berubah — jadi file yang hadir dan terbanding penuh dilaporkan sebagai hilang.
  Diperbaiki agar membedakan file hilang dari himpunan kolom berubah.

## Session End

Status: **SELESAI** untuk Tier-A rebuild + verifikasi.
Laporan: `2. paper 1/quality_reports/2026-08-06_tierA_rebuild_REPORT.md`

Yang tercapai:
- Tier-A dijalankan utuh dari raw, 11/11 OK, 2 jam 45 menit
- Panel kanonik terbukti reproducible pada seluruh variabel analisis
- Leg GIS (MMI, KRB, crosswalk) terbukti byte-identical
- 3 cacat pipeline pre-existing dikonfirmasi + 2 di antaranya diperbaiki
- Baseline utuh dan bisa dikembalikan dengan satu `mv`

Pertanyaan terbuka untuk sesi berikutnya:
- Akar penyebab permutasi 8.980 desa (14,30%) di A.1 — tersangka utama dependensi
  melingkar `crosswalk_all_waves_to_2003.dta`. Uji: jalankan A.1 dua kali dari
  keadaan awal identik, hanya file itu yang divariasikan.
- Apakah `id_parent_2003` masih dikonsumsi kode hidup? Kalau tidak, cacat itu laten.
- Regresi perlu dijalankan ulang: semua N di CLAUDE.md §8 dihitung pada panel
  435.981-baris yang sudah tidak ada.

### Pembersihan `3. temp/` pasca-rebuild

- [13:03] Dijalankan lewat `99_cleanup_temp.py` (kurasi), **bukan** hapus per pola —
  sesuai [[project_temp_policy_20260731]]. Dry-run dulu: 29 durable (2.102 MB)
  dilindungi, 52 target (391 MB), 0 orphan, 0 archive-only.
- [13:03] **Jebakan ditemukan di daftar target: `exposure_windowed_nb2005.csv`.**
  Guard Tier-B master (baris 145-153) mensyaratkannya dengan `error 601` yang TIDAK
  di-capture, sedangkan satu-satunya penulisnya adalah `M1_dropin_2005_inputs.do:69`
  = langkah B0.0, yang berjalan SETELAH guard. Menghapusnya membuat run master
  berikutnya mati di guard dan tidak pernah sampai ke langkah yang membuatnya kembali.
  Skrip menandainya "regenerable" karena secara teknis ada penulisnya — benar secara
  teknis, buntu secara operasional. Diamankan sebelum apply, dikembalikan sesudahnya,
  checksum cocok (`4d6342501e4a8056`). **Usul: masukkan ke whitelist DURABLE skrip
  cleanup, atau pindahkan guard master ke setelah B0.0.**
- [13:04] Applied: **52 file, 391 MB**. Terverifikasi utuh sesudahnya: 10 file
  seed/guard tanpa produser, 6 output durable Tier-A, kedua arsip `_baseline_20260806`.
- [13:06] Kandidat yang TERNYATA TIDAK AMAN meski tampak usang: `podes_mmi_b2003.dta`
  (161 MB) dirujuk **8 skrip hidup**, `mechanism_podes_b2003.dta` (278 MB) 1 skrip,
  `podes_mmi_b2005.dta` (142 MB) prasyarat keras A.7. Dibiarkan.
- [13:08] Dihapus atas persetujuan user: kembaran shapefile
  `peta_desa_2003.{shp,dbf,shx,prj,cpg}` = **362 MB**. Diverifikasi lebih dulu bahwa
  `PETA` di ketiga skrip GIS menunjuk `.gpkg` (baris 141/114/43), dan nol skrip hidup
  menyebut `.shp/.dbf/.shx` selain produsernya sendiri. Manifest sha256:
  `quality_reports/2026-08-06_deleted_peta2003_shapefile.csv`. Bisa dibuat ulang
  dengan `auxiliary/build_peta_2003.py`.
- [13:08] Total dibebaskan **753 MB**; `3. temp` 3,1 GB → 2,5 GB. Disk 98% → 97%.
  Arsip baseline 1,7 GB sengaja DIPERTAHANKAN atas keputusan user: itu satu-satunya
  rollback dan satu-satunya pembanding untuk menyelidiki cacat permutasi 14,30%.

### KOREKSI BESAR — "permutasi 14,30%" itu artefak kunci perbandingan saya

Agen Fable 5 dilanjutkan untuk mengejar akar penyebab. Ia menolak tersangka utama saya
dan menawarkan hipotesis tandingan. Saya uji, dan **agen yang benar**.

- [13:40] `village_code` BUKAN identitas. `clean_podes_0024.do:18692-18694`:
  `sort id_parent_2003 year_podes` lalu `gen village_code = sum(first_obs)` — indeks
  posisi berurutan, labelnya sendiri berbunyi "Sequential village ID". Ubah satu parent
  di mana pun dalam urutan itu, dan seluruh village_code sesudahnya bergeser satu.
  **Saya membandingkan dua vintage pada indeks turunan.**
- [13:42] **UJI PENENTU.** Himpunan `id_parent_2003`: 62.803 di kedua sisi,
  **selisih simetris tepat 2** — `1409030015` (Riau) keluar, `3204200021` (Jabar) masuk.
  Satu pertukaran. Itu menjelaskan pita 14→19→31→32 dan kenapa Sumbar (13) nol: ia
  berada SEBELUM titik divergensi, bukan istimewa.
- [13:45] Disejajarkan ulang pada `id_parent_2003 × year_podes` (439.614 sel bersama):

  | Variabel | Saya laporkan | Sebenarnya |
  |---|---|---|
  | `id_parent_2003` | 62.860 baris / 8.980 desa | **2 parent** dari 62.803 |
  | `conflict_intergroup` | 2.075 baris | **1 baris** (parent 1409030010, wave 2008, 0→1) |
  | `pop` | 26.925 baris | **21 baris** |
  | `village_code` | — | 62.853 (14,3%) = artefak indeks |

  Yang tersisa nyata: `desa` 23.599 (5,4%), `desa_id` 23.166, `kec` 2.463 — pemilihan
  desa perwakilan dalam sel pemekaran, tidak stabil. 7 sel hilang + 7 muncul = 1 parent
  × 7 gelombang.
- [13:45] **Akar penyebab (dari agen, terverifikasi di kode):** `sort` Stata tanpa
  `stable` mengacak observasi seri per run, dan `clean_podes_0024.do` tidak punya
  `set sortseed` sama sekali. Dua mekanisme: (a) tie skor reclink2 di 17833/17875/
  17963/17970 `bysort _uid (score): keep if _n==_N` — dua parent berskor sama diputus
  urutan acak; (b) `(firstnm)` di 18259/18604 atas `sort` yang kuncinya tak unik di sel
  pemekaran. (b) menjelaskan 23.599 beda label DAN kenapa `podes_full_preaggregate.dta`
  berukuran sama tapi beda sha.
- [13:45] **Tersangka utama saya GUGUR, dengan bukti jalur:**
  `crosswalk_all_waves_to_2003.dta` dibaca 13415, disimpan 13423, lalu **tidak pernah
  dibaca lagi** sebelum dirakit ulang total di 17493-17517 dari empat tempfile yang
  tidak satu pun turunan darinya. Perannya cuma eksistensi.
- [13:50] **Konsumen hidup ditemukan dan diverifikasi:** `00b_build_analysis_panel_nb2005.do`
  (master B0.0b, baris 172) mengambil kovariat baseline 2002 per `id_parent_2003`,
  menjembatani ke id_parent_2005, jadi kontrol `b0_*` di `analysis_panel_nb2005.dta`.
  Jadi cacat ini menyentuh spesifikasi primer, tapi hanya lewat nilai kontrol baseline
  parent yang benar-benar pindah, diencerkan dua `collapse (mean)`.
- [13:55] Laporan diperbaiki: §4 ditulis ulang dengan blok koreksi eksplisit, ringkasan
  headline diganti, §7 baru soal konsumen hidup, §8 rekomendasi diurut ulang. Temuan
  sesungguhnya bukan "14% desa ter-permutasi" melainkan **cleaner tidak deterministik**:
  tanpa `set sortseed`, dua run dengan input byte-identical tidak akan pernah
  menghasilkan panel b2003 yang byte-identical.

### B0.0 + B0.0b + B1 + B2 — clean data siap, lalu analisis bertahap

- [13:39] B0.0 (M1 drop-in) bersih. `podes_mmi_native_b2005.dta` diperbaiki dari
  jalur stale N=436.198 → **N=441.805, 63.115 desa**. `exposure_windowed_nb2005.csv`
  hasil M1 **byte-identical** dengan yang saya kembalikan manual pasca-cleanup —
  konfirmasi pemulihan itu tepat.
- [13:40] B0.0b bersih. `analysis_panel_nb2005.dta` dibangun ulang: 303.457 baris,
  43.351 unit, 148 kolom — semua metrik identik dengan versi 4 Agustus, termasuk
  kedelapan kontrol `b0_*`. Itu menjawab prioritas 2 laporan: cacat `id_parent_2003`
  berdampak NOL pada nilai kontrol baseline.
- [13:45–13:50] Enam file yang terhapus cleanup dibangun ulang. Whitelist
  `99_cleanup_temp.py` ditambal: ia hanya memuat satu dari dua output A.8, sehingga
  **insiden 2026-08-03 terulang persis**. Commit `de42362`.
- [13:57] **B1.1 bersih.** m0 `D_treat` = −0.0146518 (0.0030485) N=303.457;
  **m0c (primer) = −0.0171719 (0.0031650) N=292.712**; baseline `conflict_any`
  0.0256 → efek −67% laju dasar. `mmi_w1` nol (p=0.740).
- [14:0x] **Uji isolasi: rebuild TIDAK menggeser koefisien.** Konstruksi dan
  perintah identik pada panel 4 Agt (arsip) vs panel rebuild → **identik sampai
  tujuh desimal** di kedua sisi. Pergeseran dari −0.01150 (28 Jul) mendahului
  pekerjaan hari ini: panel 4 Agt sudah `in_sample` 303.457 vs 299.201.
  **Apa yang berubah antara 27 Jul dan 4 Agt masih belum diketahui.** Commit `d14b2e2`.
- [14:44–15:01] **B2 (staggered): 8/9 OK.**

  | Estimator | Spesifikasi | Efek | Uji pra-perlakuan |
  |---|---|---|---|
  | TWFE `D_treat` | kondisional baseline×wave | −0.01717 (0.00317) p<0.001 | — |
  | CS(2021) `conflict_any` | kondisional, 7 `b0_*` level | −0.01224 (0.00411) p=0.003 | `Pre_avg` +0.01538 (0.00411) **p=0.000** |
  | CS(2021) `conflict_warga` (kode menyebut PRIMARY) | kondisional | −0.00411 (0.00324) **p=0.204** | `Pre_avg` +0.01116 (0.00359) **p=0.002** |
  | dCdH absorbing | **tanpa kontrol** | −0.00430 CI[−0.01063,+0.00204] | joint placebo p=0.0561 |

  Magnitudo menyusut monoton seiring estimator makin tahan heterogenitas.

- [14:49] **PARALLEL TRENDS KONDISIONAL DITOLAK** di kedua outcome. Ini kondisi
  stop-and-ask eksplisit di `orchestrator-protocol.md`, dan −25 di `quality-gates.md`.
  Koreksi tafsir saya sendiri: saya sempat menduga csdid berjalan tanpa kontrol —
  SALAH, `$ctrl_base` didefinisikan di `08_analysis_csdid_nb2005.do:42` (7 kovariat
  `b0_*` level). Jadi yang ditolak adalah uji kondisional, yaitu asumsi yang
  `main.tex:788-794` andalkan.
  **Penjelasan paling didukung bukti sudah ada di CLAUDE.md:484-486 sendiri:**
  `$ctrl_base` lama seluruhnya ter-lag dan kosong di gelombang 2, sehingga
  pengondisian menghapus setiap observasi `rel = −2` — "uji pre-trend berkontrol
  lebih lemah dari tampilannya". Perbaikan bad-control 28 Juli mengembalikan
  observasi itu, dan log hari ini menunjukkan `Tm2` justru signifikan (+0.0198
  p=0.017 warga; +0.0333 p=0.001 komposit). Jadi ini kemungkinan besar uji jujur
  pertama pada data lengkap, bukan regresi baru. BELUM TERVERIFIKASI secara
  definitif; memisahkannya butuh csdid dengan kedua set kontrol pada panel sama.
- [14:55] **Bug urutan KETIGA hari ini.** B2.5 gagal r(601): baris 105 membaca
  `stacked_event_specific.dta`, produsernya B2b.1 di master baris 222 — **18 baris
  SETELAH** B2.5 di baris 204. Pola identik dengan dua bug Tier-A. Ketiganya tak
  terlihat selama sisa run sebelumnya masih ada.
- [15:01] Alarm palsu dari saya sendiri: runner B2 melaporkan
  `tab_estimator_comparison_nb2005.tex` MISSING, padahal B2.6d menulis
  `tab_estimator_comparison.tex` tanpa sufiks (baris 420). Saya menebak nama file
  alih-alih membacanya. Diperbaiki.
- [15:04] B2b.1 dijalankan manual, bersih, `stacked_event_specific.dta` terbentuk;
  B2.5 diulang.

### BUG DEKADE SHAKEMAP — satu baris menghapus satu dekade treatment

- [18:0x] Penelusuran berangkat dari pertanyaan penulis: "aneh, gempa kan tidak bisa
  diprediksi" — kalau ada pre-trend, penyebabnya konstruksi data, bukan perilaku.
- [18:0x] **Tersangka 1: komponen outcome hilang.** `conflict_desa` punya NOL
  observasi di gelombang 2005 (tidak ditanyakan PODES 2005). `conflict_any` komposit
  dari warga+desa+suku, jadi 2005 kehilangan komponen senilai ±0,013. Gelombang 2005
  adalah gelombang pertama panel → masuk periode-pra SETIAP kohort, dengan porsi yang
  menurun monoton menurut kohort. **Diuji** dengan membangun `conflict_ws`
  (warga+suku, konsisten semua gelombang): joint Wald 42,61 → 26,68 (χ² turun 37%),
  tapi masih menolak p=0,032. Artefak nyata, tapi bukan penjelasan tunggal.
  Temuan sampingan yang lebih besar: ATT ikut turun −0,0122 (p=0,003) → −0,0044
  (p=0,182), jadi signifikansi headline bergantung pada komponen yang hilang di
  gelombang penjangkar.
- [18:1x] **Tersangka 2, dan inilah bug-nya.** `04a_mmi_spatial_join_native.py:136`
  menghitung folder sebagai `f"{(year//10)*10}an"` → "1990an" untuk gempa 1992.
  `download_shakemap.py:get_decade_folder` menaruh SEMUA tahun sebelum 2010 di
  "2000an". Folder `1990an` tidak pernah ada → `base.exists()` False → event dilewati
  diam-diam sebagai "tidak ada raster". **430 raster ada di disk, nol terpakai.**
  Termasuk Flores 1992 M7,8 (37 km dari Maumere), Biak 1996 M8,1, Palu 1996 M7,9,
  Gorontalo 1990 M7,8.
- [18:1x] Sebelum menemukan bug, saya sempat menyimpulkan perlu MENGUNDUH data.
  Audit ketersediaan ke ComCat (query massal `producttype=shakemap`, bukan per-event)
  menunjukkan USGS punya 424 ShakeMap untuk 1990-an dan proyek punya nol. Ternyata
  bukan soal unduh — datanya sudah ada, salah folder. **Pelajaran: dry-run skrip
  unduh (`653 dari 835 sudah ada`) bertentangan dengan log join (`0 diproses`), dan
  kontradiksi itulah yang menunjuk ke bug. Dua skrip yang sama-sama "berhasil" bisa
  memakai konvensi berbeda.**
- [18:2x] Diperbaiki dengan mencerminkan konvensi downloader + fallback lintas-bucket.
  A.5a dijalankan ulang, 34,8 menit. Event 1990-an diproses: **0 → 359**. Baris
  `mmi_event_native` 2.068.048 → 2.485.684. Event MMI≥VI: **168 → 203** (+35 dari
  1990-an). Estimasi skrining saya sebelumnya menebak 38; aktual 35.
- [19:0x] **Pergeseran kohort, semuanya satu arah.** Desa pernah-terpapar
  14.116 → 15.693 (+1.577). 246 desa pindah kohort, SELURUHNYA ke kohort 2:
  111 dari g=4, 79 dari g=7, 30 dari g=3, 15 dari g=6, 10 dari g=8, 1 dari g=5.
  79 desa sebelumnya dihitung kontrol bersih selama LIMA gelombang padahal sudah
  dihantam gempa besar sebelum panel mulai.

### Hasil pasca-perbaikan (rantai 18 langkah)

| Spesifikasi | Jalur | Sebelum | Sesudah |
|---|---|---|---|
| TWFE `D_treat` m0c | kohort | −0,01717 (0,00317) | **−0,02024 (0,00328)** |
| CS(2021) komposit | kohort | −0,01224 (0,00411) p=0,003 | **−0,01499 (0,00429) p=0,000** |
| CS(2021) warga | kohort | −0,00411 p=0,204 | **−0,00597 p=0,075** |
| dCdH absorbing warga | kohort | −0,00430 CI memuat nol | **−0,00670 CI[−0,0132,−0,0001]** |
| dCdH absorbing komposit | kohort | — | −0,01706 (0,00425) |
| TWFE `D_interval` | interval | −0,01401 (0,00261) | **identik** |
| dCdH switching | interval | −0,0150 (0,0040) | **identik** |
| `d6_w1`, `mmi_w1` | jendela | −0,0055 / +0,00007 | **identik** |

Spesifikasi jalur-kohort menguat 18–45%; spesifikasi jalur-interval dan jendela
TIDAK bergerak sama sekali. Itu pemeriksaan internal yang lolos: `g_wave` hanya masuk
ke jalur kohort. Arahnya konsisten dengan bias atenuasi yang terkoreksi — kontrol yang
tercemar punya konflik lebih rendah dari kontrol sejati, sehingga selisihnya mengecil.

### HIPOTESIS SAYA TERBANTAH — perbaikan gempa TIDAK memperbaiki pre-trend

Saya memprediksi: kalau kontrol yang tercemar adalah penyebab sisa pre-trend
(p=0,032 setelah artefak kuesioner dikeluarkan), maka mengeluarkan 1.577 desa yang
sebenarnya sudah terpapar akan menyusutkan penolakan. **Prediksi itu salah.**

| Uji pra-perlakuan | Sebelum | Sesudah | Arah |
|---|---|---|---|
| Joint Wald warga | χ²(15)=29,0 p=0,016 | **29,4 p=0,014** | sedikit MENGUAT |
| Joint Wald komposit | χ²(15)=42,6 p=0,000 | **42,9 p=0,000** | sedikit MENGUAT |
| Pre-lead t−2 komposit | +0,0071 ns | **+0,0138\*\*** | jadi SIGNIFIKAN |
| Placebo dCdH komposit | +0,0073 | **+0,0140 (t≈2,04)** | MENGUAT |
| `Pre_avg` warga | p=0,320 | p=0,559 | melemah |
| `Pre_avg` komposit | p=0,234 | p=0,329 | melemah |

Empat dari enam uji bergerak MENJAUH dari "pre-trend bersih". Hanya `Pre_avg` yang
melemah, dan itu uji rata-rata yang memang bisa lolos saat lead berosilasi tanda.

**Pemisahan yang harus dipegang: perbaikan gempa memperbaiki ESTIMASI EFEK, bukan
MASALAH PRE-TREND.** Saya sempat menggabungkan keduanya. Efek menguat di semua
spesifikasi jalur-kohort (warga p=0,204→0,075; dCdH warga CI kini tidak memuat nol),
tapi penyebab pre-trend masih belum teridentifikasi. Kandidat tersisa: artefak
kuesioner (terbukti menyumbang 37% penurunan χ², menyisakan p=0,032) dan sesuatu
yang belum ditemukan.

**Catatan tabel kini salah dua kali** — masih berbunyi "the definition-stable warga
outcome passes cleanly" padahal warga joint Wald p=0,014, menolak lebih kuat dari
sebelumnya. Draf pengganti dari agen jadi lebih mendesak.

Inferensi tingkat-event TIDAK tersentuh dan tetap nol: 22 gempa, mean setara-event
−0,0012 p=0,94. Perbaikan tidak bisa menambah gempa ke desain stacked karena event
1990-an semuanya sebelum panel mulai — mereka memindahkan desa ke kohort 2
(always-treated), bukan menciptakan onset baru di 2005-2024.

LEARN tags:
- [LEARN:verification] **Jangan pernah diff dua vintage pada indeks turunan.**
  `village_code` di panel ini adalah `sum(first_obs)` atas urutan sort — satu parent
  berubah menggeser semuanya. Saya melaporkan "14,30% desa ter-permutasi" padahal
  kebenarannya 2 parent dari 62.803. Sejajarkan pada kunci yang dibangun dari data
  (`id_parent_2003`), bukan dari posisi.
- [LEARN:verification] Ukuran byte identik BUKAN bukti isi identik. Permutasi tidak
  mengubah ukuran file. Pakai checksum, selalu.
- [LEARN:econometrics] `sort` Stata tanpa `stable` tidak mempertahankan urutan observasi
  seri, dan tanpa `set sortseed` hasilnya berbeda antar-run. Setiap
  `bysort … : keep if _n==1/_n==_N` dan setiap `(firstnm)` di atas kunci tak unik adalah
  koin yang dilempar ulang tiap run.
- [LEARN:pipeline] **Pipeline ini punya SETIDAKNYA TIGA dependensi maju** — langkah
  membaca file yang baru ditulis langkah berikutnya: `A.1:17434`←A.2,
  `A.1:13415`←`A.1:17517`, `B2.5`←`B2b.1`. Semuanya tak terlihat selama sisa run
  sebelumnya ada di disk. Konsekuensi: klaim reproduksi apa pun hanya sah kalau
  diuji dari keadaan bersih, dan pembersihan `3. temp/` akan MEMBONGKAR bug-bug ini,
  bukan menyebabkannya. Kalau muncul r(601) pasca-cleanup, cek urutan master dulu
  sebelum menyalahkan penghapusan.
- [LEARN:pipeline] **Dua skrip yang sama-sama "berhasil" bisa memakai konvensi path
  berbeda, dan tidak ada yang mengeluh.** `download_shakemap.py` menaruh gempa 1990-an
  di `2000an/`, `04a_mmi_spatial_join_native.py` mencarinya di `1990an/`. Satu dekade
  data hilang senyap selama entah berapa lama. Yang mengungkapnya: membandingkan
  KLAIM dua skrip terhadap fakta yang sama ("653 sudah ada" vs "0 diproses"), bukan
  membaca salah satunya. Kalau dua bagian pipeline melaporkan hal yang tidak bisa
  sama-sama benar, itu bug, bukan salah baca.
- [LEARN:econometrics] Spesifikasi yang TIDAK berubah adalah pemeriksaan sekuat yang
  berubah. Saat `g_wave` diperbaiki, jalur-kohort bergerak 18–45% sementara
  `D_interval`, `d6_w1`, `mmi_w1` identik sampai digit terakhir — konfirmasi bahwa
  perubahannya merambat lewat jalur yang benar dan tidak ada efek samping tak terduga.
- [LEARN:verification] Jangan menebak nama file output untuk pengecekan keberadaan.
  Runner B2 saya melaporkan tabel MISSING padahal ada, karena saya menambahkan sufiks
  `_nb2005` yang tidak dipakai step itu. Cek yang mengarang nama justru memproduksi
  kegagalan palsu — lebih buruk daripada tidak ada cek.
- [LEARN:verification] Skrip verifikasi wajib diuji pada kasus yang diketahui
  jawabannya. Dua bug di skrip saya sendiri (nodata −999 vs 999; NA-vs-file-hilang)
  keduanya menghasilkan kesimpulan yang salah arah sebelum ketahuan.
- [LEARN:estimation] Laju per-item bukan dasar ekstrapolasi tanpa memodelkan tingkat
  skip. Benchmark A.5a meleset 4× karena mengasumsikan semua event diproses.
- [LEARN:tooling] `gis-env/bin` tidak punya `pip`, hanya `pip3` → `pip` jatuh ke venv
  lain. Selalu `python3 -m pip`. Glob zsh yang tidak match membatalkan seluruh
  perintah, jadi hasil `find` kosong bisa berarti perintahnya tidak pernah jalan.
