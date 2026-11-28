# Tahap B: rantai desain berbasis penugasan (v2)

Tanggal: 11 November 2026. Ditulis mengikuti `CLAUDE.md` bagian 3 dan Nasrudin slide 22, 34–35, sebelum PAP v2. Sasaran yang dinilai: Tier B (JDE) sebagai bawaan `publication-bar.md`; penilaian jujur peluangnya ada di bagian 8. Tidak ada luaran konflik yang dipasangkan dengan paparan selama penulisan berkas ini. Setiap angka eksposur di bawah dihitung dari `4. cleandata/episode.parquet`, `satuan_episode.parquet`, dan `jadwal_pencacahan.csv` saja (skrip sekali jalan di scratchpad, 11 Nov; tanpa kolom luaran). Angka hasil v1 yang dikutip berasal dari laporan di `quality_reports/` dan diberi label "dilihat".

Berkas ini bukan pra-registrasi buta. Data yang sama sudah dianalisis di PAP v1 (hasil beku 8–9 Nov 2026) dan di proyek-proyek sebelumnya. Bagian 1 mendaftar apa yang sudah dilihat, supaya pembaca bisa menilai sendiri pilihan mana yang berpotensi terbentuk oleh hasil. Satuan desa dan crosswalk sedang dipilih di Tahap A menurut tingkat atrisi; setiap tempat yang membutuhkannya ditandai `[CROSSWALK: diisi dari Tahap A]`.

## 1. Apa yang sudah dilihat sebelum rantai ini ditulis

Angka berikut dilihat di `PAP_v1.md`, `log_deviasi.md`, dua laporan wasit 8 Nov, ringkasannya, dan `main.tex` v1. Semuanya memakai crosswalk induk 2005 (CW2), satuan garis keturunan 2005 dengan agregasi maksimum atas anggota, T = MMI ≥ VII, C = IV–V di seluruh jejak gempa, satu gelombang pra dan satu gelombang sesudah, bobot sama per episode.

1. Estimand utama v1 pada 8 episode: −1,44 pp [−4,50; 1,62], p RI 0,41, dasar pra desa T 3,9%. Tanda negatif berasal dari Lombok 2018 (−6,5) dan Palu 2018 (−7,2); enam episode lain rata-rata +0,36 [−2,23; 2,95].
2. Pembanding provinsi yang sama memberi −0,74; tanpa Sumbar 2009 memberi −1,93; tiga episode yang jendelanya bebas COVID memberi +0,22 [−2,97; 3,41]; pembanding dicocokkan −1,39; bobot jumlah desa T −1,39; keanggotaan satuan tetap −1,88; bukan pesisir −2,67.
3. Plasebo pasangan gelombang tepat sebelum pasangan aktual −1,24, didorong Palu 2014→2018 (−12,6). Rata-rata semua sel plasebo sebelum gempa −0,09 (E59a). Lead studi peristiwa bertumpuk +1,68 per gelombang.
4. Kemiringan kontras atas beda level pra T−C di sel plasebo −0,92 [−1,33; −0,52]: beda level T−C hampir tidak bertahan antargelombang, sehingga kontras perubahan di satu pasangan didominasi pembalikan beda level pra (E59b). Beda level pra di pasangan aktual: Lombok +5,7, Palu +7,8, Maluku −13,2. Kontras yang distandardisasi menurut nilai pra: −1,56 [−4,00; 0,88].
5. Uji langsung COVID (E57): pasangan 2018→2021 pada desa lima episode lain −0,02 [−3,85; 3,81]; penjelasan COVID untuk Lombok dan Palu tidak didukung.
6. Tahap pertama (kepala desa melaporkan gempa dengan kerugian): +22,5 pp atas 8 episode; +32,0 untuk lima episode yang gempanya masuk jendela ingatan bencana gelombang sesudah; Sumbar 2009 −3,1 (patahan formulir nagari 2011); Lombok −4,4 dan Palu −15,9 (gempa di luar jendela bencana 2021).
7. Estimator staggered dengan pembanding tidak pernah terguncang (CS, BJS, dCdH, SA): efek rata-rata −0,6 sampai +0,3, tetapi plasebo pra-tren menolak (dCdH +2,93 [1,37; 4,49]; SA lead −4,52).
8. Mekanisme: P4 (pencurian vs penganiayaan) +1,0 [−7,0; 9,0]; pencurian − perkelahian +0,96 [−7,89; 9,80]; sebab "kekuasaan" −0,93 [−1,84; −0,02] (tidak lolos koreksi 6 uji); bantuan pusat jauh lebih sering sampai ke desa T (Yogyakarta 100% vs 29%, Sumbar 51% vs 1%). 2SLS jarak hiposentral: 0,00 per unit MMI, ±1,43 dengan klaster episode. ACLED 2015–2025: +0,15 [−0,98; 1,29].
9. Keseimbangan pra (E52): konflik pra 3,9% vs 4,5% (beda standar −0,04); riwayat konflik 15,3% vs 15,3%; desa T lebih sering pesisir (0,57) dan sedikit lebih besar (0,18).

