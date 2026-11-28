# Pre-Analysis Plan v3 (draf): Earthquakes and Communal Conflict: Evidence from Indonesian Villages

Paper 1 disertasi Billy Thandy Tulungen, Fakultas Ekonomi dan Bisnis, Universitas Indonesia. Draf 13 November 2026. Status: belum beku. PAP v3 adalah amandemen PAP v2 (beku 11 November 2026, `PAP_v2.md`, hash di `PAP_v2.sha256`); naskah ini ditulis utuh supaya bisa dibaca sendiri, dan semua yang tidak disebut di bagian 0 sama dengan PAP v2. Pembekuan dilakukan dengan menyalin naskah final ke `PAP_v3.md` dan mencatat SHA-256-nya di `PAP_v3.sha256`, oleh Claude atas delegasi Billy (keputusan 13 November 2026 di `keputusan_v3.md`), seperti PAP v1 dan v2; unggahan ke registri publik (OSF) dilakukan Billy. Sasaran penilaian tetap Tier B sebagai bawaan `publication-bar.md`; penilaian jujurnya Tier C (World Development), lihat bagian 13.

## 0. Perubahan dari PAP v2 dan apa yang sudah terlihat

PAP ini bukan pra-registrasi buta, dan lebih tidak buta daripada PAP v2. Data yang sama sudah dianalisis empat kali: proyek-proyek PODES sebelumnya (2025–Oktober 2026), PAP v1 (beku 8 November, hasil dikunci 9 November), PAP v2 (beku 11 November, hasil 11–12 November), dan baris ketahanan eksploratif pada crosswalk CAS26 beserta audit estimator (13 November). Hasil v3 tidak bisa diklaim konfirmatori. Yang bisa diklaim: setiap perubahan dari v2 punya alasan yang tidak bersumber dari kontras aktual, alasan itu ditulis di sini sebelum kode v3 menyentuh pasangan aktual, dan semua yang sudah terlihat diungkapkan.

### 0.1 Hasil yang sudah terlihat

Dari v1 dan proyek sebelumnya (rincian di `B_rantai_desain.md` bagian 1): estimand utama v1 −1,44 pp [−4,50; 1,62] pada dasar 3,9%, didorong Lombok dan Palu 2018; pembanding provinsi sama −0,74; tanpa Sumbar −1,93; tiga episode bebas COVID +0,22; pencocokan −1,39; keanggotaan tetap −1,88; kontras distandardisasi nilai pra −1,56; bobot desa −1,39; bukan pesisir −2,67; plasebo pasangan sebelumnya −1,24; lead bertumpuk +1,68; uji langsung COVID −0,02; tahap pertama +22,5; mekanisme P4 +1,0 [−7,0; 9,0]; sebab "kekuasaan" −0,93.

Dari v2 pada crosswalk CW2 (`C2_hasil.md`, `F_respons_wasit.md`, `log_deviasi_v2.md`): τ −0,47 pp, selang Fisher [−3,79; 2,68], p 0,78, dasar 3,57; τ^A −1,38 [−2,95; 0,83]; spesifikasi v1 −1,42; bobot n_T +0,91; CV3 SE 1,95 dengan selang t(6) [−5,25; 4,31]; WCR-C [−4,73; 4,46]; rentang buang-satu [−2,08; 0,68]; τ_e per episode (Yogyakarta +0,10; Sumatera Barat +9,16; Pidie Jaya −1,40; Lombok −4,59; Palu −7,38; Cianjur +0,47; Maluku +0,33); lead −2/−3/−4/−5 = +0,55/−0,31/−1,31/−2,17; Wald 0,59 (p 0,90); HonestDiD M̄ 0,5 [−6,88; 6,26] dan M̄ 1 [−10,83; 10,30]; tahap pertama F_T 50,6; seluruh tabel mekanisme, heterogenitas, dan ketahanan R1–R12; hasil eksploratif Tahap F (lead per episode, kemiringan pembalikan −0,92, plasebo pra-gempa saja, selang tak terpusat). Semua baris itu ada di `c02_estimasi.csv` dan sudah dibaca.

Dari CAS26 (`A3_tau_cas26.md`), yaitu partisi satuan yang sama dengan crosswalk PAP ini: τ −0,23 pp, selang Fisher [−2,97; 2,93], p 0,99, dasar 3,11; τ^A −1,69 [−3,01; 0,42]; spesifikasi v1 −1,23; bobot n_T +1,01; CV3 SE 1,90 dengan selang t(6) [−4,87; 4,41]; WCR-C Webb [−4,38; 4,55]; rentang buang-satu [−1,79; 0,88]; τ_e (Yogyakarta +0,10; Sumatera Barat +9,14; Pidie Jaya −1,39; Lombok −4,09; Palu −6,91; Cianjur +0,47; Maluku +1,07); lead −2/−3/−4/−5 = +1,84/+0,80/−0,69/−1,01; Wald 2,10 (p 0,55); HonestDiD kovarians RI M̄ 0,5 [−6,17; 5,89] dan M̄ 1 [−10,15; 9,30]; F_T 50,0. Berkas `c02_estimasi_CAS26.csv` memuat juga semua baris sekunder; baris itu tersimpan dan dianggap terlihat.

