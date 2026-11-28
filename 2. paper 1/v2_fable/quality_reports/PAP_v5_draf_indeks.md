# DRAF Pre-Analysis Plan v5: Indeks paparan gempa pada luaran yang belum dipasangkan dengan indeks

Status: **DRAF, belum dibekukan.** Ditulis 21 November 2026 sesudah gerbang G1 (D86a panel Susenas, D86b panel ACLED dan SNPK) dan G2 (D87 daya uji dari sebaran nol katalog tandingan). Dasarnya persetujuan Billy (20 Nov): "sepanjang dapat meningkatkan kualitas paper dan peluang ke top econ journal, saya akan setuju semuanya." Hanya Billy yang bisa membekukan PAP ini. Saat dibekukan, berkas ini disalin menjadi `PAP_v5.md`, hash SHA-256-nya dicatat di `PAP_v5.sha256` sebelum kode estimasi ditulis, lalu hash kode dicatat di `PAP_v5_kode.sha256` sebelum kode dijalankan.

PAP_v2, PAP_v3, PAP_v4, dan PAP_bulanan_v1 tidak diubah. A1/D22 tetap menjadi hasil pra-registrasi untuk pertanyaan "satu guncangan MMI ≥ VI". Draf `PAP_v5_draf_paparan_berulang.md` (17 Nov; desain frekuensi lawan intensitas, sejak 1990) tidak pernah dibekukan dan **digantikan** oleh berkas ini. Keputusan Billy sesudah draf itu (indeks promotor sebagai kontribusi, gempa sejak 2000, radius 100 km, bulanan, jarak hiposentral, tanpa MMI, TWFE sebagai penerapan) membuat desain draf lama tidak relevan lagi.

## 0. Yang sudah terlihat sebelum draf ini ditulis

**Hasil PODES dengan indeks promotor.** Semuanya eksploratif dan tercatat di `log_deviasi_v3.md`:
- D80–D83: hasil utama naskah v5, B11 dengan C × gelombang: −0,58 per SD (RI p 0,131, selang RI [−1,51; 0,20]); tanpa 2021: −0,26 (p 0,50).
- D84: daya (MDE 1,08 per SD, 31% rata-rata dasar) dan validasi ShakeMap serta eq_rep_any.
- D85: selisih pertama, bobot dCdH, saudara Allen, waktu paruh dan jendela.

**Luaran konflik baru, dengan ukuran paparan lain.** Kedua sumber sudah pernah dipasangkan dengan paparan berbasis MMI, dan hasilnya sudah terlihat:
- ACLED E27–E30 (8 Nov): +0,15 pp [−0,98; 1,29].
- Desain bulanan PAP_bulanan_v1 (13 Nov): SNPK +0,96 [−1,54; 3,46]; ACLED +0,48 [−0,33; 1,28]. Keluarga SNPK a_komunal di bawah ini memakai definisi m01 yang sama.
- d35: PODES lawan SNPK.

Jadi luaran ini **segar terhadap indeks, tetapi tidak segar terhadap gempa**. Naskah wajib menyatakannya. Korelasi dalam desa antara indeks promotor dan akumulasi ShakeMap adalah 0,72 (D84), sehingga hasil MMI lama memberi sebagian informasi tentang arah. Status konfirmatori di bawah adalah "konfirmatori terhadap indeks", bukan "luaran yang belum pernah dilihat".

**Susenas.** Belum pernah dipasangkan dengan paparan gempa apa pun. Yang sudah terlihat hanya sebaran per tahun tanpa paparan (QA s01) dan daya uji D87.

**Daya uji D87.** Dihitung dari koefisien luaran teramati pada paparan tandingan terekentering, tanpa paparan teramati. Tabelnya ada di `5. output/tables/p46_d87_mde.csv`. Pilihan di bawah memakai angka ini; tidak ada estimasi efek yang terlihat.

## 1. Pertanyaan

