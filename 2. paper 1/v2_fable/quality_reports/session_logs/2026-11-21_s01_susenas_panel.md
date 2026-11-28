# Session Log: D86a panel Susenas 2012–2025 (G1, tanpa paparan)
Date: 2026-11-21

## Goal
Panel desa × tahun dan satuan CAS26-R × tahun dari Susenas Kor Maret 2012–2025, hanya pembangunan data (G1).

## Approach
Baca kolom yang perlu saja dari berkas Drive per segmen 300 MB, lalu berkas diusir dari disk lokal
(FileManager.evictUbiquitousItem lewat s01_evict.swift), karena Drive for desktop (File Provider) menyimpan bagian
yang sudah dibaca di dalam berkas itu sendiri sampai diusir. Ekstrak kolom terbatas disimpan sementara di
3. temp/s01_susenas_ekstrak (tidak disinkron ke Drive), lalu dihapus sesudah pembangunan final.

## Decisions Log
- 07:30 rclone tidak bisa dipakai (token kedaluwarsa, perlu login interaktif); jalur Drive mount dipakai.
- 07:40 Uji: baca penuh 2013m.dta membuat berkas termaterialisasi 340 MB di disk; evict mengembalikan ruang.
- 07:44 Log deviasi D86a (sebelum dijalankan) ditulis.
- 07:46 Ekstraksi dua proses paralel (urutan kecil ke besar).
- 08:00 Berkas 2012–2014 = sampel setahun (≈286 rb RT), bukan Maret saja. Digit ke-13 URUT punya 4 nilai (2/4/6/8) hampir 25% masing-masing → cocok subsampel triwulan, tetapi tak terdokumentasi; semua RT dipakai, ditandai.
- 08:05 2013: kunci RT = variabel `id` (unik per KRT); urut1 tidak unik.
- 08:08 Urutan gelombang tautan dibuat berbasis data: gelombang dengan pangsa kode cocok tertinggi didahulukan (2013 lebih cocok dengan kode PODES 2011 daripada 2014).
- 08:10 Bug ditemukan saat uji: kode "sementara tidak bekerja" (1/5) berbeda dari kode "bekerja" ('A'/''); fungsi employed() kini menerima kode terpisah.
- 08:20 Throughput Drive ~1,4 MB/s total, paralel tidak menambah; proses 2019/2020/2021 paralel dihentikan, berkas besar dikerjakan berurutan di dua antrean.
- 08:24 Uji bangun pada 7 tahun pertama: tautan RT 99,34–100%. 2014: 1 RT dengan dua kode desa (tabrakan kunci) dibuang.
- 08:25 Catatan: migran kab 2024–2025 (1,9–2,5%) jauh di bawah 2012–2018 (4–5%); bunyi pertanyaan sama (cek VSEN18 vs VSEN24); dilaporkan sebagai temuan, tidak dikoreksi.
- 11:15 Drive macet: 2015 tak bergerak sejak 08:48, 2023 tak lewat header sejak 10:12. Ekstraksi dihentikan, berkas sebagian diusir.
- 13:00 2017 r804 memakai daftar seksi KBLI (1 = pertanian, layout 2017), bukan 26 kategori; dikoreksi (pangsa tani 0,54 → 0,31).
- 14:26 Bangun final 8 tahun; log deviasi D86a (hasil) ditulis.

## Session End
Status: Partial (8/14 tahun). Terbuka: ekstrak 2015, 2019–2023 saat Drive normal (atau rclone reconnect); kode 2019–2023 dicek pada data; ekstrak terbatas di 3. temp/s01_susenas_ekstrak dipertahankan sampai tahun sisa selesai, lalu `s01_susenas_bangun.py hapus`.

## Lanjutan (malam 21 Nov)
- 19:40 rclone tersambung lagi. Salinan berkas penuh ke Mac ditolak pemeriksa izin (instruksi awal Billy: jangan salin berkas Susenas utuh), jadi 2015 dan 2019–2023 dibaca dengan `rclone cat --offset/--count` ke memori (S01_RCLONE=1), dua aliran paralel, ~1–2 MB/s per aliran.
- 20:20 2022–2023 (dan sebagian kecil 2019, 2021): IDDESA berisi byte sampah 8 karakter untuk ~1.100 RT; diperlakukan kosong dan dihitung tak tertaut. Kode migrasi 2021–2022 berisi byte sampah hanya untuk anak <5 (tidak ditanya) → kosong.
- 21:25 Bangun 14 tahun; kode 2019–2023 diverifikasi pada sebaran nilai; log deviasi D86a (hasil akhir) ditulis; ekstrak 3. temp dihapus.
Status akhir: Done.
