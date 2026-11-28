# Indeks paparan gempa sebagai kontribusi, TWFE sebagai penerapan (18 Nov 2026)

Sasaran yang dinilai: Tier B (JDE, JUE, JPubE, JEEM), dengan penilaian terpisah untuk Tier C. Keputusan Billy tidak dibuka lagi di sini: kontribusi naskah adalah pembangunan indeks paparan, dan penerapan empirisnya TWFE panel biasa. Tidak ada regresi atau analisis baru yang dijalankan untuk laporan ini; semua angka hasil dibaca dari berkas yang sudah ada (`5. output/tables/p29_*`, `p34_*`, `p39_*`, `p40_*`, `2. log/p29_bobot.log`) dan dari log deviasi D56–D82a. Tidak ada mikrodata PODES yang dibuka; yang dibaca hanya nama kolom data bersih.

Catatan sumber. Kuota OpenAlex tanpa kunci habis hari ini (HTTP 429, anggaran harian bersama), jadi pencarian OpenAlex tidak bisa dijalankan. Gantinya: teks lengkap paper di `5. main literature/_teks_markdown`, pencarian web ke RePEc/IDEAS, IZA, NBER, CESifo, dan PDF IZA DP 17925 yang diunduh dan dibaca bagian ukurannya. Status verifikasi tiap paper ditulis di Bagian 1.

## Putusan singkat

Indeks ini, sebagaimana dirumuskan sekarang, bukan kontribusi Tier B, dan peluangnya di JDE/JUE/JPubE/JEEM saya nilai sangat kecil. Tiga dari empat unsur yang diklaim baru sudah ada di literatur ekonomi: akumulasi antargempa, jarak hiposentral, dan pembangunan paparan hanya dari katalog. Unsur keempat, radius tetap, juga sudah dipakai. Yang benar-benar belum saya temukan di literatur gempa adalah satu hal: karena indeks hanya memakai katalog, proses penugasannya bisa ditulis, katalog tandingan bisa dibangkitkan, dan keseimbangan serta plasebo bisa diuji dengan inferensi pengacakan. Sifat itu nyata, tetapi dalam data ini justru sifat itulah yang menunjukkan penerapan TWFE-nya tidak kausal.

Untuk Tier C (misalnya World Development) naskah ini mungkin layak, dengan syarat bagian validasi tanpa luaran konflik dikerjakan dan hasilnya mendukung. Tanpa validasi itu, indeks paling tepat ditempatkan sebagai bagian data dan lampiran dari naskah yang lebih luas, bukan sebagai naskah sendiri. Kuartil SJR jurnal Tier C pada tahun pengiriman BELUM TERVERIFIKASI.

## 1. Posisi kontribusi

### 1.1 Bagaimana literatur ekonomi mengukur paparan gempa

Ukuran yang dipakai terbagi ke lima kelompok. Kelompok pertama memakai peta guncangan USGS ShakeMap secara langsung: Kirchberger (2017, JDE) memakai MMI ShakeMap untuk gempa Yogyakarta 2006 dan menyebutnya ukuran eksogen; Orderud (2025) memakai MMI dan PGA ShakeMap untuk Haiti; Joseph (2022) memakai MMI. Kelompok kedua menghitung guncangan sendiri dari katalog dengan persamaan atenuasi (GMPE, rumus seismologi yang memprediksi percepatan tanah dari magnitudo, jarak, dan kedalaman): Gignoux dan Menéndez (2016, JDE) menghitung PGA per kecamatan IFLS dari Centennial Earthquake Catalog dengan Zhao et al. (2006); Shui et al. (2025) menghitung PGA per kode pos dengan persamaan Dost et al. (2004). Kelompok ketiga memakai radius tetap dan ambang magnitudo: Bentzen (2019, EJ) memakai gempa M ≥ 6 dalam 100 km dari batas distrik; Buonanno et al. (2023, EJPE) memakai dummy episentrum dalam d km dari batas kota (utama 5 km) dan ambang Mw 4,63; Keefer et al. (2011) memakai radius 15 km dengan uji 30 dan 50 km (angka radius Keefer saya ambil dari laporan promotor, tidak saya cek ulang ke teks). Kelompok keempat memakai intensitas makroseismik hasil survei lapangan (Italia: Belloc et al. 2016, Masiero dan Santarossa 2021, Basile et al. 2024). Kelompok kelima memakai magnitudo maksimum per wilayah: Huang et al. (2024, WD) per prefektur dengan jendela 0–3 tahun dan 4 tahun lebih; Felbermayr dan Gröschl (2014, JDE) per negara-tahun.

