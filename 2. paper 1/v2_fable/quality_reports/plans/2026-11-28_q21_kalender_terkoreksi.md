# Rencana: q21 — q18 dengan kalender terkoreksi, PU 2010 utama, KRB ikut (DRAF)

Sumber: penilaian yang ditempel Billy (28 Nov) + "pakai KRB juga krn KRB-nya 2010 produknya".

## Goal
Menjalankan ulang desain predetermined q18 (P6, indeks 3, spek 2) dengan kalender gempa dan pencacahan
yang diperbaiki, dan melaporkan PU 2010 ≥0,40 g, KRB, dan panel nasional dalam satu tabel bersama
varian tanpa 2021 dan tanpa Palu.

## Fakta yang sudah diverifikasi (28 Nov)
| Klaim | Status | Bukti |
|---|---|---|
| q18 PU040 spek 2 RF −2,11 (SE 2,56), p RI 0,658; IV menyentuh batas grid atas 8 | benar | `q18_1_hasil.csv` |
| tanpa 2021 +3,28 (p 0,492); tanpa Palu +2,13 | benar | `q18_1_hasil.csv`, `q18_6_rangkaian.csv` (b_tanpa_rangkaian Palu 2,133) |
| 181 dari 4.000 rangkaian dipermutasi berjendela susulan lewat 2024-05-02 | benar | `q19_2_sensor.csv`, D137 hasil |
| KRB di q18 (P6): RF −2,54 (SE 0,88), p RI 0,085, IV [−5,53; 1,55]; tanpa 2021 −0,64 (p 0,748) | benar | `q18_1_hasil.csv` |
| "KRB produk 2010" | **sebagian** | Tahun lembar PVMBG per provinsi (q11b, D127b): 2009–2010 hanya 16,7% satuan KRB tinggi (DIY, Bali, Jateng, Jatim, Sulut); 2012 23,0%; 2013 11,8%; 2014 37,6% (Aceh, Jabar); tidak diketahui 10,9%. Lembar Aceh memuat gempa merusak sampai 2 Juli 2013; Sultra memuat 25 Apr 2011. D129/D130: KRB=4 memprediksi guncangan 2011–2024 di atas PU 2010 + PuSGeN + provinsi (1,49, SE 0,40), tidak memprediksi guncangan 2000–2010 (−0,01) — dibawa Pidie Jaya 2016, yang sesudah semua lembar, jadi bisa juga pemetaan sesar yang lebih baik. |

Implikasi: di bawah P6 (rangkaian ≥ 2011-04-01 yang mengidentifikasi), KRB predetermined untuk rangkaian
sesudah tahun lembarnya, tetapi tidak untuk rangkaian April 2011 sampai tahun lembar (2012–2014) di 71,6%
satuan.

## Steps
1. Entri log deviasi D139 (kalender) dan D140 (q21) SEBELUM kode.
2. Kalender (D139), aturan sama untuk sejarah aktual dan tandingan:
   a. declustering GK pada katalog berpenyangga s.d. 2025-12-30, lalu hanya gempa ≤ batas pengamatan yang masuk stok;
   b. batas pencacahan dibandingkan dengan tanggal lokal (WIB/WITA/WIT per provinsi), bukan UTC;
   c. tanggal pencacahan PODES 2018 dan 2021: cari dokumen resmi BPS di folder literatur/dataset; bila tidak ada,
      tetap jadwal sekarang dan tambah kepekaan ±1 bulan, ditandai BELUM TERVERIFIKASI.
3. `q21` (exec bagian depan q18 dengan kalender D139): populasi PU040 (utama), KRB, U0; spek 2 (+ spek 1/3 di lampiran);
   satu tabel: semua gelombang, tanpa 2021, tanpa Palu; RF utama, IV pendamping.
4. Grid inversi IV diperluas ±8 → ±40 SD; laporkan apakah himpunan tertutup.
5. KRB menurut keputusan Billy (lihat pertanyaan).
6. Cek: dengan perbaikan dimatikan, q21 = q18 sel demi sel; C1–C6 q18; μ = G di 2011.
7. Tafsir: RF paparan rangkaian sebagai hasil utama; IV dosis PGA hanya dengan asumsi eksklusi tambahan
   (tsunami, likuefaksi, relokasi, bantuan ikut berpindah bersama kalender).

## Verification
Log bersih; cek di langkah 6 lolos; semua angka dari CSV q21.

## Risks
- Penyangga katalog pun belum lengkap untuk jendela sampai 2026 (D137).
- Run berat (2.000 tarikan × 3 populasi); jangan bersamaan dengan job lain; pakai caffeinate.
- Cutoff KRB yang lebih lambat membuang rangkaian 2011–2014 dari variasi pengidentifikasi.