Apakah hubungan indeks paparan dengan konflik komunal yang terlihat di PODES muncul juga pada catatan konflik dari sumber lain? Sumber lain itu adalah media yang dikode SNPK dan ACLED, bukan laporan kepala desa. Lalu, lewat jalur ekonomi mana paparan bergerak di rumah tangga (Susenas)? PAP ini juga menguji apakah indeks mengukur guncangan yang dirasakan, menurut pelapor yang berbeda (rumah tangga).

## 2. Ukuran paparan (dikunci, sama dengan D83)

- **Indeks.** Gempa_it = Σ_{t'=t−180}^{t} e^{−θ(t−t')} Σ_k M_k / r_ik² · 1{jarak episentral ≤ 100 km}. Blok bulanan 30,4375 hari mundur dari tanggal acuan; θ = ln2/72; r hiposentral; ComCat M ≥ 5 sejak 1 Januari 2000; kernel `p17_kernel_tiga_v4.npz`.
- **Paparan harapan μ.** Rata-rata 2.000 katalog tandingan (permutasi tanggal awal rangkaian Gardner–Knopoff di dalam zona Slab2, seed 20261210). Paparan dalam regresi adalah z̃ = z − μ per SD z teramati di sampel estimasi masing-masing (aturan D83).
- **Indeks sekunder.** Saudara fisik Allen, Wald & Worden (2012), hanya dari katalog: Σ w · max(I − 4, 0), episentrum ≤ 100 km. μ-nya dihitung sendiri dengan seed dan skema yang sama.
- **Tanggal acuan** (sama dengan p46, D87):
  - Susenas: 1 Maret tahun t. Untuk 2012–2014 (triwulan tergabung) dipakai rata-rata paparan pada 1 Maret, 1 Juni, 1 September, dan 1 Desember.
  - ACLED dan SNPK: 1 Januari tahun t, sehingga seluruh jendela luaran tahun t jatuh sesudah tanggal paparan.
- **Batas katalog.** Katalog berakhir pada awal pencacahan PODES 2024; gempa terakhirnya 30 April 2024. Susenas 2025 tidak dipakai, dan katalog tidak diperpanjang.

## 3. Luaran, sampel, dan keluarga uji

Semua luaran adalah rata-rata atau indikator tingkat satuan CAS26-R atau kecamatan dari panel G1. Tahun tanpa butir dibiarkan kosong, tidak diisi nol. SNPK dan ACLED tidak pernah digabung.

### 3.1 Luaran primer (satu, tanpa koreksi uji berganda)

**K0. SNPK, tingkat kecamatan, indikator ≥ 1 kejadian a_komunal dalam tahun t** (konflik sumber daya, identitas, dan main hakim sendiri; definisi m01).
- Tahun 1998–2014. Paparan 1998–2000 nol untuk semua kecamatan dan semua tarikan, jadi tahun-tahun itu hanya mengidentifikasi efek tetap.
- 2.879 kecamatan, 36.518 kecamatan-tahun; rata-rata 22,0%; MDE 2,78 pp (13% rata-rata).

Alasan desain, tanpa melihat hasil:
1. Di antara sumber lain, konstruk ini paling dekat dengan "perkelahian massal" PODES.
2. Tautan kecamatan mencakup 88,6% kejadian a_komunal, sedangkan tautan satuan hanya 37,6%. Di tingkat satuan, nol berarti "tidak ada kejadian yang tertaut", bukan "tidak ada kejadian".
3. Daya relatifnya terkuat di antara luaran konflik: 13%, lawan 31% untuk PODES D83.

### 3.2 Keluarga sekunder (koreksi Westfall–Young di dalam keluarga, §5)

**K. Konflik, sumber lain.**
- K1: SNPK kecamatan b_konflik (semua konflik kekerasan).
- K2–K5: ACLED kecamatan a_komunal, a2_kerusuhan, b_kekerasan, c_protes, tahun 2015–2024.
- K6: Susenas korban_any, korban kejahatan rumah tangga. Pelapornya rumah tangga, dan tersedia di semua tahun kecuali 2018.

Catatan daya: MDE relatif ACLED kecamatan adalah 71% (a_komunal), 44%, 36%, dan 22%. Naskah melabeli K2 kurang daya apa pun hasilnya.