### 1.2 Pesaing terdekat dan apa yang baru terhadap masing-masing

| Paper | Ukuran paparan (terverifikasi dari) | Yang sudah ada di sana | Yang tidak ada di sana |
|---|---|---|---|
| Gignoux dan Menéndez 2016, JDE | PGA dari katalog (Centennial) dengan GMPE Zhao 2006, per kecamatan, riwayat per jendela umur 0–1, 2–5, 6–12 tahun (teks lokal: bagian data dan Lampiran A.1) | Hanya katalog; kedalaman; akumulasi riwayat; Indonesia; dasar fisik | Bobot peluruhan kontinu; satuan desa; katalog tandingan dan uji keseimbangan berbasis pengacakan |
| Shui et al. 2025, IZA DP 17925 | PGA terakumulasi k tahun (utama 3 tahun), GMPE Dost 2004 dengan jarak hiposentral; uji kekokohan jumlah gempa (PDF dibaca: persamaan 1–2 dan paragraf keterbatasan) | Akumulasi; jarak hiposentral; hanya katalog; mereka sendiri menulis bobot rata dalam jendela sebagai keterbatasan | Peluruhan menurut umur gempa; uji berbasis pengacakan |
| Bai dan Li 2021, WD | PGA enam gempa 2004–2007 per kecamatan (data USGS), jumlah kejadian dengan PGA > 1,4%g, dan intensitas terakumulasi (teks lokal: bagian 2) | Akumulasi dan frekuensi; Indonesia | Banyak gempa; peluruhan; uji berbasis pengacakan. Apakah PGA mereka dari ShakeMap atau hitungan sendiri BELUM TERVERIFIKASI |
| Bentzen 2019, EJ | M ≥ 6 dalam 100 km dari batas distrik; jarak ke zona gempa (teks lokal: catatan kaki 19) | Radius tetap 100 km | Jarak dan kedalaman di dalam radius; akumulasi |
| Buonanno et al. 2023, EJPE | Dummy dan jumlah gempa dalam d km; alasan memakai magnitudo, bukan intensitas: "kurang bergantung pada penilaian subjektif" (teks lokal: §3) | Argumen katalog lebih objektif daripada intensitas; frekuensi lawan magnitudo | Variasi waktu dalam panel; kedalaman; peluruhan |
| Ikefuji et al. 2022, JASA | Intensitas gempa prediktif yang bergantung pada semua gempa lampau dengan bobot lebih besar untuk yang baru (hanya abstrak lewat pencarian) | Bobot menurun menurut umur gempa | Bentuk fungsional bobotnya BELUM TERVERIFIKASI; konteksnya harga properti Jepang |
| Skoufias, Strobl dan Tveit 2021, IJDRS | Indeks kerusakan gempa kabupaten Indonesia 2004–2014 dari peta gerak tanah puncak dan kurva kerapuhan bangunan, diagregasi dengan lampu malam (abstrak) | "Indeks" gempa untuk Indonesia yang sudah terbit | Satuan desa; akumulasi berpeluruhan. Sumber peta gerak tanahnya BELUM TERVERIFIKASI |
| Hsiang dan Jina 2014, NBER | Paparan angin siklon per negara-tahun dengan lag terdistribusi (abstrak) | Lag terdistribusi yang diestimasi, bukan peluruhan yang dipatok | Gempa |

