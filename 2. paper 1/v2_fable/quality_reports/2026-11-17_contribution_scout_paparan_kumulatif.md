# Contribution scout: paparan gempa kumulatif berdiskonto (17 Nov 2026)

Agen: contribution-scout. Target: Tier B (top field: JDE, JPubE, JUE, JEEM), dengan penilaian kecocokan Tier C (World Development). Sumber hanya literatur dan dokumen resmi; tidak ada data mikro yang dibuka. Tidak ada satu pun paper di bawah yang saya baca utuh dari awal sampai akhir, sehingga semua baris tabel berstatus BELUM TERVERIFIKASI; kolom status menyebut bagian mana yang sudah dibaca. Pustaka Zotero tidak bisa diakses (koneksi ditolak); sebagai gantinya saya memakai folder `5. main literature` dan teks markdown-nya.

## Question

Apakah paparan gempa yang berulang memengaruhi konflik komunal desa secara berbeda dari satu guncangan kuat, dan apakah yang penting itu seberapa sering desa diguncang (frekuensi) atau seberapa keras (intensitas)? Perlakuan: indeks paparan kumulatif 15 tahun, diskonto bulanan dengan waktu paruh 6 tahun, jarak hiposentral atau guncangan prediksi/ShakeMap, untuk 17.505 satuan desa KRB tinggi. Luaran: laporan perkelahian massal PODES (7 gelombang 2005–2024). Desain sekarang: TWFE kontinu dengan distributed lag dan plasebo, inferensi pengacakan tanggal rangkaian gempa. Hasil awal tidak kausal: −15 sampai −24% dari rata-rata dasar per SD, p tingkat gempa di sekitar 0,05; dalam 100 km frekuensi lebih kuat daripada Richter/d², tetapi pemisahannya tidak presisi.

## Still open

(i) Ukuran paparan saja: NO. Penjumlahan guncangan dari banyak gempa per lokasi sudah dipakai di ekonomi. Bai dan Li (2021, WD) menjumlahkan PGA enam gempa 2004–2007 per kecamatan di Indonesia dan memakai jumlah kejadian PGA > 1,4%g sebagai ukuran frekuensi. Shui et al. (2025, IZA DP 17925) memakai PGA terakumulasi dalam jendela 3 tahun, dan mereka sendiri menyebut bobot yang sama untuk gempa lama dan baru sebagai keterbatasan. Bai (2023, EJ) memakai rata-rata guncangan kecil 25 tahun terakhir. Gignoux dan Menéndez (2016, JDE) membangun riwayat PGA per kecamatan IFLS dengan jendela umur 0–1, 2–5, dan 6–12 tahun. Hsiang dan Jina (2014, NBER) memakai distributed lag paparan siklon. Diskonto eksponensial, jarak hiposentral, dan bobot ShakeMap adalah perbaikan pengukuran yang layak dicantumkan di bagian data, tetapi wasit Tier B tidak akan menerimanya sebagai kontribusi. Membingkainya sebagai perluasan indeks "market access" juga tidak menambah bobot, karena penjumlahan guncangan berbobot jarak memang sudah menjadi cara standar membangun intensitas dari persamaan atenuasi.

