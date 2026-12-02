# Contribution scout 28 Nov 2026: kebaruan desain global (A), Indonesia (B), dan demonstrasi lokasi lawan waktu (C)

Ringkasan laporan agen `contribution-scout`, yang dijalankan atas permintaan Billy ("coba jalankan ulang untuk cari tau noveltynya"). Tier sasaran B (JDE). Laporan ini melanjutkan `../../quality_reports/peta_kontribusi.md` (7 Nov) dan `2026-11-23_pesaing_indeks_paparan.md`.

Label status:
- **TV-TL**: terverifikasi dari teks lengkap.
- **TV-A**: terverifikasi dari abstrak atau ringkasan resmi.
- **BTV**: belum terverifikasi.

Butir berlabel TV-A dicek agen, tetapi belum saya baca ulang.

## Putusan

| Desain | Putusan | Pesaing terdekat |
|---|---|---|
| A. Global (ShakeMap, kontras di dalam rangkaian, UCDP GED, RI tanggal, 172 rangkaian) | **Baru sebagai kombinasi.** Tidak ada pesaing langsung baru sejak 7 Nov. Kebaruannya ada pada identifikasi dan pengukuran, bukan data | Tennant & Gilmore 2025 (JPR, siklon); Amarasinghe et al. 2026 (EER, EM-DAT, 27 gempa); **Castells-Quintana, López-Uribe & McDermott 2022 (JDE 103: 102922; banjir → disorder perkotaan; BARU bagi proyek, TV-A)** |
| B. Indonesia (Borusyak–Hull, PODES) | **Sebagian baru, nilainya rendah bila berdiri sendiri.** CI [−53%; +62%] dari dasar tidak menyingkirkan besaran pesaing mana pun | Gignoux & Menéndez 2016 (JDE); Barron et al. 2009 (WD); Borusyak & Hull 2023 |
| C. Lokasi lawan waktu (negatif signifikan di TWFE/CS yang hilang di bawah identifikasi waktu) | **Sebagian baru.** Poin metodenya sudah dikenal, tetapi penerapannya pada bencana dan konflik belum ada | **Christian & Barrett 2024 (EJ 134(659), panel IV palsu dalam literatur konflik; TV-A)**; Sarsons 2015 (JDE); Arezki et al. 2025 (IMF WP 25/232, EM-DAT vs USGS membalik kesimpulan pertumbuhan; TV-A) |

Selang A dalam persen dasar adalah [−30,7%; +29,7%]. Selang ini menyingkirkan tiga titik estimasi yang sudah terbit: Amarasinghe et al. (gempa lokal −63%), De Juan et al. (hingga −39%), dan Brancati (+54%). Bai (+23–25%) dan Silverio-Murillo et al. (+14%) masih di dalam selang. Unit dan luaran studi-studi itu berbeda dari Paper 1, jadi perbandingan ini kasar.

Literatur belum menyatakan bahwa estimasi berbasis hazard cenderung nol untuk konflik. Celah "hazard lawan dampak" masih terbuka. Belum ada paper bencana dan konflik yang memakai RI atas tanggal atau melaporkan jumlah guncangan efektif.

Preseden hasil nol yang terbit: Bazzi & Blattman 2014 (AEJ: Macro, TV-TL), Sarsons 2015 (JDE), Christian & Barrett 2024 (EJ), Bergholt & Lujala 2012 (JPR).

## Risiko baru untuk B

Sheng & Torgovitsky 2026 (arXiv 2606.21569, TV-A) menunjukkan bahwa estimasi formula instrument peka terhadap asumsi sebaran guncangan, sampai tandanya bisa berbalik pada aplikasi Borusyak–Hull. Akibatnya B wajib melaporkan kepekaan terhadap strata permutasi dan kalender tandingan. Paket R `formulaiv` tersedia untuk itu.

## Butir baru lain (sebagian besar terbit sebelum Nov, belum ada di memo proyek)

