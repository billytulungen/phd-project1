# Pre-Analysis Plan v2 (draf): Earthquakes and Communal Conflict: Evidence from Indonesian Villages

Paper 1 disertasi Billy Thandy Tulungen, Fakultas Ekonomi dan Bisnis, Universitas Indonesia. Draf Tahap B, 11 November 2026. Status: belum beku. Pembekuan dilakukan sesudah Tahap A menetapkan crosswalk (selesai 11 Nov 2026, `A_atrisi_crosswalk.md`) dan sesudah Tahap C1 menghitung daya uji dari pasangan plasebo saja; hash SHA-256 dicatat di `PAP_v2.sha256`. Pembekuan dilakukan Claude atas delegasi Billy (perintah 11 Nov 2026: "buat dari awal hingga akhir"), seperti PAP v1; unggahan ke registri publik (OSF) dilakukan Billy.

## 0. Desain berinformasi hasil

PAP ini bukan pra-registrasi buta. Data yang sama sudah dianalisis dua kali: dalam proyek-proyek PODES sebelumnya (2025–Oktober 2026) dan dalam PAP v1 yang dibekukan 8 November 2026 dan hasilnya dikunci 9 November (`quality_reports/HASIL_BEKU_v1_2.sha256`). Penulis dan agen yang menyusun draf ini sudah melihat hasil-hasil berikut (rinciannya di `B_rantai_desain.md` bagian 1):

- estimand utama v1: −1,44 pp [−4,50; 1,62] pada dasar 3,9%, didorong Lombok dan Palu 2018; enam episode lain +0,36;
- varian yang sudah dilihat: pembanding provinsi sama −0,74; tanpa Sumbar −1,93; tiga episode bebas COVID +0,22; pencocokan −1,39; keanggotaan tetap −1,88; kontras distandardisasi menurut nilai pra −1,56; bobot desa −1,39; bukan pesisir −2,67;
- diagnostik: plasebo pasangan sebelumnya −1,24 (Palu −12,6); rata-rata sel plasebo pra-gempa −0,09; beda level pra T−C hampir tidak bertahan antargelombang (kemiringan −0,92); lead studi peristiwa bertumpuk +1,68; uji langsung COVID −0,02 (penjelasan COVID tidak didukung); pembanding tidak pernah terguncang gagal plasebo pra-tren;
- tahap pertama +22,5 (lima episode yang teramati kuesioner +32,0; Sumbar −3,1); mekanisme P4 +1,0 [−7,0; 9,0]; sebab "kekuasaan" −0,93 [−1,84; −0,02]; bantuan pusat jauh lebih sering ke desa T.

Karena itu PAP ini melindungi diri dari jalur bercabang dengan empat cara, bukan dengan kebutaan:

(a) Spesifikasi utama dipilih dengan argumen kredibilitas ex ante yang ditulis di `B_rantai_desain.md` bagian 7 sebelum estimasi, dan setiap pilihan yang mungkin terbentuk oleh hasil ditandai "berinformasi hasil" di bagian 5.

(b) Spesifikasi utama v1 dibawa serta sebagai perbandingan prapenentuan dan dilaporkan di tabel utama apa pun hasilnya (bagian 5.4).

(c) Semua analisis sekunder, mekanisme, heterogenitas, dan ketahanan didaftar sekarang, dengan aturan uji berganda (bagian 14). Analisis di luar daftar adalah deviasi.

(d) Aturan deviasi: analisis di luar PAP dicatat di `v2_fable/quality_reports/log_deviasi_v2.md` sebelum dijalankan, diberi label eksploratif, dan dilaporkan apa pun hasilnya (bagian 15).

Satu konsekuensi dari status ini ditulis terbuka: hasil v2 tidak bisa diklaim "konfirmatori" dalam arti pra-registrasi. Yang bisa diklaim adalah bahwa estimand, sampel, dan inferensi ditetapkan sebelum estimasi v2, bahwa alasannya ditulis, dan bahwa semua yang sudah dilihat diungkapkan.

## 1. Pertanyaan

Apa yang terjadi pada konflik komunal desa sesudah guncangan gempa yang merusak, dibandingkan keadaan seandainya desa itu hanya merasakan gempa yang sama? Tujuannya kausal (Nasrudin slide 12). Kerangka konseptual (`B_kerangka_konseptual.md`) tidak memprediksi tanda efek rata-rata; ia memberi empat mekanisme dengan prediksi yang masing-masing diuji di bagian 10.

## 2. Tujuh unsur

| Unsur | Ketetapan |
|---|---|
| Unit | Satuan desa garis keturunan BPS 2005 menurut crosswalk CW2 (`4. cleandata/crosswalk_unit_induk2005.parquet`, SHA-256 f8fd3b3b…; dipilih Tahap A sebagai atrisi terendah yang lolos pagar mutu) × gelombang PODES. Bila satuan memuat lebih dari satu desa pada suatu gelombang, luaran satuan adalah rata-rata indikator atas desa anggota. |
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

