# Rencana: tinjauan ulang seluruh pekerjaan Paper 1 dan pemangkasan

Tanggal: 28 Nov 2026. Pemicu: Billy, "kita cek lagi dari awal yang sudah kita lakukan sebelumnya dari awal. lalu drop yang tidak diperlukan."

## 1. Tujuan

Menetapkan, dari riwayat 7–28 Nov, mana yang masuk naskah, mana yang ke lampiran, dan mana yang dibuang (dari naskah dan dari folder kerja). Tidak ada estimasi baru, dan tidak ada yang dihapus permanen.

## 2. Riwayat ringkas (dari log deviasi; 339 entri v2_fable + E1–E61 jalur PAP v1)

| Fase | Tanggal | Isi | Status |
|---|---|---|---|
| 0 | 7 Nov | Keputusan G0: global sebagai utama, desa Indonesia sebagai pendamping; PAP v1 dibekukan (hash) | Dasar yang dipertahankan |
| 1 | 8–9 Nov | Hasil PAP v1: global H1 −0,0006 [−0,031; 0,030]; Indonesia I_H −0,014 [−0,045; 0,016], 8 episode. E1–E61 (simulasi wasit, ACLED, isolasi, DGP). **Keputusan 14: naskah jadi paper Indonesia** | Hasil beku dipertahankan |
| 2 | ±10–13 Nov | v2_fable: crosswalk Cassidy, PAP v2, v3, bulanan v1, panel seimbang | Infrastruktur data, sebagian masih dipakai |
| 3 | 13–16 Nov | D1–D43: baterai DiD berbasis lokasi (CS, TWFE, BJS, dCdH, SA, HonestDiD, CPT), PAP v4 (15 Nov), "estimator gabungan" D22 | Desain gugur (pra-tren, rata-rata yang balik, regresi ke rata-rata) |
| 4 | 16–21 Nov | D44–D85: indeks paparan promotor dan varian (radius, kedalaman, bulanan, tahunan, hiposentral); recentering Borusyak–Hull pertama; PAP v5 | Varian indeks, sebagian besar tidak dipakai |
| 5 | 22–24 Nov | PAP v6 draf (gempa berulang F, S, F×S), indeks Allen, katalog lebar, GMPE PuSGeN, stacked event study, satuan berjangkar 2011 (q01–q06), sembilan indeks, Scordilis, batas 300 km | Satuan 2011 dan GMPE dipakai; sisanya tidak |
| 6 | 24–27 Nov | Diagnostik BH (q10), populasi KRB/PU 2010/GSHAP, naskah v7 (klaim kausal), q16–q20 populasi predetermined P6, mekanisme Susenas | Klaim v7 dicabut; populasi P6 dipakai |
| 7 | 28 Nov | Digitasi PU 2010 v2 (q12b), kalender terkoreksi, **q21 desain utama: RF −2,79, p RI 0,53**, D140a, q21b selang RI | Hasil Indonesia final saat ini |

Temuan saat inventaris: **seluruh folder `v2_fable/` tidak terlacak git** (`git status`: `?? ./`). Tidak ada salinan cadangan untuk 302 skrip, 78 laporan, dan naskah v2–v7 di sana, jadi memindahkan atau membuang apa pun di sana tidak bisa dibatalkan lewat git.

## 3. Usulan pemangkasan ISI naskah (bergantung keputusan desain Billy)

Dengan arah yang diusulkan (global utama, Indonesia pendamping):

| Kelas | Isi |
|---|---|
| Teks utama | Global PAP v1: H1 dan sub-estimand (jenis kekerasan, fase, VIII, pra-tren). Indonesia: q21 RF untuk PU040 dan U0, dengan selang RI q21b; I_H PAP v1 dan I_F (desa melaporkan gempa) |
| Lampiran | Semua sel q21 yang tercatat sebelum run (KRB, GSHAP, P6-2015, tanpa 2021, tanpa Palu), tabel guncangan efektif (q21_6), keseimbangan, lead, uji proses; satu desain berbasis lokasi beserta diagnostik yang menggugurkannya; kalender D139 dan digitasi PU 2010 |
| Dibuang dari naskah (tetap di log deviasi; jumlah analisis diungkap) | Baterai estimator D1–D43 selain satu demonstrasi; varian indeks D44–D85; F/S/F×S, indeks Allen, sembilan indeks, Scordilis; IV dosis; klaim kausal v7; "indeks sebagai kontribusi"; mekanisme Susenas (tidak ada efek utama yang bisa dijelaskan) |