Dari audit estimator (`Z_audit_estimator.md`): implementasi ulang independen mereproduksi 77 dari 77 besaran; WCR-C Rademacher terenumerasi [−4,18; 4,65]; lead di bawah aturan §7 yang ketat (lead −3/−4/−5 = +0,85/−0,72/−1,00; Palu k=−3 +2,00); Wald dengan kovarians jackknife 4,97 (p 0,17 dengan acuan χ²); studi peristiwa komposisi tetap lima episode (lead −4/−3/−2 = −0,72/+0,54/+2,10; τ −1,71); HonestDiD satu lead M̄ 1 [−5,16; 6,90]; dekomposisi τ^A (ρ_C rata-rata 0,08; τ^A terpusat per episode −1,28; rentang rata-rata minimum dan maksimum per episode [−3,12; +1,20]); tabel estimator alternatif (tumpukan Wing et al. +1,01; tipe Callaway–Sant'Anna −0,85 sampai +2,12; tipe imputasi −1,61 dan −1,17; kemiringan MMI +0,02); Sumatera Barat +9,1 dengan 20 pembanding provinsi sama dan +1,8 dengan pembanding nasional.

Akibatnya, hampir semua angka yang akan dihasilkan run aktual v3 sudah diketahui sampai pembulatan: τ, τ^A, selang CV3, dan WCR-C tidak berubah oleh amandemen ini. Yang belum pernah dihitung pada pasangan aktual: uji pra-tren dan HonestDiD pada himpunan episode tetap dengan kovarians jackknife (bagian 7), baris R3 uji langsung dengan permutasi yang benar, baris heterogenitas riwayat dan R8 pencocokan sesudah perbaikan `riwayat()`, R11 dengan aturan lead yang ketat, R12 dalam definisi barunya, dan p CV3 untuk keluarga mekanisme.

### 0.2 Perubahan dan dasarnya

Tidak ada perubahan di bawah yang dipilih karena menggeser estimasi titik atau mempersempit selang. Perubahan inferensi melebarkan selang utama dari sekitar 5,9 pp menjadi sekitar 9,3 pp, berlawanan dengan kepentingan klaim.

| No. | Perubahan | Dasar (bukan kontras aktual) |
|---|---|---|
| 1 | Crosswalk utama: metode Cassidy, Merdikawati dan Velayudhan (2026) dijalankan ulang pada PODES kita (CAS26-R). Crosswalk terbaik kedua untuk R7: CW2, menggantikan B12. | Mutu data, dengan aturan Tahap A yang dipatok sebelum τ mana pun dihitung pada CAS26: atrisi kumulatif 0,31% lawan 0,45% (CW2), lolos pagar uji nama (99,68 / 0,32 / 0,25), satuan terbesar 10 desa basis lawan 67, kode dan data terbuka. Keputusan Billy 13 November diambil sesudah τ CAS26 terlihat; τ bergeser 0,24 pp ke arah nol dan selangnya tidak menyempit dalam satuan dasar. |
| 2 | Inferensi utama: jackknife CV3 atas episode dengan selang dan p t(E−1); WCR-C dilaporkan di sampingnya. Inferensi plasebo-waktu dihitung dengan enumerasi penuh dan diturunkan menjadi sebaran acuan. | Cakupan terukur tanpa menyentuh kontras aktual. Selang Fisher plasebo-waktu bernominal 95% mencakup 0,77 (0,80) pada sel plasebo data dan 0,84–0,89 pada simulasi terkalibrasi; sebabnya 4–5 sel acuan per episode. CV3 t(6) mencakup 0,947 dan 0,967–0,977. Enumerasi menghapus galat undian (bug B5). |
| 3 | MDE dihitung dari SE inferensi utama dengan nilai kritis t(E−1). | Konsistensi dengan butir 2; MDE naik dari 4,38 menjadi 5,45 pp. |
| 4 | Uji pra-tren dan HonestDiD memakai kovarians jackknife pada himpunan episode tetap; tidak ada kovarians plasebo untuk lead; HonestDiD berlabel kepekaan deskriptif; daya pra-tren dinyatakan terhadap dasar aktual. | Bug B1: penugasan plasebo tidak punya komposisi episode yang sama dengan lead aktual (lead −4 aktual rata-rata lima episode, di penugasan plasebo rata-rata 2,05), sehingga SD plasebo lead −4 sepuluh kali SD jackknife. Aljabar dan komposisi, bukan hasil. |
| 5 | Aturan lead di kode disamakan dengan bunyi PAP v2 §7 yang lebih ketat. | Bug B2: kode beku lebih longgar daripada teks beku. Teks yang dipegang. |
| 6 | R3 uji langsung COVID: permutasi label pasangan diimplementasikan. | Bug B3: kode beku meminjam sebaran τ untuk baris ini. |
| 7 | `riwayat()`: isian kosong tetap kosong; bendera kelurahan R2 diperlakukan sama. | Bug B4 dan aturan kosong bukan nol. |
| 8 | τ^A tidak lagi disebut pengapit; ia estimand sekunder dengan dekomposisi aljabarnya; aturan tafsir hanya bersandar pada τ. | Identitas aljabar yang diverifikasi di 36 dari 37 sel dan ρ_C ≈ 0,08 dari sel plasebo: τ^A hampir sama dengan beda level sesudah, dan urutan τ_e terhadap τ^A_e berganti tanda antarepisode. |
| 9 | R12 didefinisikan ulang (studi peristiwa komposisi tetap); R11 mengikuti aturan lead butir 5; WCR-S tidak dilaporkan; tabel estimator alternatif menjadi lampiran deskriptif prapenentuan. | R12 lama (kovarians jackknife) kini menjadi inferensi utama bagian 7. WCR-S identik dengan WCR-C di desain ini (p 0,9027 lawan 0,9028). Estimator alternatif diminta audit sebagai pengungkapan. |

Butir 8 perlu satu catatan kejujuran. Di CAS26 τ^A adalah angka yang paling dekat dengan "bukti awal efek negatif" (−1,69, p acuan 0,17). Menurunkannya dari peran pengapit membuang jalur itu; alasannya aljabar, tetapi arahnya memang menjauh dari klaim.

Empat pelindung PAP v2 terhadap jalur bercabang tetap berlaku: (a) alasan ex ante tiap pilihan tertulis (`B_rantai_desain.md` bagian 7 dan tabel di atas); (b) spesifikasi v1 dibawa sebagai perbandingan prapenentuan dan masuk tabel utama apa pun hasilnya; (c) semua analisis sekunder, mekanisme, heterogenitas, dan ketahanan didaftar di sini dengan aturan uji berganda; (d) analisis di luar daftar dicatat di log deviasi sebelum dijalankan dan dilaporkan apa pun hasilnya.

## 1. Pertanyaan

Apa yang terjadi pada konflik komunal desa sesudah guncangan gempa yang merusak, dibandingkan keadaan seandainya desa itu hanya merasakan gempa yang sama? Tujuannya kausal (Nasrudin slide 12). Kerangka konseptual (`B_kerangka_konseptual.md`) tidak memprediksi tanda efek rata-rata; ia memberi empat mekanisme dengan prediksi yang masing-masing diuji di bagian 10.

## 2. Tujuh unsur

| Unsur | Ketetapan |
|---|---|
| Unit | Satuan desa berjangkar 2005 menurut crosswalk CAS26-R (`4. cleandata/crosswalk_cassidy_v3.parquet`, SHA-256 963dfa9f…5164, tercatat di `CROSSWALK_v3.txt`) × gelombang PODES. Bila satuan memuat lebih dari satu desa pada suatu gelombang, luaran satuan adalah rata-rata indikator atas desa anggota. |
| Populasi | Desa Indonesia di jejak gempa 2005–2024 yang menimbulkan guncangan MMI ≥ VII pada sekurang-kurangnya 10 satuan, dan desa pembandingnya di provinsi yang sama. Kesimpulan tidak digeneralisasi ke desa di luar jejak atau ke gempa di negara lain. |
| Luaran | Indikator kepala desa melaporkan sekurang-kurangnya satu perkelahian massal di desa dalam 12 bulan sebelum pencacahan (bunyi per gelombang di bagian 3.1). |
| Perlakuan | Terguncang merusak: MMI rata-rata tertimbang luas di satuan ≥ 7 pada episode (maksimum atas gempa anggota episode). Pembanding: 4 ≤ MMI < 6. Pita 6 ≤ MMI < 7 dikeluarkan dari kontras utama. Waktu: gelombang pra = gelombang terakhir yang pencacahannya dimulai sebelum tanggal gempa utama; gelombang sesudah = gelombang berikutnya; jendela ingatan gelombang sesudah harus sepenuhnya sesudah tanggal kejadian terakhir episode. |
| Pembanding | Satuan IV–V di episode yang sama yang berada di provinsi yang memuat sekurang-kurangnya satu satuan T episode itu. |
| Horizon | Jendela 12 bulan yang berakhir pada awal pencacahan gelombang sesudah; dimulai h_e bulan sesudah gempa, h_e ∈ [0, 22] menurut jadwal. Dilaporkan per episode. |
| Estimand | Rata-rata bobot sama atas episode dari selisih T−C dalam perubahan peluang laporan perkelahian massal (persamaan 2). Estimand sekunder: bobot jumlah satuan T. |

## 3. Data dan pengukuran

### 3.1 Luaran utama: bunyi pertanyaan per gelombang

Diambil dari teks kuesioner desa (`00. input/PODES/.../*.pdf`, pdftotext 11 Nov 2026). Variabel `conf_any` di `podes_desa_gelombang.parquet` (02a).

| Gelombang | Butir | Bunyi (verbatim) | Jawaban |
|---|---|---|---|
| 2005 | R1202a | "Apakah pernah terjadi perkelahian massal selama setahun terakhir" | Ya 1 / Tidak 2 |
| 2008 | R1201a | "Apakah pernah terjadi perkelahian massal selama setahun terakhir?" | Ya 1 / Tidak 2 |
| 2011 | R1301a | "Kejadian perkelahian massal selama setahun terakhir :" | Ada 1 / Tidak ada 2 |
| 2014 | R1301a | "Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir :" | Ada 1 / Tidak ada 2 |
| 2018 | R1301a | "Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir:" | Ada 1 / Tidak ada 2 |
| 2021 | R1301a | "Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir:" | Ada 1 / Tidak ada 2 |
| 2024 | R1301a | "Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir:" | Ada 1 / Tidak ada 2 |

Dua patahan rumusan yang ditangani di desain, bukan ditemukan sesudah hasil: frasa "di desa/kelurahan" baru ada sejak 2014 (pasangan 2005→2008, 2008→2011 memakai rumusan tanpa lokasi; Pedoman 2011 mendefinisikan perkelahian yang terjadi di desa), dan Sumatera Barat 2011 memakai formulir nagari dengan jawaban nagari = ada bila salah satu jorong melapor. Pembanding provinsi sama membuat kedua patahan dialami T dan C bersama; Sumbar 2009 juga dikeluarkan sebagai uji ketahanan.

Luaran tambahan (bunyi dan ketersediaan): jenis perkelahian dan jumlah kejadian per jenis (2008+), korban meninggal (semua gelombang; `conf_death_any`), sebab utama perkelahian (2008+; kode "ketidakpuasan kebijakan" hanya 2011+), pencurian (`crime_theft`, "Pencurian", semua gelombang), penganiayaan (`crime_assault`, "Penganiayaan/kekerasan" 2005–2008, "Penganiayaan" 2011+), pencurian dengan kekerasan (2011+, menggantikan "perampokan"), laporan gempa dengan kerugian (`eq_rep_any`), bantuan bencana per sumber (2008 R514, 2011 R602b), jumlah musyawarah desa tahun sebelumnya (`musy_n`, 2018+), warga lebih dari satu suku/etnis (`multi_ethnic`, semua gelombang, bunyi sedikit berbeda), pesisir, pertanian, kelurahan, penduduk (2005–2011 saja).

### 3.2 Jadwal pencacahan dan jendela ingatan

Dari `4. cleandata/jadwal_pencacahan.csv` (sumber per gelombang tercantum di sana; 2005 belum terverifikasi dari dokumen BPS primer).

| Gelombang | Awal pencacahan | Jendela perkelahian massal (12 bulan) | Jendela bencana alam |
|---|---|---|---|
| 2005 | 1 Apr 2005 (bulan terverifikasi, hari diasumsikan) | Apr 2004–Apr 2005 | 3 tahun terakhir |
| 2008 | 24 Apr 2008 (s.d. 24 Mei) | Apr 2007–Apr 2008 | 3 tahun terakhir |
| 2011 | 1 Apr 2011 | Apr 2010–Apr 2011 | Jun 2008–saat pencacahan (Pedoman) |
| 2014 | 1 Apr 2014 | Apr 2013–Apr 2014 | kolom 2011, 2012, 2013 |
| 2018 | 1 Mei 2018 (s.d. 30 Mei) | Mei 2017–Mei 2018 | kolom 2015, 2016, 2017 |
| 2021 | 1 Jun 2021 (s.d. 30 Jun) | Jun 2020–Jun 2021 | kolom 2020 dan Jan–Mei 2021 |
| 2024 | 2 Mei 2024 (s.d. 31 Mei) | Mei 2023–Mei 2024 | kolom 2023 dan Jan–Apr 2024 |

Jendela dipatok pada hari pertama pencacahan; pencacahan berlangsung sekitar satu bulan, sehingga jendela sebenarnya bergeser ±1 bulan antardesa. Tidak ada tanggal wawancara per desa. Masa COVID-19 ditetapkan Mar 2020–Des 2021.

### 3.3 Paparan

ShakeMap USGS (ComCat, versi pilihan per gempa): MMI satuan = rata-rata tertimbang luas pada grid yang disupersampel (~185 m), dengan nilai titik untuk satuan yang lebih kecil dari satu subsel atau hanya berlokasi titik. Episode: gempa dengan ≥ 1 satuan MMI ≥ 6, digabung bila ≤ 60 hari dan ≤ 100 km dari pusat episode, atau ≤ 400 km bila ≤ 2 hari. Paparan satuan di episode = maksimum MMI atas gempa anggota. Tanggal episode = tanggal gempa utama; "kejadian terakhir" = tanggal gempa anggota terakhir.

Paparan untuk satuan CAS26-R tidak dibangun ulang: ia sudah dibangun pada 13 November untuk partisi yang sama (`c11_peta_cas26.py`, `c11_mmi_cas26.py`, `c11_episode_cas26.py`, `c11_mmi_alt_titik_cas26.py`; poligon HDX 2020 dilebur per satuan, 99,47% satuan berpoligon; 2.114 gempa; 153 episode dengan himpunan gempa yang identik dengan CW2). Kode v3 memeriksa hash kelima berkas itu, memeriksa bahwa partisi dan nomor satuan `crosswalk_cassidy_v3` identik dengan partisi A2 pada seluruh 558.468 rekaman kita, dan memeriksa bahwa cakupan satuan sama persis dengan semesta paparan (70.126 satuan).

### 3.4 Satuan dan crosswalk

Crosswalk mengikuti metode Cassidy, Merdikawati dan Velayudhan (2026): setiap gelombang ditautkan ke crosswalk resmi BPS lewat kode dan nama, koreksi manual penulis dipakai bila crosswalk resmi kosong atau salah, dan sisa desa PODES 2005 dan 2008 dicocokkan dengan nama mirip di dalam kode yang sama (`reclink2`, skor minimum 0,97). Kode terbitan mereka dijalankan ulang pada berkas PODES kita untuk 2005, 2008, 2011, 2014, 2018, 2021, dan 2024, dengan perubahan hanya sejauh yang dituntut format berkas (`A4_crosswalk_cassidy_v3.md`; diff lengkap tersimpan). Hasilnya sama dengan lineage terbitan untuk semua rekaman yang kita miliki (kesesuaian 100% di 21 pasangan gelombang); satu-satunya selisih adalah PODES 2005 Nias (656 desa), yang tidak ada di data kita.

Lineage mereka memberi satu baris per desa mutakhir dan mengulang rekaman induk sebelum pemekaran. Supaya setiap rekaman terhitung tepat sekali, baris lineage yang berbagi rekaman PODES digabung menjadi satu satuan (komponen terhubung). Satuan adalah kelompok desa terkecil yang wilayah gabungannya dapat dilacak melalui setiap pemekaran dan penggabungan 2005–2024.

Atrisi, dengan definisi Tahap A dan basis 69.957 desa PODES 2005: 214 desa (0,31%) berada di satuan yang tidak teramati di sekurang-kurangnya satu gelombang 2008–2024, 156 di antaranya sudah hilang pada 2008; satu desa basis tidak punya satuan. Ke-69.956 desa bersatuan membentuk 69.470 satuan; 98,91% desa basis sendirian di satuannya; satuan terbesar memuat sepuluh. Pangsa satuan beranggota lebih dari satu naik dari 0,4% (2005) menjadi 11,6% (2024) karena pemekaran, jadi aturan rata-rata anggota berlaku.

Cakupan satuan: satuan yang memuat rekaman PODES 2005 kita, ditambah satuan keturunan 656 desa Nias yang pencacahan PODES 2005-nya terpisah (ada di lineage terbitan, tidak ada di berkas kita). Satuan Nias teramati sejak 2008 dan tidak pernah masuk pasangan yang berawal 2005; perlakuan ini sama dengan `in_2005_unit` CW2 di PAP v2. Baris Papua yang satuannya tidak punya rekaman PODES 2005 berdata tidak masuk sampel. Jumlah satuan dalam cakupan 70.126.

Dua desa Sumba Timur (2005) dan 32 desa Puncak Jaya (2008) punya rekaman menurut crosswalk tetapi tidak punya baris luaran di berkas luaran kita; mereka masuk sebagai anggota dengan semua butir kosong, sehingga di bawah aturan ketat satuannya kosong pada gelombang itu.

Crosswalk terbaik kedua untuk R7 adalah CW2 (garis keturunan desa BPS 2005 buatan sendiri, crosswalk utama PAP v2; atrisi kumulatif 0,45%), dengan sampel dan paparan persis seperti di rantai beku PAP v2. Luaran satuan multi-desa = rata-rata atas desa anggota, dengan syarat semua anggota tidak kosong (aturan ketat); versi longgar (rata-rata atas anggota yang mengisi) sebagai ketahanan. Jumlah anggota per gelombang (`n_vil`) disimpan. Riwayat 2000 dan 2003 (hanya untuk heterogenitas riwayat dan pencocokan R8 pada pasangan berawal 2005) diambil dari satuan CW2 induk desa anggota 2005; 22 satuan punya lebih dari satu induk dan memakai rata-ratanya.

### 3.5 Data kosong

Kosong bukan nol. `conf_any` kosong tetap kosong; satuan-gelombang dengan luaran kosong tidak masuk kontras pasangan itu dan tidak diimputasi. Jumlah per jenis di dalam gerbang "ada" yang kosong pada 2008 dibaca 0 (formulir 2008 hanya menyimpan nilai positif, didokumentasikan di 02a); pada gelombang lain tetap kosong. Isian bantuan bencana 2008/2011 bernilai 0 bila tidak ada bencana (nol struktural). Galat pencatatan diferensial diuji (bagian 12, R10). Satuan tanpa lokasi (geo_src = none) tidak punya paparan dan tidak masuk sampel.

## 4. Aturan pemilihan episode

Aturan ini hanya memakai eksposur dan jadwal pencacahan, dan tidak berubah dari PAP v2.

1. Episode dengan tanggal gempa utama sesudah awal pencacahan 2005 dan sebelum awal pencacahan 2024.
2. Gelombang pra = gelombang terakhir yang awal pencacahannya mendahului tanggal gempa utama; gelombang sesudah = gelombang berikutnya.
3. Jendela ingatan 12 bulan gelombang sesudah dimulai pada atau sesudah tanggal kejadian terakhir episode.
4. Sekurang-kurangnya 10 satuan T (MMI ≥ 7) dan 10 satuan C (4 ≤ MMI < 6, provinsi sama) sesudah aturan pencemaran (butir 6).
5. Satuan di DKI Jakarta dikeluarkan dari semua sampel (patahan formulir kelurahan 2005–2008).
6. Pencemaran: satuan dibuang dari episode e untuk pasangan (pra, sesudah) bila episode lain mengguncangnya MMI ≥ 6 dalam [awal jendela ingatan pra − 36 bulan, awal pencacahan sesudah]. Aturan untuk observasi lead ada di bagian 7.

Pada CAS26-R, aturan 1–6 (`D1_tabel_episode_v3.csv`, dihitung dari eksposur dan jadwal saja) menghasilkan tujuh episode utama yang sama dengan PAP v2. Satuan T dan C (provinsi sama) sesudah pencemaran: Yogyakarta 2006 28/1.967; Sumatera Barat 2009 449/20; Pidie Jaya 2016 538/2.462; Lombok 2018 87/206; Palu 2018 228/484; Cianjur 2022 67/685; Maluku 2023 21/273. Sumatera Utara 2023 gugur pada aturan 4 (7 satuan T sesudah pencemaran) dan masuk sampel perluasan VI bersama Sulawesi Utara 2008, Jawa Tengah 2011, Maluku Utara 2015, dan episode 20 Desember 2015; perluasan R4 karena itu memuat 12 episode (11 pada CW2). Tuban 2024 dibuang aturan 3. Sumatera Barat 2009 lolos aturan 4 dengan tepat 20 satuan C provinsi sama; 3.043 satuan IV–V lainnya berada di provinsi lain dan hanya masuk pembanding jauh (M-C, R8). Spesifikasi v1 (bagian 5.4) memakai himpunan dan aturan v1, yaitu delapan episode termasuk Sumatera Utara 2023.

Dua hal diungkapkan. Hari pertama pencacahan PODES 2005 (1 April) belum terverifikasi dari dokumen BPS primer, dan gempa Nias 28 Maret 2005 (2.883 satuan ≥ VII) terjadi empat hari sebelumnya; statusnya sebagai gempa pra-panel bergantung pada asumsi itu. Tidak ada episode utama yang gempanya jatuh dalam 45 hari dari awal pencacahan mana pun.

## 5. Desain, estimand, dan estimator

Notasi: i satuan desa, e episode, w gelombang; $w_e^-$ gelombang pra dan $w_e^+$ gelombang sesudah episode e; $Y_{iw} \in [0,1]$ luaran (indikator, atau pangsa anggota untuk satuan multi-desa); $D_{ie} = 1$ untuk satuan T dan 0 untuk satuan C; $\mathcal{T}_e$ dan $\mathcal{C}_e$ himpunan T dan C bersih episode e; E = jumlah episode utama.

### 5.1 Estimand utama

$$\Delta Y_{ie} = Y_{i w_e^+} - Y_{i w_e^-} \tag{1}$$

$$\tau_e = \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{T}_e] - \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{C}_e], \qquad \tau = \frac{1}{E}\sum_{e=1}^{E} \tau_e \tag{2}$$