Jawaban jujurnya per unsur. Akumulasi sudah ada (Gignoux dan Menéndez, Bai dan Li, Shui et al.). Kedalaman lewat jarak hiposentral sudah ada (Shui et al.; Zhao 2006 di Gignoux dan Menéndez memuat suku kedalaman). Radius tetap sudah ada (Bentzen, Keefer et al., Buonanno et al.). Hanya-katalog sudah ada, dan di JDE, untuk Indonesia (Gignoux dan Menéndez). Peluruhan eksponensial dengan waktu paruh yang dinyatakan belum saya temukan di paper gempa bidang pembangunan, tetapi Hsiang dan Jina menunjukkan cara yang lebih umum: mengestimasi koefisien per lag. Wasit akan bertanya mengapa θ dipatok padahal panelnya memungkinkan lag terdistribusi, dan laporan promotor memang sudah punya lag terdistribusi itu.

Yang tersisa sebagai kebaruan ada tiga, semuanya sempit. Pertama, gabungan keempat unsur pada satuan desa, 6.262 gempa, dan lima sampai tujuh gelombang. Kedua, argumen desain: indeks hanya-katalog punya proses penugasan yang bisa disimulasikan (tanggal mulai rangkaian gempa dipermutasi di dalam zona Slab2), sehingga paparan harapan, uji keseimbangan lintasan, dan plasebo bisa dihitung dengan inferensi pengacakan menurut Borusyak dan Hull (2023). Pencarian saya tidak menemukan paper gempa yang melakukan ini, tetapi pencariannya terbatas (tanpa OpenAlex), jadi klaim "belum ada" berstatus BELUM TERVERIFIKASI. Ketiga, produk data: indeks desa × gelombang (atau × bulan) yang seluruh bahannya publik (ComCat dan poligon HDX) dan bisa dirilis.

### 1.3 Kelemahan bentuk fungsional dan cara membelanya

Magnitudo adalah logaritma energi, sehingga M/r² tidak punya dasar fisik. Dari M5 ke M8 pembilang hanya naik 1,6 kali, padahal energi naik sekitar 30.000 kali. Akibatnya indeks ini pada praktiknya adalah hitungan gempa M ≥ 5 yang dibobot kedekatan dan kebaruan, bukan ukuran guncangan. Data proyek sendiri menunjukkannya. Pada 2.047.064 pasangan desa–gempa ShakeMap, korelasi peringkat M/r² dengan MMI hanya 0,42 (episentral berlantai 0,43), sedangkan bentuk logaritmik (MMI = 3,69 + 0,81 M − 1,01 ln r) menjelaskan 72% varians (`p34_korelasi_promotor.csv`, `p34_regresi_mmi.csv`). Dalam radius 100 km, jumlah gempa saja memberi −0,92 per SD, dan bila dimasukkan bersama, koefisien frekuensi −0,63 sedangkan suku M/r² −0,37 (`p29_radius_bulan_hipo_r100_2000.csv`). Wasit seismologi atau ekonom bencana akan langsung menunjuk Gignoux dan Menéndez, yang sepuluh tahun lalu sudah memakai GMPE dari katalog.

Usul saya: rumus promotor tetap ukuran utama, tetapi naskah menyebutnya dengan nama yang jujur, yaitu indeks kedekatan dan kebaruan gempa (proximity- and recency-weighted earthquake count), dan tidak menyebutnya ukuran guncangan. Di sampingnya dilaporkan satu saudara yang berdasar fisik dan tetap hanya-katalog: suku M/r² diganti intensitas prediksi dari persamaan yang hanya butuh magnitudo dan jarak hiposentral, misalnya Allen et al. (2012), yang kodenya sudah ada di `00. input/ipe_allen2012`, atau PGA Zhao (2006) dengan kelas tapak dipatok sama untuk semua desa (tanpa Vs30). Struktur lain (radius, bulan, θ, jendela) sama persis. Catatan: paparan v4.1 yang sudah ada (D74: −0,54, p pengacakan 0,051) memakai Vs30 sehingga bukan hanya-katalog; versi tanpa Vs30 belum dibangun. Dua ukuran ini lalu diadu di bagian validasi (Bagian 2), dan penerapan TWFE dilaporkan untuk keduanya. Bila keduanya sejalan, bentuk fungsional tidak menentukan hasil. Bila berbeda, naskah harus mengatakannya.