- Felbermayr & Gröschl 2014 (JDE): seleksi entri EM-DAT menurut PDB.
- Rosvold & Rustad 2026 (JPR): ceasefire lebih mungkin sesudah bencana.
- Chesler 2024 (JPR): pengungsian akibat bencana di Afrika.
- González 2026 (Risk Analysis): protes +69% sesudah bencana; ukuran bencananya BTV.

Tidak ada tumpang tindih baru untuk Indonesia. Adityo et al. 2026, Kashiwagi & Todo 2023, Cinque et al. 2026, dan Garg et al. 2026 statusnya tidak berubah.

## Saringan desk-reject JDE (paket A utama + B pendamping)

1. Paper bisa dikirim ke referee bila abstrak membuka dengan batas efek ("rules out effects larger than about 30 percent of baseline"). Pemicu tolak-meja:
   - kalimat "no effect";
   - membuka dengan Indonesia, PODES, atau recentering;
   - tidak ada bukti bahwa MMI ≥ VII adalah guncangan ekonomi yang nyata.
2. Paper ini masuk percakapan JDE lewat Castells-Quintana et al. 2022 dan Cinque et al. 2026.
3. Desainnya bisa diterima. Referee akan meminta:
   - daya uji pra-tren;
   - limpahan ke sel MMI IV–V;
   - perubahan pelaporan UCDP sesudah gempa;
   - aturan seleksi 172 rangkaian.

## Peluang (penilaian agen, bukan data)

| Sasaran | Paket A+B |
|---|---|
| Top 5 | < 5% |
| EJ, REStat, AEJ: Applied | 5–10% |
| JDE | 15–25% |
| JPR, JCR | 30–40% |
| World Development | 35–45% |

Peluang B sendirian tidak dinilai terpisah. Menurut memo 23 Nov, tempatnya Tier C.

Tiga perubahan yang paling menaikkan peluang JDE, berurutan:
1. Rekonsiliasi di data global yang sama: ukuran dampak (EM-DAT/GDIS) atau pembandingan berbasis lokasi mereproduksi efek besar yang terbit, sedangkan desain hazard di dalam peristiwa memberi batas sekitar ±30%. Ini analisis baru, jadi harus dicatat di log deviasi dulu.
2. Tahap pertama ekonomi: MMI ≥ VII menggerakkan cahaya malam, kerusakan, atau pengungsian di sel yang sama.
3. Batas yang bisa gagal: uji ekuivalensi terhadap besaran pesaing, MDE dan daya uji pra-tren, cincin pembanding luar untuk menguji limpahan, dan untuk B, kepekaan sebaran tandingan Sheng & Torgovitsky.

## Draf paragraf kontribusi (agen; satuan B harus dicek sebelum dikutip)

> Published estimates of how earthquakes and other rapid-onset disasters affect violence range from large increases to large declines (Brancati, 2007; De Juan et al., 2020; Bai, 2023; Amarasinghe et al., 2026). Most measure disasters by their reported impact or compare places that were hit with places that were not, which can confound the shock with the vulnerability and conflict trends of exposed regions (Tennant and Gilmore, 2025). We compare grid cells that were strongly shaken (ShakeMap intensity VII or higher) with cells that felt the same earthquake only weakly, across 172 earthquake sequences, and base inference on re-dating each sequence. Strong shaking changes the probability of any organized-violence event in the following three years by −0.06 percentage points (randomization 95% CI [−3.1, 3.0]) on a baseline of 10.1 percent, ruling out effects larger than about 30 percent of the mean in either direction. In Indonesian villages, significant declines from location-based designs do not survive identification from earthquake timing alone.

## Celah cakupan

- OpenAlex: sekitar 30 kueri, satu dibalas 403.
- SSRN, PreventionWeb, Nature, Elsevier: tidak bisa diakses.
- IDEAS: hanya lewat pencarian web.
- Scopus dan Zotero: tidak tersedia.
- Program konferensi: tidak ditelusuri.
- Sitasi maju De Juan et al. dan Montalvo & Reynal-Querol sesudah 23 Nov: belum dijalankan.