**M1. Biaya peluang dan pendapatan.** Luaran utama keluarga ini lexp (log pengeluaran per kapita nominal; 2012, 2013, 2015–2019). Luaran lainnya kerja_share, tani_share, dan food_share.

**M2. Sumber daya yang diperebutkan (bantuan).** Luaran utama keluarga ini bs_any (2014, 2017–2020, 2024). Luaran lainnya bs_pkh, bs_kks, dan bs_bpnt. Efek tetap tahun menyerap perubahan nasional dalam komposisi program.

**M3. Migrasi.** migran_kab_share, tahun 2012–2021 saja. Alasannya desain: penomoran butir berubah sejak 2022, dan efek tetap tahun hanya menyerap pergeseran tingkat nasionalnya.

**V. Validasi indeks oleh pelapor rumah tangga.** Ini bukan luaran mekanisme.
- V1: Kor 2017 bencana_alami ("dalam setahun terakhir pernah mengalami bencana alam"), potong lintang. Regresornya komponen indeks dari gempa dalam 12 bulan sebelum 1 Maret 2017, terekentering dengan μ komponen yang sama. Spesifikasi ini memakai efek tetap provinsi dan klaster kabupaten, tanpa efek tetap satuan. Butirnya mencakup banjir dan bencana lain, jadi hubungan yang lemah tidak dibaca sebagai kegagalan indeks.
- V2: bencana_trauma dengan spesifikasi yang sama.
- V3: lantai_tanah, atap_rapuh, dan rumah_milik pada panel 2014, 2017–2020, 2024. Catatan daya: MDE relatif atap_rapuh 71%.

### 3.3 Sampel

- **Konflik:** semua kecamatan yang memuat ≥ 1 satuan KRB di kernel, dengan paparan kecamatan = rata-rata indeks satuan KRB di kecamatan itu, seperti p46. Kecamatan yang hanya teramati satu tahun dibuang. Kepekaan yang dikunci: hanya kecamatan dengan ≥ 80% satuannya di KRB, karena luaran kecamatan juga mencakup desa di luar populasi indeks.
- **Susenas:** satuan KRB yang tertaut ke kernel dan teramati ≥ 2 tahun (39.721 satuan sebelum syarat itu). Kolom utama memakai sampel B11 dengan C lengkap (14.505 satuan tertaut), supaya sama dengan spesifikasi D83. Kolom tanpa C pada semua satuan KRB selalu ditampilkan di sampingnya.

## 4. Spesifikasi

### 4.1 Statis (utama untuk semua luaran panel)

y_it = α_i + λ_t + β · z̃_it + (C_i × λ_t)'γ + ε_it

- **Efek tetap:** satuan (Susenas) atau kecamatan (konflik), dan tahun.
- **C:** {k05, k08, log_pop, urban} × tahun, untuk Susenas di sampel B11.
- **Konflik:** C PODES 2005 tidak didefinisikan di tingkat kecamatan, jadi kolom utama konflik tanpa C. Kepekaan yang dikunci:
  - provinsi × tahun;
  - untuk SNPK saja: rata-rata luaran SNPK 1998–2000 × tahun, yaitu tingkat konflik sebelum indeks bernilai positif.
- **Estimasi:** tanpa bobot, FWL eksak untuk panel tak seimbang.
- **Galat baku:** klaster kabupaten.
- **Bentuk luaran:** indikator × 100 untuk konflik. Bentuk log(1 + jumlah) dilaporkan di lampiran.

### 4.2 Lag terdistribusi dan plasebo

Indeks dipecah menjadi komponen gempa per jendela tahunan di sekitar jendela luaran:
- **F (plasebo):** gempa dalam 12 bulan **sesudah** jendela luaran berakhir. Untuk konflik, itu tahun t+1. Untuk Susenas, 1 Maret t sampai 1 Maret t+1; untuk 2012–2014, 12 bulan sesudah 1 Desember.
- **C0:** gempa di dalam jendela luaran konflik (tahun t). Koefisiennya dilaporkan, tetapi tidak dipakai untuk aturan baca, karena urutan gempa dan kejadian di dalam tahun yang sama tidak diketahui. Susenas tidak punya C0, karena tanggal acuannya sudah awal pencacahan.
- **L0, L1, L2:** gempa dalam 12, 13–24, dan 25–36 bulan sebelum tanggal acuan.
- **Sisa:** stok yang lebih tua.