Log deviasi, PAP, hash, dan log sesi tidak pernah dibuang. Membuangnya akan menjadi pelaporan selektif.

## 4. Pemangkasan BERKAS (folder kerja)

Prinsip: tidak ada `rm`. Yang "dibuang" dipindah ke `v2_fable/_arsip_20261128/` dengan struktur path yang sama, sesudah ada cadangan.

Langkah:
0. **Cadangan dulu.** Pilihannya git (kode, laporan, naskah; data tetap di luar git) atau tar ke drive BILLY. Billy memilih.
1. **Jejak dependensi saat berjalan, bukan tebakan statis.** Jejak statis q21 dan q21b sudah menemukan 18 skrip yang dieksekusi lewat `exec`/`import`, termasuk p12, p14, p56, p62, p63, p66, p70, p73, p74, p82, q00, q06, q18. Ini berarti rantai "p" lama masih menjadi bagian kode q21. Jejak saat berjalan: q21 dan q21b mode smoke dijalankan dengan audit hook `open` yang mencatat setiap berkas yang dibaca. Hasilnya daftar skrip dan data yang benar-benar dipakai, lalu produsen setiap berkas data itu ditelusuri ke hulu. Jalur PAP v1 (`2. paper 1/1. dofiles/g*`) diperlakukan sama.
2. **Inventaris pertahankan/arsip** untuk 302 skrip, 181 berkas data (2,6 GB), 849 tabel, dan naskah v2.2/v4–v7, masing-masing dengan alasan. Ditulis ke `quality_reports/2026-11-28_inventaris_keep_drop.md`.
3. Billy menyetujui daftar.
4. Pindahkan ke arsip. Jalankan ulang smoke q21/q21b dan cek identitas (b_rf sama dengan q21_0_utama hingga 1e-9) untuk memastikan set yang dipertahankan berdiri sendiri.
5. **Memori.** MEMORY.md 26,4 KB melewati batas 24,4 KB. Entri Agustus–September tentang desain nb2005 yang sudah pensiun dipindah ke berkas arsip memori, sehingga indeks hanya memuat jangkar desain sekarang.

## 5. Verifikasi

- Jejak saat berjalan: daftar berkas yang dibuka q21/q21b sebelum dan sesudah pemindahan sama, dan tidak ada yang hilang.
- Smoke q21/q21b sesudah pemindahan: semua CHECK lolos, b_rf identik.
- Ukuran `v2_fable/` sebelum dan sesudah, jumlah berkas yang dipindah, dan cadangan bisa dibuka.

## 6. Risiko

- Skrip "lama" ternyata dieksekusi sebagai teks oleh q21. Ditangani dengan jejak saat berjalan.
- Berkas `.bak` atau `_smoke` bisa jadi masukan hidup (memori `project_temp_policy`). Tidak ada pemindahan berdasarkan pola nama.
- RAM 8 GB: smoke q21 dijalankan sendiri, tidak bersamaan dengan pekerjaan berat lain.
- Keputusan isi naskah (§3) bergantung pada pilihan Billy soal desain utama (membalik Keputusan 14 atau tidak).

## 7. Keputusan Billy (28 Nov 2026, AskUserQuestion)

- Arah naskah: **tetap paper Indonesia** (Keputusan 14 berlaku). q21 desain utama; global PAP v1 disebut di lampiran sebagai bagian PAP. §3 disesuaikan: teks utama = q21 (PU040, U0) + selang q21b + I_H/I_F PAP v1; global ke lampiran.
- Cakupan "drop": isi naskah dan berkas.
- Cadangan: keduanya. Git untuk kode, laporan, naskah (948 berkas, 14 MB; dipindai, tanpa mikrodata; satu-satunya kode desa adalah tiga kode wilayah BPS publik di perbaikan crosswalk a02). Tar data ke drive BILLY: **tertunda, drive tidak terpasang** dan disk internal tersisa 12 GB. Karena itu berkas DATA tidak dipindah sampai tar ada; kode/laporan boleh dipindah sesudah commit git.