Hipotesis nol: $\tau = 0$, dua sisi. τ adalah efek diferensial guncangan merusak relatif terhadap guncangan terasa pada peluang laporan perkelahian massal di jendela 12 bulan ke-$h_e$ sesudah gempa, dirata-ratakan atas gempa dengan bobot sama.

### 5.2 Estimator utama: LPM pada selisih pertama di dalam episode

Setiap $\tau_e$ diestimasi sebagai koefisien OLS dalam model probabilitas linear pada selisih pertama,

$$\Delta Y_{ie} = \alpha_e + \tau_e D_{ie} + \varepsilon_{ie}, \qquad i \in \mathcal{T}_e \cup \mathcal{C}_e, \tag{3}$$

yang identik dengan selisih rata-rata di (2). Estimasi dilakukan per episode lalu dirata-ratakan; tidak ada kontrol kovariat di spesifikasi utama. Kovariat 2005 hanya dipakai di tabel keseimbangan dan di ketahanan.

Lead diestimasi sebagai selisih panjang berpasangan, bukan dari regresi efek tetap dua arah. Untuk $k \le -2$,

$$\beta_k^e = \mathbb{E}[Y_{i, w_e^- + k + 1} - Y_{i w_e^-} \mid \mathcal{T}_e^k] - \mathbb{E}[Y_{i, w_e^- + k + 1} - Y_{i w_e^-} \mid \mathcal{C}_e^k], \qquad \bar\beta_k = \frac{1}{E_k}\sum_e \beta_k^e, \tag{4}$$