(ii) Pertanyaan paparan berulang serta frekuensi versus intensitas: PARTLY. Pertanyaan ini sudah diajukan untuk luaran kerja sama dan kepercayaan. Buonanno et al. (2023, EJPE) memecah bahaya gempa menjadi frekuensi, ruang, magnitudo, dan waktu untuk modal sipil kota-kota Italia. Hasil mereka: efeknya terutama dibawa gempa bermagnitudo tinggi, sedangkan frekuensi berhubungan cekung (marginal mendekati nol sesudah 30–40 kejadian). Ini berlawanan arah dengan pola awal Paper 1. Bai dan Li (2021) menemukan akumulasi intensitas berhubungan U terbalik dengan partisipasi sosial di Indonesia. Gualtieri et al. (2019, JEBO) menunjukkan bahwa hanya guncangan terakhir dalam rangkaian L'Aquila yang menggeser preferensi redistribusi. Toya dan Skidmore (2014, Kyklos) mengaitkan frekuensi bencana antarnegara dengan kepercayaan. Untuk konflik, Brancati (2007) memakai jumlah gempa per negara-bulan dan Ahlerup (2009) membedakan magnitudo, keduanya di tingkat negara. Saya tidak menemukan studi yang memisahkan frekuensi dan intensitas paparan gempa untuk kekerasan atau konflik komunal dengan variasi di dalam satuan lokal dalam panel. Ruang yang masih terbuka sempit: luaran konflik, variasi di dalam desa, dan uji tanding frekuensi lawan intensitas. Ruang itu hanya bernilai bila pemisahan keduanya kredibel; dengan presisi yang ada sekarang, wasit akan membacanya sebagai pola deskriptif.

Keputusan untuk Tier B: belum. Kontribusi ini sekarang paling cocok sebagai bagian perluasan (atau paper pendamping) di naskah Tier C (World Development), bukan klaim utama naskah JDE. Ada tiga perubahan yang paling menaikkan peluang, berurutan menurut bobot. Pertama, desain yang memisahkan frekuensi dari intensitas: bandingkan desa dengan total guncangan terdiskonto yang sama tetapi jumlah kejadian berbeda, dengan rekentering Borusyak–Hull untuk kedua komponen dan pengacakan tanggal rangkaian, lalu nyatakan daya uji terhadap selisih koefisiennya. Kedua, buang efek mekanis susulan (declustering, misalnya Gardner–Knopoff) dan uji kelengkapan katalog M≥5 ComCat sepanjang 1990–2024. Tanpa itu, "frekuensi" bisa berarti panjang rangkaian susulan dari segelintir gempa besar, atau perbaikan deteksi dari waktu ke waktu. Ketiga, bukti mekanisme yang bisa membedakan teori: belajar/adaptasi (Gallagher, 2014; Hsiang dan Narita, 2012) memprediksi frekuensi menurunkan konflik melalui kesiapsiagaan dan institusi lokal, sedangkan kelangkaan/rente (Brancati, 2007; Kikuta, 2019; De Juan et al., 2020) memprediksi intensitas dan bantuan rekonstruksi yang penting. Butir PODES tentang mitigasi bencana, siskamling, atau penerimaan bantuan, diukur menurut waktu, bisa dipakai untuk uji ini.

## Piranha check

Dampak bencana terhadap kekerasan tercatat dengan kedua tanda dan besaran sedang sampai besar. Ke arah positif: Silverio-Murillo et al. (2024, WD) menemukan penganiayaan naik 14% sesudah gempa Meksiko 2017; Denti et al. (2026) menemukan insiden kebencian rasial naik 3,43% per IQR PGA dan 7,34% per IQR kerusakan; Nel dan Righarts (2008) serta Brancati (2007) menemukan risiko konflik sipil naik. Ke arah negatif: De Juan et al. (2020, WD) melaporkan peristiwa konflik sosial desa turun sesudah gempa Nepal 2015; Amarasinghe et al. (2026, EER) mencatat konflik turun di lokasi terdampak tetapi naik di tetangganya; Slettebak (2012) menemukan risiko perang saudara lebih rendah. Penurunan 15–24% dari rata-rata dasar per SD bukan besaran yang mustahil, tetapi besar untuk ukuran biner dengan sekitar 11 gempa efektif. Selain itu, temuan Amarasinghe et al. memperingatkan bahwa penurunan lokal bisa berupa perpindahan konflik ke desa tetangga, bukan pengurangan bersih. Uji limpahan spasial (desa tetangga yang paparannya rendah) perlu dilakukan sebelum angka ini ditafsirkan.

## Framing risks