Setiap komponen terekentering dengan μ-nya sendiri dan dinyatakan per SD. Tahun terakhir setiap sumber (SNPK 2014, ACLED 2024, Susenas 2024) dibuang dari model ini, karena komponen F tidak teramati penuh.

### 4.3 Inferensi

- Inferensi utama adalah RI: 5.000 katalog tandingan (seed 20261212, tarikan yang sama dengan D83), p dua sisi, dan himpunan 95% dengan inversi uji di bawah efek konstan.
- RI bersyarat: 10% tarikan terdekat menurut jarak Mahalanobis pada vektor ketimpangan D83. Untuk kecamatan, vektornya adalah korelasi kemiringan paparan dengan rata-rata kecamatan k05, k08, dan log_pop.
- SE klaster kabupaten dilaporkan di samping.

### 4.4 Keseimbangan (dihitung sebelum membaca β; diagnostik dicetak lebih dulu di log)

Kemiringan z̃ per satuan atau kecamatan, sesudah efek tetap (dan C), diregresikan pada kovariat PODES 2005. Kovariatnya sama dengan D83: multi_ethnic, coastal, agri_main, st_kel, fac_pusk, fac_market, fac_sd_n, n_vil, crime_theft, crime_assault. Untuk kecamatan dipakai rata-ratanya. Dilaporkan R² gabungan beserta p RI.

## 5. Koreksi uji berganda

- K0 diuji sendirian.
- Di dalam setiap keluarga K, M1, M2, M3, dan V, p RI dikoreksi dengan Westfall–Young step-down max-|t|. Koreksinya memakai 5.000 tarikan yang sama secara bersamaan untuk semua luaran keluarga, sehingga korelasi antarluaran ikut diperhitungkan.
- Yang dilaporkan: p mentah dan p terkoreksi. Klaim di teks utama memakai p terkoreksi.
- Luaran utama keluarga (lexp di M1, bs_any di M2) tetap ikut dalam koreksi; status "utama" hanya menentukan urutan penyajian.

## 6. Aturan baca (dikunci sebelum hasil)

**K0, dengan indeks promotor:**
1. "Mendukung hubungan PODES": β K0 negatif, p RI < 0,05, plasebo F p RI ≥ 0,10, dan keseimbangan gabungan p RI ≥ 0,10.
2. "Berlawanan dengan PODES": β K0 positif dengan p RI < 0,05. Ini dilaporkan sama menonjolnya.
3. Selain itu: laporkan β, himpunan RI, dan rentang efek yang tersingkir dalam pp dan dalam % rata-rata. Kalimat "tidak ada efek" tidak dipakai. Patokannya adalah MDE 2,78 pp. Bila himpunan RI menyingkirkan efek sebesar −17% rata-rata (besaran D83), itu dinyatakan.
4. Plasebo atau keseimbangan gagal (p < 0,10): hasil apa pun disebut "tidak bisa ditafsirkan sebagai efek indeks" dan uji yang gagal disebut.

**Label kausal (hanya dari kolom utama, tidak pernah dari kepekaan).**
- K0 tanpa C: bila aturan 1 atau 2 terpenuhi, label "kausal di bawah asumsi desain". Asumsi desainnya: waktu awal rangkaian gempa dapat dipertukarkan di dalam zona Slab2, sehingga z̃ tidak berkorelasi dengan luaran potensial.
- Luaran Susenas di kolom B11 dengan C: bila syarat mekanisme di bawah dan keseimbangan p RI ≥ 0,10 terpenuhi, label "kausal bersyarat" (bersyarat pada C × tahun, seperti D83).
- Kepekaan yang lolos tidak bisa memberi label bila kolom utama gagal.
- Label yang tidak tercapai ditulis sebagai "estimasi tidak cukup tepat untuk klaim kausal", disertai rentang efek yang tersingkir.