dengan $\mathcal{T}_e^k, \mathcal{C}_e^k$ satuan T dan C bersih episode e yang gelombang lead-nya lolos aturan lead bagian 7 dan teramati di kedua gelombang. Setiap lead punya sampel satuannya sendiri; komposisinya (satuan per episode per lead) ditabelkan. PAP v2 menulis (4) sebagai regresi efek tetap satuan×episode dan episode×gelombang; kode beku v2 sebenarnya menghitung selisih berpasangan ini, dan pada tumpukan tak seimbang keduanya berbeda untuk lead (audit bagian 2). PAP v3 menulis estimator apa adanya. Jumlah lead yang tersedia: Yogyakarta 0; Sumatera Barat 1; Pidie Jaya 3; Lombok dan Palu 4; Cianjur dan Maluku 5.

### 5.3 Estimand sekunder: kontras level bersyarat laporan pra

$$\tau_e^{A} = \sum_{s \in \{0,1\}} \pi_{es}^{T}\Big( \mathbb{E}[Y_{i w_e^+} \mid \mathcal{T}_e, S_{ie} = s] - \mathbb{E}[Y_{i w_e^+} \mid \mathcal{C}_e, S_{ie} = s] \Big), \qquad \tau^{A} = \frac{1}{E}\sum_e \tau_e^{A}, \tag{5}$$

dengan $S_{ie} = \mathbb{1}[Y_{i w_e^-} > 0]$ dan $\pi_{es}^T$ pangsa satuan T episode e di strata s. Strata tanpa T atau tanpa C dibuang dan bobot dinormalisasi ulang; untuk satuan multi-desa strata tetap $Y > 0$. τ^A adalah kontras T−C pada level luaran gelombang sesudah, di antara satuan dengan status laporan pra yang sama. PAP v2 menyebutnya pengapit; PAP v3 tidak, karena untuk luaran biner berlaku

$$\tau_e^A = L_{1e} - (p_{Te} - p_{Ce})\,\rho_{Ce}, \qquad \tau_e = L_{1e} - L_{0e}, \tag{5a}$$

dengan $L_{1e}$ dan $L_{0e}$ beda level T−C di gelombang sesudah dan pra, $p_{Te}, p_{Ce}$ pangsa satuan ber-$Y_{pra} > 0$, dan $\rho_{Ce} = \mathbb{E}[Y_{i w^+} \mid \mathcal{C}_e, S=1] - \mathbb{E}[Y_{i w^+} \mid \mathcal{C}_e, S=0]$. Pada sel plasebo ρ_C rata-rata 0,08: indikator tertinggal satu gelombang hampir tidak memprediksi luaran, sehingga τ^A mengurangi sekitar 8% dari beda level pra sedangkan τ mengurangi seluruhnya. τ^A karena itu memuat beda level T−C yang menetap per episode, dan urutan τ_e terhadap τ^A_e ditentukan tanda $(p_{Te} - p_{Ce})$ yang berganti antarepisode. Yang dilaporkan: τ^A dengan inferensi bagian 6; komponen (5a) per episode; τ^A terpusat (dikurangi rata-rata τ^A sel plasebo episode itu); dan rentang [rata-rata minimum, rata-rata maksimum] dari pasangan (τ_e, τ^A_e) per episode. Tidak ada aturan tafsir yang bersandar pada τ^A (bagian 14.2).

### 5.4 Perbandingan prapenentuan: spesifikasi v1

Estimand (2) dihitung menurut PAP v1 §4: pembanding C = semua satuan IV–V di jejak episode (tanpa pembatasan provinsi), luaran satuan = maksimum atas desa anggota, aturan episode v1 (ambiguitas 61 hari, ≥ 10 T, horizon ≥ 6 bulan), pencemaran v1. Spesifikasi ini dihitung pada CAS26-R dan masuk tabel utama apa pun hasilnya; versinya pada CW2 dilaporkan di R7. Hasil yang sudah terlihat: −1,44 (v1), −1,42 (CW2), −1,23 (CAS26).

### 5.5 Dosis per pita (sekunder)

$$\tau_e^{b} = \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{B}_{e}^{b}] - \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{C}_e], \quad b \in \{\text{VI}, \text{VII}, \text{VIII+}\}, \tag{6}$$

dengan $\mathcal{B}^{VI}_e$ satuan 6 ≤ MMI < 7, $\mathcal{B}^{VII}_e$ 7 ≤ MMI < 8, $\mathcal{B}^{VIII+}_e$ MMI ≥ 8, pembanding C yang sama. Rata-rata atas episode yang punya ≥ 10 satuan di pita itu. Kemiringan linear ΔY pada MMI (semua pita IV ke atas, efek tetap episode, bobot 1/n_e) dilaporkan sebagai deskriptif, bukan sebagai estimand; rata-rata bobot sama dari kemiringan per episode dilaporkan di lampiran estimator alternatif (bagian 12.1).

### 5.6 Pilihan yang berinformasi hasil

Pilihan berikut mungkin terbentuk oleh apa yang sudah dilihat, walaupun alasannya ex ante atau berbasis mutu data: pembanding provinsi sama (dilihat −0,74 di v1), luaran rata-rata anggota (dilihat −1,88 untuk keanggotaan tetap), crosswalk CAS26-R (dipilih sesudah τ CAS26 terlihat), dan seluruh perubahan inferensi bagian 0.2 (dipilih sesudah selang Fisher dan CV3 pada pasangan aktual terlihat). Naskah menyebut semuanya. Yang tidak diubah sejak v1: ambang VII dan IV–V, bobot sama per episode, aturan pencemaran 36 bulan, dan himpunan episode v1.

## 6. Inferensi

Jumlah guncangan independen adalah jumlah episode, bukan jumlah satuan. Dilaporkan: E = 7, jumlah satuan T dan C per episode, dan jumlah guncangan efektif dengan bobot satuan $1/\sum_e s_e^2$ ($s_e$ pangsa satuan T episode e; sekitar 3,6, karena Pidie Jaya dan Sumatera Barat memuat 69% satuan T).

### 6.1 Inferensi utama: jackknife atas episode (CV3)

Untuk setiap estimand yang berupa rata-rata (berbobot) atas episode,

$$\mathrm{SE}_{CV3} = \sqrt{\frac{E-1}{E}\sum_{e}\big(\hat\theta_{(-e)} - \bar{\hat\theta}_{(\cdot)}\big)^2}, \tag{6a}$$

dengan $\hat\theta_{(-e)}$ estimasi tanpa episode e. Selang 95% = $\hat\theta \pm t_{0{,}975;\,E-1}\,\mathrm{SE}_{CV3}$ dan p dua sisi dari $t = \hat\theta / \mathrm{SE}_{CV3}$ pada sebaran t(E−1), dengan E jumlah episode yang menyumbang ke estimand itu. Untuk rata-rata bobot sama, SE ini sama dengan simpangan baku kontras episode dibagi √E. Semua pernyataan "menyingkirkan" di naskah memakai selang ini. Estimand dengan kurang dari tiga episode tidak diberi SE.

Di samping CV3 dilaporkan wild cluster bootstrap terbatas (WCR-C) pada regresi bertumpuk (3) dengan bobot 1/(2n_Te) untuk T dan 1/(2n_Ce) untuk C (koefisien gabungan = rata-rata bobot sama τ_e) dan klaster episode: bobot Webb dengan 9.999 ulangan (seed 20261111), dan bobot Rademacher yang dienumerasi penuh (128 vektor tanda untuk tujuh klaster). WCR-C dilaporkan untuk τ dan ketiga uji mekanisme M-A sampai M-C. WCR-S tidak dilaporkan: dengan hanya efek tetap episode di model terbatas, ia identik dengan WCR-C di desain ini. Bila selang CV3 dan WCR-C berbeda, naskah melaporkan keduanya dan memakai yang lebih lebar untuk pernyataan "menyingkirkan".