Kontribusi tidak boleh bertumpu pada "data PODES baru", "Indonesia", atau "indeks baru" (memori `indonesia-bukan-alasan`). Pembingkaian yang bisa diterima wasit adalah ekonomi: perbedaan antara iklim bahaya (seberapa sering) dan guncangan (seberapa keras), dengan analogi cuaca lawan iklim dalam literatur iklim-konflik. Ada satu jebakan identifikasi yang perlu disebut terus terang. Dengan efek tetap desa, frekuensi yang diidentifikasi adalah variasi frekuensi gempa terbaru di sekitar rata-rata desa itu sendiri, bukan iklim bahaya jangka panjang (yang terserap efek tetap). Kalimat seperti "desa yang terbiasa gempa lebih rukun" karena itu tidak didukung desain ini. Klaim yang aman adalah "periode dengan lebih banyak gempa di sekitar desa berasosiasi dengan lebih sedikit laporan perkelahian massal", ditambah interval dan p tingkat gempa.

## Closest competitors

| Penulis–tahun | Outlet | Desain | Estimasi | Perbedaan dengan Paper 1 | Status |
|---|---|---|---|---|---|
| Bai & Li 2021 | World Development 138 | DiD panel IFLS; perlakuan dummy, jumlah kejadian (PGA > 1,4%g) dan PGA terjumlah enam gempa 2004–07 per kecamatan | +1 SD PGA terakumulasi → +2,7 pp ikut rapat komunitas (11% rerata); U terbalik terhadap intensitas | Pesaing paling dekat: Indonesia, ukuran akumulasi, frekuensi dan intensitas. Luarannya partisipasi, bukan kekerasan; hanya 6 gempa dan dua gelombang; tanpa diskonto; tanpa uji tanding frekuensi lawan intensitas | BELUM TERVERIFIKASI (abstrak, data, hasil utama, bagian ketaklinieran dibaca) |
| Buonanno, Plevani & Puca 2023 | European Journal of Political Economy 78 | Potong lintang kota Italia, efek tetap pasangan tetangga, katalog gempa 1005–2014; dekomposisi frekuensi, jarak, magnitudo, waktu | +1 SD bahaya → +6,7% SD modal sipil; didorong gempa magnitudo tinggi; frekuensi cekung | Pertanyaan frekuensi lawan magnitudo yang sama, tetapi untuk modal sipil jangka sangat panjang dan tanpa variasi waktu. Hasilnya (magnitudo yang penting) berlawanan dengan pola awal Paper 1, jadi ketegangan ini bisa dipakai di pendahuluan | BELUM TERVERIFIKASI (abstrak, pendahuluan, §5.2 dibaca) |
| Shui, van den Berg, Mierau & Viluma 2025 | IZA DP 17925 | Efek tetap individu, kohort Lifelines; PGA terakumulasi 3 tahun (gempa induksi Groningen); robust jumlah gempa terasa | +1 PGA terakumulasi → +0,043 gejala depresi, +0,055 kecemasan | Ukuran akumulasi paling mirip (tanpa diskonto; mereka menyebut bobot rata sebagai keterbatasan). Luaran kesehatan jiwa; jumlah gempa hanya uji kekokohan, bukan uji tanding | BELUM TERVERIFIKASI (abstrak, pendahuluan, definisi ukuran, §5.2 dibaca) |
| Bai 2023 | Economic Journal 133(652) | Panel grid 2,5° di Tiongkok 1300–1838; DiD dengan lead/lag 30 tahun; rata-rata guncangan kecil (MMI IV–V) 25 tahun | Satu guncangan kecil → +0,315 konflik dalam 25 tahun (25,5% rerata) | Paparan kumulatif terhadap konflik, tetapi konflik melawan negara dan mekanisme legitimasi; guncangan kecil dipisahkan dari guncangan besar (intensitas), bukan frekuensi | BELUM TERVERIFIKASI (abstrak dan pendahuluan dibaca) |
| Denti, Faggian, Modica & Noy 2026 | CESifo WP 12585; AEA 2026 | DiD dan event study, gempa Emilia 2012; PGA kontinu lawan kerusakan rumah | Per IQR: kebencian rasial +3,43% (PGA), +7,34% (kerusakan); tabrak lari +3,12% | Satu kejadian; membedakan guncangan lawan kerusakan, bukan frekuensi; luaran permusuhan antarkelompok paling dekat ke konflik komunal | BELUM TERVERIFIKASI (abstrak dan pendahuluan draf AEA dibaca) |
| De Juan, Pierskalla & Schwarz 2020 | World Development 126 | Tingkat desa Nepal, intensitas gempa 2015, mediasi bantuan | Desa terpapar: peristiwa konflik sosial turun; bantuan melemahkan efek | Tanda sama dengan Paper 1 (konflik turun); satu gempa; mekanisme bantuan | BELUM TERVERIFIKASI (abstrak dibaca) |
| Gignoux & Menéndez 2016 | Journal of Development Economics 118 | Panel IFLS, PGA per kecamatan dari katalog USGS; riwayat paparan per jendela umur | Rugi jangka pendek, pulih 2–5 tahun, untung 6–12 tahun | Preseden JDE untuk paparan berulang di Indonesia dengan jendela umur; luaran kesejahteraan | BELUM TERVERIFIKASI (abstrak dan bagian data dibaca) |
| Gualtieri, Nicolini & Sabatini 2019 | JEBO 167 | Rangkaian guncangan L'Aquila selama 8 hari, PGA per guncangan | Hanya tiga guncangan terakhir yang signifikan | Pengulangan dalam satu rangkaian, bukan antarperiode; luaran preferensi | BELUM TERVERIFIKASI (abstrak dan pendahuluan dibaca) |
| Brancati 2007 | Journal of Conflict Resolution 51(5) | Panel 185 negara 1975–2002, jumlah gempa dan magnitudo | Gempa menaikkan peluang konflik, lebih besar untuk magnitudo tinggi | Tingkat negara; tanda berlawanan | BELUM TERVERIFIKASI (abstrak dibaca) |
| Amarasinghe, Raschky, Zenou & Zhou 2026 | European Economic Review | Panel 5.944 distrik Afrika 1989–2020, jaringan | Konflik turun di lokasi, naik di tetangga, naik bersih | Peringatan perpindahan spasial bagi tanda negatif Paper 1 | BELUM TERVERIFIKASI (abstrak dan pendahuluan dibaca) |
| Hsiang & Narita 2012 | Climate Change Economics 3(2) | Potong lintang global siklon 1950–2008 | Iklim siklon lebih intens → kerugian marginal lebih kecil | Kerangka teori iklim bahaya lawan guncangan untuk frekuensi | BELUM TERVERIFIKASI (abstrak lewat pencarian) |
| Gallagher 2014 | AEJ: Applied 6(3) | Panel county AS, banjir besar | Take-up asuransi naik ~10% lalu pudar dalam ~15 tahun | Dasar teori untuk diskonto (belajar Bayes dengan lupa); bukan konflik | BELUM TERVERIFIKASI (ringkasan AEA lewat pencarian) |

