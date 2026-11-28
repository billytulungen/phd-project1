# Pesaing dan posisi kontribusi: indeks paparan gempa berulang dan konflik desa

Tanggal penelusuran: 23 November 2026. Peran: contribution-scout. Tier sasaran yang dipakai untuk menilai: Tier B (top field, misalnya JDE), sesuai tugas. Laporan ini hanya membaca berkas penulis, tidak mengubahnya.

Pertanyaan yang diuji: dengan guncangan terbesar dibuat sama, apakah tambahan gempa yang berulang mengubah peluang desa melaporkan perkelahian massal? Perlakuan: stok guncangan prediksi yang meluruh (waktu paruh 6 tahun, IPE Allen et al. 2012, katalog ComCat M ≥ 5 sejak 2000), dipecah menjadi sumbangan rangkaian terbesar dan sumbangan rangkaian lain. Desain: recentering ala Borusyak dan Hull (2023) dengan 2.000 katalog tandingan, efek tetap desa dan provinsi × gelombang, randomization inference di tingkat gempa. Data: PODES 2011–2024, 17.505 desa.

Ringkasnya: ukuran paparan itu baru sebagian saja, pertanyaannya masih terbuka, dan "indeks adalah kontribusi" tidak cukup untuk Tier B bila berdiri sendiri.

## 1. Apakah ukuran paparannya baru? SEBAGIAN

Hampir semua bahan penyusunnya sudah ada di jurnal ekonomi. Yang tidak saya temukan adalah gabungannya, dan dua unsur khusus: pemecahan "terbesar lawan sisanya" per rangkaian gempa, dan recentering dengan katalog tandingan.

Yang sudah baku, beserta paper yang memutuskannya:

| Unsur indeks | Sudah dipakai oleh | Cara mereka |
|---|---|---|
| Guncangan prediksi di titik satuan dari katalog + persamaan atenuasi | Gignoux dan Menéndez (2016, JDE), dibaca penuh | Katalog Centennial USGS, Zhao et al. (2006) → PGA → MMI (Wald et al. 1999), di kecamatan IFLS Indonesia. Jarak, magnitudo, dan kedalaman sudah masuk. |
| Guncangan dari ShakeMap (PGA, MMI) | Skoufias et al. (2017, World Bank WPS 8188), dibaca sebagian | Indeks kerusakan gempa Indonesia dari PGA ShakeMap, ambang MMI V. |
| Menjumlahkan gempa masa lalu menjadi satu regresor "stok" | Belloc et al. (2016, QJE); Bai (2023, EJ), dibaca sebagian | Bai memakai rata-rata guncangan ringan pada 25 tahun ke belakang dan menyebutnya efek kumulatif; ia mengikuti Belloc et al. yang "aggregates earthquakes across consecutive periods". Ini stok berjendela kotak, tanpa peluruhan. |
| Frekuensi gempa, jangka pendek lawan panjang | Huang et al. (2024, World Development) | Jumlah gempa sejak 1990, dipecah 0–3 tahun dan 4+ tahun; magnitudo maksimum diuji terpisah. |
| Memisahkan frekuensi, magnitudo, dan waktu | Buonanno et al. (2023, EJPE) | Jumlah gempa dalam 5 km, dipecah menurut frekuensi, ruang, magnitudo, waktu; hubungan cekung. |
| Guncangan berulang dalam satu rangkaian | Gualtieri et al. (2019, JEBO) | PGA tiap guncangan L'Aquila 2009; hanya tiga guncangan terakhir yang berkorelasi dengan preferensi redistribusi. |
| Profil waktu efek (hilang atau berbalik) | Gignoux dan Menéndez (2016); Bentzen (2019, EJ) | Jendela 0–1, 2–5, 6–12 tahun; Bentzen: efek gempa terbaru memudar. |
| Gempa tandingan acak yang mempertahankan pengelompokan ruang-waktu | Belloc et al. (2016), bagian IV.D | 10.000 set gempa plasebo, dipakai sebagai uji plasebo, bukan untuk recentering. |
| Plasebo gempa masa depan | Gignoux dan Menéndez (2016) | Gempa 1–3 tahun sesudah pengamatan. |

Catatan untuk Bentzen (2019): setelah dibaca, ukuran utamanya adalah jarak distrik ke zona risiko gempa tinggi (zona 3–4 UNEP/GRID), bukan frekuensi dalam 100 km. Angka 100 km hanya muncul pada dummy kontrol dan studi peristiwa: gempa M ≥ 6 dalam 100 km dari batas distrik pada tahun t dan t−1. Jadi Bentzen bukan preseden untuk stok berbobot riwayat.