Dua pelajaran yang membentuk v2 dan berasal dari hasil, bukan dari teori: (i) satu gelombang pra adalah ukuran yang sangat berisik untuk kecenderungan konflik desa, sehingga desain yang hanya memakai satu gelombang pra rentan terhadap pembalikan beda level pra; (ii) pembanding tidak pernah terguncang tidak sah untuk luaran ini. Keduanya ditulis terbuka di sini, dan pilihan yang dibuat karena keduanya ditandai di PAP sebagai "berinformasi hasil".

## 2. Mata rantai 1: aturan penugasan

Siapa yang menerima guncangan, kapan, dan mengapa. Gempa terjadi karena pelepasan tegangan di sesar atau zona subduksi. Penugasan "guncangan kuat ke desa i pada bulan t" terdiri dari tiga bagian yang berbeda sifatnya.

Waktu kejadian. Seismologi tidak bisa meramalkan bulan terjadinya gempa besar di sesar tertentu dalam rentang beberapa tahun. Bagian inilah yang plausibel acak: posisi gempa relatif terhadap jadwal pencacahan PODES (April–Juni, tiap 3–4 tahun) tidak ditentukan oleh konflik desa. Konsekuensinya, horizon antara gempa dan jendela ingatan gelombang sesudah (12 bulan sebelum pencacahan) bervariasi antarepisode karena kebetulan, 0–34 bulan.

Lokasi. Lokasi tidak acak. Sesar membentang di wilayah tertentu, sehingga wilayah rawan gempa bisa berbeda secara sistematis dalam tren konflik, kepadatan, urbanisasi, dan kehadiran negara. Karena itu desain tidak pernah membandingkan desa terguncang dengan desa yang tidak pernah terguncang di tempat lain. Hasil v1 (butir 7 di atas) menunjukkan konsekuensi empirisnya: pembanding tidak pernah terguncang gagal plasebo pra-tren.

Intensitas di dalam satu gempa. Untuk gempa tertentu, MMI di desa ditentukan oleh jarak ke bidang patahan, kedalaman, arah pecahan, dan kondisi tanah setempat. Tidak satu pun dipilih penduduk sebagai respons terhadap konflik baru-baru ini. Tetapi dua di antaranya berkorelasi dengan ciri desa yang tetap: amplifikasi tanah lunak terjadi di lembah, pesisir, dan kota, dan jarak ke episentrum berkorelasi dengan kedekatan ke pusat kegiatan. Keseimbangan v1 memperlihatkannya (pesisir 0,57 beda standar). Jadi intensitas di dalam gempa "as good as random" hanya sesudah memperhitungkan perbedaan tetap antardesa, yang diserap oleh pembedaan antargelombang, dan dengan asumsi bahwa perbedaan tetap itu tidak disertai perbedaan tren.

Apa yang tidak dipisahkan dari guncangan. Paket perlakuan "guncangan merusak" memuat semua hal yang datang bersama gempa dan menurun menurut jarak dari pecahan: kerusakan bangunan, korban jiwa, tsunami dan likuefaksi (Palu), tanah longsor, kedatangan bantuan, relawan, aparat, dan relokasi. Desain ini mengestimasi efek paket itu, bukan efek getaran semata, dan naskah harus mengatakannya.

## 3. Mata rantai 2: variasi pengidentifikasi

Variasi yang dipakai adalah gradien intensitas di dalam satu gempa: perubahan luaran antara gelombang pra dan gelombang sesudah pada desa yang terguncang merusak (T, MMI ≥ VII) dikurangi perubahan yang sama pada desa yang hanya merasakan gempa itu (C, MMI IV–V), di dalam episode yang sama. Dengan begitu, tren nasional, tren regional, guncangan makro (termasuk COVID-19 bila mengenai T dan C sama rata), dan perubahan formulir yang berlaku di wilayah yang sama terserap.