Kalimat tentang apa yang ditambahkan Paper 1 terhadap tiga yang terdekat:

Terhadap Bai dan Li (2021): Paper 1 beralih dari partisipasi sosial ke kekerasan komunal, memakai ribuan gempa dan tujuh gelombang sehingga variasinya ada di dalam desa, serta menguji frekuensi melawan intensitas secara langsung, bukan masing-masing sendiri.

Terhadap Buonanno et al. (2023): Paper 1 menanyakan hal yang sama (frekuensi atau magnitudo) dalam panel dengan variasi waktu dan untuk luaran konflik. Bila pola awal bertahan, hasilnya berlawanan, dan perbedaan itu bisa dijelaskan sebagai efek jangka pendek pengalaman terbaru lawan pembentukan norma berabad-abad.

Terhadap Shui et al. (2025): Paper 1 mengganti bobot rata dalam jendela tetap dengan diskonto eksplisit dan jarak hiposentral, serta memperlakukan jumlah gempa sebagai komponen yang diuji, bukan sekadar uji kekokohan. Ini tambahan pengukuran; nilainya bergantung pada pertanyaan ekonominya.

## Contribution paragraph (draft, academic English, 160 words)

Evidence on whether earthquakes raise or lower violence points both ways (Brancati, 2007; De Juan et al., 2020; Amarasinghe et al., 2026), and most of it studies one event or a binary hit indicator. Communities in seismic zones are shaken repeatedly, and theories of learning and adaptation imply that how often a place is shaken may matter differently from how hard (Hsiang and Narita, 2012; Gallagher, 2014). We measure the shaking that each of 17,505 high-hazard Indonesian villages received from every magnitude-5 earthquake in the preceding fifteen years, discounted by age and adjusted for source depth, and split it into the number of events and their strength. Within villages, periods of higher cumulative exposure are associated with fewer reported mass fights, and within 100 km the association loads on frequency rather than intensity. Bai and Li (2021) and Buonanno et al. (2023) relate accumulated shaking to participation and civic capital; we study violence, use within-village variation from thousands of earthquakes, and conduct inference at the level of the earthquake sequence.