ShakeMap USGS (ComCat, versi pilihan per gempa; 04b): MMI satuan = rata-rata tertimbang luas pada grid yang disupersampel (~185 m), dengan nilai titik untuk satuan yang lebih kecil dari satu subsel atau hanya berlokasi titik. Episode (04d): gempa dengan ≥ 1 satuan MMI ≥ 6, digabung bila ≤ 60 hari dan ≤ 100 km dari pusat episode, atau ≤ 400 km bila ≤ 2 hari. Paparan satuan di episode = maksimum MMI atas gempa anggota. Tanggal episode = tanggal gempa utama; "kejadian terakhir" = tanggal gempa anggota terakhir.

### 3.4 Satuan dan crosswalk

Crosswalk: CW2 (garis keturunan desa BPS 2005; pemekaran sesudah 2005 dikembalikan ke satuan induknya, penggabungan menyatukan garis keturunan menjadi satu satuan). Tahap A (`A_atrisi_crosswalk.md`, aturan pemilihan ditetapkan sebelum dihitung) mengukur atrisi atas 69.955 desa ber-PODES 2005: atrisi kumulatif (satuan tidak teramati di sekurang-kurangnya satu gelombang 2008–2024) 0,50% (347 desa, 48% di Papua); per gelombang 0,36 / 0,31 / 0,26 / 0,27 / 0,31 / 0,34%. Rata-rata 1,027 desa 2005 per satuan; 95,6% desa 2005 sendirian di satuannya, jadi satuan multi-desa ada dan aturan rata-rata anggota berlaku. Papua yang tidak tercacah 2005 (`keluar_papua05`) tidak masuk sampel. Crosswalk terbaik kedua untuk R7 = B12 (satu-satunya crosswalk lain yang lolos pagar; atrisi kumulatif 1,64%). Luaran satuan multi-desa = rata-rata atas desa anggota yang isiannya tidak kosong, dengan syarat semua anggota tidak kosong (aturan ketat); versi longgar (rata-rata atas anggota yang mengisi) sebagai ketahanan. Jumlah anggota per gelombang (`n_vil`) disimpan.

### 3.5 Data kosong

Kosong bukan nol. `conf_any` kosong tetap kosong; satuan-gelombang dengan luaran kosong tidak masuk kontras pasangan itu dan tidak diimputasi. Jumlah per jenis di dalam gerbang "ada" yang kosong pada 2008 dibaca 0 (formulir 2008 hanya menyimpan nilai positif, didokumentasikan di 02a); pada gelombang lain tetap kosong. Isian bantuan bencana 2008/2011 bernilai 0 bila tidak ada bencana (nol struktural). Galat pencatatan diferensial diuji (bagian 12, R10). Satuan tanpa lokasi (geo_src = none) tidak punya paparan dan tidak masuk sampel.

## 4. Aturan pemilihan episode

Aturan ini hanya memakai eksposur dan jadwal pencacahan. Diterapkan ulang pada crosswalk Tahap A; himpunan episode yang dihasilkan dicatat sebelum luaran dibuka.

1. Episode dari 04d dengan tanggal gempa utama sesudah awal pencacahan 2005 dan sebelum awal pencacahan 2024.
2. Gelombang pra = gelombang terakhir yang awal pencacahannya mendahului tanggal gempa utama; gelombang sesudah = gelombang berikutnya.
3. Jendela ingatan 12 bulan gelombang sesudah dimulai pada atau sesudah tanggal kejadian terakhir episode.
4. Sekurang-kurangnya 10 satuan T (MMI ≥ 7) dan 10 satuan C (4 ≤ MMI < 6, provinsi sama) sesudah aturan pencemaran (butir 6).
5. Satuan di DKI Jakarta dikeluarkan dari semua sampel (patahan formulir kelurahan 2005–2008).
6. Pencemaran: satuan dibuang dari episode e untuk pasangan (pra, sesudah) bila episode lain mengguncangnya MMI ≥ 6 dalam [awal jendela ingatan pra − 36 bulan, awal pencacahan sesudah]. Untuk observasi lead (gelombang sebelum pra), satuan-gelombang dibuang bila episode lain mengguncangnya MMI ≥ 6 dalam [awal jendela gelombang itu − 36 bulan, awal pencacahan gelombang itu].

Pada crosswalk CW2, aturan 1–6 (dihitung Tahap C1 dari eksposur dan jadwal saja, `C1_tabel_episode.csv`) menghasilkan 7 episode utama: Yogyakarta 2006, Sumatera Barat 2009, Pidie Jaya 2016, Lombok 2018, Palu 2018, Cianjur 2022, Maluku 2023. Satuan T dan C (provinsi sama) sesudah pencemaran: Yogyakarta 28/1.966, Sumatera Barat 436/20, Pidie Jaya 536/2.489, Lombok 85/198, Palu 215/453, Cianjur 67/683, Maluku 21/268. Sumatera Utara 2023, yang masuk himpunan utama v1, gugur pada aturan 4 karena aturan 6: dari 18 satuan T, 11 terguncang MMI ≥ 6 oleh episode 13 Maret 2022 di dalam jendela pencemaran pasangan 2021→2024, menyisakan 7 (tabel `B_rantai_desain.md` bagian 3 dihitung sebelum pencemaran dan sebelum pembatasan provinsi). Episode itu masuk sampel perluasan VI (R4, 54 satuan MMI ≥ 6) bersama Sulawesi Utara 2008, Jawa Tengah 2011, dan Maluku Utara 2015, yang hanya punya 1–4 satuan T. Tuban 2024 dibuang aturan 3 (jendela memuat 11 bulan pra-gempa). Sumatera Barat 2009 lolos aturan 4 dengan 20 satuan C provinsi sama (37 sebelum pencemaran oleh episode Solok Maret 2007); 2.991 satuan IV–V-nya berada di provinsi lain dan hanya masuk pembanding jauh (M-C, R8). Spesifikasi v1 (§5.4) tetap memakai himpunan dan aturan v1, yaitu 8 episode termasuk Sumatera Utara 2023.