Yang diidentifikasi adalah efek diferensial, bukan efek total gempa. Desa C ikut mengalami gempa yang sama: merasakannya, mungkin menerima pengungsi, bantuan, atau pengalihan aparat. Setiap efek yang dialami seluruh jejak gempa, misalnya ketakutan kolektif atau respons pemerintah provinsi yang merata, hilang dari kontras. Jadi τ adalah "efek guncangan merusak relatif terhadap guncangan terasa", dan efek pada C sendiri dibaca dari perbandingan C terhadap cincin luar (MMI < IV, R), yang hanya mengidentifikasi efek "terasa relatif terhadap hampir tidak terasa".

Jumlah guncangan independen. Dari eksposur saja (tanpa luaran), episode 2005–2024 dengan sekurang-kurangnya satu satuan MMI ≥ VII dan dengan satuan IV–V ada 12. Yang punya ≥ 10 satuan T ada 9; yang jendela ingatan gelombang sesudahnya sepenuhnya di belakang gempa ada 8. Tabel berikut dihitung sebelum aturan pencemaran dan sebelum pembatasan provinsi, dari satuan garis keturunan 2005 saat ini (jumlah akan berubah dengan crosswalk Tahap A).

| ep | Gempa utama | Mag | MMI maks satuan | Pra→sesudah | Jendela sesudah, bulan sejak gempa | T (≥VII) | ≥VII,5 | ≥VIII | VI | C (IV–V) | R (<IV) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | Yogyakarta, 26 Mei 2006 | 6,3 | 7,49 | 2005→2008 | 11–23 | 28 | 0 | 0 | 295 | 1.968 | 13.369 |
| 84 | Sumatera Barat, 30 Sep 2009 | 7,6 | 8,05 | 2008→2011 | 6–18 | 550 | 216 | 88 | 840 | 6.252 | 3.312 |
| 121 | Pidie Jaya, 6 Des 2016 | 6,5 | 8,33 | 2014→2018 | 5–17 | 536 | 281 | 126 | 566 | 3.110 | 2.644 |
| 128 | Lombok, 28 Jul–25 Agu 2018 | 6,9 | 8,11 | 2018→2021 | 22–34 | 85 | 33 | 3 | 282 | 913 | 3.144 |
| 129 | Palu, 28 Sep 2018 | 7,5 | 8,21 | 2018→2021 | 20–32 | 215 | 128 | 43 | 166 | 1.377 | 4.708 |
| 148 | Cianjur, 21 Nov 2022 | 5,6 | 8,26 | 2021→2024 | 5–17 | 67 | 40 | 16 | 82 | 690 | 7.450 |
| 149 | Maluku (laut Banda), 9 Jan 2023 | 7,6 | 7,37 | 2021→2024 | 4–16 | 21 | 0 | 0 | 100 | 360 | 295 |
| 150 | Sumatera Utara, 24 Apr 2023 | 7,1 | 8,19 | 2021→2024 | 0–12 | 18 | 9 | 1 | 47 | 1.898 | 722 |
| 78 | Sulawesi Utara, 16 Nov 2008 | 7,4 | 7,04 | 2008→2011 | 17–29 | 2 | 0 | 0 | 171 | 805 | 1.604 |
| 94 | Jawa Tengah, 24 Apr 2011 | 6,1 | 7,16 | 2011→2014 | 23–35 | 4 | 0 | 0 | 27 | 904 | 647 |
| 114 | Maluku Utara, 27 Jul 2015 | 7,0 | 7,00 | 2014→2018 | 21–33 | 1 | 0 | 0 | 29 | 786 | 606 |
| 152 | Jawa Timur (Tuban), 22 Mar 2024 | 6,4 | 7,84 | 2021→2024 | −11–1 | 15 | 5 | 0 | 15 | 5.994 | 1.309 |

Nama tempat di kolom kedua adalah label kerja dari koordinat episode, belum diverifikasi ke nama resmi gempa; naskah memakai satu nama per episode. Dengan bobot sama, jumlah guncangan efektif adalah 8. Dengan bobot jumlah desa T, 1/HHI = 3,6: Sumbar, Aceh, dan Palu menyumbang 86% desa T. Inferensi di level episode harus memperhitungkan keduanya, dan naskah melaporkan keduanya.

Episode dengan 50 satuan VI atau lebih tetapi tanpa satuan VII (12 episode lagi, misalnya Bengkulu–Mentawai 2007, Aceh 2012) tidak masuk estimand utama. Mereka menjadi sampel perluasan untuk pita VI.

## 4. Mata rantai 3: asumsi