Yang tidak saya temukan di ekonomi (penelusuran di Lampiran):

Pertama, peluruhan eksponensial dengan waktu paruh pada stok guncangan. Ini perubahan bentuk fungsi dari jendela kotak Bai dan Belloc et al., jadi nilainya tambahan kecil, bukan gagasan baru. Di riset konflik, fungsi peluruh waktu sejak kejadian sudah lazim (misalnya "communal conflict decay" pada Petrova 2022), sehingga referee tidak akan menganggapnya baru.

Kedua, pemecahan stok menjadi rangkaian Gardner–Knopoff terbesar dan semua rangkaian lain. Saya tidak menemukan paper ekonomi yang mendeklaster katalog lalu memisahkan dua komponen itu. Yang terdekat adalah Huang et al. (magnitudo maksimum dan frekuensi) dan Buonanno et al. (frekuensi lawan magnitudo). Ini unsur yang paling bisa diklaim.

Ketiga, recentering Borusyak–Hull untuk paparan gempa. Tidak ada penerapan yang saya temukan. Tetapi Borusyak dan Hull (2023) sendiri menulis bahwa proses penugasan bisa berasal dari pengetahuan ilmiah "when g captures weather or seismic shocks", dan catatan kaki 9 menyebut contoh gempa Carvalho et al. (2021) dengan "our recentering approach still applies naturally". Jadi ini penerapan yang sudah diisyaratkan pembuat metodenya, bukan sumbangan metode.

Terus terang: klaim "indeks baru" tidak bertahan. Klaim yang bertahan adalah "pemecahan terbesar lawan berulang, diidentifikasi dengan paparan harapan dari katalog tandingan". Itu sempit, dan itu desain, bukan indeks.

## 2. Apakah pertanyaannya masih terbuka? YA, dengan batas

Tidak ada paper yang saya temukan yang menguji gempa berulang, dengan guncangan terbesar ditahan tetap, terhadap konflik lokal. Tidak ada pula paper panel PODES tentang gempa dan perkelahian massal.

Batasnya: pertanyaan yang lebih luas, "apakah gempa mengubah konflik", sudah banyak dijawab dan jawabannya terbelah. Brancati (2007) menemukan kenaikan konflik antarnegara-tahun. De Juan et al. (2020) menemukan penurunan konflik sosial di desa Nepal. Amarasinghe et al. (2025) menemukan bencana menurunkan konflik di distrik terkena dan menaikkannya di distrik tetangga di Afrika. Bai (2023) menemukan guncangan ringan menaikkan konflik di Tiongkok historis dan sudah memakai paparan kumulatif. Untuk Indonesia, Barron et al. (2009) sudah melaporkan dari PODES 2003 bahwa bencana alam (gempa, longsor, banjir dalam tiga tahun) berasosiasi positif dengan konflik berkekerasan, dalam logit potong lintang. Jadi yang terbuka adalah sisi "berulang" dan identifikasinya, bukan topik gempa dan konflik.

## 3. Pesaing terdekat

| Penulis-tahun | Terbit di | Ukuran dan desain | Estimasi | Beda paper ini |
|---|---|---|---|---|
| Bai (2023) | Economic Journal 133, 1286–1317 | Grid 2,5° Tiongkok 1300–1838; MMI dari magnitudo dan jarak; rata-rata guncangan ringan (MMI IV–V) 25 tahun ke belakang; DiD dengan efek tetap grid dan tahun | Satu guncangan ringan dalam 25 tahun: +0,7 pp peluang konflik (20% dari rata-rata 0,035) | Paper ini memisahkan guncangan berulang dari guncangan terbesar dan memakai paparan harapan, bukan hanya efek tetap; salurannya bukan legitimasi penguasa. |
| De Juan et al. (2020) | World Development 126, 104715 | Desa Nepal, satu gempa (2015); intensitas guncangan JRC; DiD | Skala bahaya 5 → 10: log kejadian konflik turun 25% SD | Satu peristiwa lawan riwayat banyak rangkaian; paper ini menanyakan apa yang ditambahkan gempa berikutnya. |
| Gignoux dan Menéndez (2016) | JDE 118, 26–44 | IFLS Indonesia; PGA Zhao et al. → MMI; dummy gempa MMI ≥ VI per jendela waktu; efek tetap individu | Konsumsi −0,098 log (0–1 th), +0,096 (6–12 th) | Ukuran guncangannya serupa; luaran mereka kesejahteraan, tanpa stok, tanpa pemecahan, tanpa paparan harapan. |
| Brancati (2007) | J. Conflict Resolution 51(5), 715–743 | 185 negara 1975–2002; gempa M ≥ 5,5 per negara-tahun | Gempa menaikkan peluang konflik; besaran tidak saya catat | Tingkat negara dan hitungan kejadian; paper ini tingkat desa dengan guncangan di titik desa. |
| Barron et al. (2009) | World Development 37(3), 698–713 | PODES 2003, potong lintang, logit; dummy bencana alam 3 tahun terakhir | Asosiasi positif dengan konflik berkekerasan; besaran tidak saya catat | Sumber luaran sama (laporan kepala desa); paper ini panel empat gelombang dengan paparan dari katalog, bukan laporan bencana kepala desa. |