## 5. Desain, estimand, dan estimator

Notasi: i satuan desa, e episode, w gelombang; $w_e^-$ gelombang pra dan $w_e^+$ gelombang sesudah episode e; $Y_{iw} \in [0,1]$ luaran (indikator, atau pangsa anggota untuk satuan multi-desa); $D_{ie} = 1$ untuk satuan T dan 0 untuk satuan C; $\mathcal{T}_e$ dan $\mathcal{C}_e$ himpunan T dan C bersih episode e; E = jumlah episode utama.

### 5.1 Estimand utama

$$\Delta Y_{ie} = Y_{i w_e^+} - Y_{i w_e^-} \tag{1}$$

$$\tau_e = \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{T}_e] - \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{C}_e], \qquad \tau = \frac{1}{E}\sum_{e=1}^{E} \tau_e \tag{2}$$

Hipotesis nol: $\tau = 0$, dua sisi. τ adalah efek diferensial guncangan merusak relatif terhadap guncangan terasa pada peluang laporan perkelahian massal di jendela 12 bulan ke-$h_e$ sesudah gempa, dirata-ratakan atas gempa dengan bobot sama.

### 5.2 Estimator utama: LPM bertumpuk di dalam episode

Setiap $\tau_e$ diestimasi sebagai koefisien OLS dalam model probabilitas linear pada selisih pertama,

$$\Delta Y_{ie} = \alpha_e + \tau_e D_{ie} + \varepsilon_{ie}, \qquad i \in \mathcal{T}_e \cup \mathcal{C}_e, \tag{3}$$

yang identik dengan selisih rata-rata di (2). Untuk diagnostik tren, model yang sama ditulis dalam level pada tumpukan semua gelombang pra yang tersedia sampai gelombang sesudah,

$$Y_{iew} = \mu_{ie} + \lambda_{ew} + \sum_{k = -K_e,\, k \neq -1}^{0} \beta_{k}^{e}\, D_{ie}\, \mathbb{1}[w = w_e^- + k + 1] + \varepsilon_{iew}, \tag{4}$$

dengan $\mu_{ie}$ efek tetap satuan×episode, $\lambda_{ew}$ efek tetap episode×gelombang, k = 0 gelombang sesudah, k = −1 gelombang pra (acuan), dan k ≤ −2 lead. Pada tumpukan yang seimbang di pasangan (pra, sesudah), $\beta_0^e = \tau_e$ di (3), sehingga estimand tidak berubah oleh penambahan lead; lead $\beta_{-2}^e, \dots$ dipakai untuk uji pra-tren dan HonestDiD. $K_e$ = jumlah gelombang pra yang tersedia untuk episode e (Yogyakarta 0 lead; Sumbar 1; Pidie Jaya 3; Lombok dan Palu 4; episode 2022–23 5). Lead dirata-ratakan atas episode yang memilikinya dengan bobot sama, $\bar\beta_k = \frac{1}{E_k}\sum_e \beta_k^e$.

Estimasi dilakukan per episode (regresi terpisah, atau satu regresi bertumpuk dengan interaksi penuh episode), lalu dirata-ratakan; tidak ada kontrol kovariat di spesifikasi utama. Kovariat 2005 hanya dipakai di tabel keseimbangan dan di ketahanan.

### 5.3 Pengapit ANCOVA

Pasangan pengapit (Ding dan Li 2019) mengkondisikan pada nilai luaran gelombang pra, bukan membedakannya:

$$\tau_e^{A} = \sum_{s \in \{0,1\}} \pi_{es}^{T}\Big( \mathbb{E}[Y_{i w_e^+} \mid \mathcal{T}_e, S_{ie} = s] - \mathbb{E}[Y_{i w_e^+} \mid \mathcal{C}_e, S_{ie} = s] \Big), \qquad \tau^{A} = \frac{1}{E}\sum_e \tau_e^{A}, \tag{5}$$

dengan $S_{ie} = \mathbb{1}[Y_{i w_e^-} > 0]$ dan $\pi_{es}^T$ pangsa satuan T episode e di strata s. Strata tanpa T atau tanpa C dibuang dan bobot dinormalisasi ulang; episode yang kehilangan semua strata tidak menyumbang. Untuk satuan multi-desa dengan luaran pangsa, strata tetap $Y > 0$. Aturan tafsir pengapit ada di bagian 14. Pengungkapan: (5) sama dengan uji E59b(ii) v1 yang hasilnya sudah dilihat (−1,56).

### 5.4 Perbandingan prapenentuan: spesifikasi v1