Ada dua hal lain yang akan ditanyakan. Katalog mencampur skala magnitudo: 78–88% kejadian M ≥ 4,5 berskala mb (`p39_kelengkapan.csv`), yang jenuh pada gempa besar; porsi mb di antara M ≥ 5 perlu dihitung dan dilaporkan. Lalu gempa susulan dihitung satu per satu, sehingga satu rangkaian besar menyumbang banyak suku; versi per rangkaian (Gardner–Knopoff, `p14_gempa_rangkaian.csv`) sudah tersedia sebagai uji.

## 2. Bagian validasi tanpa luaran konflik

Kontribusi pengukuran dipercaya bila indeks terbukti mengukur sesuatu yang nyata dengan data yang tidak dipakai untuk membangunnya, dan bila setiap pilihan (kedalaman, radius, peluruhan, tahun mulai) ditunjukkan akibatnya. Semua uji di bawah tidak menyentuh luaran konflik. Tidak satu pun saya jalankan.

**V1. ShakeMap sebagai pembanding, bukan bahan.** Data ada: `4. cleandata/c11_mmi_satuan_gempa_CAS26.parquet` (2.114 peta; 2.047.064 pasangan dari 1.743 gempa). Yang sudah ada hanya tingkat pasangan (korelasi 0,42 tadi) dan cakupan radius per kelas magnitudo (`p34_cakupan_per_magnitudo.csv`: radius 100 km mencakup 98% pasangan MMI ≥ VI untuk M7–7,5, tetapi 62% untuk M7,5–8 dan 5% untuk M ≥ 8). Yang perlu dikerjakan adalah validasi pada tingkat indeks: untuk tiap desa-gelombang, bandingkan indeks dengan akumulasi berpeluruhan dari MMI atau PGA ShakeMap, dalam tingkat dan di dalam desa (sesudah efek tetap desa dan gelombang), untuk rumus promotor dan saudara GMPE-nya. Korelasi di dalam desa adalah angka yang menentukan, karena TWFE hanya memakai variasi itu. Angka cakupan M ≥ 8 perlu ditulis terbuka: gempa terbesar justru paling banyak terpotong radius 100 km.

**V2. Laporan gempa oleh kepala desa di PODES.** Data ada di `../4. cleandata/podes_desa_gelombang.parquet` (kolom `eq_rep_any`, `eq_rep_n`, `eq_rep_deaths`, dan hitungan per tahun) dan sudah teragregasi ke satuan (`eq_rep_any`, `eq_death_any` di `d01_panel_satuan_v3.parquet`). Ujinya: apakah komponen baru indeks memprediksi laporan bencana gempa pada gelombang yang sama, dan apakah komponen gempa sesudah pencacahan tidak memprediksinya. Jendela ingatan butir bencana berbeda antargelombang, jadi komponen indeks harus dipotong mengikuti jendela tiap gelombang. Skrip lama (`g5_12_dgp_indonesia.py`) pernah memakai `eq_rep_any` sebagai tahap pertama untuk desain MMI biner; dengan indeks promotor BELUM dikerjakan. Keterbatasannya: pelapor butir ini sama dengan pelapor konflik.

**V3. Kerusakan dan korban BNPB.** Yang ada di `00. input/bnpb`: jumlah kejadian per kabupaten 2010–2024 (semua jenis bencana digabung) dan berkas `stat_by_wil` per provinsi per tahun 2000–2023 dengan kolom kejadian, meninggal, dan rumah rusak berat. Apakah berkas itu bisa dipisah per jenis bencana dan per kabupaten BELUM TERVERIFIKASI (saya hanya membaca kepala berkas). Bila bisa, indeks yang diagregasi ke kabupaten-tahun diuji terhadap rumah rusak dan korban akibat gempa.

**V4. Kerusakan bangunan per kejadian.** Ada peta tingkat kerusakan Copernicus EMS untuk lima aktivasi (`copernicus_ems`: EMSR304, 317, 393, 493, 641) dan peta proksi kerusakan ARIA/EOS untuk Palu 2018, Mamuju 2021, dan Cianjur 2022 (`dpm_eos`). Ini hanya memvalidasi suku per gempa (M/r² lawan intensitas prediksi) di dalam satu kejadian, bukan akumulasinya. Belum ada skrip yang mengolahnya di v2_fable (BELUM TERVERIFIKASI untuk folder lain).

