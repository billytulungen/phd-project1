# Session Log: Tahap A v2, atrisi panel crosswalk desa
Date: 2026-11-11
Plan: definisi dan aturan pemilihan dibekukan di prompt tugas sebelum angka dihitung (disalin ke bagian "Definisi yang dibekukan" di `quality_reports/A_atrisi_crosswalk.md`).

## Goal
Mengukur atrisi panel delapan crosswalk desa pada satu definisi yang sama dan memilih crosswalk beratrisi terendah yang lolos pagar mutu uji nama, tanpa menyentuh luaran.

## Approach
Satu skrip Python (`1. dofiles/a01_atrisi_crosswalk.py`) memuat tiap crosswalk satu per satu sebagai peta kode → satuan per gelombang (logika pemuatan disalin dari skrip penerimaan arsip dan 01h), memeriksa kecocokan format kode dulu, lalu menghitung A_t, R, C_t, dan resolusi pada basis bersama 69.955 desa berekaman PODES 2005. Pagar mutu diambil dari arsip untuk enam crosswalk; uji nama direplikasi pada kerangka proksi `podes_keys` untuk semua crosswalk agar proksi bisa dicek terhadap arsip sebelum dipakai pada IND03 dan CAS. `norm_name` disalin ke `a00_util.py` karena mengimpor `cw_util.py` membuat folder di `3. temp/` di luar `v2_fable`.

## Decisions Log
- 08:30 Kerangka uji nama proyek 14 (`frame_2005/2024.parquet`, `cw_util.py`, daftar Papua) tidak ada di disk; salinan beku hanya 16 berkas. Pagar untuk IND03 dan CAS dihitung lewat proksi `podes_keys`, dengan uji kesesuaian proksi vs arsip pada enam crosswalk lain.
- 08:33 `crosswalk_induk2003.parquet` ternyata hanya memuat `versi = induk2003` (627.960 baris, 2003–2024); `crosswalk_induk2005.parquet` (01i) berpartisi identik dengan `crosswalk_unit_induk2005.parquet` (01j), bedanya 01j mengosongkan satuan baris `keluar_papua05`. Versi 01i tidak dinilai terpisah karena metrik basisnya identik menurut konstruksi.
- 08:35 `podes_desa_gelombang` 2008 punya 75.378 kode, `podes_keys` 2008 75.410; 32 kode selisihnya semua Papua, berasal dari daftar SILASTIK 2008 yang tidak ada di `podes08.dta` (log 01b). Definisi tetap memakai `podes_desa_gelombang` sesuai tugas; dampaknya dilaporkan (32 desa, 0,05 pp, semua atrisi 2008 saja).
- 08:40 Dua bug sintaks saat run pertama (`Index.eq`, kolom `ne` bentrok dengan metode DataFrame); diperbaiki, run bersih 08:42.
- 08:45 Hasil: CW2 1−R 0,50% (347 desa), lolos pagar; IND03 0,48% tetapi tergabung 7,19%; B12 1,64% lolos pagar; P14/C13/A3/S1 gagal pagar; CAS tanpa 2024. Pemenang CW2 menurut aturan.
- 08:50 Cek kewarasan: basis hanya punya 31 kode provinsi 2005 (Sulbar di 73, Papua Barat di 94); Nias 159 desa basis atrisi nol; Sumbar 2011 hanya 2 desa; C13/A3 kehilangan 1.320 desa basis karena dibangun di atas PODES 2005 lama sebelum `podes05_gab`.
- 08:55 CW2+ tidak dibangun: batas atas aturan (≥ 2 crosswalk independen mengamati semua gelombang hilang dan nama mirip ≥ 0,6 di kabupaten sama) 60 desa = 0,086 pp < ambang 0,2 pp.

## Session End
Status: Done
Open questions:
- 32 desa Papua dengan rekaman SILASTIK 2008 (ada di `podes_keys`, tidak di `podes_desa_gelombang`): diputuskan di Tahap B (02a), bukan di crosswalk.
- 83 desa basis punya desa bernama persis sama di kabupaten yang sama pada gelombang hilang (Muara Enim 2021, Buru 2008): tautan terlewat yang bisa diisi dengan aturan baru, tetapi aturan itu butuh validasi sendiri dan bukan bagian Tahap A.
- Tabel per provinsi memakai 31 kode provinsi 2005; bila naskah butuh 34/38 provinsi, desa harus dipetakan ke provinsi terkini lewat satuan.
LEARN tags:
- [LEARN:data] `podes_keys` 2008 memuat 32 kode SILASTIK yang tidak ada di `podes08.dta`/`podes_desa_gelombang`; semua Papua, semuanya jadi atrisi 2008 di CW2.
- [LEARN:crosswalk] C13 dan A3 dibangun pada PODES 2005 lama (68.637 desa); pada basis `podes05_gab` (69.955) keduanya otomatis kehilangan ~1.320 desa.