Estimand (2) dihitung persis menurut PAP v1 §4: pembanding C = semua satuan IV–V di jejak episode (tanpa pembatasan provinsi), luaran satuan = maksimum atas desa anggota, aturan episode v1 (ambiguitas 61 hari, ≥ 10 T, horizon ≥ 6 bulan), pencemaran v1. Karena crosswalk Tahap A sama dengan crosswalk v1 (CW2), spesifikasi ini dihitung pada CW2 dan masuk tabel utama apa pun hasilnya; versinya pada B12 dilaporkan di R7. Hasil v1 yang sudah dilihat: −1,44 [−4,50; 1,62].

### 5.5 Dosis per pita (sekunder)

$$\tau_e^{b} = \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{B}_{e}^{b}] - \mathbb{E}[\Delta Y_{ie} \mid i \in \mathcal{C}_e], \quad b \in \{\text{VI}, \text{VII}, \text{VIII+}\}, \tag{6}$$

dengan $\mathcal{B}^{VI}_e$ satuan 6 ≤ MMI < 7, $\mathcal{B}^{VII}_e$ 7 ≤ MMI < 8, $\mathcal{B}^{VIII+}_e$ MMI ≥ 8, pembanding C yang sama. Rata-rata atas episode yang punya ≥ 10 satuan di pita itu. Kemiringan linear ΔY pada MMI (semua pita IV ke atas, efek tetap episode, bobot 1/n_e) dilaporkan sebagai deskriptif, bukan sebagai estimand.

### 5.6 Pilihan yang berinformasi hasil

Tiga pilihan di atas mungkin terbentuk oleh apa yang sudah dilihat, walaupun alasannya ex ante: pembanding provinsi sama (dilihat −0,74 di v1), luaran rata-rata anggota (dilihat −1,88 untuk keanggotaan tetap), dan pengapit ANCOVA (dilihat −1,56). Naskah menyebut ketiganya. Yang tidak diubah: ambang VII dan IV–V, bobot sama per episode, aturan pencemaran 36 bulan, dan himpunan 8 episode.

## 6. Inferensi

Jumlah guncangan independen adalah jumlah episode, bukan jumlah satuan. Dilaporkan: E = 7, jumlah satuan T dan C per episode, dan jumlah guncangan efektif dengan bobot satuan $1/\sum_e s_e^2$ ($s_e$ pangsa satuan T episode e; pada CW2 sesudah pencemaran 3,6, karena Pidie Jaya dan Sumatera Barat memuat 70% satuan T).

1. Inferensi randomisasi di level episode (utama). Dalam setiap dari 2.000 undian (seed 20261111), setiap episode dipasangkan ke pasangan gelombang berdampingan yang dipilih acak dari pasangan bukan aktual yang jendela sesudahnya tidak memuat gempa episode itu; aturan pencemaran diterapkan ulang (gempa episode sendiri dihitung sebagai pencemar di pasangan plasebo); $\tau$, $\tau^A$, lead $\bar\beta_k$, dan semua estimand sekunder dihitung ulang. Dilaporkan: p-value dua sisi = pangsa undian dengan $|\tau^{(r)} - \bar\tau^{(\cdot)}| \ge |\hat\tau - \bar\tau^{(\cdot)}|$; selang 95% hasil inversi uji Fisher dengan efek aditif konstan, $\{\delta: |\hat\tau - \delta - \bar\tau^{(\cdot)}| < q_{0,95}\}$; selang normal $\hat\tau \pm 1{,}96\,\mathrm{SD}^{(\cdot)}$ sebagai pembanding dengan v1. Distribusi RI juga dilaporkan tanpa destinasi 2018→2021 (pasangan COVID).
   Aturan kelayakan pasangan plasebo (ditetapkan sebelum beku, usulan C1): pasangan plasebo suatu episode harus memenuhi aturan 4 bagian 4 (≥ 10 T dan ≥ 10 C) sesudah pencemaran diterapkan ulang; pasangan yang tidak memenuhinya tidak masuk undian episode itu.
2. Jackknife atas episode (CV3): $\mathrm{SE} = \sqrt{\frac{E-1}{E}\sum_e(\hat\tau_{(-e)} - \bar{\hat\tau}_{(\cdot)})^2}$, selang t dengan E − 1 derajat bebas.
3. Wild cluster bootstrap terbatas (WCR-S, `boottest` dengan `jk`, Webb, 9.999 ulangan) pada regresi bertumpuk (3) dengan klaster episode, dilaporkan bersama WCR-C; dengan 8 klaster, hasilnya ditafsirkan sebagai pelengkap, bukan pengganti RI.
4. Rentang buang-satu-episode untuk setiap estimand utama dan sekunder.
5. Semua selang dilaporkan tanpa bintang; SE dalam kurung, selang 95% untuk hasil utama.

## 7. Pra-tren, daya uji pra-tren, dan HonestDiD

Uji pra-tren: uji Wald gabungan $H_0: \bar\beta_{-2} = \dots = \bar\beta_{-K} = 0$ dengan K = 3 (lead yang tersedia untuk ≥ 4 episode), matriks kovarians dari distribusi RI vektor $(\bar\beta_{-4}, \bar\beta_{-3}, \bar\beta_{-2}, \hat\tau)$ (setiap undian menghitung seluruh vektor relatif terhadap pasangan plasebonya), dicek dengan kovarians jackknife episode.