**V5. Lampu malam.** Raster harmonisasi Li et al. (2020) 1992–2024 ada di `li2020_hntl/raw`; data Chen et al. (2021) hanya metadata. Statistik per desa belum dibuat. Saya menaruh ini paling akhir: untuk gempa M5–6 sinyalnya lemah, dan lampu malam lebih mirip luaran ekonomi daripada pembanding pengukuran.

**V6. Perilaku tiap unsur indeks.** Sebagian besar sudah ada dan tinggal dirapikan menjadi satu tabel. Kedalaman: tanpa kedalaman dan tanpa lantai, nilai tertinggi 18.772 kali median; dengan jarak hiposentral 51 kali, 1% teratas menyumbang 11% total (D81; `p29_deskripsi_bulan_hipo_r100_2000.csv`). Radius: 25 sampai 200 km dan dasar seismologinya (D70, D71, D78). Tahun mulai: 1990 lawan 2000 (D77, D80); jendela 15 tahun gelombang 2011 dan 2014 terpotong di kiri bila mulai 2000, dan ini harus ditulis. Bulanan lawan tahunan (D72). Nol dan sebaran: 1,6% desa-gelombang bernilai nol; indeks turun dari gelombang sebelumnya pada 65% desa-gelombang karena peluruhan. Kelengkapan katalog: Mc ≤ 5,0 di semua periode (`p39_kelengkapan.csv`). Yang BELUM ada untuk versi akhir (hiposentral, 100 km, sejak 2000): kepekaan terhadap waktu paruh (misalnya 3, 6, 12 tahun, tanpa peluruhan) dan jendela (10, 15 tahun), serta kepekaan terhadap titik desa (titik representatif lawan sentroid; 3 sumber lokasi).

Peluruhan tidak bisa divalidasi dengan data fisik, karena θ adalah asumsi tentang ingatan dan pemulihan, bukan tentang guncangan. Naskah harus mengatakannya, memberi dasar literatur (Gallagher 2014 untuk memudarnya respons terhadap banjir; angkanya BELUM TERVERIFIKASI ke teks), dan menunjukkan kepekaan.

**V7. Uji atas klaim eksogenitas itu sendiri.** Alasan membuang ShakeMap adalah MMI bergantung pada laporan warga dan kerapatan stasiun. Itu sekarang pernyataan, belum bukti. Ujinya bisa dikerjakan tanpa luaran: selisih antara MMI ShakeMap dan intensitas prediksi dari katalog, per pasangan, diregresikan pada penduduk dan status kota 2005 (`d24_kovariat2005_v3.dta`) dan pada jumlah titik pengamatan per peta (kolom `n_point` di `c11_mmi_gempa_ringkas_CAS26.parquet`; arti persis kolom itu perlu dicek di `c11_mmi_cas26.py`). Bila selisihnya memang berhubungan dengan kepadatan, itu temuan yang berguna bagi literatur yang memakai ShakeMap (Kirchberger 2017 menyebutnya eksogen). Bila tidak, argumen eksogenitas harus dilunakkan menjadi argumen keterulangan dan keterujian.

Urutan kerja yang saya sarankan: V1 tingkat indeks, V2, V7, lalu tabel V6; V3 dan V4 bila datanya ternyata bisa dipakai.

## 3. Penerapan TWFE

**Spesifikasi.** Untuk desa i (satuan garis keturunan) dan gelombang t ∈ {2011, 2014, 2018, 2021, 2024}:

y_it = α_i + λ_t + β · Gempa_it / SD(Gempa) + ε_it,

dengan y_it = 100 bila ada laporan perkelahian massal dan 0 bila tidak (model probabilitas linear), α_i efek tetap desa, λ_t efek tetap gelombang, Gempa_it indeks sebagaimana didefinisikan, dan SD dihitung pada panel estimasi. Sampel: 17.505 satuan KRB tinggi yang teramati di semua gelombang. Galat baku diklaster per kabupaten (230 klaster). Karena paparan ditugaskan oleh rangkaian gempa, p dan selang utama berasal dari inferensi pengacakan: 2.000 katalog tandingan dengan tanggal mulai rangkaian dipermutasi di dalam zona Slab2.