Pesaing lapis kedua yang perlu disebut di naskah: Belloc et al. (2016, QJE) untuk agregasi lag dan gempa plasebo; Amarasinghe et al. (2025, EER) untuk limpahan ruang; Huang et al. (2024, World Development) untuk "multiple earthquakes"; Kashiwagi dan Todo (2023, IJDRR) untuk persepsi antarkelompok sesudah gempa Sulawesi 2018.

Tanda kecocokan jurnal: paper gempa dan konflik terdekat terbit di Economic Journal, World Development, dan Journal of Conflict Resolution. Di JDE yang terbit adalah Gignoux dan Menéndez (2016) dan Cinque et al. (2026, bencana × larangan migrasi, PODES 2005–2014), keduanya dengan luaran kesejahteraan.

## 4. Apakah "indeks adalah kontribusi" bisa bertahan di Tier B?

Tidak, bila berdiri sendiri. Alasannya tiga. Bahan indeksnya sudah ada di JDE sendiri (Gignoux dan Menéndez 2016), jadi editor akan membacanya sebagai variasi bentuk fungsi. JDE menerbitkan jawaban atas pertanyaan ekonomi, bukan ukuran. Dan beberapa angka indeks masih berstatus asumsi (waktu paruh 6 tahun, strata permutasi), sehingga indeks yang dijadikan kontribusi utama mengundang serangan pada tiap angka itu.

Yang bisa bertahan: pertanyaan ekonomi di depan, yaitu apakah komunitas yang sudah pernah terguncang bereaksi lain terhadap gempa berikutnya, dengan indeks dan recentering sebagai alat ukur dan identifikasi. Kontribusi kedua, lebih kecil, adalah desain: paparan harapan dari katalog tandingan untuk guncangan yang tidak acak menurut tempat.

Penilaian peluang, dengan jujur: untuk lolos Tier B, taksiran komponen berulang harus cukup sempit untuk menyingkirkan efek sebesar pesaing (Bai: 20% dari rata-rata; De Juan et al.: 25% SD), dan harus ada bukti mekanisme dari Susenas. Pemecahannya belum diestimasi, jadi saya tidak bisa menilai itu sekarang. Bila hasilnya null yang lebar tanpa mekanisme, tempat yang wajar adalah Tier C (World Development), tempat pesaing terdekat terbit.

Uji tolak-meja untuk JDE, tiga baris. Editor mengirimnya ke referee hanya bila abstrak membuka dengan pertanyaan "berulang lawan terbesar" dan satu besaran; kalimat "we propose a new exposure index" di abstrak adalah pemicu tolak-meja. Percakapan JDE yang relevan ada (Gignoux dan Menéndez 2016; Cinque et al. 2026), tetapi tidak ada paper konflik-gempa di JDE, jadi naskah harus menautkan diri ke literatur guncangan dan konflik JDE. Desainnya dapat diterima referee JDE bila keterpertukaran tanggal rangkaian dibela dan sebaran nol RI dilaporkan.

Draf paragraf kontribusi (sekitar 175 kata; angka dalam kurung siku diisi sesudah estimasi konfirmatori):

