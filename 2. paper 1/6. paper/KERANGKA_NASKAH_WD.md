# Kerangka Naskah Baru — World Development

Disusun 2026-09-25 dari hasil uji reversi (do-file 89, 95–103). Status: usulan,
menunggu persetujuan promotor. Naskah lama (`paper1_journal.tex`) tidak diubah.

## Ketentuan jurnal

Dari arsip Guide for Authors WD (Wayback, 27 Feb 2024:
https://web.archive.org/web/20240227135350/https://www.sciencedirect.com/journal/world-development/publish/guide-for-authors).
Halaman langsung menolak akses otomatis (HTTP 403), jadi cek ulang sebelum submit.

- Panjang: minimal 4.500 dan maksimal sekitar 10.000 kata, di luar rujukan,
  catatan akhir, gambar, dan tabel. Draf 2026-09-26 (revisi penulis + tambahan Bellemare): sekitar 7.700 kata.
- Naskah diserahkan sebagai file **Word yang bisa diedit**, bukan PDF,
  dianonimkan, spasi ganda. Perlu konversi dari LaTeX sebelum submisi.
- Abstrak maksimal 300 kata, dengan struktur yang disarankan: kalimat konteks,
  kalimat rincian, kalimat hasil utama ("Here we show..."), dua kalimat tentang
  makna dibanding literatur, satu atau dua kalimat konteks luas. Draf revisi penulis: 211 kata,
  belum mengikuti struktur itu persis.
- Kata kunci maksimal enam. Highlights 3–5, masing-masing maksimal 125 karakter.
- Wajib memuat: Abstract, Keywords, Introduction, Materials and Methods,
  Results, Conclusions.

## Judul kerja

Pilihan (pilih satu bersama promotor):

1. *Do Earthquakes Calm Communal Conflict? Evidence from Indonesia's Seismic Zones*
2. *Earthquakes and Communal Conflict: Pacification or Reversion?*
3. *When Disasters Strike Places Already Calming Down: Earthquakes and Communal
   Conflict in Indonesia*

## Klaim inti (satu kalimat)

Penurunan konflik komunal setelah gempa, yang muncul kuat dalam desain
difference-in-differences standar, hampir seluruhnya mencerminkan desa yang
konfliknya sudah sedang surut; setelah jalur konflik sebelum gempa dikontrol,
gempa tidak menurunkan konflik komunal, dan efek lebih besar dari sekitar 1,3
poin persentase dapat ditolak.

## Angka kunci (sumber: `2. log/`)

| Angka | Nilai | Log |
| --- | --- | --- |
| Estimasi standar, komposit (stacked, prov×gelombang) | −1,64 pp; WCB p = 0,040 | 103 |
| Estimasi standar, gate | −1,86 pp; WCB p = 0,046 | 103 |
| Kontrol seluruh jalur, komposit | +0,23 pp; WCB 95% [−1,14; +1,59] | 103 |
| Kontrol seluruh jalur, gate | +0,02 pp; WCB 95% [−2,00; +1,94] | 103 |
| Ekuivalensi 90%, komposit / gate | [−0,92; +1,31] / [−1,68; +1,63] | 101 |
| Plasebo gempa palsu, komposit / gate | −2,20 / −2,13 pp; 100/100 negatif | 101 |
| Rata-rata pra-paparan desa terpapar | 6,4% (komposit), 6,9% (gate) | 103 |
| Kohort 2021: perubahan 2014→2018, sebelum gempa | sekitar −6 pp | 96 |
| Tanpa kohort 2021, gate | −0,19 pp (p = 0,69) | zz_cohort_pretrends |

## Struktur naskah

### 1. Introduction (~2.000 kata)

- Paragraf pembuka: pertanyaan dan taruhannya bagi kebijakan pascabencana
  (alokasi anggaran antara rekonstruksi dan pencegahan konflik).
- Perdebatan tanda di literatur: Brancati (2007), Nel & Righarts (2008) naik;
  Slettebak (2012) turun; Amarasinghe dkk. (2026) turun lokal, naik di sekitar.
- Jawaban paper, dengan besaran: desain standar menemukan penurunan sekitar
  seperempat dari basis; hilang setelah kontrol riwayat; gempa palsu mereproduksinya.
- Mengapa ini terjadi: gempa di Indonesia mengenai zona yang tumpang tindih dengan
  provinsi pascakonflik yang sedang surut, dan desa yang baru mengalami lonjakan.
- Tiga kontribusi: (1) jawaban substantif dengan sensus seluruh desa di zona
  rawan gempa; (2) diagnostik sederhana untuk literatur bencana dan konflik
  (kontrol jalur riwayat + plasebo gempa palsu); (3) pesan kebijakan untuk
  evaluasi konflik pascabencana.
- Peta jalan naskah.

### 2. Context: communal conflict and earthquakes in Indonesia (~1.000 kata)

- Konflik komunal lokal dan tren penurunan pasca-Reformasi (Barron dkk. 2009;
  Tajima 2014). Dipertahankan dari naskah lama, diringkas.
- Zona rawan gempa (KRB) dan paparan berulang.
- Mengapa desa terpapar berada pada lintasan konflik yang berbeda: data
  deskriptif jalur konflik sebelum paparan.

### 3. Why reversion can look like pacification (~1.000 kata)

- Hipotesis pasifikasi yang diuji: gangguan kontak, pemantauan oleh petugas
  darurat, beban rekonstruksi. Satu paragraf per saluran, tanpa kerangka
  kapasitas organisasi yang panjang.
- Mekanisme reversi: hasil biner, gelombang tiga tahunan, desa yang baru
  mengalami lonjakan cenderung turun kembali; bila paparan berkorelasi dengan
  lintasan itu, DiD standar mencatat penurunan sebagai efek.
- Tiga prediksi yang membedakan: (a) efek hilang bila jalur riwayat dikontrol;
  (b) gempa palsu pada desa dengan riwayat sama menghasilkan penurunan serupa;
  (c) penurunan sudah mulai sebelum gempa.

### 4. Data (~1.200 kata)

- PODES 2005–2024, 43.351 desa di zona KRB sedang/tinggi, panel batas 2005.
- ShakeMap MMI ≥ VI, pemetaan ke gelombang pencacahan (dari naskah lama).
- Luaran: gate (definisi stabil) dan komposit; kejahatan lain sebagai luaran
  sekunder.
- Tabel 1: statistik deskriptif (dibangun ulang untuk sampel stacked).

### 5. Empirical strategy (~1.500 kata)

- 5.1 Desain standar: stacked DiD, FE desa × tumpukan dan provinsi × gelombang ×
  tumpukan (persamaan).
- 5.2 Kontrol jalur riwayat: FE pola konflik sebelum paparan × gelombang ×
  tumpukan (persamaan); versi dua gelombang terakhir dan seluruh jalur.
- 5.3 Plasebo gempa palsu: prosedur pencocokan pola riwayat, 100 undian.
- 5.4 Inferensi: klaster desa, kabupaten, wild cluster bootstrap provinsi; uji
  ekuivalensi (TOST).
- 5.5 Keterbatasan pengondisian pada riwayat hasil: estimasi FE dan estimasi
  berkontrol riwayat mengapit efek (Angrist & Pischke 2009); laporkan rentang.

### 6. Results (~2.500 kata)

- 6.1 Desain standar menemukan pasifikasi (Tabel 2 kolom 1; event study).
- 6.2 Dari mana penurunan berasal: dekomposisi kohort; kohort 2021 dan jalur
  2014–2018 (Gambar 2).
- 6.3 Kontrol jalur riwayat (Tabel 3 = `tab_reversion_main_nb2005.tex`).
- 6.4 Gempa palsu (Gambar 3 = `fig_placebo_reversion_nb2005.pdf`).
- 6.5 Ekuivalensi: besaran yang dapat ditolak.
- 6.6 Jenis tindak lain: pencurian, perampokan, penganiayaan (Tabel 4); tidak
  ada efek yang bertahan dengan inferensi di tingkat provinsi.

### 7. Robustness and alternative explanations (~1.000 kata; rincian ke lampiran)

- Pandemi: sisa efek kohort 2021 ada di gelombang 2024, bukan 2021.
- Perubahan definisi: gate identik di tujuh gelombang.
- Panjang riwayat, spesifikasi nonlinear (Poisson, conditional logit).
- Data independen SNPK: tidak presisi, tidak bertentangan.
- Guncangan paling merusak (Lombok, Palu, Ambon) secara terpisah.

### 8. Discussion (~800 kata)

- Merekonsiliasi literatur: estimasi tanpa kontrol lintasan konflik akan
  cenderung menemukan pasifikasi di tempat yang sedang surut.
- Apa yang tidak dikatakan paper: tidak menolak efek lokal pada guncangan
  katastrofik tunggal atau pemindahan konflik ke wilayah sekitar.
- Implikasi kebijakan: evaluasi konflik pascabencana perlu pembanding dengan
  lintasan konflik serupa; hitungan konflik yang sepi bukan bukti keberhasilan.

### 9. Conclusion (~500 kata)

## Eksponat

| No. | Isi | Status |
| --- | --- | --- |
| Tabel 1 | Statistik deskriptif | Siap (`tab_wd_desc_nb2005.tex`, do-file 105) |
| Tabel 2 | Desain standar + dekomposisi kohort | Siap (`tab_wd_standard_nb2005.tex`, 105) |
| Tabel 3 | Kontrol jalur riwayat, tiga inferensi | Siap (`5. output/tables/tab_reversion_main_nb2005.tex`) |
| Tabel 4 | Empat jenis tindak dengan kontrol riwayat | Siap (`tab_wd_acts_nb2005.tex`, 105) |
| Gambar 1 | Peta paparan dan zona KRB | Cek di `5. output/figures/` |
| Gambar 2 | Event study tanpa dan dengan kontrol seluruh riwayat | Siap (`fig_eventstudy_history_nb2005.pdf`, 104/104b) |
| Gambar 3 | Sebaran efek gempa palsu | Siap (`5. output/figures/fig_placebo_reversion_nb2005.pdf`) |

## Yang dikeluarkan dari naskah lama

- Kerangka kapasitas organisasi dan analisis komposisi sebagai klaim utama
  (maksimal satu paragraf di Bagian 6.6 atau 8).
- Moderator sinyal telepon, margin konflik pertama kali, sebagian besar
  HonestDiD dan diagnostik estimator (ringkas di lampiran).
- Suplemen 157 halaman dipangkas menjadi lampiran daring yang hanya memuat
  bukti bagi klaim baru.

## Hasil analisis tambahan (2026-09-25, do-file 104 dan 105)

- Panjang riwayat, gate (SE kabupaten): tanpa −1,86; 1 gelombang −0,93; 2 −0,38;
  3 −0,28; seluruh jalur +0,02. Komposit: −1,64; −0,71; −0,15; −0,03; +0,23.
  Efek menyusut monoton seiring riwayat yang dikontrol makin panjang.
- Inferensi tingkat gempa (56 gempa + 28 provinsi = 84 klaster, wild bootstrap):
  gate tanpa riwayat −1,86, p = 0,044; seluruh jalur +0,02, SK 95% [−1,24; +1,36].
  Komposit seluruh jalur +0,23, SK 95% [−0,73; +1,24]. Lebih sempit daripada
  klaster provinsi.
- Event study gabungan tanpa riwayat: lead −0,3, −0,6, +1,1 (tidak signifikan),
  pasca −1,9 dan −2,5. Lead gabungan tampak datar walau reversi ada: contoh
  konkret uji pre-trend yang lemah (Roth 2022). Dengan riwayat: pasca sekitar nol.
- Tiga gempa terbesar dengan kontrol riwayat: Palu +0,58 dan Ambon +0,37 (nol),
  tetapi Lombok tetap −3,75 pada gate (SE 1,79) dan −1,97 pada komposit (SE 1,19).
  Lombok adalah satu-satunya guncangan dengan sisa penurunan; harus dilaporkan
  terbuka di Bagian 7.
- Desa terpapar sebelum paparan: konflik 6,9% (gate) lawan 3,2% pada desa yang
  tidak pernah terpapar; pola serupa untuk perampokan dan penganiayaan.

## Analisis yang masih dibutuhkan sebelum menulis

Kelima analisis sudah selesai (lihat bagian di atas). Tersisa: memeriksa batas
panjang naskah WD secara manual, lalu mulai menulis.

## Urutan kerja yang diusulkan

1. Persetujuan promotor atas klaim inti dan judul.
2. Analisis 1–5 di atas.
3. Menulis Bagian 5 dan 6 lebih dulu (paling bergantung pada angka), lalu 1, 3,
   2, 4, 7, 8, 9, dan abstrak terakhir.
4. Pembacaan internal dan presentasi di seminar sebelum submisi.

## Tugas menuju submisi (per 2026-09-25)

1. Tinjauan penulis atas draf AI (Bagian 1, 3, 8, 9, abstrak; lihat daftar klaim
   di catatan sesi).
2. SELESAI 2026-09-26: HonestDiD (106 A), SDiD estimasi titik (106 B), common
   support (107), plasebo 1.000 undian berstrata provinsi (107b/107c).
3. Abstrak disesuaikan dengan struktur WD; highlights 3–5.
4. Lampiran daring ramping.
5. Konversi ke Word, anonimisasi, paket replikasi (do-file 89–105).