### 6.2 Sebaran acuan plasebo-waktu (bukan dasar klaim)

Setiap episode dipasangkan ke satu pasangan gelombang berdampingan yang bukan pasangan aktualnya; aturan pencemaran diterapkan ulang (gempa episode sendiri dihitung sebagai pencemar di pasangan plasebo). Pasangan plasebo layak bila jendela sesudahnya tidak memuat gempa episode itu dan aturan 4 bagian 4 (≥ 10 T dan ≥ 10 C) terpenuhi sesudah pencemaran ulang. Sebaran acuan suatu estimand adalah nilainya pada semua kombinasi satu pasangan layak per episode, dihitung dengan enumerasi penuh (25.600 kombinasi untuk tujuh episode utama; 30 sel). Hanya bila jumlah kombinasi melampaui dua juta (baris perluasan VI dengan 12 episode) dipakai 200.000 kombinasi acak berbenih, dan baris itu ditandai. Dilaporkan sebagai acuan: rata-rata dan SD plasebo, p terpusat $\Pr(|\theta^{(r)} - \bar\theta^{(\cdot)}| \ge |\hat\theta - \bar\theta^{(\cdot)}|)$, selang hasil inversi dengan efek aditif konstan, SD tanpa destinasi 2018→2021, dan pangsa penugasan plasebo yang komposisi episodenya sama dengan estimasi.

Cakupan terukur prosedur ini ditulis bersama angkanya di setiap tabel yang memuatnya. Pada sel plasebo data (setiap kombinasi sel bergantian menjadi pasangan aktual semu): selang acuan bernominal 95% mencakup 0,77 untuk τ (0,80 bila sel berikutnya tidak dibuang) dan 0,70 (0,81) untuk τ^A; selang CV3 t(6) mencakup 0,947 untuk τ dan 1,00 untuk τ^A (terlalu lebar untuk τ^A: 12,2 pp lawan 2,7 pp). Pada simulasi parametrik terkalibrasi audit (enam proses pembangkit, 20.000 ulangan): acuan 0,84–0,89, CV3 0,967–0,977. Kode v3 mereproduksi angka data itu persis (`d06_cek_v3.csv`). Angka data bertumpu pada 30 sel yang saling bergantung dan tidak presisi; arahnya didukung simulasi.

Sebaran acuan tidak dihitung untuk lead, karena penugasan plasebo tidak punya komposisi episode yang sama dengan lead aktual. Keterbatasan lain diungkapkan di naskah: 8 dari 30 sel terletak sesudah gempa; 6 sel berbagi gelombang pra dengan pasangan aktual; dua sel Pidie Jaya memakai 17 satuan T, bukan 538; dan beda T−C melonjak bersama pada gelombang 2014 di banyak episode (gelombang ketika frasa "di desa/kelurahan" masuk kuesioner), sehingga kontras antarepisode pada pasangan kalender yang sama tidak tampak independen.

### 6.3 Pelaporan lain

Rentang buang-satu-episode dilaporkan untuk setiap estimand utama dan sekunder. Semua selang dilaporkan tanpa bintang; SE dalam kurung, selang 95% untuk hasil utama.

## 7. Pra-tren, daya uji pra-tren, dan HonestDiD

Aturan lead (bunyi PAP v2 §7, kini juga di kode): gelombang lead w suatu satuan di episode e hanya dipakai bila tidak ada guncangan MMI ≥ 6 dari episode mana pun dalam [awal jendela ingatan gelombang w − 36 bulan, awal pencacahan gelombang pra]. Lead tidak boleh melintasi gempa episode itu sendiri. Satu pengecualian hanya menyangkut pasangan plasebo sesudah gempa dan tidak pernah muncul di pasangan aktual: gempa episode sendiri tidak dihitung bila gelombang lead adalah gelombang sesudah aktual episode itu. Di mode plasebo, lead yang mereproduksi kontras aktual ditolak kode. Komposisi lead (satuan T dan C per episode per lead, dan pangsanya terhadap sampel τ) dilaporkan dalam satu tabel; dari audit sudah diketahui bahwa lead −3 dan −4 Pidie Jaya memakai 17 dari 538 satuan T.

Himpunan episode tetap. L1 = enam episode yang punya lead −2 (semua kecuali Yogyakarta), dengan vektor $(\bar\beta_{-2}, \tau^{L1})$. L3 = lima episode yang punya lead −4 sampai −2 (Pidie Jaya, Lombok, Palu, Cianjur, Maluku), dengan vektor $(\bar\beta_{-4}, \bar\beta_{-3}, \bar\beta_{-2}, \tau^{L3})$; $\tau^{L}$ adalah rata-rata τ_e atas episode himpunan itu. Episode yang kehilangan salah satu koefisien karena tidak ada satuan bersih keluar dari himpunan, dan itu dicatat. Kovarians vektor rata-rata adalah kovarians jackknife episode di dalam himpunan, yang sama dengan matriks kovarians sampel antarepisode dibagi jumlah episode. Kovarians plasebo tidak dipakai.

Uji pra-tren ada dua, keduanya pada taraf 5%. T3: uji Wald gabungan $H_0: \bar\beta_{-4} = \bar\beta_{-3} = \bar\beta_{-2} = 0$ pada L3; dengan kovarians jackknife statistiknya adalah Hotelling T², dan p diambil dari $F(3, n-3)$ sesudah penskalaan $(n-3)/(3(n-1))$, n = 5; p dengan acuan χ²(3) dilaporkan di sampingnya. T1: uji t untuk $\bar\beta_{-2} = 0$ pada L1 dengan t(5). Lead −5 (empat episode) dan semua lead per episode dilaporkan deskriptif dengan SE CV3.

Daya uji pra-tren (bagian 13) dinyatakan terhadap tren linear diferensial yang menggeser τ sebesar 50% dan 100% dari dasar aktual (rata-rata pra satuan T pada pasangan aktual), dengan nilai harapan $\hat\tau$ bersyarat lolos kedua uji. Kriterianya uji gabungan di atas, bukan kriteria "tidak ada koefisien pra yang signifikan sendiri-sendiri" di Roth (2022); naskah menyebut beda itu. Lolos uji pra-tren bukan validasi.

HonestDiD (Rambachan dan Roth 2023), relative magnitudes: pelanggaran tren paralel sesudah gempa dibatasi $|\delta_0 - \delta_{-1}| \le \bar M \max_k |\delta_{k} - \delta_{k-1}|$ atas lead, $\bar M \in \{0; 0{,}5; 1; 1{,}5; 2\}$, pada target τ himpunan itu, dihitung dua kali: pada L1 (satu lead) dan pada L3 (tiga lead), dengan koefisien mentah (tidak dipusatkan pada rata-rata plasebo) dan kovarians jackknife. Dilaporkan selang robust per $\bar M$ dan $\bar M$ titik patah (nilai terkecil ketika selang memuat nol, dan ketika memuat +100% dasar himpunan itu). Varian smoothness ($\Delta^{SD}$, M ∈ {0; 0,005; 0,01; 0,02}) dilaporkan di lampiran untuk L3. Hasil HonestDiD diberi label kepekaan deskriptif: jaminan cakupannya bersandar pada normalitas asimtotik dengan banyak klaster, sedangkan di sini ada lima atau enam episode dan matriks kovarians L3 diestimasi dari lima episode untuk empat koefisien. Bila kalimat hasil mengutip HonestDiD, yang dikutip adalah selang yang lebih lebar di antara L1 dan L3 pada $\bar M$ itu.

## 8. Pelaporan besaran

Setiap estimasi dilaporkan dalam poin persen dan relatif terhadap rata-rata pra desa T (rata-rata bobot sama atas episode sampel estimasi itu), dengan selang 95% CV3 t(E−1). Hasil utama ditulis dalam bentuk "estimasi b, 95% CI [l, u]", lalu "efek yang tersingkir": kenaikan lebih besar dari u (u/dasar persen) dan penurunan lebih besar dari |l| (bila l di atas −dasar; bila tidak, batas bawah tidak informatif dan dikatakan begitu). Pernyataan ini diberi syarat tren paralel, dan diikuti versi HonestDiD $\bar M = 0{,}5$ dan 1 berlabel kepekaan deskriptif. Tidak ada kalimat "tidak ada efek". Karena dasar aktual bergantung pada sedikit satuan di episode kecil (Maluku 2023: rata-rata pra T 0% dari 21 satuan), batas dilaporkan dalam poin persen lebih dulu dan dalam persen dasar sesudahnya. Pembanding literatur yang sudah diekstrak (`2026-11-09_pembanding_literatur.md`) dipakai hanya untuk studi dengan konstruk dan rata-rata yang terverifikasi.

## 9. Tahap pertama dan validasi

Tahap pertama per pita b ∈ {VI, VII, VIII+} relatif terhadap C, pada luaran `eq_rep_any` di gelombang sesudah (level, bukan perubahan, karena jendela bencana tidak sama antargelombang),

$$F_e^{b} = \mathbb{E}[\mathrm{EQ}_{i w_e^+} \mid \mathcal{B}_e^b] - \mathbb{E}[\mathrm{EQ}_{i w_e^+} \mid \mathcal{C}_e], \tag{7}$$