Catatan pemakaian: paragraf ini sengaja tidak memakai bahasa kausal. Kalimat "loads on frequency" baru boleh dipakai bila perubahan pertama dan kedua di atas sudah dikerjakan dan hasilnya bertahan. Kalau tidak, ganti dengan "we cannot separate frequency from intensity with useful precision". Angka 17,505 dan "thousands of earthquakes" (8.774 gempa M≥5 di katalog) perlu dicek ke log sebelum masuk naskah.

## Journals that published the closest papers (fit signal)

World Development memuat paling banyak pesaing dekat: Bai dan Li (2021), De Juan et al. (2020), Silverio-Murillo et al. (2024), Huang et al. (2024; banyak gempa kecil dan PDB), dan Bertinelli et al. (2023). Ini sinyal kuat untuk Tier C. Kuartil SJR WD tahun pengiriman perlu dicek dulu, sesuai publication-bar. Satu-satunya preseden Tier B yang langsung relevan adalah JDE (Gignoux dan Menéndez, 2016); JDE juga sasaran yang realistis bila desain frekuensi lawan intensitas menjadi kredibel. JPubE, JUE, dan JEEM tidak menunjukkan kecocokan untuk pertanyaan ini: tidak ada pesaing di sana, dan luaran konflik tidak masuk percakapan inti mereka. Jalur Tier A (EJ, EER) menerbitkan Bai (2023), Bentzen (2019), dan Amarasinghe et al. (2026), tetapi di sana ketiganya menang dengan mekanisme yang tajam (legitimasi, coping religius, limpahan jaringan), bukan dengan ukuran paparan.

Saringan desk-reject untuk JDE. (1) Editor akan berhenti pada kalimat yang mengklaim kontribusi dari indeks paparan atau setting Indonesia, dan pada hasil yang "associated" dengan p sekitar 0,05 di tingkat gempa. (2) Percakapan JDE tentang gempa dan bencana ada (Gignoux dan Menéndez, 2016), tetapi untuk konflik komunal percakapannya ada di WD dan JCR, bukan JDE. (3) TWFE kontinu dengan rekentering dan pengacakan tanggal dapat diterima wasit JDE hari ini, asalkan pemisahan frekuensi dan intensitas punya daya uji dan susulan sudah ditangani.

## Searches run (17 Nov 2026)