**Ketergantungan pada 2020–2022.** Hanya relevan untuk ACLED dan Susenas; SNPK berakhir 2014. Varian tanpa 2020–2022 selalu dilaporkan. Klaim "tidak bergantung pada masa COVID" hanya ditulis bila varian itu bertanda sama dan titik estimasinya berada di dalam himpunan RI kolom utama.

**Mekanisme M1–M3.** Ditulis sebagai "konsisten dengan jalur X" hanya bila p Westfall–Young < 0,05 dan plasebo F p ≥ 0,10. Hasil di luar itu dilaporkan sebagai estimasi beserta MDE-nya. Tidak ada jalur yang disebut "teruji" atau "terbukti". Ini uji jalur pada luaran antara, bukan dekomposisi efek.

**Validasi V.** Indeks dinyatakan "tervalidasi oleh pelapor rumah tangga" bila V1 positif dengan p RI < 0,05. Hasil null dilaporkan dengan catatan cakupan butir (semua bencana alam).

**Indeks Allen.** Hanya untuk K0, lexp, dan bs_any. Dilaporkan di samping indeks promotor. Tidak dipakai untuk aturan baca, dan tidak bisa menggantikan hasil indeks promotor.

## 7. Kepekaan yang dikunci (semua dilaporkan, tidak ada yang lain)

1. Provinsi × tahun.
2. Tanpa 2020–2022.
3. Kecamatan ≥ 80% KRB (konflik).
4. Rata-rata SNPK 1998–2000 × tahun (SNPK).
5. Susenas tanpa C pada semua satuan KRB.
6. Susenas berbobot jumlah rumah tangga sampel per satuan.
7. Bentuk log(1 + jumlah) untuk konflik.
8. Indeks Allen untuk K0, lexp, dan bs_any.

Satuan tingkat (unit) untuk ACLED dan SNPK dilaporkan di lampiran sebagai deskriptif, karena tautan satuan SNPK 34% dan MDE ACLED satuan 52–85%.

## 8. Kode dan keluaran yang direncanakan

- Skrip `1. dofiles/p47_pap5_estimasi.py`. Skrip ini memeriksa hash `PAP_v5.md` terhadap `PAP_v5.sha256` dan berhenti bila berbeda. Fungsi kernel, μ, dan RI dipakai ulang dari p40/p41/p46 lewat reuse(), tanpa mengubahnya.
- Cek identitas: z dan μ pada tanggal pencacahan PODES harus sama dengan p40_mu_B11.parquet, dan baris rujukan D83 harus mereproduksi p41_estimasi.csv. Bila salah satu gagal, skrip berhenti.
- Keluaran: `5. output/tables/p47_*.csv` dan log `2. log/p47_pap5_estimasi.log`. Tabel naskah dihasilkan dari skrip (p45 diperluas atau p48).
- Uji jalan memakai tarikan kecil yang hanya mencetak N dan diagnostik keseimbangan, bukan β. Run penuh dijalankan sekali.

## 9. Deviasi

Analisis apa pun di luar §3–§7 dicatat di `log_deviasi_v3.md` sebelum dijalankan dan dilaporkan apa pun hasilnya. Kesalahan kode yang ditemukan sesudah run diperbaiki agar sesuai PAP ini. Perbaikannya dicatat sebelum run ulang, dan hasil sebelum perbaikan tetap tercatat.

## 10. Yang perlu diputuskan Billy sebelum pembekuan

1. Kolom utama Susenas: sampel B11 dengan C (sama dengan D83, MDE relatif 1,0–1,7 kali lebih besar), atau semua satuan KRB tanpa C. Draf ini memilih B11 dengan C demi konsistensi dengan hasil utama naskah.
2. K0 sebagai satu-satunya luaran primer. Alternatifnya ACLED a_komunal, yang lebih baru tetapi kurang daya (MDE 71%).
3. Membekukan.