hanya untuk episode yang tanggal gempanya berada di dalam jendela ingatan bencana gelombang sesudah: Yogyakarta 2006, Sumatera Barat 2009, Pidie Jaya 2016, Maluku 2023. Cianjur 2022, Lombok dan Palu 2018 tidak teramati kuesioner bencana gelombang sesudahnya; untuk ketiganya naskah menulis "tahap pertama tidak teramati". Prediksi: $F^{VIII+} > F^{VII} > F^{VI} > 0$. Inferensi: SE CV3 atas empat episode teramati dengan t(3); untuk $F^{VII+}$ dilaporkan p satu sisi (ekor kanan) dari statistik t itu. PAP v2 meminta uji RI satu sisi yang tidak terdefinisi di bawah desain plasebo (dicatat di log deviasi v2); PAP v3 menggantinya dengan uji t ini. Sumatera Barat diharapkan lemah karena formulir nagari; hasilnya dilaporkan apa adanya. Validasi tambahan: `eq_rep_any` di C vs R (terasa vs hampir tidak terasa), dan korban jiwa gempa yang dilaporkan per pita.

## 10. Mekanisme (ditetapkan ex ante, label per uji)

Setiap uji memakai kontras (2) pada luaran lain, episode utama, dan inferensi bagian 6.1. Keluarga mekanisme untuk koreksi Benjamini–Hochberg (q < 0,10) terdiri dari tiga uji berlabel "uji mekanisme" (M-A, M-B, M-C) dengan p CV3; uji berlabel "deskriptif" tidak masuk keluarga dan tidak diberi p konfirmatori.

| Kode | Mekanisme | Luaran | Prediksi | Label | Sampel |
|---|---|---|---|---|---|
| M-A | Biaya peluang (pendapatan jatuh) | Δ(pencurian) − Δ(penganiayaan) | Positif: kejahatan harta naik relatif terhadap kekerasan interpersonal | Uji mekanisme | 7 episode; pasangan 2008→2011 (Sumbar) diberi tanda karena rumusan penganiayaan berubah 2011 |
| M-B | Perebutan bantuan dan rekonstruksi | Indikator ada perkelahian dengan sebab harta atau ketidakpuasan kebijakan (`conf_cause_prop` ∪ `conf_cause_policy`; policy hanya 2011+) | Positif | Uji mekanisme | Episode dengan gelombang pra ≥ 2008 (6: semua kecuali Yogyakarta); kode policy hanya di pasangan dengan kedua gelombang ≥ 2011 |
| M-C | Kehadiran aparat dan perpindahan | Δ conf_any: C dekat (provinsi sama) vs C jauh (provinsi lain di jejak) | Positif bila kekerasan berpindah ke desa terasa yang dekat; nol bila tidak | Uji mekanisme | Episode dengan ≥ 10 C jauh (tiga menurut tabel episode: Sumatera Barat, Lombok, Palu); t(2), sangat lemah (bagian 13) |
| M-D | Kohesi sesudah bencana | Δ jumlah musyawarah desa (`musy_n`, 2018+), T vs C | Positif | Deskriptif (SE CV3 atas 4 episode, tanpa p konfirmatori) | Episode dengan pasangan 2018→2021 atau 2021→2024 (4) |
| M-B' | Perebutan bantuan: tahap pertama bantuan | Level bantuan pemerintah pusat/kabupaten di gelombang sesudah, T vs C (2008, 2011) | Positif | Deskriptif | Yogyakarta, Sumbar |
| M-B'' | Perebutan bantuan: jenis | Indikator perkelahian warga dengan aparat pemerintah (`conf_n_gov` > 0), T vs C | Positif | Deskriptif | Episode dengan gelombang pra ≥ 2008 |
| M-A' | Komposisi kejahatan | Δ pencurian dan Δ penganiayaan masing-masing; Δ(pencurian) − Δ(perkelahian) | Pencurian positif | Deskriptif | 7 episode |
| H | Fase | τ_e dipisah: jendela sesudah dimulai ≤ 12 bulan (5 episode) vs > 18 bulan (Lombok, Palu) | Kerangka: fase awal lebih negatif (kohesi), fase rekonstruksi lebih positif (perebutan) | Deskriptif; kedua episode fase akhir adalah yang mendorong hasil v1 | 7 episode |

Tiga koreksi redaksional terhadap tabel PAP v2, tanpa perubahan kode: jumlah episode M-B adalah enam (syarat gelombang pra ≥ 2008 membuang Yogyakarta; kode beku v2 sudah begitu), dan M-A' serta H berjalan pada tujuh episode utama, bukan delapan. Mekanisme yang tidak bisa diuji dengan PODES dan ditulis di keterbatasan: aliran bantuan per rumah tangga, kepercayaan dan modal sosial (butir gotong royong tidak sebanding antargelombang), dan fase darurat 0–6 bulan.

## 11. Heterogenitas (dilandasi teori, dibatasi)

Tiga moderator yang ditentukan sebelum gempa, masing-masing sebagai interaksi $D_{ie} \times Z_{ie}$ pada (3), dengan $\tau_e^{Z=1} - \tau_e^{Z=0}$ dirata-ratakan atas episode, inferensi CV3 (bagian 6.1) untuk selisihnya, keluarga BH tersendiri (q < 0,10):

1. Konflik sebelumnya: satuan pernah melaporkan perkelahian massal pada gelombang mana pun sebelum gelombang pra (untuk Yogyakarta: PODES 2003 lewat `4. cleandata/podes_satuan_2000_2003_induk2005.parquet`, dibawa ke satuan CAS26-R lewat satuan CW2 induknya; satuan tanpa tautan 2003 tidak menyumbang di Yogyakarta). Prediksi kerangka: perebutan hadiah membutuhkan pelaku terorganisasi, sehingga efek lebih positif di satuan berkonflik.
2. Multietnis (`multi_ethnic` di gelombang pra). Prediksi: perebutan bantuan lebih mudah mengambil garis kelompok, efek lebih positif.
3. Zona bahaya gempa (peta KRB PVMBG, kelas tinggi vs lainnya, dipetakan ke satuan CAS26-R lewat kode desa berkas KRB; bila vintage peta tidak dapat dipastikan mendahului gempa episode, moderator ini dilaporkan sebagai deskriptif dan keluar dari keluarga BH). Prediksi: adaptasi dan antisipasi di zona berbahaya mengecilkan efek dalam nilai mutlak.

Heterogenitas tidak dipakai untuk menyelamatkan hasil nol; subkelompok lain adalah deviasi.

Dua ketentuan tambahan PAP v3. Riwayat konflik bernilai 1 bila ada gelombang sebelumnya yang teramati dan melaporkan perkelahian massal; bernilai 0 hanya bila semua gelombang panel sebelum gelombang pra teramati dan tidak ada yang melaporkan; selain itu kosong, dan satuan berriwayat kosong tidak masuk kelompok mana pun. Kode beku v2 membaca gelombang kosong sebagai "tidak ada perkelahian" (34 satuan T atau C terkena pada CAS26). Untuk pasangan berawal 2005, riwayat ditentukan PODES 2003 (tautannya wajib) dan laporan PODES 2000 bila teramati; Keluarga BH heterogenitas berisi dua uji (riwayat, multietnis) dengan p CV3; zona bahaya dilaporkan deskriptif karena vintage peta tidak dapat dipastikan mendahului semua episode.

## 12. Ketahanan: satu uji untuk satu ancaman

| Kode | Perubahan | Ancaman yang dijawab |
|---|---|---|
| R1 | Tanpa Sumatera Barat 2009 | Formulir nagari dan jorong 2011 (luaran nagari = gabungan jorong), rumusan penganiayaan 2011, dan ketergantungan τ_e Sumatera Barat pada 20 satuan pembanding |
| R2 | Tanpa satuan DKI Jakarta di semua pasangan (sudah di aturan utama); tambahan: tanpa satuan kelurahan di seluruh sampel (status kelurahan kosong tidak dibaca "bukan kelurahan") | Patahan formulir kelurahan 2005–2008 dan perbedaan administrasi kelurahan |
| R3 | Hanya episode yang jendela pra dan sesudahnya di luar Mar 2020–Des 2021 (Yogyakarta, Sumbar, Pidie Jaya), dengan dasar sendiri. Ditambah uji langsung: rata-rata kontras T−C pada pasangan 2018→2021, dan terpisah pada 2021→2024, atas episode utama yang pasangan itu merupakan pasangan plasebo layaknya; nilai-p dari permutasi label pasangan, yaitu sebaran rata-rata yang sama atas semua kombinasi satu pasangan plasebo layak per episode itu (enumerasi penuh, penugasan teramati ikut dihitung), ditambah SE CV3 | COVID-19 di jendela sesudah (Lombok, Palu) atau jendela pra (2022–23) |
| R4 | Ambang T alternatif: MMI ≥ 6 (dengan C IV–V; sampel bertambah lima episode VI tanpa VII sebagai sampel perluasan, total 12), MMI ≥ 7,5; pita VI sebagai dosis (persamaan 6) | Klasifikasi salah di sekitar ambang VII; nonlinearitas dosis |
| R5 | Klasifikasi "pasti": T bila mmi_mean − mmi_std ≥ 7, C bila mmi_mean + mmi_std < 6; versi ShakeMap alternatif dan MMI titik (bukan rata-rata luas) | MMI yang dimodelkan, ketidakpastian ShakeMap, dan cara agregasi |
| R6 | Buang satu episode; buang dua episode terbesar (Sumbar, Pidie Jaya); bobot jumlah satuan T; bobot invers varians | Ketergantungan pada satu atau dua episode; estimand per desa |
| R7 | Crosswalk terbaik kedua: CW2 (τ dan spesifikasi v1 pada sampel beku PAP v2); luaran maksimum atas anggota (aturan v1); aturan longgar anggota; hanya satuan beranggota satu di kedua gelombang | Atrisi dan pemekaran; agregasi yang menaikkan luaran secara mekanis; ketergantungan pada satu metode penautan desa |
| R8 | Pembanding seluruh jejak (v1); pembanding dicocokkan (provinsi, riwayat konflik, penduduk 2005, 3 tetangga terdekat); kontras di dalam strata pesisir | Kelokalan pembanding; ketidakseimbangan pesisir dan ukuran |
| R9 | Jendela pencemaran 24 dan 48 bulan | Limpahan antarwaktu dan gempa berulang |
| R10 | Kontras isian kosong (pra → sesudah); luaran kematian dalam perkelahian | Galat pencatatan diferensial dan diskresi kepala desa |
| R11 | Baseline rata-rata semua gelombang pra yang lolos aturan lead bagian 7, alih-alih gelombang pra terakhir | Beda level pra yang kebetulan, bila beda level T−C berfluktuasi di sekitar rata-rata episodenya (kemiringan pembalikan −0,92 dari sel plasebo) |
| R12 | Studi peristiwa dengan komposisi tetap: lima episode L3, hanya satuan yang bersih menurut aturan lead dan teramati di kelima gelombang (lead −4, −3, −2, pra, sesudah); lead dan τ pada satuan yang sama | Lead dan kontras utama dihitung pada satuan yang berbeda (Pidie Jaya k = −3, −4: 3% satuan T) |