Lead tidak boleh melintasi gempa: gelombang lead suatu episode hanya dipakai bila tidak ada guncangan ≥ VI dari episode itu atau episode lain di antara gelombang lead dan gelombang pra (aturan pencemaran bagian 4 butir 6); di mode plasebo, lead yang mereproduksi kontras aktual ditolak.

Daya uji pra-tren (Roth 2022): untuk tren linear diferensial $\delta_k = \gamma k$ dengan $\gamma$ sedemikian sehingga bias pada $\tau$ (satu gelombang) sama dengan 50% dan 100% rata-rata pra desa T, dilaporkan peluang uji di atas menolak pada 5%, dan nilai harapan $\hat\tau$ bersyarat lolos uji. Bila daya terhadap tren 100% dasar di bawah 50%, naskah menyatakan bahwa uji pra-tren tidak informatif dan memimpin dengan HonestDiD.

HonestDiD (Rambachan dan Roth 2023), relative magnitudes: pelanggaran tren paralel sesudah gempa dibatasi $|\delta_0 - \delta_{-1}| \le \bar M \max_k |\delta_{k} - \delta_{k-1}|$ atas lead, $\bar M \in \{0; 0{,}5; 1; 1{,}5; 2\}$, pada target $\tau$ dengan kovarians RI; dilaporkan selang robust per $\bar M$ dan $\bar M$ titik patah (nilai terkecil ketika selang memuat nol, dan ketika memuat +100% dasar). Varian smoothness ($\Delta^{SD}$, M ∈ {0; 0,005; 0,01; 0,02}) dilaporkan di lampiran. Karena Yogyakarta tidak punya lead, HonestDiD dihitung atas 6 episode berlead dan τ pada 6 episode yang sama dilaporkan di sampingnya.

## 8. Pelaporan besaran

Setiap estimasi dilaporkan dalam poin persen dan relatif terhadap rata-rata pra desa T (rata-rata bobot sama atas episode sampel estimasi itu), dengan selang 95% RI. Hasil utama ditulis dalam bentuk "estimasi b, 95% CI [l, u]", lalu "efek yang tersingkir": kenaikan lebih besar dari u (u/dasar persen) dan penurunan lebih besar dari |l| (bila l di atas −dasar; bila tidak, batas bawah tidak informatif dan dikatakan begitu). Pernyataan ini diberi syarat tren paralel, dan diikuti versi HonestDiD $\bar M = 0{,}5$ dan 1. Tidak ada kalimat "tidak ada efek". Pembanding literatur yang sudah diekstrak (`2026-11-09_pembanding_literatur.md`) dipakai hanya untuk studi dengan konstruk dan rata-rata yang terverifikasi.

## 9. Tahap pertama dan validasi

Tahap pertama per pita b ∈ {VI, VII, VIII+} relatif terhadap C, pada luaran `eq_rep_any` di gelombang sesudah (level, bukan perubahan, karena jendela bencana tidak sama antargelombang),

$$F_e^{b} = \mathbb{E}[\mathrm{EQ}_{i w_e^+} \mid \mathcal{B}_e^b] - \mathbb{E}[\mathrm{EQ}_{i w_e^+} \mid \mathcal{C}_e], \tag{7}$$

hanya untuk episode yang tanggal gempanya berada di dalam jendela ingatan bencana gelombang sesudah: Yogyakarta 2006 (2008, 3 tahun), Sumbar 2009 (2011, Jun 2008–Apr 2011), Pidie Jaya Des 2016 (2018, kolom 2015–2017), Maluku Jan 2023 (2024, kolom 2023). Sumatera Utara 2023 tidak termasuk episode utama (bagian 4). Cianjur Nov 2022, Lombok dan Palu 2018 tidak teramati kuesioner bencana gelombang sesudahnya; untuk ketiganya naskah menulis "tahap pertama tidak teramati". Prediksi: $F^{VIII+} > F^{VII} > F^{VI} > 0$; uji satu sisi RI untuk $F^{VII+}$. Sumbar diharapkan lemah karena formulir nagari; hasilnya dilaporkan apa adanya. Validasi tambahan: `eq_rep_any` di C vs R (terasa vs hampir tidak terasa), dan korban jiwa gempa yang dilaporkan per pita.

## 10. Mekanisme (ditetapkan ex ante, label per uji)

Setiap uji memakai kontras (2) pada luaran lain, episode utama, RI yang sama. Keluarga mekanisme untuk koreksi Benjamini–Hochberg (q < 0,10) terdiri dari tiga uji berlabel "uji mekanisme" (M-A, M-B, M-C); uji berlabel "deskriptif" tidak masuk keluarga dan tidak diberi p-value konfirmatori.