| Query | Sumber | Filter | Hits |
|---|---|---|---|
| repeated earthquakes conflict | OpenAlex | – | 48.790 (teknik sipil; tidak relevan) |
| cumulative disaster exposure violence | OpenAlex | – | 18.379 (psikologi) |
| frequency intensity natural disasters social cohesion | OpenAlex | – | 11.581 (Biferale et al. 2026 IEJ) |
| repeated natural disasters trust cooperation | OpenAlex | – | 31.039 (Botchway & Filippin 2026 JRU, tidak terkonfirmasi) |
| earthquakes communal conflict village | OpenAlex | – | 7.788 (De Juan et al. 2020) |
| cumulative ground shaking exposure | OpenAlex | – | 16.024 (Lackner 2017, disertasi) |
| accumulated peak ground acceleration | OpenAlex | – | 66.294 (Shui et al. 2025 SSRN) |
| past cyclone exposure index discounted | OpenAlex | – | 1.675 (Hsiang & Jina 2014) |
| earthquake conflict Indonesia | OpenAlex | – | 27.552 (tidak ada pesaing) |
| earthquake village Indonesia PODES | OpenAlex | – | 375 (tidak ada pesaing konflik) |
| natural disasters conflict Indonesia village | OpenAlex | – | 29.020 (Barron et al. 2004) |
| earthquake Indonesia social conflict economics | OpenAlex | – | 9.014 (Aksoy et al. 2024 ulasan) |
| earthquakes conflict violence | OpenAlex | ≥2023, bidang ekonomi | 265 (tidak ada pesaing) |
| repeated disasters social capital trust | OpenAlex | ≥2023, bidang ekonomi | 908 (tidak ada pesaing) |
| earthquakes social cohesion | OpenAlex | ≥2023 | 9.406 (Denti et al. 2026) |
| multiple earthquakes long-term impact | OpenAlex | ≥2023, bidang ekonomi | 2.081 (tidak relevan) |
| disaster frequency intensity | OpenAlex | ≥2023, bidang ekonomi | 4.156 (Acharya et al. 2023 NBER, teori) |
| cumulative earthquake exposure | OpenAlex | ≥2023 | 9.827 (Méon et al. 2026 JDS; Beine et al. 2025 EER; Buonanno et al. 2023) |
| seismic shaking exposure economic outcomes | OpenAlex | ≥2023, bidang ekonomi | 18 (tidak relevan) |
| earthquake hate crime refugees Turkey | OpenAlex | ≥2023 | 214 (tidak ada studi ekonomi) |
| earthquakes crime | OpenAlex | ≥2022, bidang ekonomi | 461 (tidak relevan) |
| number of earthquakes social capital | OpenAlex | bidang ekonomi | 7.497 (tidak relevan) |
| disaster history repeated exposure conflict | OpenAlex | ≥2022, bidang ekonomi | 545 (tidak relevan) |
| seismic exposure index distance decay population weighted | OpenAlex | bidang ekonomi | 26 (tidak relevan) |
| earthquakes violence Indonesia | OpenAlex | ≥2015 | 6.823 (tidak ada studi ekonomi) |
| recurrent natural disasters communal violence | OpenAlex | ≥2015 | 3.603 (tidak relevan) |
| Denti Faggian Modica Noy "Can't Shake It Off" | WebSearch (Google Scholar/RePEc) | – | 10 |
| Shui van den Berg Mierau accumulated PGA IZA DP 17925 | WebSearch | – | 10 |
| repeated exposure natural disasters conflict frequency versus intensity | WebSearch | – | 10 (tidak ada pesaing langsung) |
| Botchway Filippin "Persistent risk of natural disasters fosters cooperation" | WebSearch | – | 10 (judul tidak ditemukan) |
| natural disasters village conflict Indonesia PODES mass fights earthquake | WebSearch | – | 10 (Barron et al. 2004; tidak ada pesaing) |
| natural disasters local violence Indonesia village panel PODES | WebSearch | – | 10 (Barron et al. 2004/2009) |
| Ying Bai "Shaking Legitimacy" | WebSearch | – | 10 (EJ 133(652)) |
| Hsiang Narita adaptation to cyclone risk | WebSearch | – | 10 |
| repeated/recurrent earthquakes social capital trust conflict 2024–2025 | WebSearch (extended) | 2024–2025 | 10 (tidak ada pesaing) |
| earthquakes conflict violence NBER/SSRN/IZA 2025–2026 | WebSearch | 2025–2026 | 10 (Ahlerup 2009; Montalvo & Reynal-Querol) |
| cumulative typhoon/cyclone exposure violence Philippines | WebSearch | – | 10 (bukan ekonomi) |
| experience-weighted disaster exposure Malmendier–Nagel | WebSearch | – | 10 (NBER w19534; JFQA) |
| discounted/exponentially decaying disaster exposure index | WebSearch | – | 10 (tidak ada pesaing) |
| Gallagher 2014 learning about an infrequent event | WebSearch | – | 10 |
| Nel Righarts 2008 | WebSearch | – | 10 |
| Slettebak 2012 | WebSearch | – | 10 |
| earthquake hazard frequency habituation 2023–2025 | WebSearch | 2023–2025 | 10 (tidak ada pesaing) |
| site:nber.org earthquakes conflict/violence/social capital | WebSearch (NBER) | – | 10 (tidak ada WP NBER gempa-konflik) |
| site:papers.ssrn.com repeated earthquakes / earthquake frequency | WebSearch (SSRN) | – | 10 (filter situs tidak berlaku) |
| site:ideas.repec.org earthquakes communal conflict village Indonesia | WebSearch (RePEc) | – | 10 (tidak ada pesaing) |
| earthquake; repeated | Zotero | – | gagal (koneksi ditolak) |
| Folder lokal `5. main literature` (01 Bencana alam, 02 Konflik) | Lokal | – | 12 paper dibaca sebagian (lihat tabel) |