> Most studies of earthquakes and conflict compare places hit by one event with places spared (De Juan et al., 2020), or count events in a country or grid cell (Brancati, 2007; Bai, 2023). Yet people in seismic zones are shaken repeatedly, and the existing evidence, which finds both more conflict and less, does not say whether a further earthquake matters for a community that has already been hit. We separate the two. For each village we build a stock of predicted shaking that decays over time, and split it into the contribution of the largest earthquake sequence and that of all others. Because villages near active faults differ from other villages, we compare each village's realized stock with the stock expected under counterfactual catalogues that reshuffle the timing of sequences within subduction zones (Borusyak and Hull, 2023). Holding the largest shaking fixed, a one-standard-deviation rise in recurrent shaking changes the probability that a village head reports mass fighting by [b] percentage points (95% CI [l, u]), which excludes effects larger than [x] percent of the mean.

Kalimat terakhir sengaja menulis rentang, bukan "no effect", dan menyebut luaran apa adanya (laporan kepala desa tentang perkelahian massal).

## 5. Risiko pembingkaian dan yang belum terverifikasi

Risiko pembingkaian, berurut dari yang paling berat.

IPE Allen et al. (2012) berjudul "Intensity attenuation for active crustal regions". Sebagian besar gempa Indonesia adalah gempa subduksi (antarmuka dan intraslab). Referee yang paham seismologi akan bertanya mengapa persamaan kerak aktif dipakai untuk gempa lempeng. Perlu validasi terhadap ShakeMap atau DYFI per rezim tektonik, atau pembanding dengan kernel Zhao et al. yang sudah ada di proyek.

Label luaran. Adityo et al. (2026), dari abstraknya, menghitung bahwa pada PODES 2024 ada 2.031 desa dengan perkelahian massal, dan 575 kasus adalah perkelahian pelajar. Menyebut luaran "communal conflict" melebihi isi variabelnya. Tulis "mass fighting reported by the village head" dan laporkan rincian jenisnya bila tersedia.

Luaran sudah terlihat. PAP v6 sendiri mencatat indeks total sudah dipasangkan dengan luaran (D83, D92, D96). Karena total = terbesar + berulang, naskah wajib menyatakan bahwa hanya pemecahannya yang konfirmatori.

Pemecahan bukan manipulasi bebas. Identitas rangkaian terbesar berganti dari gelombang ke gelombang karena peluruhan, dan kedua komponen berkorelasi secara mekanis. "Holding the largest fixed" perlu dijelaskan sebagai pengondisian pada komponen yang juga direkenter, bukan eksperimen.

Keterpertukaran tanggal awal rangkaian di dalam zona Slab2 adalah asumsi; dukungan literatur yang dicatat proyek hanya untuk M ≥ 7 global. Waktu paruh 6 tahun juga asumsi; tampilkan kisi waktu paruh.

Barron et al. (2009) harus dijawab langsung, karena memakai sumber luaran yang sama dan menemukan asosiasi positif. Hasil SNPK (positif) dan PODES (negatif pada indeks total) yang berlawanan tanda harus dilaporkan berdampingan, per sumber.

Jangan memakai "pertama di Indonesia" atau "data baru". Jangan menyebut recentering sebagai sumbangan metode.

Piranha check: tidak relevan saat ini, karena paper tidak mengklaim efek besar.

Yang belum terverifikasi (hanya abstrak, cuplikan, atau metadata):

| Paper | Yang dibaca | Catatan |
|---|---|---|
| Theisen dan Slettebak (2011), "Disaster Dips?", SSRN 10.2139/ssrn.1911393 | Metadata saja (SSRN menolak akses) | Bencana dan kekerasan di provinsi Indonesia 1990–2003. Pesaing setting yang wajib dibaca sebelum naskah dikirim. |
| Studi PODES 2018 bencana dan kriminalitas (jurnal Undiksha, MKG) | Cuplikan mesin pencari; laman menolak akses | Penulis dan DOI belum dipastikan; jangan dikutip. |
| Reiners (2023), disertasi Göttingen, 10.53846/goediss-10131 | Abstrak | Muncul pada penelusuran teks penuh "PODES + earthquake + mass fighting"; babnya belum dibaca. |
| Ahlerup (2009), "Earthquakes and Civil War", WP Gothenburg 387 | Cuplikan | Tanpa DOI; laman menolak akses. |
| Montalvo dan Reynal-Querol (2019), JCE 47(3) | Parafrase abstrak | Gempa dan terorisme; satuan grid menurut cuplikan. |
| Amarasinghe et al. (2025), EER 181 | Abstrak dan bagian data | Bencana dari EM-DAT; besaran tidak dicatat. |
| Mehmood dan Mobarak (2026), NBER w35360 | Abstrak | Siklon Bhola 1970 dan pemberontakan. |
| Kustov et al. (2025), HiCN WP 444 | Abstrak | Guncangan kolektif dan preferensi sosial, global. |
| Denti et al. (draf AEA 2026) | Abstrak | Bertanda "do not circulate"; jangan dikutip tanpa izin. |
| Adityo et al. (2026), IJHESS 6(2) | Abstrak | Deskriptif; angka perkelahian massal PODES perlu dicocokkan ke data sendiri. |
| Marending dan Tripodi (2026, JDE); Boeri dan Crescenzi (2024, SSRN) | Metadata | Mengutip Borusyak–Hull dalam konteks guncangan alam; belum diketahui apakah mereka merekenter paparan bencana. Perlu dibaca. |
| Shidiqi et al. (2023); Moni et al. (2025); Galindo-Silva (2026); Méon et al. (2026); Cinque et al. (2026) | Abstrak | Bukan pesaing langsung. |
| Lin (2019), "Feeling is Believing?"; Fabian et al. (2019); Kirchberger (2017) | Metadata atau tidak dibaca sesi ini | Kemungkinan preseden ukuran guncangan; belum dicek. |