| Kode | Mekanisme | Luaran | Prediksi | Label | Sampel |
|---|---|---|---|---|---|
| M-A | Biaya peluang (pendapatan jatuh) | Δ(pencurian) − Δ(penganiayaan) | Positif: kejahatan harta naik relatif terhadap kekerasan interpersonal | Uji mekanisme | 7 episode; pasangan 2008→2011 (Sumbar) diberi tanda karena rumusan penganiayaan berubah 2011 |
| M-B | Perebutan bantuan dan rekonstruksi | Indikator ada perkelahian dengan sebab harta atau ketidakpuasan kebijakan (`conf_cause_prop` ∪ `conf_cause_policy`; policy hanya 2011+) | Positif | Uji mekanisme | Episode dengan gelombang pra ≥ 2008 (7); kode policy hanya di pasangan dengan kedua gelombang ≥ 2011 |
| M-C | Kehadiran aparat dan perpindahan | Δ conf_any: C dekat (provinsi sama) vs C jauh (provinsi lain di jejak) | Positif bila kekerasan berpindah ke desa terasa yang dekat; nol bila tidak | Uji mekanisme | Episode dengan ≥ 10 C jauh |
| M-D | Kohesi sesudah bencana | Δ jumlah musyawarah desa (`musy_n`, 2018+), T vs C | Positif | Deskriptif (keputusan pembekuan: distribusi RI yang layak tidak ada, lihat bagian 13; dilaporkan dengan SE CV3 atas 4 episode, tanpa p-value konfirmatori) | Episode dengan pasangan 2018→2021 atau 2021→2024 (4) |
| M-B' | Perebutan bantuan: tahap pertama bantuan | Level bantuan pemerintah pusat/kabupaten di gelombang sesudah, T vs C (2008, 2011) | Positif | Deskriptif | Yogyakarta, Sumbar |
| M-B'' | Perebutan bantuan: jenis | Indikator perkelahian warga dengan aparat pemerintah (`conf_n_gov` > 0), T vs C | Positif | Deskriptif | 7 episode |
| M-A' | Komposisi kejahatan | Δ pencurian dan Δ penganiayaan masing-masing; Δ(pencurian) − Δ(perkelahian) | Pencurian positif | Deskriptif | 8 episode |
| H | Fase | τ_e dipisah: jendela sesudah dimulai ≤ 12 bulan (6 episode) vs > 18 bulan (Lombok, Palu) | Kerangka: fase awal lebih negatif (kohesi), fase rekonstruksi lebih positif (perebutan) | Deskriptif; kedua episode fase akhir adalah yang mendorong hasil v1 | 8 episode |

Mekanisme yang tidak bisa diuji dengan PODES dan ditulis di keterbatasan: aliran bantuan per rumah tangga, kepercayaan dan modal sosial (butir gotong royong tidak sebanding antargelombang), dan fase darurat 0–6 bulan (jendela PODES tidak pernah mulai lebih awal dari bulan ke-0 dan biasanya bulan ke-4 atau lebih).

## 11. Heterogenitas (dilandasi teori, dibatasi)

Tiga moderator yang ditentukan sebelum gempa, masing-masing sebagai interaksi $D_{ie} \times Z_{ie}$ pada (3), dengan $\tau_e^{Z=1} - \tau_e^{Z=0}$ dirata-ratakan atas episode, RI untuk selisihnya, keluarga BH tersendiri (q < 0,10):

1. Konflik sebelumnya: satuan pernah melaporkan perkelahian massal pada gelombang mana pun sebelum gelombang pra (untuk Yogyakarta: PODES 2003 lewat `4. cleandata/podes_satuan_2000_2003_induk2005.parquet`, tautan 2003 ke satuan CW2; satuan tanpa tautan 2003 tidak menyumbang di Yogyakarta). Prediksi kerangka: perebutan hadiah membutuhkan pelaku terorganisasi, sehingga efek lebih positif di satuan berkonflik.
2. Multietnis (`multi_ethnic` di gelombang pra). Prediksi: perebutan bantuan lebih mudah mengambil garis kelompok, efek lebih positif.
3. Zona bahaya gempa (peta KRB PVMBG, kelas tinggi vs lainnya, dipetakan ke poligon satuan CW2 di `4. cleandata/units_peta.gpkg`; bila vintage peta tidak dapat dipastikan mendahului gempa episode, moderator ini dilaporkan sebagai deskriptif dan keluar dari keluarga BH). Prediksi: adaptasi dan antisipasi di zona berbahaya mengecilkan efek dalam nilai mutlak.

Heterogenitas tidak dipakai untuk menyelamatkan hasil nol; subkelompok lain adalah deviasi.

## 12. Ketahanan: satu uji untuk satu ancaman