Asumsi utama (tidak bisa diuji langsung). Tanpa gempa, perubahan peluang desa T melaporkan perkelahian massal antara gelombang pra dan gelombang sesudah akan sama dengan perubahan pada desa C di episode dan provinsi yang sama. Ini tren paralel di dalam gempa.

Bagian yang bisa diuji:

1. Tren paralel sebelum gempa, dengan beberapa gelombang pra. Episode 2016–2023 punya 3–5 gelombang pra; Sumbar 1; Yogyakarta tidak punya (PODES 2003 dan 2000 hanya tertaut sebagian dan dicacah 2002/1999). Uji gabungan atas lead dilaporkan bersama daya ujinya terhadap tren linear yang akan menggeser τ sebesar 50% dan 100% dari dasar (Roth 2022), dan kepekaan HonestDiD (relative magnitudes) dilaporkan untuk setiap klaim. Lolos uji pra-tren bukan validasi.
2. Pertukaran pasangan gelombang (dasar inferensi randomisasi). Tanpa efek, kontras T−C di pasangan aktual dapat dipertukarkan dengan kontras di pasangan gelombang lain pada himpunan desa yang sama. v1 (E59a) memperlihatkan rata-rata sel plasebo sebelum gempa −0,09, mendukung pertukaran secara rata-rata, tetapi dengan sebaran lebar.
3. Pelaporan tidak berubah secara diferensial. Diuji lewat kontras isian kosong, kematian dalam perkelahian sebagai luaran yang lebih sedikit diskresinya, dan tahap pertama per pita MMI pada episode yang gempanya masuk jendela ingatan bencana.
4. Tidak ada limpahan ke C (SUTVA). Diuji lewat C vs cincin R, dan C dekat (provinsi sama) vs C jauh (provinsi lain di jejak yang sama).

Bagian yang tidak bisa diuji: ada atau tidaknya guncangan lain yang datang bersamaan dengan gempa dan menurun menurut jarak dari pecahan, selain yang dianggap bagian paket perlakuan; dan apakah perbedaan tetap T−C (pesisir, ukuran) disertai perbedaan tren yang baru muncul pada periode sesudah gempa. HonestDiD membatasi yang kedua secara kuantitatif, tidak mengujinya.

Asumsi tambahan untuk ANCOVA (pasangan pengapit). Bersyarat pada nilai luaran di gelombang pra dan episode, penugasan T tidak bergantung pada luaran potensial. Ini benar bila beda level pra T−C adalah kebetulan, salah bila beda itu permanen. DiD benar bila beda itu permanen, dan berisik bila kebetulan. Ding dan Li (2019) menunjukkan keduanya mengapit efek sebenarnya di bawah syarat monotonisitas; v2 melaporkan keduanya sebagai pengapit, dengan DiD sebagai utama (alasannya di bagian 7).

## 5. Mata rantai 4: pembanding

Pembanding utama: desa di episode yang sama dengan MMI IV–V (terasa, tidak merusak menurut definisi skala MMI) dan berada di provinsi yang memuat sekurang-kurangnya satu desa T episode itu. Tiga alasan:

1. Mereka mengalami gempa yang sama pada bulan yang sama, sehingga semua yang bergantung pada waktu kejadian relatif terhadap pencacahan identik.
2. Pemerintah provinsi adalah unit koordinasi tanggap darurat, BPBD, dan kepolisian daerah, sehingga respons kelembagaan umum (bukan yang menurun menurut jarak) sama untuk T dan C.
3. Patahan formulir PODES berlaku di tingkat provinsi: formulir nagari dan jorong 2011 berlaku untuk seluruh Sumatera Barat, sehingga T dan C episode Sumbar 2009 sama-sama mengalaminya. Dengan C seluruh jejak (v1), 6.252 desa C Sumbar sebagian besar berada di provinsi lain dengan formulir standar, dan patahan itu kolinear dengan perlakuan.

Pengungkapan: pembanding provinsi sama adalah uji ketahanan v1 dan hasilnya sudah dilihat (−0,74). Alasan 1–3 berdiri sendiri, tetapi pembaca berhak tahu bahwa pilihan ini tidak buta. Pembanding seluruh jejak (aturan v1) tetap dilaporkan sebagai perbandingan prapenentuan dan sebagai pembanding jauh dalam uji limpahan.

Ancaman terhadap pembanding, dan ujinya:

- Limpahan: pengungsi, bantuan, atau aparat berpindah ke desa terasa yang dekat. C dekat vs C jauh (provinsi lain) menguji ini; C vs R menguji apakah desa terasa sendiri berubah.
- Beda tren yang menetap: desa T lebih pesisir dan lebih besar. Diuji dengan lead pra-gempa, dibatasi dengan HonestDiD, dan dicek dengan kontras di dalam strata pesisir.
- Pita VI (6 ≤ MMI < 7) dikeluarkan dari T dan C agar klasifikasi salah di sekitar ambang tidak mencampur kelompok. Pita VI dilaporkan sebagai dosis tersendiri.

## 6. Mata rantai 5: estimand

Untuk siapa: desa Indonesia yang berada di jejak gempa yang menimbulkan guncangan merusak (MMI ≥ VII) pada 2005–2024, sebagaimana terwakili oleh 8 episode. Bukan "semua desa Indonesia", bukan "gempa di negara berkembang".

Margin: peluang kepala desa melaporkan sekurang-kurangnya satu perkelahian massal di desa dalam 12 bulan sebelum pencacahan. Luaran biner, estimator LPM; magnitudo dalam poin persen dan relatif terhadap rata-rata pra desa T.

Horizon: jendela 12 bulan yang berakhir pada awal pencacahan gelombang sesudah, yaitu bulan ke-h_e sampai h_e + 12 sesudah gempa, dengan h_e antara 0 (Sumatera Utara 2023) dan 22 (Lombok). Enam episode punya jendela yang dimulai pada bulan ke-0 sampai ke-11 (tahun pertama dan kedua sesudah gempa); dua (Lombok, Palu) dimulai pada bulan ke-20 dan ke-22 (tahun ketiga). Estimand utama merata-ratakan keduanya dan menyatakannya; pemisahan menurut horizon adalah analisis deskriptif yang ditetapkan sekarang, dengan catatan bahwa kedua episode berhorizon panjang adalah episode yang mendorong hasil v1.

Agregasi: rata-rata bobot sama atas episode dari kontras T−C. Bobot sama menjawab "apa yang terjadi sesudah sebuah gempa kuat"; bobot jumlah desa T menjawab "apa yang terjadi pada sebuah desa yang terguncang kuat" dan menjadi estimand sekunder.

Definisi satuan: `[CROSSWALK: diisi dari Tahap A]`. Bila satuan memuat lebih dari satu desa pada suatu gelombang, luaran satuan adalah rata-rata indikator atas desa anggota (pangsa desa anggota yang melapor), bukan maksimum, supaya pemekaran tidak menaikkan luaran secara mekanis. Pilihan ini berinformasi hasil (wasit 8 Nov, M7/M4), tetapi dasarnya pengukuran, bukan hasil.

## 7. Turnamen desain

Empat kandidat dinilai dengan kriteria yang ditetapkan di awal: (a) kesesuaian waktu perlakuan dengan jendela ingatan 12 bulan; (b) ketahanan terhadap pembalikan beda level pra (regresi ke rata-rata) ketika luaran biner langka dan persistensinya rendah; (c) kelokalan pembanding; (d) inferensi dengan sedikit guncangan; (e) apa yang diidentifikasi.

| Kandidat | Yang diidentifikasi | (a) waktu | (b) pembalikan level | (c) lokal | (d) inferensi | Catatan dari v1 (dilihat) |
|---|---|---|---|---|---|---|
| K1. DiD bertumpuk di dalam gempa, T vs C, satu gelombang pra dan satu sesudah | Efek diferensial merusak vs terasa pada jendela 12 bulan ke-h_e; kontrafaktual = perubahan C | Baik: pra dan sesudah ditetapkan dari jadwal pencacahan | Lemah bila hanya satu gelombang pra: beda level pra kebetulan dibalik; dengan RI pasangan plasebo, ini masuk varians, bukan bias, tetapi membuat estimasi titik sangat peka | Bisa dibuat lokal (provinsi sama) | RI di level episode, CV3, WCR; 8 guncangan | Estimand v1. −1,44; Lombok/Palu mendorong; plasebo pra −1,24; E59b kemiringan −0,92 |
| K2. ANCOVA: level sesudah pada T, bersyarat pada level pra (strata nilai pra) | Efek T pada level sesudah, di antara desa dengan riwayat pra sama; kontrafaktual = C dengan nilai pra sama | Sama dengan K1 | Kuat bila beda pra kebetulan; bias bila beda pra permanen (Ding–Li); lebih efisien bila autokorelasi rendah (McKenzie 2012) | Sama dengan K1 | Sama dengan K1 | Setara E59b(ii): −1,56; gagal di episode dengan beda level menetap (Maluku, Palu) |
| K3. Dosis MMI kontinu di dalam gempa (ΔY pada MMI, semua pita IV ke atas) | Kemiringan per unit MMI, dengan bentuk fungsional yang dipaksakan; memuat pita VI | Sama | Sama dengan K1 | Pembanding implisit = seluruh gradien | Sama | 2SLS jarak: 0,00 per MMI, ±1,43 (klaster episode); tidak lebih informatif per selisih T−C |
| K4. Panel bertahap, pembanding tidak pernah terguncang (CS, BJS, dCdH, SA) | Efek guncangan relatif terhadap tempat lain di Indonesia | Perlakuan menyerap; horizon campur | Pembanding banyak, tetapi lokasi gempa menjadi variasi | Tidak lokal | Klaster kabupaten (banyak), tetapi lokasi tidak acak | Plasebo pra-tren menolak (dCdH +2,93; SA −4,52) |