Yang dibaca dari teks penuh di pustaka lokal (bagian yang relevan, bukan seluruh naskah): Gignoux dan Menéndez (2016), Bentzen (2019), Bai (2023), De Juan et al. (2020), Belloc et al. (2016), Huang et al. (2024), Buonanno et al. (2023), Gualtieri et al. (2019), Skoufias et al. (2017), Barron et al. (2009), Borusyak dan Hull (2023). Tidak ada yang ditarik (OpenAlex is_retracted = false untuk yang dicek). Replikasi atau komentar terhadap paper-paper itu tidak saya telusuri.

Batas penelusuran: Zotero menolak sambungan dan Scopus gagal tersambung, jadi pustaka lokal `5. main literature` dipakai sebagai pengganti. Google Scholar tidak ditanyai langsung. Indeks teks penuh OpenAlex tidak lengkap, sehingga "tidak ditemukan" untuk recentering gempa berarti tidak ditemukan pada sumber di bawah, bukan pasti tidak ada.

## Lampiran: penelusuran yang dijalankan (semua 23 November 2026)

| Sumber | Kueri | Hasil | Yang relevan |
|---|---|---|---|
| OpenAlex, judul+abstrak | earthquake AND conflict AND (subnational OR district OR village OR municipality), urut sitasi | 233 | De Juan et al. |
| OpenAlex, judul+abstrak | sama + grid, sejak 2023 | 61 | tidak ada |
| OpenAlex, judul+abstrak | earthquakes AND (civil conflict/war/violence) AND (causal/panel) | 94 | tidak ada yang baru |
| OpenAlex, judul+abstrak | "natural disasters" AND conflict AND Indonesia | 225 | Barron et al. 2004 |
| OpenAlex, judul+abstrak | PODES AND (earthquake OR disaster); PODES AND conflict | 697; 3.072 (bising) | Barron et al. |
| OpenAlex, judul+abstrak, bidang ekonomi/sosial | earthquake × conflict × desa/distrik, sejak Juni 2023 | — | tidak ada |
| OpenAlex, judul+abstrak | Indonesia × bencana × konflik × desa/PODES | 79 | Adityo et al. 2026 |
| OpenAlex, judul+abstrak | earthquakes × (repeated/recurrent/cumulative/frequency) × (trust/conflict/…) | — | tidak ada |
| OpenAlex, judul+abstrak | ShakeMap/GMPE/IPE/PGA × luaran ekonomi | — | Paudel 2022, 2023 |
| OpenAlex, judul+abstrak | earthquake × decay/half-life × exposure | 9 | tidak ada |
| OpenAlex, sitasi | mengutip Borusyak–Hull 2023 × kata bencana | 8 | Marending dan Tripodi; Boeri dan Crescenzi |
| OpenAlex, sitasi | mengutip Brancati 2007 × earthquake, sejak 2021 | 14 | Aksoy et al. 2024 (tinjauan) |
| OpenAlex, sitasi | mengutip De Juan et al. × earthquake, sejak 2021 | 12 | tidak ada pesaing |
| OpenAlex, sitasi | mengutip Bai 2023 | 19 | Mehmood dan Mobarak 2026 |
| OpenAlex, sitasi | mengutip Gignoux–Menéndez × conflict/repeated/… | 22 | Silverio-Murillo et al. 2024 |
| OpenAlex, sitasi | mengutip Barron et al. 2009 × disaster/earthquake | 4 | Theisen dan Slettebak 2011; Reiners 2023 |
| OpenAlex, teks penuh | earthquake AND recentered AND Borusyak; earthquakes AND recentering AND "Borusyak and Hull" | 12; 11 | tidak ada penerapan gempa |
| OpenAlex, teks penuh | (cyclone/hurricane/flood/…) AND recentered AND "Borusyak and Hull" | 12 | tidak ada penerapan bencana yang jelas |
| OpenAlex, teks penuh | PODES AND earthquake AND ("mass fighting"/"perkelahian massal"/…) | 3 | Reiners 2023 |
| OpenAlex, teks penuh | Gardner AND Knopoff × efek tetap × rumah tangga/desa | 1 | tidak ada |
| OpenAlex, teks penuh | repeated/recurrent/cumulative earthquakes × fixed effects × conflict/trust | 9 | Moni et al. 2025; Galindo-Silva 2026 |
| NBER (API penelusuran) | earthquake conflict; earthquakes violence; natural disasters conflict; earthquake exposure shaking; recurrent disasters; Indonesia earthquake | 15 teratas tiap kueri, disaring judul | Mehmood dan Mobarak 2026 |
| WebSearch (umum) | 14 kueri: gempa–konflik subnasional; PODES–perkelahian massal (Inggris dan Indonesia); paparan kumulatif/peluruhan; penerapan Borusyak–Hull pada bencana; SNPK–bencana; ShakeMap di ekonomi; Bentzen; Skoufias; Theisen–Slettebak | — | Bai 2023; Denti et al.; Kustov et al.; Cinque et al. |
| WebSearch dibatasi RePEc/IDEAS, EconPapers, SSRN, NBER, IZA, CEPR | earthquake conflict/violence/unrest; earthquake exposure seismic intensity cumulative | — | Montalvo dan Reynal-Querol |
| Crossref | pencocokan DOI untuk 20-an rujukan | — | semua yang ditabelkan punya DOI, kecuali Ahlerup dan Kustov et al. |
| Pustaka lokal `5. main literature` | 22 PDF diubah ke teks dan dibaca bagian ukurannya | — | lihat daftar di §5 |
| Zotero; Scopus | — | gagal tersambung | — |