| Kode | Perubahan | Ancaman yang dijawab |
|---|---|---|
| R1 | Tanpa Sumatera Barat 2009 | Formulir nagari dan jorong 2011 (luaran nagari = gabungan jorong) dan rumusan penganiayaan 2011 |
| R2 | Tanpa satuan DKI Jakarta di semua pasangan (sudah di aturan utama); tambahan: tanpa satuan kelurahan di seluruh sampel | Patahan formulir kelurahan 2005–2008 dan perbedaan administrasi kelurahan |
| R3 | Hanya episode yang jendela pra dan sesudahnya di luar Mar 2020–Des 2021 (Yogyakarta, Sumbar, Pidie Jaya), dengan dasar sendiri; ditambah uji langsung: kontras T−C di pasangan 2018→2021 dan 2021→2024 pada himpunan desa episode lain, permutasi label pasangan (seperti E57 v1) | COVID-19 di jendela sesudah (Lombok, Palu) atau jendela pra (2022–23) |
| R4 | Ambang T alternatif: MMI ≥ 6 (dengan C IV–V; sampel bertambah 12 episode VI tanpa VII sebagai sampel perluasan), MMI ≥ 7,5; pita VI sebagai dosis (persamaan 6) | Klasifikasi salah di sekitar ambang VII; nonlinearitas dosis |
| R5 | Klasifikasi "pasti": T bila mmi_mean − mmi_std ≥ 7, C bila mmi_mean + mmi_std < 6; versi ShakeMap alternatif (folder `alt`, gempa dengan > 1 ShakeMap) dan MMI titik (bukan rata-rata luas) | MMI yang dimodelkan, ketidakpastian ShakeMap, dan cara agregasi |
| R6 | Buang satu episode; buang dua episode terbesar (Sumbar, Pidie Jaya); bobot jumlah satuan T; bobot invers varians | Ketergantungan pada satu atau dua episode; estimand per desa |
| R7 | Crosswalk terbaik kedua dari Tahap A (B12, atrisi kumulatif 1,64%); luaran maksimum atas anggota (aturan v1); hanya satuan beranggota satu di kedua gelombang | Atrisi dan pemekaran; agregasi yang menaikkan luaran secara mekanis |
| R8 | Pembanding seluruh jejak (v1); pembanding dicocokkan (provinsi, riwayat konflik, penduduk 2005, 3 tetangga terdekat); kontras di dalam strata pesisir | Kelokalan pembanding; ketidakseimbangan pesisir dan ukuran |
| R9 | Jendela pencemaran 24 dan 48 bulan | Limpahan antarwaktu dan gempa berulang |
| R10 | Kontras isian kosong (pra → sesudah); luaran kematian dalam perkelahian | Galat pencatatan diferensial dan diskresi kepala desa |
| R11 | Baseline rata-rata semua gelombang pra (gaya imputasi) alih-alih gelombang pra terakhir | Beda level pra yang kebetulan (dibaca bersama pengapit ANCOVA) |
| R12 | Lead dan HonestDiD dihitung dengan kovarians jackknife, bukan RI | Kepekaan kovarians dengan 8 episode |

Semua baris memakai sampel yang didefinisikan di tabelnya sendiri dan dilaporkan dengan selang 95%; tidak ada baris yang diberi status "lolos" atau "gagal" dari p-value saja.

## 13. Daya uji dan MDE (Tahap C, dari eksposur saja)

Sebelum pembekuan, Tahap C1 (11 November 2026, `C1_daya_uji.md`, skrip `c02_estimasi.py --mode plasebo`) menghitung SD RI pasangan plasebo untuk $\tau$, $\tau^A$, dan setiap mekanisme pada sampel 7 episode utama dengan crosswalk CW2 (2.000 undian, seed 20261111; luaran dibaca hanya di pasangan plasebo; setiap episode diberi pasangan plasebo yang layak menurut bagian 6.1 dan aturan 4 sesudah pencemaran ulang); MDE pada daya 80% dan α 5% = 2,80 × SD RI, dalam pp dan persen dasar plasebo (rata-rata luaran desa T di gelombang pra plasebo: konflik 4,55 pp). Angka ini ditulis ke PAP sebelum beku dan tidak diubah sesudahnya.

| Estimand | SD RI (pp) | MDE (pp) | MDE (% dasar plasebo) |
|---|---|---|---|
| $\tau$, 7 episode | 1,74 | 4,88 | 107 |
| $\tau^A$ | 1,00 | 2,80 | 62 |
| $\tau$ pada 6 episode berlead | 2,07 | 5,79 | 127 |
| $\tau$ bobot $n_T$ | 3,21 | 8,99 | 197 |
| Spesifikasi v1 pada CW2 (8 episode v1) | 1,45 | 4,05 | — |
| Dosis VI; VII; VIII+ vs C | 1,65; 1,51; 5,89 | 4,62; 4,24; 16,5 | 102; 93; 362 |
| Lead −2; −3; −4 | 1,59; 2,98; 5,31 | 4,46; 8,35; 14,9 | 98; 183; 326 |
| M-A Δ(pencurian) − Δ(penganiayaan) | 3,75 | 10,5 | 24 (dasar pencurian 44,6) |
| M-B sebab harta/kebijakan | 0,69 | 1,93 | 678 (dasar 0,28) |
| M-C C dekat vs C jauh (3 episode; 64 nilai RI) | 2,56 | 7,17 | 157 |
| M-D Δ musyawarah per desa (satuan: musyawarah) | 1,99 | 5,56 | 79 (dasar 7,0) |
| C vs R | 1,28 | 3,58 | 79 (dasar C 3,90) |

Tanpa destinasi 2018→2021: SD $\tau$ 1,70, $\tau^A$ 1,02. MDE $\tau$ melampaui 100% dasar, sehingga abstrak menyatakannya. Rujukan v1: SD RI 1,56 pp, MDE 4,4 pp (112% dasar).