Keputusan: K1 sebagai desain utama, dengan tiga perbaikan yang semuanya bisa dibela ex ante, dan K2 sebagai pasangan pengapit yang dilaporkan di tabel yang sama.

Mengapa K1, bukan K2. Penugasan T di dalam gempa tidak sepenuhnya acak: desa T lebih pesisir dan lebih besar, dan di Palu desa T adalah inti kota. Perbedaan tetap seperti itu membuat beda level pra sebagian permanen, dan ANCOVA bias dalam keadaan itu. DiD membedakannya habis. Kelemahan DiD, yaitu kepekaan terhadap beda level pra yang kebetulan, adalah persoalan varians yang ditangkap oleh inferensi randomisasi pasangan plasebo, bukan bias. Keputusan ini sejalan dengan Nasrudin: pertanyaannya "variasi apa yang mengidentifikasi parameter", dan jawabannya tetap gradien di dalam gempa dengan perbedaan tetap diserap.

Mengapa K2 tetap dilaporkan. Karena beda level pra Lombok dan Palu hampir tidak bertahan di sel plasebo (E59b), kemungkinan bahwa sebagian beda itu kebetulan nyata. DiD dan ANCOVA mengapit efek sebenarnya (Ding dan Li 2019), dan naskah melaporkan keduanya di tabel utama. Aturan tafsirnya ditulis di PAP: bila keduanya setanda dan selang keduanya memuat nol, hasilnya null berbatas dengan batas dari selang yang lebih lebar; bila berbeda tanda, tanda efek tidak teridentifikasi.

Mengapa bukan K3. Dosis kontinu memaksakan linearitas dari IV ke IX dan memasukkan pita VI yang klasifikasinya paling rentan salah; selisih T−C yang tersirat tidak lebih presisi. Pita dosis (VI, VII, ≥ VIII, masing-masing vs C) dilaporkan sebagai analisis sekunder; kemiringan linear sebagai deskriptif.

Mengapa bukan K4. Lokasi gempa tidak acak, dan hasil v1 memperlihatkan konsekuensinya: pembanding tidak pernah terguncang gagal plasebo pra-tren pada luaran ini. Ini bukan sekadar hasil yang buruk; itu bukti bahwa asumsi K4 salah untuk data ini. K4 tidak dilaporkan sebagai estimasi tandingan, hanya disebut di naskah sebagai alasan desain di dalam gempa.

Tiga perbaikan pada K1 untuk v2:

1. Pembanding provinsi sama (bagian 5), dengan C seluruh jejak sebagai perbandingan prapenentuan dan pembanding jauh.
2. Semua gelombang pra yang tersedia masuk ke estimasi bertumpuk sebagai lead, untuk uji pra-tren dengan daya dan HonestDiD. Koefisien sesudah tetap sama dengan DiD satu pasangan (acuan = gelombang pra terakhir), sehingga estimand tidak berubah; yang bertambah adalah diagnostik dan kepekaan. Baseline rata-rata banyak gelombang pra (gaya imputasi BJS) ditolak sebagai utama karena memperbesar bias di bawah tren diferensial linear (jarak waktu ke baseline lebih panjang), walaupun lebih presisi di bawah guncangan transitori; ia dilaporkan sebagai ketahanan.
3. Luaran satuan = rata-rata atas desa anggota, bukan maksimum `[CROSSWALK: diisi dari Tahap A]`.

Satu hal yang tidak diubah walaupun hasilnya sudah dilihat: ambang T = MMI ≥ VII dan C = IV–V, karena keduanya mengikuti definisi skala MMI (VII = kerusakan ringan sampai sedang pada bangunan biasa; IV–V = terasa, tanpa kerusakan struktural).

## 8. Mata rantai 6: diagnostik

Yang direncanakan, masing-masing menjawab satu ancaman:

1. Keseimbangan pra pada kovariat bukan luaran (pesisir, pertanian, multietnis, kelurahan, fasilitas, penduduk 2005, jarak hiposentral) T vs C, per episode dengan bobot sama, beda standar. Tujuannya menunjukkan seberapa tidak seimbang datanya (Bellemare hlm 23).
2. Lead pra-gempa: uji gabungan, daya uji terhadap tren linear yang menggeser τ sebesar 50% dan 100% dasar, dan HonestDiD relative magnitudes dengan M̄ ∈ {0; 0,5; 1; 1,5; 2}; M̄ titik patah dilaporkan.
3. Pengapit ANCOVA (K2).
4. Plasebo waktu: kontras di semua pasangan gelombang bukan aktual, dipisah sebelum dan sesudah gempa; ini juga distribusi RI.
5. Tahap pertama: laporan gempa dengan kerugian per pita MMI (IV–V, VI, VII, ≥ VIII), hanya pada episode yang gempanya masuk jendela ingatan bencana gelombang sesudah (Yogyakarta 2006 di 2008; Sumbar 2009 di 2011; Pidie Jaya 2016 di 2018; Maluku dan Sumatera Utara 2023 di 2024). Cianjur Nov 2022 berada di luar kolom 2023 dan Jan–Apr 2024, Lombok dan Palu 2018 di luar kolom 2020 dan Jan–Mei 2021; untuk ketiganya tahap pertama tidak teramati, dan itu ditulis, bukan diklaim.
6. Galat pencatatan diferensial: kontras isian kosong; luaran kematian dalam perkelahian.
7. Limpahan: C dekat vs C jauh; C vs R.
8. Buang-satu-episode, dan rentangnya; ketergantungan pada satu episode disebut di abstrak bila rentang melintasi nol.
9. Jumlah klaster dan guncangan efektif (8 dengan bobot sama; 1/HHI dengan bobot desa).

## 9. Ancaman yang dibahas di naskah (Bellemare hlm 28–29)

Kausalitas terbalik. Konflik tidak menyebabkan gempa. Konflik bisa memengaruhi laporan kerusakan, karena itu perlakuan memakai MMI yang dimodelkan, bukan kerusakan yang dilaporkan; laporan dipakai hanya sebagai tahap pertama.

Heterogenitas tak teramati. Desa dekat pecahan lebih pesisir, lebih besar, dan kadang perkotaan; mereka bisa punya tren konflik berbeda. Ditangani lewat pembedaan, lead, HonestDiD, pengapit ANCOVA, dan kontras di dalam strata pesisir. Arah bias sisa: bila desa T berada di jalur konflik yang menurun (seperti yang tampak di Palu 2014→2018), τ bias ke bawah.

Galat ukur perlakuan. MMI dimodelkan dari data seismik dan, pada era real-time, laporan "Did You Feel It?" yang bergantung pada penduduk. Klasifikasi biner tidak punya galat klasik, jadi atenuasi tidak diklaim. Ditangani dengan: ambang alternatif (VI, VII,5), klasifikasi "pasti T" (mmi_mean − mmi_std ≥ 7), versi ShakeMap alternatif untuk gempa yang punya lebih dari satu, dan dosis per pita.

Galat ukur luaran. Laporan kepala desa, ya/tidak, 12 bulan terakhir; kata "di desa/kelurahan" baru ada sejak 2014; satuan multi-desa; formulir nagari 2011. Ditangani dengan agregasi rata-rata, keanggotaan tetap, pembanding provinsi sama, dan pengeluaran Sumbar sebagai ketahanan.

SUTVA. Limpahan ke C diuji (bagian 8 butir 7); limpahan antarwaktu dibatasi dengan aturan pencemaran ≥ VI dalam [awal jendela pra − 36 bulan, pencacahan sesudah].

Guncangan yang datang bersamaan. COVID-19 (jendela sesudah Lombok dan Palu; jendela pra tiga episode 2022–23), tsunami dan likuefaksi Palu, formulir nagari 2011. Masing-masing punya uji ketahanan di PAP; COVID juga punya uji langsung (pasangan 2018→2021 pada desa episode lain), yang di v1 tidak mendukung penjelasan COVID.

## 10. Keputusan yang bergantung pada Tahap A