Semua baris memakai sampel yang didefinisikan di tabelnya sendiri dan dilaporkan dengan selang 95% CV3; tidak ada baris yang diberi status "lolos" atau "gagal" dari p saja. R12 versi PAP v2 (lead dan HonestDiD dengan kovarians jackknife) sudah menjadi prosedur utama bagian 7.

### 12.1 Lampiran estimator alternatif (deskriptif, prapenentuan)

Tabel ini tidak menggantikan estimand utama dan tidak masuk aturan tafsir; ia menunjukkan seberapa jauh angka bergeser bila bobot, pembanding, atau estimand diganti. SE = jackknife atas episode atau kohort. Barisnya: (i) τ persamaan (2) sebagai acuan; (ii) tumpukan dengan bobot korektif Wing et al. (2024), yaitu ATT agregat terpangkas berbobot jumlah satuan T, identik dengan τ berbobot n_T; (iii) studi peristiwa bertumpuk pada jendela seimbang (−2, −1, 0) atas enam episode, bobot sama dan bobot Wing et al., dengan koefisien e = −2; (iv) tipe Callaway–Sant'Anna ATT(g, g) pada panel bertahap (perlakuan = guncangan MMI ≥ VII pertama sesudah pencacahan 2005, semua satuan dalam cakupan, tanpa aturan pencemaran dan jendela ingatan, bobot kohort) dengan tiga pembanding: belum terguncang ≥ VII se-Indonesia, belum terguncang ≥ VI se-Indonesia, belum terguncang ≥ VI di provinsi sama; (v) tipe imputasi Borusyak et al. (2024) dengan efek tetap satuan dan gelombang, dan satuan dan provinsi×gelombang; (vi) kemiringan ΔY pada MMI di dalam episode (rata-rata bobot sama per episode; gabungan berbobot 1/n_e; hanya satuan T dan C). Estimator (iv) dan (v) ditulis tangan tanpa kovariat dan tanpa SE analitik, sehingga diberi label "tipe". Estimator dCdH tidak dijalankan: perlakuannya menyerap dan satu kali per satuan pada definisi ini. Nilai tabel ini pada CAS26 sudah terlihat di audit (bagian 0.1).

## 13. Daya uji dan MDE (dari sel plasebo saja)

Angka di bagian ini dihitung 13 November 2026 oleh `d02_estimasi_v3.py --mode plasebo` (`d02_mde_v3_PLASEBO.csv`, `d02_daya_pratren_v3_PLASEBO.csv`, `d02_cakupan_v3_PLASEBO.csv`; log `d02_estimasi_v3_PLASEBO.log`). Luaran dibaca hanya di pasangan plasebo; mode aktual menolak berjalan karena `PAP_v3.md` belum ada. Angka ini tidak diubah sesudah beku.

MDE pada daya 80% dan α 5% dua sisi:

$$\mathrm{MDE} = \big(t_{0{,}975;\,E-1} + t_{0{,}80;\,E-1}\big)\times \mathrm{SE}_{CV3}, \tag{8}$$

dengan $\mathrm{SE}_{CV3}$ akar rata-rata kuadrat SE CV3 atas semua penugasan plasebo (setiap kombinasi satu pasangan plasebo layak per episode diperlakukan sebagai pasangan aktual semu dan SE (6a)-nya dihitung). Untuk E = 7 faktornya 2,447 + 0,906 = 3,353 (PAP v2 memakai 2,80 × SD plasebo). Dasar plasebo = rata-rata luaran desa T di gelombang pra sel plasebo, bobot sama per episode. Rumus (8) adalah pendekatan; daya eksak uji t memakai sebaran t nonsentral.

| Estimand | E | SE CV3 (pp) | MDE (pp) | MDE (% dasar plasebo) | SD plasebo (pp), acuan |
|---|---|---|---|---|---|
| $\tau$, 7 episode | 7 | 1,63 | 5,45 | 120 (dasar 4,54) | 1,57 |
| $\tau^A$ | 7 | 2,53 | 8,50 | 187 | 0,92 |
| $\tau$ pada L1 (6 episode) | 6 | 1,80 | 6,29 | 134 (dasar 4,70) | 1,73 |
| $\tau$ pada L3 (5 episode) | 5 | 1,87 | 6,96 | 146 (dasar 4,78) | 1,77 |
| $\tau$ bobot $n_T$ | 7 | 3,26 | 10,9 | 240 | 2,99 |
| Spesifikasi v1 (8 episode v1) | 8 | 1,45 | 4,73 | 108 (dasar 4,37) | 1,35 |
| Dosis VI; VII vs C | 7 | 1,60; 1,40 | 5,35; 4,70 | 118; 103 | 1,58; 1,34 |
| Dosis VIII+ vs C | 3 | 5,52 | 29,6 | 592 | 5,51 |
| M-A Δ(pencurian) − Δ(penganiayaan) | 7 | 4,00 | 13,4 | 30 (dasar pencurian 44,5) | 3,86 |
| M-B sebab harta/kebijakan | 6 | 0,65 | 2,28 | 805 (dasar 0,28) | 0,63 |
| M-C C dekat vs C jauh | 3 | 2,40 | 12,9 | 266 | 2,42 |
| C vs R | 7 | 1,19 | 4,00 | 83 (dasar C 4,84) | 1,17 |
| Heterogenitas riwayat; multietnis (selisih) | 6; 7 | 8,91; 3,69 | 31,1; 12,4 | 694; 272 | 8,75; 3,44 |
| R8 pencocokan; R11 baseline rata-rata | 7 | 2,75; 1,67 | 9,22; 5,61 | 203; 123 | 2,36; 1,21 |
| R7 τ pada CW2 | 7 | 1,76 | 5,90 | 130 (dasar 4,55) | 1,72 |

Pada beberapa baris jumlah episode yang menyumbang berbeda antarpenugasan plasebo (M-B, riwayat, dosis VIII+, v1); kolom E memuat nilai modusnya dan berkas CSV memuat pangsanya. Baris L1 dan L3 dihitung pada episode desainnya (ditentukan eksposur dan jadwal). M-D tidak ditabelkan: ia deskriptif.

Terhadap dasar aktual yang sudah terlihat (3,11 pp untuk tujuh episode; 3,62 untuk L1), MDE τ sebesar 5,45 pp adalah 175% dasar, dan MDE τ pada L1 174%. Kontras utama tidak berdaya terhadap efek seukuran dasar, bahkan terhadap efek satu setengah kali dasar; abstrak menyatakannya. SE CV3 aktual CAS26 yang sudah terlihat (1,90) lebih besar daripada akar rata-rata kuadrat plasebo (1,63), sehingga MDE yang dihitung dari SE aktual adalah 6,4 pp. Untuk τ^A, CV3 jauh lebih lebar daripada sebaran plasebonya (cakupan 1,00), jadi MDE 8,5 pp-nya konservatif; itu konsisten dengan statusnya sebagai estimand sekunder. Keluarga mekanisme lemah: hanya M-A yang MDE-nya di bawah dasarnya sendiri, dan M-C bertumpu pada tiga episode. Penilaian jujur terhadap sasaran: null berbatas dengan batas selebar ini realistis untuk Tier C (World Development), bukan Tier B.

Cakupan selang pada sel plasebo (nominal 0,95; 25.600 penugasan semu): acuan plasebo-waktu 0,768 untuk τ dan 0,697 untuk τ^A (0,804 dan 0,809 bila sel berikutnya tidak dibuang); ±1,96 SD plasebo 0,851 (0,898); CV3 t(6) 0,947 untuk τ dan 1,000 untuk τ^A. Lebar rata-rata untuk τ: acuan 4,98 pp, CV3 7,59 pp.