**Estimand dalam kata-kata.** β adalah rata-rata berbobot dari hubungan, di dalam desa yang sama, antara penyimpangan indeks dari rata-rata desa itu (sesudah guncangan bersama per gelombang dibuang) dan penyimpangan peluang laporan perkelahian massal. β sama dengan efek kenaikan satu SD paparan hanya bila lintasan paparan tidak berhubungan dengan lintasan konflik tanpa gempa dan efeknya linear serta sama di semua desa dan gelombang. Kedua syarat itu tidak terpenuhi di sini, jadi β dilaporkan sebagai asosiasi di dalam desa.

**Bahasa klaim.** Yang boleh ditulis: "Within villages, waves with a one-standard-deviation higher exposure index are associated with a 0.72 percentage point lower probability of a reported mass fight (95% CI −1.30 to −0.13 with district-clustered standard errors; randomization-inference p = 0.07–0.09, interval −1.70 to 0.11), against a baseline mean of 3.51." Yang tidak boleh: "earthquakes reduce conflict", "effect", "impact", atau tafsiran mekanisme. Status klaim menurut publication-bar: klaim kausal *not established*; asosiasi negatif *narrower*, yaitu ada pada panel 2011–2024, bergantung pada gelombang 2021, dan tidak terbedakan dari nol pada inferensi tingkat gempa.

**Diagnostik minimum yang harus tampil di samping TWFE**, semuanya sudah ada hasilnya:

1. Plasebo gempa sesudah pencacahan: −0,15, p pengacakan 0,55 (lolos). Ini tidak menebus butir 2.
2. Keseimbangan lintasan paparan terhadap konflik pra-panel: gagal. Kemiringan paparan per desa berkorelasi dengan konflik 2008 (r 0,07, p 0,002), perubahan 2005–2008 (r 0,03, p 0,003), dan log penduduk (r 0,25, p 0,04); uji gabungan p 0,034 (`p40_keseimbangan.csv`). Inilah alasan utama hasilnya tidak kausal, dan harus ada di teks utama, bukan lampiran.
3. Tanpa gelombang 2021: −0,35 dengan selang klaster [−0,82; 0,13]. Ada selisih angka yang perlu diluruskan sebelum dikutip: `p40_rekentering.csv` dan `2. log/p40_rekentering_bh.log` mencatat p pengacakan 0,3775, sedangkan baris hasil D82 di log deviasi menulis 0,49. Angka 0,485 di berkas adalah batas atas selang pengacakan, jadi tampaknya tertukar. Kesimpulannya sama.
4. Inferensi tingkat gempa di samping klaster kabupaten, dengan selang pengacakan [−1,70; 0,11]; rekentering Borusyak–Hull tidak mengubah estimasi (−0,71) karena paparan harapan menjelaskan sekitar 0% varians di dalam desa.
5. Bobot negatif: 49.430 dari 86.057 sel berbobot negatif, jumlah −0,35 (`2. log/p29_bobot.log`). Tanda β hanya bisa dibaca sebagai tanda efek rata-rata bila efeknya homogen.
6. Kestabilan: provinsi × gelombang −0,59; karakteristik 2005 × gelombang −0,56; tanpa Aceh −0,90 (p 0,08, keseimbangan tetap gagal); buang satu rangkaian −0,71 sampai −0,88.
7. Kepekaan definisi indeks: radius (25 km −0,38; 50 km −0,55; 75–200 km −0,67 sampai −0,79), dengan dan tanpa kedalaman, tahun mulai, dan saudara GMPE dari Bagian 1.3.
8. Lag terdistribusi komponen baru: gelombang pertama −0,58 (p 0,058), sesudahnya mendekati nol.

Satu hal untuk dipertimbangkan Billy, tanpa mengubah keputusan TWFE: koefisien statis mencampur gempa baru dengan peluruhan gempa lama, dan indeks turun pada 65% desa-gelombang. Lag terdistribusi komponen baru adalah bentuk TWFE yang paling mudah ditafsirkan dan sebaiknya ditampilkan sejajar dengan koefisien statis.