## Unverified

Semua baris tabel pesaing BELUM TERVERIFIKASI, karena tidak ada yang dibaca utuh. Yang dibaca paling dalam: Buonanno et al. (2023), Bai dan Li (2021), Shui et al. (2025), Denti et al. (2026, draf AEA), dan Bai (2023). Yang lain hanya pada tingkat abstrak atau pendahuluan. Rincian ukuran Hsiang dan Jina (2014: distributed lag paparan angin maksimum) berasal dari ingatan dan abstrak, bukan teks. Angka Gallagher (2014) berasal dari ringkasan AEA. Angka Nel dan Righarts (2008) hanya abstrak (angka "30%" dari sumber sekunder sengaja tidak dipakai). Rincian Slettebak (2012), Ahlerup (2009), Montalvo dan Reynal-Querol (2019, JCE; terorisme sesudah gempa), dan Toya dan Skidmore (2014) hanya sampai abstrak atau cuplikan. Kandidat yang ditemukan tetapi belum dibuka sama sekali: Botchway dan Filippin (2026, J. Risk Uncertainty, "Persistent risk of natural disasters fosters cooperation"; judulnya muncul di OpenAlex tetapi tidak terkonfirmasi lewat pencarian web), Biferale et al. (2026, Italian Economic Journal, bencana iklim dan kerja sukarela), Méon et al. (2026, JDS, paparan gempa dan preferensi waktu), Beine et al. (2025, EER, gempa dan preferensi risiko), Lackner (2017, disertasi Columbia tentang guncangan dan dampak sosial-ekonomi), serta Koster dan van Ommeren (2015) dan Durán (2022), yang dirujuk Shui et al. sebagai pendahulu ukuran PGA terakumulasi. Lackner dan Botchway–Filippin perlu dicek sebelum naskah dikirim, karena keduanya paling mungkin menyentuh ukuran atau pertanyaan frekuensi.