Daya uji pra-tren, dari simulasi yang dikalibrasi ke sel plasebo saja (20.000 ulangan per baris). Beda level T−C episode e pada gelombang w dimodelkan normal dengan simpangan baku $s_e/\sqrt{2}$, $s_e$ = simpangan baku kontras sel plasebo episode itu (Yogyakarta 4,1; Sumatera Barat 6,3; Pidie Jaya 0,9; Lombok 3,2; Palu 8,7; Cianjur 1,7; Maluku 3,8 pp), ditambah tren linear γ per gelombang; himpunan L1 dan L3 dan kedua uji persis seperti bagian 7. Model utama: beda level independen antargelombang (beda level berbalik, seperti ditunjukkan sel plasebo); model pembanding: kontras satu-pasangan independen (beda level menetap).

| Tren (γ, pergeseran τ) | Model | Daya T1 (lead −2, t(5)) | Daya T3 (Hotelling, F(3,2)) | Salah satu menolak | E[$\hat\tau$ \| lolos keduanya] |
|---|---|---|---|---|---|
| 0 | level independen | 0,027 | 0,025 | 0,050 | 0,0 |
| 50% dasar 3,11 = 1,56 pp | level independen | 0,108 | 0,282 | 0,356 | 1,7 pp |
| 100% dasar 3,11 = 3,11 pp | level independen | 0,320 | 0,641 | 0,752 | 3,5 pp |
| 50% dasar 3,11 | kontras independen | 0,111 | 0,115 | 0,207 | 1,6 pp |
| 100% dasar 3,11 | kontras independen | 0,319 | 0,309 | 0,516 | 3,1 pp |
| 100% dasar L1 3,62 = 3,62 pp | level independen; kontras independen | 0,400; 0,407 | 0,733; 0,386 | 0,834; 0,624 | 4,2; 3,6 pp |

Ukuran prosedur gabungan (salah satu menolak) 0,05 pada kedua model, karena masing-masing uji konservatif ketika skala antarepisode sangat tidak sama. Terhadap tren sebesar 100% dasar, peluang salah satu uji menolak 0,75 (0,52 bila beda level menetap); terhadap 50% dasar, 0,36 (0,21). Jadi kedua uji tidak informatif terhadap tren setengah dasar, dan bila lolos, τ̂ masih bisa memuat bias sebesar tren itu. Simulasi ini memperlakukan tiap sel lead setepat sel kontras biasa; lead yang bertumpu pada sedikit satuan (Pidie Jaya k = −3, −4) lebih bising, sehingga daya sebenarnya lebih rendah daripada angka di atas.

## 14. Uji berganda dan aturan tafsir (ditetapkan sekarang)

1. Satu uji konfirmatori: $\tau = 0$ dengan CV3 t(E−1). τ^A, spesifikasi v1, WCR-C, dan sebaran acuan plasebo bukan uji tambahan.
2. Tafsir hanya bersandar pada τ. Bila selang CV3 τ memuat nol, naskah melaporkan null berbatas dengan batas dari selang CV3 (atau WCR-C bila lebih lebar). Bila selang CV3 τ tidak memuat nol, klaimnya "bukti awal" dengan tanda itu, bukan "efek", dan abstrak menyebut jumlah episode. τ^A dilaporkan sebagai estimand sekunder dengan dekomposisi (5a); ia tidak menaikkan dan tidak menurunkan klaim tentang τ, dan tidak ada kalimat yang menyebut τ dan τ^A "mengapit" efek. Bila τ dan τ^A berbeda tanda atau besaran, naskah menjelaskannya lewat beda level pra per episode, bukan sebagai bukti tentang tanda efek.
3. Keluarga mekanisme (M-A sampai M-C): BH q < 0,10 pada p CV3, dan tanda sesuai prediksi, dan rentang buang-satu tidak berubah tanda. Bila tidak, "tidak terbukti" (bukan "terbantah"). Keluarga heterogenitas (riwayat, multietnis): aturan yang sama.
4. Bila T1 atau T3 menolak pada 5%, teks utama menyatakannya di paragraf hasil utama dan memimpin dengan kepekaan HonestDiD. Daya gabungan terhadap tren 100% dasar (0,75; 0,52 pada model pembanding) berada di atas 50%, jadi ketentuan "daya di bawah 50%" PAP v2 tidak memaksa hal itu; naskah tetap menyatakan bahwa uji pra-tren tidak berdaya terhadap tren 50% dasar dan bahwa lolos uji bukan validasi.
5. Bila rentang buang-satu-episode melintasi nol padahal selang utama tidak, atau sebaliknya, abstrak menyebut ketergantungan itu.
6. Tahap pertama: bila $F^{VII+}$ pada empat episode teramati tidak positif, naskah menyatakan bahwa paparan tidak tervalidasi oleh laporan desa dan menurunkan klaim menjadi "intensitas yang dimodelkan".
7. Kalimat hasil utama, bentuknya tidak berubah: "the estimate is b, 95% CI [l, u]; under parallel trends it rules out increases above u/dasar percent of the baseline; allowing post-earthquake trend violations up to M̄ = 0,5 of the largest pre-period change, ...". Selang [l, u] adalah CV3 t(E−1); bagian HonestDiD memakai selang yang lebih lebar di antara L1 dan L3 dan disebut kepekaan deskriptif. Sebaran acuan plasebo hanya muncul di tabel dan lampiran, bersama angka cakupannya.

## 15. Deviasi, kode, dan pembekuan

1. Analisis di luar PAP ini dicatat di `v2_fable/quality_reports/log_deviasi_v3.md` sebelum dijalankan, dengan tanggal, alasan, dan label eksploratif, dan dilaporkan di lampiran apa pun hasilnya.
2. Kode yang dibekukan bersama PAP (SHA-256 di `PAP_v3_kode.sha256`; daftar dan cara menjalankan di `PAP_v3_kode_siap.md`): `d00_konfig_v3.py`, `d01_sampel_v3.py`, `d02_estimasi_v3.py`, `d03_honestdid_v3.do`, `d04_boottest_v3.do`. `d02 --mode aktual` menolak berjalan bila hash `PAP_v3.md` tidak sama dengan isi `PAP_v3.sha256`; diuji 13 November sebelum kedua berkas itu ada (keluar dengan kode 2 dan pesan REFUSED). Skrip beku v2 dan salinan CAS26 tidak disunting.
3. Verifikasi sebelum beku, pada sel plasebo saja (`d06_cek_v3.py`, 13 dari 13 cek lolos): kontras τ dan τ^A ke-30 sel plasebo, jumlah T dan C-nya, sel lead di bawah aturan bagian 7, sebaran plasebo eksak, dan angka cakupan sama dengan implementasi independen audit sampai 10⁻¹⁴ pp; sampel `d01` identik dengan sampel run A3 (panel 489.363 satuan-gelombang, 272.832 baris satuan×episode, tabel episode).
4. Pembekuan oleh Claude atas delegasi Billy, dengan tanggal dan hash dicatat; Billy dapat menarik pembekuan sebelum unggahan registri, dan penarikan itu dicatat. Salinan diunggah Billy ke registri publik (OSF) bersama PAP v1 dan v2.
5. Semua skrip Python dijalankan dengan `-I`; seed dicatat; satu master mereproduksi semua tabel.
6. Tidak ada kode desa atau mikrodata mentah di keluaran yang dibagikan.

## 16. Keputusan sebelum beku (ditutup 13 Nov 2026 oleh Claude atas delegasi Billy; semua butir memakai pilihan draf yang lebih konservatif)

1. HonestDiD di kalimat utama memakai selang yang lebih lebar di antara L1 dan L3 (bagian 7, 14.7). Pilihan lain: hanya L1 (komposisi episode sama dengan lead-nya, enam episode), dengan L3 di lampiran. Versi L1 dengan kovarians plasebo sudah terlihat lebih sempit, jadi draf ini memilih aturan yang kebal terhadap pilihan itu.
2. Cakupan satuan memuat satuan keturunan Nias yang tidak punya PODES 2005 di data kita (bagian 3.4). Mereka tidak menyentuh τ; alternatifnya membuang mereka dari baris perluasan dan pembanding seluruh jejak.
3. Usulan opsional audit untuk menaikkan R11 (dasar rata-rata semua gelombang pra) ke tabel utama dengan inferensi yang sama tidak diadopsi; R11 tetap baris ketahanan. Menaikkannya adalah keputusan desain yang mengubah bobot bukti.
4. Acuan uji T3 adalah Hotelling F(3, 2), bukan χ²(3); χ² dilaporkan di sampingnya.
5. Tanggal awal pencacahan PODES 2005 belum terverifikasi (bagian 4).


Penutupan: butir 1–4 diambil sesuai draf (selang HonestDiD terlebar di antara L1 dan L3; satuan keturunan Nias tetap; R11 tetap ketahanan; Hotelling F(3,2) dengan χ² di samping). Butir 5 diungkap di naskah sebagai keterbatasan. Pembekuan oleh Claude atas delegasi Billy (11 Nov: "buat dari awal hingga akhir"; 13 Nov: "CAS26 jadi crosswalk utama ... cek lagi estimatornya"); Billy dapat menarik pembekuan sebelum unggahan OSF.