## 4. Kerangka naskah

Judul kerja: "Repeated Earthquake Exposure and Communal Conflict: Evidence from Indonesian Villages".

1. Introduction. Masalah pengukuran (biner, satu kejadian, ShakeMap), apa yang dibangun, bagaimana divalidasi, apa yang ditunjukkan penerapannya, dan batasnya.
2. Measuring earthquake exposure in economics. Lima kelompok ukuran di Bagian 1.1; Tabel 1 membandingkan paper terdekat menurut sumber data, kedalaman, akumulasi, peluruhan, dan keterujian.
3. The exposure index. Definisi, tiap pilihan beserta dasarnya, saudara GMPE. Gambar 1 ilustrasi (sudah ada, `p37`); Gambar 2 peta per gelombang (sudah ada, `p38`); Tabel 2 sebaran, nol, dan konsentrasi.
4. Validation. V1, V2, V7, lalu V3–V4 bila ada. Tabel 3 indeks lawan ShakeMap (tingkat dan di dalam desa); Tabel 4 laporan gempa PODES; Tabel 5 selisih ShakeMap lawan kepadatan; Gambar 3 perilaku kedalaman dan radius.
5. Assignment process and design-based checks. Katalog tandingan, paparan harapan, uji keseimbangan lintasan. Tabel 6 keseimbangan.
6. Application: exposure and reported mass fights. Data PODES, spesifikasi, Tabel 7 TWFE (hemat ke lengkap, sampel sama), Tabel 8 diagnostik (plasebo, pengacakan, tanpa 2021, bobot negatif), Gambar 4 lag terdistribusi, subbagian Limitations.
7. Conclusion.

Lampiran: kelengkapan katalog dan campuran skala magnitudo; radius dan seismologi; kepekaan waktu paruh, jendela, tahun mulai, bulanan lawan tahunan; versi per rangkaian; buang satu rangkaian dan tanpa Aceh; panel 2008 dan 2005; riwayat lengkap spesifikasi yang sudah dilihat (D56–D82a) dan PAP.

**Draf paragraf kontribusi (Inggris).**

Most economic studies of earthquakes measure exposure with a binary indicator for one event or with modelled shaking maps, and the few that accumulate shaking across events weight old and recent earthquakes equally (Gignoux and Menéndez, 2016; Bai and Li, 2021; Shui et al., 2025). We construct a village-level index of repeated earthquake exposure for Indonesia that uses only the earthquake catalogue: each of 6,262 magnitude-5 or larger earthquakes since 2000 within 100 km of a village enters with a weight that falls with hypocentral distance and with the time elapsed since the earthquake. Because the index has no inputs that depend on local conditions, its assignment process can be simulated, and we use counterfactual catalogues to test whether changes in exposure are balanced on prior village characteristics. We validate the index against shaking maps, village-reported earthquake damage, and a ground-motion-based alternative built from the same catalogue. In an application to 17,505 high-hazard villages, a one-standard-deviation higher index is associated with a 0.72 percentage point lower probability of a reported mass fight within villages, but the association depends on the 2021 survey wave, is not distinguishable from zero under earthquake-level randomization inference, and the balance test fails; we do not interpret it as causal.

Catatan pemakaian: kalimat validasi baru boleh dipakai sesudah V1 dan V2 dikerjakan dan hasilnya mendukung. Frasa "weight old and recent earthquakes equally" benar untuk Shui et al. dan Bai dan Li; Gignoux dan Menéndez memakai jendela umur, jadi kalimat itu perlu dirapikan sebelum masuk naskah.

## 5. Tiga perubahan yang paling menaikkan peluang

Pertama, kerjakan validasi tanpa luaran konflik (V1 pada tingkat indeks, V2, V7) dan jadikan itu inti naskah. Tanpa bukti bahwa indeks mengukur sesuatu, yang tersisa hanya rumus.

Kedua, tangani bentuk fungsional secara terbuka: namai rumus promotor sebagai hitungan berbobot kedekatan dan kebaruan, bangun saudara GMPE yang hanya-katalog, dan laporkan keduanya di validasi dan di penerapan, beserta versi per rangkaian gempa.

