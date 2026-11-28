# Rencana D61: dosis gempa baru (rumus promotor dengan ambang terasa), dCdH non-biner, rekentering dan RI

Tanggal: 2026-11-17, ditulis sebelum kode dan sebelum luaran dibaca dengan perlakuan ini.
Persetujuan Billy: "ya blh" atas usulan: perlakuan = dosis gempa baru dengan ambang terasa, estimator dCdH non-biner,
rekentering Borusyak–Hull, inferensi pengacakan, plasebo, keseimbangan.

## Dasar literatur (diverifikasi dari teks lengkap, 17 Nov)
- Callaway–Goodman-Bacon–Sant'Anna: ATT(d|d) relatif dosis nol butuh P(D = 0) > 0 dan tidak ada perlakuan di periode awal;
  ekstensi multi-periode hanya untuk adopsi bertahap dengan dosis tetap. Indeks promotor (positif untuk semua, berubah
  tiap periode) tidak memenuhi.
- de Chaisemartin & D'Haultfœuille (REStat 108(4), 2026): perlakuan non-biner, tidak menyerap, efek dinamis; pembanding =
  unit dengan perlakuan periode pertama sama yang belum berubah; tidak dapat dipakai bila semua unit berubah tiap periode.
- Indeks stok promotor: 68% satuan-gelombang turun karena peluruhan (D60) → stok bukan perlakuan yang tepat.

## Perlakuan
Untuk panel dengan baseline b (B11 utama: pencacahan 2011):
  C_it = Σ_{k: enum_b < t_k ≤ enum_t} M_k / max(d_ik, 10 km)² · 1{MMI_hat_ik ≥ c}
- M_k/max(d,10)² = suku rumus promotor (magnitudo, jarak episentral, lantai 10 km), gempa ComCat M ≥ 5.
- MMI_hat_ik = intensitas prediksi v4.1 (Zhao 2006 + Worden 2012; jenis gempa, jarak patahan, kedalaman, Vs30).
- c = 5 (utama: dirasakan hampir semua orang); kepekaan c = 4 dan c = 6. Ambang ditetapkan sekarang, dari makna fisik.
- Tanpa diskonto di dalam panel: C hanya naik bila ada gempa baru yang terasa, sehingga satuan tanpa gempa baru terasa
  adalah stayer. Pemudaran efek ditangkap oleh efek dinamis ℓ = 0, 1, 2 (bukan oleh rumus).
- C_ib = 0 untuk semua satuan (dosis awal sama), sesuai syarat dCdH.
- Sejarah sebelum baseline: dosis terasa 15 tahun sebelum enum_b (rumus promotor terasa dengan diskonto 2^(−umur/6)) →
  tersil (0 = tanpa guncangan terasa, lalu dua kelompok positif dibagi median) sebagai sel pembanding.

## Estimator
dCdH (DID_ℓ) untuk perlakuan non-biner, pembanding satuan belum berubah (C tetap 0) di provinsi × sel sejarah yang sama
(trends_nonparam), efek ℓ = 0, 1, 2, plasebo 1, 2, versi:
- tidak dinormalisasi: efek rata-rata guncangan baru pertama yang terasa (poin persen);
- dinormalisasi: per satuan dosis kumulatif (dibagi Σ_{k≤ℓ}(C_{F−1+k} − C_{F−1})), dilaporkan per SD dosis guncangan pertama.
Implementasi Python dicocokkan dengan did_multiplegt_dyn (Stata) pada data teramati (selisih ≤ 1e-6).

## Inferensi dan diagnostik
- 2.000 sejarah tandingan S3 (tanggal mulai rangkaian diacak dalam zona Slab2), benih 20261206; C dan estimator dihitung
  ulang tiap tarikan. Estimasi terekentering = teramati − rata-rata tarikan; p RI dua sisi; interval ±t16·SD (aproksimasi).
- Plasebo dCdH (1, 2) dan uji gabungan RI.
- Keseimbangan: 13 karakteristik 2005 pada dosis guncangan pertama terekentering (RI gabungan).
- Kepekaan: c = 4, 6; B08, B05; tanpa sel sejarah (provinsi saja).

## Sampel dan luaran
Panel seimbang KRB tinggi (17.505 satuan), y = 100 × ada desa anggota yang melapor perkelahian massal.

## Aturan baca (sebelum hasil)
Klaim kausal "guncangan baru yang terasa mengubah laporan perkelahian massal" hanya bila: (1) plasebo gabungan p RI ≥ 0,10;
(2) keseimbangan gabungan p RI ≥ 0,10; (3) efek ℓ = 0 atau ATT rata-rata ℓ = 0..1 p RI < 0,05 dengan tanda sama di c = 4 dan 6.
Bila (1) atau (2) gagal: tidak kausal. Bila (3) gagal: batas efek (interval) yang dilaporkan.

## Langkah
1. p22_kernel_mmi4.py: kernel pasangan satuan × gempa dengan MMI_hat ≥ 4 (simpan MMI_hat dan suku promotor).
2. p23_dosis_baru_dcdh.py: jalur C, estimator, RI, diagnostik; p23_validasi.do untuk did_multiplegt_dyn.