1. Definisi satuan dan crosswalk `[CROSSWALK: diisi dari Tahap A]`; jumlah satuan per pita di tabel bagian 3 dihitung ulang.
2. Aturan agregasi luaran satuan multi-desa (rata-rata vs maksimum) hanya relevan bila Tahap A menghasilkan satuan multi-desa.
3. Crosswalk terbaik kedua dari Tahap A menjadi ketahanan "crosswalk alternatif".
4. Pemetaan peta KRB (berkas `0. dataset/gis/gempa bumi/kawasan rawan gempa/KRB - desa.dta`, kunci GADM gid_4 dan kode BPS cc_4 vintage yang belum dicek) ke satuan Tahap A, untuk moderator bahaya.
5. Keterkaitan PODES 2000/2003 (hanya bagian B, dicacah 1999 dan Agustus 2002) ke satuan Tahap A, untuk lead tambahan Yogyakarta dan Sumbar.

## 11. Hal di pipeline lama yang perlu dicek atau saya anggap keliru

1. Teks v1 menyebut MMI satuan sebagai maksimum titik grid; kode 04b menghitung rata-rata tertimbang luas (sudah dikoreksi di naskah 8 Nov, tetapi PAP v1 tidak menyebut cara agregasi). PAP v2 menyebutnya eksplisit.
2. Aturan ambiguitas v1 (episode dalam 61 hari sesudah awal pencacahan dibuang) membuang Jawa Tengah 2011 (4 satuan T, tidak material) dan tidak diperlukan untuk luaran berjendela 12 bulan; v2 menggantinya dengan aturan jendela sesudah utuh dan minimum 10 T, yang menghasilkan himpunan 8 episode yang sama.
3. Horizon ≥ 6 bulan di v1 adalah aturan ad hoc; aturan jendela sesudah sepenuhnya di belakang gempa lebih tepat sasaran dan hanya membuang Tuban 2024 (jendela memuat 11 bulan pra-gempa).
4. Inferensi RI v1 memakai selang normal (±1,96 SD plasebo), bukan inversi uji; batas bawahnya bisa di bawah batas yang mungkin (−3,9 pp). v2 melaporkan inversi Fisher.
5. Distribusi RI v1 memakai pasangan 2018→2021 sebagai destinasi plasebo untuk enam episode non-2018, padahal pasangan itu memuat masa COVID dan mungkin tidak dapat dipertukarkan dengan pasangan lain; v1 juga memakai undian plasebo yang jendela sesudahnya bisa memuat gempa episode itu sendiri (efek sesungguhnya masuk ke distribusi nol, walaupun aturan pencemaran biasanya membuang satuan itu). v2 mengecualikan pasangan yang memuat gempa episode dan melaporkan juga distribusi RI tanpa destinasi 2018→2021.
6. Pencocokan E47 memakai penduduk rata-rata semua gelombang 2005–2011 (sebagian pasca-gempa untuk Yogyakarta dan Sumbar); sudah dikoreksi di E58c (penduduk 2005). v2 hanya memakai kovariat gelombang 2005 atau gelombang pra.
7. Tahap pertama v1 diklaim untuk 8 episode walaupun hanya 5 yang teramati oleh kuesioner. v2 menyatakan cakupannya.
8. Luaran satuan v1 = maksimum atas anggota; pangsa satuan multi-desa naik dari 1,8% (2005) ke 11,9% (2024), dan satuan multi-desa melaporkan perkelahian 2,3 kali lebih sering (wasit WD, V-own). Ini bukan kesalahan kode, tetapi pilihan yang menaikkan luaran secara mekanis.
9. `indonesia_desain.py` menghitung horizon dengan 30,44 hari per bulan sedangkan 04d memakai 365,25/12; selisihnya kecil, tetapi v2 memakai satu konstanta.
10. Kerangka konseptual v1 mencantumkan P1–P3 yang hanya bisa diuji dengan data bulanan (UCDP) dan tidak bisa diuji dengan PODES; untuk paper Indonesia, kerangka harus ditulis ulang supaya hanya memuat prediksi yang diuji (`B_kerangka_konseptual.md`).

## 12. Penilaian tier yang jujur

Dengan 8 guncangan efektif, satu luaran ya/tidak per 3–4 tahun, dan MDE v1 sekitar 95–112% dari dasar, desain ini tidak akan mencapai Tier B kecuali ada data tambahan (SNPK 2005–2014 atau Updating 2019/2020, yang diputuskan tidak dibeli). Yang bisa dicapai dengan data yang ada adalah null berbatas yang tahan tren (HonestDiD), dengan pengapit, validasi, dan mekanisme deskriptif yang jujur: Tier C (World Development atau Journal of Development Studies). PAP v2 ditulis untuk membuat null berbatas itu kredibel, bukan untuk mengejar signifikansi.