Ketiga, pindahkan bobot kontribusi dari rumus ke keterujian: indeks hanya-katalog memungkinkan uji keseimbangan berbasis pengacakan, dan uji itu menunjukkan bahwa TWFE dengan galat baku klaster (selang yang tidak memuat nol) memberi kesan lebih kuat daripada yang didukung desain. Pelajaran itu berlaku juga bagi paper yang memakai indeks akumulasi serupa dengan efek tetap. Ini pembingkaian yang paling jujur terhadap hasil, dan menurut saya paling mungkin diterima wasit Tier C.

## 6. Risiko yang akan diangkat wasit

Dengan data yang ada bisa dijawab: bentuk fungsional (saudara GMPE); susulan (versi per rangkaian); potongan kiri katalog (versi 1990); radius memotong gempa M ≥ 8 (tabel cakupan dan radius 150–200 km); θ dipatok (kepekaan dan lag terdistribusi). Tidak bisa dijawab dengan data yang ada: lintasan paparan tidak seimbang terhadap konflik pra-panel; hasil bergantung pada gelombang 2021 yang bertepatan dengan COVID; pelapor luaran dan pelapor butir validasi PODES sama.

## 7. Yang belum terverifikasi

Kebaruan "belum ada paper gempa yang memakai katalog tandingan dan uji keseimbangan berbasis pengacakan" hanya bersandar pada pencarian web terbatas; perlu diulang di OpenAlex dengan kunci API. Ikefuji et al. (2022), Skoufias et al. (2021), Hsiang dan Jina (2014), Felbermayr dan Gröschl (2014), Fabian et al. (2019, EDE), Lackner (2018), Koster dan van Ommeren (2015, EER), dan Méon et al. (2026, JDS) hanya sampai abstrak atau ringkasan pencarian; rincian ukuran mereka belum dibaca dari teks. Kocornik-Mina et al. (2020) tidak saya periksa. Radius Keefer et al. (2011) dan rujukan Wells dan Coppersmith (1994) saya ambil dari laporan promotor. Struktur berkas BNPB per jenis bencana, isi tiga aktivasi Copernicus selain Lombok dan Palu, arti kolom `n_point`, dan porsi skala mb di antara gempa M ≥ 5 belum dicek. Semua uji validasi V1 (tingkat indeks), V2, V3, V4, V5, dan V7 belum dijalankan, jadi belum diketahui apakah hasilnya mendukung indeks.

## Pencarian yang dijalankan (18 Nov 2026)

| Kueri | Sumber | Hasil |
|---|---|---|
| 10 kueri ukuran paparan gempa dan indeks bencana | OpenAlex | gagal, HTTP 429 (kuota harian tanpa kunci habis) |
| Skoufias Strobl Tveit damage indices Indonesia | Web (RePEc, World Bank, IJDRS) | IJDRS 12(3) 2021; WPS 8188 |
| Shui et al. accumulated PGA IZA DP 17925 | Web + PDF IZA | PDF dibaca |
| Lackner Earthquakes and Economic Growth ShakeMap | Web (FIW, NHESS) | FIW WP 190; definisi ukuran tidak terlihat |
| Fabian Lessmann Sofke earthquakes nightlights | Web (CESifo, Cambridge) | EDE 2019; ukuran tidak terlihat |
| Paparan gempa kumulatif berdiskonto, working paper 2024–2026 | Web | tidak ada pesaing langsung |
| Felbermayr Gröschl GeoMet; Hsiang Jina; Strobl | Web (CESifo, NBER) | abstrak |
| Koster van Ommeren; Durán (Groningen, PGV) | Web (RePEc, Tinbergen) | abstrak |
| Bobot peluruhan eksponensial gempa lampau | Web | Ikefuji et al. 2022 JASA |
| Méon et al. 2026; Beine et al. 2025 | Web (RePEc) | Méon terkonfirmasi (JDS 62(8)); Beine tidak ditemukan |
| Borusyak–Hull rekentering untuk gempa atau bencana | Web (NBER, CEPR) | tidak ada penerapan gempa yang ditemukan |
| 14 teks paper di `5. main literature/_teks_markdown` | Lokal | bagian ukuran dibaca |