## Koreksi sesudah pemeriksaan teks langsung (23 Nov 2026, sesi utama)

Bagian pengukuran gempa di lima paper dibaca ulang dari teks lengkap di `5. main literature/_teks_markdown`. Koreksi atas tabel §1:
- Belloc et al. (2016) TIDAK membentuk stok. Mereka memakai dummy gempa untuk tahun t sampai t−20 (lag), lalu koefisien lag dirata-ratakan per lima tahun (persamaan 2, "quake_{-5h}"). "Aggregates earthquakes across consecutive periods" merujuk ke agregasi lag itu.
- Bai (2023) satu-satunya ukuran kumulatif: rata-rata 25 tahun (bobot sama) dari pangsa luas grid 2,5° yang terkena guncangan ringan MMI IV–V dan berat MMI VI+ (lingkaran berjari-jari dari hubungan intensitas–jarak episentral; tanpa kedalaman; tanpa peluruhan). Variabel tabel: "Cumulative minor shaking: average of minor shaking during the past 25 years".
- Gignoux & Menéndez (2016): MMI dari PGA Zhao di kecamatan (kedalaman masuk), tetapi dummy tingkat guncangan per jendela waktu, bukan stok.
- Huang et al. (2024): dummy 0–3 tahun dan 4+ tahun sejak 1990; robustness memakai jumlah gempa (Freq) dan magnitudo maksimum per jendela.
- Buonanno et al. (2023): dummy pernah ada episentrum dalam d km (d = 5), potong lintang.
- Pencarian tambahan OpenAlex (kueri stok/peluruhan/kumulatif gempa) tidak menemukan stok intensitas yang memudar di tingkat lokasi. Lackner (2018, WP) memakai ShakeMap tingkat negara-tahun dengan lag.
Kesimpulan yang dikoreksi: stok yang memudar dari intensitas guncangan di titik desa dengan jarak dan kedalaman tidak ditemukan; yang terdekat rata-rata 25 tahun Bai (2023).
