# Rencana: laporan promotor versi c (DRAF, belum disetujui)

Sumber: `quality_reports/2026-11-27_evaluasi_mendalam_laporan_promotor.md` (menilai versi 2026-11-24b).

## Goal
Memperbaiki kesalahan komputasi dan klaim yang terverifikasi di laporan promotor 24b, lalu
menyusun ulang halaman pertama di sekitar satu keputusan desain, dengan hasil q15–q18.

## Verifikasi klaim evaluasi (2026-11-27)

| Klaim | Status | Bukti |
|---|---|---|
| `np.tile(GI_u, 4)` di uji keseimbangan q10 | benar | `q10_cek_asumsi_bh.py:451`; `pwd()` meratakan per satuan (:246–248). Hanya `se_kab`/`p_t_kab` Tabel 15 terkena; p RI dan p RI gabungan tidak. Regresi utama q06/q07/q16 memakai `np.repeat` (benar). q18 menyalin bug ini (D136b). v7 hanya memakai p RI (`r05:272–281`), tidak terkena. |
| §10.2 "SE klaster tidak dapat dipakai" bersandar pada Tabel 15 | benar | `bagian_bh.tex:78` |
| §12 "tanpa 2021 himpunan IV mencakup nol di semua versi" | salah untuk 1 dari 4 | `tab_bh_ci.tex`: indeks 3 spek 1 [−1,61; −0,06]; spek 2 [−2,15; 0,06] |
| Bintang IV dari p koefisien, himpunan dari statistik kovarians | benar | indeks 5 spek 2: p koef 0,126, p kov 0,011, himpunan [−1,06; −0,11], IV tanpa bintang |
| Bobot negatif 3,3% ex ante, 40,5% ex post; "hampir cembung" | benar | `tab_bh_bobot.tex`, `bagian_bh.tex:27,108` |
| Proses: 2011 p <0,001, 2014 0,015, kov FE 0,011 | benar | `tab_bh_proses.tex` |
| §6 "sejarah yang sama mungkinnya"; "gempa pendahulu" | benar; kode GK tanpa pendahulu (dt ≥ 0) | `laporan_promotor.tex:189`; `p14_paparan_v41.py` |
| Gambar 2 "katalog yang sama dipakai lagi" (seed 20261210 vs 20261212) | benar | `laporan_promotor.tex:225` |
| §7 TWFE "menganggap setiap desa pengamatan bebas" padahal bintang TWFE dari SE klaster kab | benar | `laporan_promotor.tex:262` |
| §2 aturan "separuh desa anggota" vs kode "separuh anggota berkelas" | benar | `q06:79` (`n4 >= n_kelas/2`, `n_kelas>0`) |
| §2 rata-rata per sensus "di seluruh satuan seimbang" di paragraf populasi KRB | benar | `laporan_promotor.tex:57` |
| §4 "hanya berbeda pada c_iq" | benar | `laporan_promotor.tex:84` |
| Pengukuran: 88% / 87% di bawah MMI V; 29/39/32; 261 stasiun, rasio 2,5; korelasi 0,84 | angka cocok | makro `pangsaBatu`, `vsLevel`, `vsKuat/Lemah/Kov`, `vpN`, `vpFak`, `korBaseSM` |
| Kuat −2,39 vs lemah −2,17, p 0,941; MDE 42% (indeks 3) / 30% (indeks 5); baru×lama 0,01 p 0,946 | cocok | `dkSelP`, `tab_pilih.tex`, `utH`/`utHp` |
| q15 PU 2010: ≥0,40 g −0,136 (0,850), tanpa 2021 +0,145 (0,840); ≥0,25 g −0,349 (0,412), −0,301 (0,494) | cocok | `q15_pu2010_ge0{40,25}/q06_1_model.csv`, `q06_2_iv.csv` |

## Steps
1. Entri log deviasi (perbaikan kode q10, tile → repeat) sebelum run.
2. Perbaiki `q10_cek_asumsi_bh.py:451`; jalankan ulang q10 penuh (seed sama); bandingkan:
   semua kolom selain `se_kab`/`p_t_kab` di `q10_4_seimbang.csv` harus identik.
3. `r02_catatan_bh.py`: Tabel 17 dipecah jadi dua pasangan (RF + p koef; IV + himpunan inversi + p kov
   di nol), tanpa bintang; "pita RF lama" ke catatan replikasi.
4. Teks: §10.2 ditulis ulang (ketergantungan antarkabupaten dibahas dari footprint rangkaian, bukan dari
   Tabel 15); §12 "semua versi" → "spesifikasi utama"; §6 "sama mungkinnya" → asumsi desain; rangkaian =
   gempa utama dan susulan; Gambar 2 dua set katalog dan dua seed; §7 kalimat TWFE dihapus; §8 catatan SD lead;
   §2 aturan KRB dan rata-rata nasional vs KRB dipisah; §4 kerangka penjumlahan yang sama; §9 per SD ≠ per g;
   "hampir cembung" → bobot ex ante dan ex post sesuai definisi; 9,5 = ukuran konsentrasi; kuat=lemah →
   "tidak dibedakan oleh data", bukan kesetaraan; §13 agenda dengan status q15–q18.
5. Halaman pertama: KRB, nasional, PU 2010, tanpa 2021, dan satu keputusan untuk promotor (sesudah q18).
6. Kompilasi; cek PDF visual; `/ai-sweep`.

## Verification
q10 log bersih; diff kolom q10_4; makro baru tertelusur ke CSV; PDF dikompilasi tanpa error dan diperiksa.

## Risks
- q10 penuh berat (RAM 8 GB): tidak bersamaan dengan q18/q19.
- Langkah 5 bergantung pada hasil q18; jangan dikunci sebelum D136 dibaca.