Daya uji pra-tren (bagian 7; kovarians RI dari 1.865 undian yang memuat ketiga lead): terhadap tren linear diferensial yang menggeser $\tau$ sebesar 50% dasar, daya 0,34 dan nilai harapan $\hat\tau$ bersyarat lolos 2,9 pp (bias 2,3 pp); terhadap 100% dasar, daya 0,92 dan nilai harapan bersyarat lolos 6,9 pp (bias 4,6 pp). Karena daya terhadap tren 100% dasar di atas 50%, aturan bagian 14.4 tidak memaksa teks utama memimpin dengan HonestDiD; HonestDiD tetap dilaporkan, dan naskah menyatakan bahwa uji pra-tren tidak berdaya terhadap tren sebesar 50% dasar.

Catatan M-D: distribusi RI M-D hanya memuat 71 nilai unik (1.766 undian valid) dan terbentuk dari episode yang bukan episode M-D, karena luaran musyawarah hanya ada 2018–2024 dan pasangan 2021→2024 tercemar gempa sendiri untuk Lombok dan Palu. Keputusan pembekuan: M-D dipindah dari keluarga BH ke deskriptif, karena distribusi nolnya tidak berasal dari episode M-D dan CV3 atas 4 episode terlalu lemah untuk uji konfirmatori; M-D dilaporkan dengan SE CV3 dan RI berlabel pelengkap.

## 14. Uji berganda dan aturan tafsir (ditetapkan sekarang)

1. Satu uji konfirmatori: $\tau = 0$ dengan RI. Pengapit $\tau^A$ dan spesifikasi v1 bukan uji tambahan; keduanya dilaporkan untuk menafsirkan τ.
2. Pengapit: bila $\hat\tau$ dan $\hat\tau^A$ setanda dan selang keduanya memuat nol, naskah melaporkan null berbatas dengan batas dari selang yang lebih lebar; bila setanda dan salah satu selang tidak memuat nol, klaimnya "bukti awal" dengan tanda itu, bukan "efek"; bila berbeda tanda, naskah menyatakan tanda efek tidak teridentifikasi oleh data ini.
3. Keluarga mekanisme (M-A sampai M-C): BH q < 0,10, dan tanda sesuai prediksi, dan rentang buang-satu tidak berubah tanda. Bila tidak, "tidak terbukti" (bukan "terbantah"). Keluarga heterogenitas: aturan yang sama.
4. Bila uji pra-tren menolak pada 5%, atau daya ujinya terhadap tren 100% dasar di bawah 50%, teks utama memimpin dengan selang HonestDiD.
5. Bila rentang buang-satu-episode melintasi nol padahal selang utama tidak, atau sebaliknya, abstrak menyebut ketergantungan itu.
6. Tahap pertama: bila $F^{VII+}$ pada empat episode teramati tidak positif, naskah menyatakan bahwa paparan tidak tervalidasi oleh laporan desa dan menurunkan klaim menjadi "intensitas yang dimodelkan".
7. Kalimat hasil utama: "the estimate is b, 95% CI [l, u]; under parallel trends it rules out increases above u/dasar percent of the baseline; allowing post-earthquake trend violations up to M̄ = 0,5 of the largest pre-period change, ...".

## 15. Deviasi, kode, dan pembekuan

1. Analisis di luar PAP ini dicatat di `v2_fable/quality_reports/log_deviasi_v2.md` sebelum dijalankan, dengan tanggal, alasan, dan label eksploratif, dan dilaporkan di lampiran apa pun hasilnya.
2. Kode yang dibekukan bersama PAP (SHA-256 di `PAP_v2_kode.sha256`): modul sampel dan estimand v2, skrip estimasi, skrip inferensi, skrip HonestDiD. Skrip menolak pasangan aktual bila hash PAP tidak cocok.
3. Pembekuan oleh Claude atas delegasi Billy (11 Nov 2026), dengan tanggal dan hash dicatat; Billy dapat menarik pembekuan sebelum unggahan registri, dan penarikan itu dicatat. Salinan diunggah Billy ke registri publik.
4. Semua skrip Python dijalankan dengan `-I`; seed dicatat; satu master mereproduksi semua tabel.
5. Tidak ada kode desa atau mikrodata mentah di keluaran yang dibagikan.

## 16. Keputusan yang dulu bergantung pada Tahap A (ditutup 11 Nov 2026)

1. Definisi satuan, atrisi per gelombang, dan jumlah satuan per pita per episode (tabel bagian 4 dihitung ulang; aturan 4 bisa mengubah himpunan episode bila jumlah T turun di bawah 10).
2. Apakah satuan multi-desa ada; bila tidak, aturan rata-rata anggota dan R7 bagian agregasi gugur.
3. Crosswalk terbaik kedua untuk R7.
4. Pemetaan peta KRB ke satuan (heterogenitas 3) dan tautan PODES 2003 bagian B (heterogenitas 1 untuk Yogyakarta, lead tambahan Sumbar).
5. Bila Tahap A memilih satuan dengan garis keturunan 2003 atau 2011, jendela dan aturan pencemaran tidak berubah, tetapi kovariat 2005 untuk keseimbangan dan pencocokan harus dipetakan ulang.
