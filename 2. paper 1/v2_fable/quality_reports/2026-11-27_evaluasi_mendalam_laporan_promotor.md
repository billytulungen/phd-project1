# Evaluasi mendalam laporan promotor Paper 1

**Versi yang dinilai:** *Paparan gempa kumulatif dan perkelahian massal di desa*, 24 November 2026 versi b, PDF 30 halaman yang dikompilasi 25 November. Ini laporan promotor terbaru yang ditemukan di proyek. Penilaian mencakup isi laporan, berkas LaTeX, tabel sumber, bagian kode yang menghasilkan angka utama, serta tampilan 30 halaman pada ukuran kecil dan beberapa halaman kunci pada ukuran baca. Analisis tanggal 27 November dibahas sebagai perkembangan setelah laporan. [PDF yang dinilai](laporan_promotor_2026-11-24b/laporan_promotor.pdf)

## Putusan

**Layak sebagai laporan kemajuan setelah koreksi tabel dan penyegaran ringkasan. Belum cukup sebagai dasar untuk mengunci desain kausal Paper 1.** Laporan membuat kemajuan yang jelas dalam pengukuran. Ia mempertahankan struktur indeks promotor, membangun ukuran PGA yang bisa dihitung untuk semua pasangan yang memenuhi batas jarak, membandingkan prediksi dengan observasi, dan mengungkap ketergantungan hasil pada 2021. Namun, kotak halaman pertama memberi bobot visual paling besar pada estimasi KRB lama. Sejumlah klaim diagnostik di bagian teknis juga lebih tegas daripada hasil yang mendukungnya.

Tiga perubahan paling penting:

1. Koreksi Tabel 15 dan cabut kesimpulan yang menggunakan nilai p klaster yang salah.
2. Bangun ulang Tabel 17 dan ringkasan agar setiap nilai p, himpunan kepercayaan, dan sampel dibaca dalam pasangan yang tepat. Perbaiki klaim “semua versi” tanpa 2021.
3. Masukkan hasil nasional dan pembanding peta PU 2010 ke halaman pertama. Minta satu keputusan tentang populasi dan variasi pengidentifikasi, lalu tempatkan pilihan estimator serta Susenas setelah keputusan itu.

## Identifikasi dan inferensi

### Tabel 15 dan kesimpulan tentang klaster

**Kesalahan kode terverifikasi.** Fungsi `pwd()` meratakan array dalam urutan desa, dengan empat gelombang berurutan untuk setiap desa. `np.tile(GI_u, 4)` memasangkan baris itu dengan empat salinan daftar kabupaten untuk semua desa. Gunakan `np.repeat(GI_u, 4)`. Koefisien, nilai p RI per kovariat, dan nilai p RI gabungan dihitung terpisah. Yang harus diperbarui ialah galat baku klaster, kedua kolom nilai p klaster Tabel 15, dan pembahasan yang memakai disparitas tersebut. Secara khusus, kalimat §10.2 bahwa tabel ini memperlihatkan “mengapa SE klaster tidak dapat dipakai” sekarang merujuk pada perhitungan yang salah. Persoalan ketergantungan antarkabupaten tetap perlu dibahas dengan dasar bahwa satu rangkaian gempa dapat mengenai beberapa kabupaten. [q10, urutan baris dan pengelompokan](../1.%20dofiles/q10_cek_asumsi_bh.py#L446) · [Tabel 15](laporan_promotor_2026-11-24b/tab_bh_seimbang.tex) · [§10.2](laporan_promotor_2026-11-24b/bagian_bh.tex#L74)

**Interpretasi keseimbangan.** Untuk indeks 3, uji gabungan memberi p RI 0,502 dan kovariat konflik 2011 memberi 0,092. Untuk indeks 5, uji gabungan memberi 0,094. Tulis bahwa desain lama memberi diagnostik yang berbeda antarindeks. Ciri 2011 dapat sudah berubah setelah gempa pra-2011, yang juga dipermutasi dalam S3. Nilai p gabungan untuk indeks 3 memberi sedikit informasi tentang bagaimana desain mengatasi masalah itu. Ganti status “sebagian besar terpenuhi” dengan hasil uji yang spesifik. Uji keseimbangan pada P6 memberi pembanding yang lebih relevan karena tahun 2011 mendahului rangkaian yang dipermutasi. [Tabel status dan pembahasan](laporan_promotor_2026-11-24b/bagian_bh.tex#L17)

### Tabel 17, dua statistik RI, dan gelombang 2021

**Kontradiksi terverifikasi.** §12 mengatakan bahwa tanpa 2021 himpunan IV mencakup nol “di semua versi”. Tabel 17 menunjukkan indeks 3 spesifikasi 1 dengan himpunan **[−1,61; −0,06]**. Untuk spesifikasi 2 yang utama, angka **[−2,15; 0,06]** benar. Ubah kalimat menjadi “tanpa 2021, himpunan IV mencakup nol pada spesifikasi utama dengan FE satuan dan provinsi × gelombang.” Laporkan spesifikasi 1 sebagai hasil pembanding dan pertahankan sifat bersyarat atas proses RI. [Tabel 17](laporan_promotor_2026-11-24b/tab_bh_ci.tex) · [§12](laporan_promotor_2026-11-24b/laporan_promotor.tex#L373)

**Bintang IV dapat disalahbaca.** Bintang IV memakai nilai p RI statistik koefisien regresi bentuk tereduksi, sedangkan himpunan IV dibentuk dengan inversi statistik kovarians. Pada indeks 5 spesifikasi 2, p RI koefisien **0,126**, p RI kovarians di nol **0,011**, dan himpunan IV **[−1,06; −0,11]**. Ketiganya bisa benar sekaligus karena statistik pengujiannya berbeda. Hapus bintang dari tabel tersebut dan jadikan dua pasangan yang bisa dibaca langsung. Pasangan pertama berisi koefisien stok yang di-recenter dan nilai p uji koefisien. Pasangan kedua berisi estimasi IV, himpunan inversi kovarians, dan p kovarians pada nol. Pindahkan “pita RF lama” ke catatan replikasi atau arsip. Jangan mendiagnosis kegagalan statistik kovarians hanya dari perbedaan dua nilai p. Skala instrumen aktual yang ekstrem memberi alasan untuk memeriksa proses penugasan yang mendasari kedua statistik. [Tabel 17](laporan_promotor_2026-11-24b/tab_bh_ci.tex) · [Pembahasan skala instrumen](laporan_promotor_2026-11-24b/bagian_bh.tex#L104) · [Borusyak–Hull](https://doi.org/10.3982/ECTA19367)

**Estimand perlu dinyatakan dua kali dengan objek yang tepat.** Pada spesifikasi utama, regresi bentuk tereduksi menghubungkan outcome dengan $Z=G-\mu_G$. IV memakai $Z$ untuk menginstrumenkan $G$. Dengan semua kolom dalam skala yang sama dan diproyeksikan terhadap FE, penyebutnya $Z'Z$ dan $Z'G$. Angka −1,13 dan −1,23 konsisten dengan tahap pertama 0,924. F klaster 2.670 terutama mencerminkan hubungan mekanis antara $G$ dan $Z$. Kelayakan pertukaran waktu dan pembatasan jalur melalui stok masih menentukan makna kausal. Hapus klaim bahwa efek berbobot “positif” tanpa kualifikasi, lalu terangkan bahwa bobot bergantung pada estimand dan proyeksi. Tabel 18 sendiri mencatat massa bobot negatif 3,3% ex ante dan 40,5% ex post untuk indeks 3, menurut definisi tabel. Baca angka 9,5 rangkaian efektif sebagai ukuran konsentrasi dengan rumus yang disebutkan, bukan jumlah rangkaian independen yang terbukti. [§6](laporan_promotor_2026-11-24b/laporan_promotor.tex#L195) · [Tabel bobot](laporan_promotor_2026-11-24b/tab_bh_bobot.tex) · [Borusyak–Hull](https://doi.org/10.3982/ECTA19367)

### Proses pengacakan, placebo dan tren

- **Kontrafaktual S3 menghadapi bukti yang merugikan.** Stok aktual 2011 berada di ekor distribusi permutasi (p RI <0,001), stok 2014 juga tidak lazim (0,015), dan kovarians setelah FE memberi 0,011. Laporan menjelaskan pengelompokan gempa besar Sunda, tetapi §6 terlebih dahulu menyebut sejarah pengganti “sama mungkinnya”. Nyatakan itu sebagai asumsi desain. Mengontrol beberapa versi paparan harapan memberi perlindungan bersyarat. Rangkaian proses yang seluruhnya tidak masuk akal tidak menjadi valid karena dimasukkan bersama. [Tabel 14](laporan_promotor_2026-11-24b/tab_bh_proses.tex) · [Borusyak–Hull](https://doi.org/10.3982/ECTA19367)
- **Dua versi lead harus muncul bersama.** Placebo q06 untuk stok tunggal memberi −0,32 dengan p RI 0,229. Lag terdistribusi q16 memberi lead sekitar −0,60 per SD lead dengan p RI nominal 0,022 pada P0 dan 0,031 pada P4. Keduanya menggunakan model yang berbeda. Pada q16, seluruh regresor diacak dan outcome dipertahankan, sehingga pengujian langsung cocok dengan nol tajam seluruh efek. Nol khusus untuk lead masih mengizinkan lag yang berpengaruh. Pada q06, outcome disesuaikan memakai taksiran komponen lain dari data aktual. Laporkan hasil sebagai diagnostik dengan aturan pembentukannya dan pertimbangkan outcome yang mendahului seluruh perlakuan relevan atau inversi yang memperhitungkan parameter gangguan. [Lead q16](../5.%20output/tables/q16_2_lag.csv) · [Implementasi q06](../1.%20dofiles/q06_indeks_bertahap_2011.py#L421)
- **Peran 2021 terbukti. Penyebabnya masih terbuka.** Di KRB, indikator PODES turun tajam pada 2021. Interaksi stok × 2021 sekitar −2,79 poin per SD dan mengendalikan status konflik 2011 × gelombang mengubah estimasi menjadi sekitar −0,70. Definisi outcome tanpa perkelahian antarpelajar masih memberi −0,92. Hasil ini melemahkan penjelasan yang hanya bertumpu pada perkelahian antarpelajar, tetapi belum memisahkan perubahan pelaporan, COVID-19 setempat, kembalinya konflik ke rata-rata, atau dampak gempa 2018. Definisikan jendela recall per gelombang dan laporkan sampel nasional dan KRB pada baris deskriptif terpisah. [Tabel 8](laporan_promotor_2026-11-24b/tab_d123_2021.tex)

## Pengukuran dan kontribusi ekonomi

**Pisahkan indeks fisik dari definisi paparan yang substantif untuk konflik.** Indeks 3 berguna sebagai stok PGA prediksi pada batuan referensi. Sekitar **88% penjumlahan PGA tanpa bobot umur** dan **87% stok berbobot umur** berasal dari pasangan di bawah MMI V. Untuk variasi stok yang tersisa setelah recentering dan FE, komponen kuat menyumbang **29%**, komponen lemah **39%**, dan sisanya **32%** adalah suku kovarians pada dekomposisi yang dilaporkan. Angka 87% menerangkan komposisi level. Koefisien bergantung pada variasi dan kovarians dengan outcome. Pada 261 rekaman stasiun yang tersedia, rasio prediksi terhadap observasi dari bias log sekitar 2,5, sehingga kesalahan prediksi pada guncangan lemah relevan untuk interpretasi. Korelasi 0,84 dengan stok PGA ShakeMap adalah pemeriksaan kesesuaian dengan produk pembanding, yang juga memuat hasil pemodelan. Jelaskan seberapa dekat rekaman stasiun dan kondisi tanah lokal dengan target batuan referensi. [§5](laporan_promotor_2026-11-24b/laporan_promotor.tex#L152) · [§11](laporan_promotor_2026-11-24b/laporan_promotor.tex#L350)

**Indeks 5 layak berdampingan dengan indeks 3.** Sebut indeks 5 “stok PGA untuk pasangan dengan MMI prediksi ≥ V”. MMI IV dapat dirasakan oleh banyak orang di dalam ruang. Koefisien kuat dan lemah dalam satuan yang sama sekitar −2,39 dan −2,17 poin per $g$. Nilai p selisih 0,941 memakai penyesuaian plug-in pada komponen bersama. Tulis bahwa uji tersebut tidak membedakan kemiringan dengan data yang tersedia. Hindari menyimpulkan kesetaraan atau bahwa indeks 3 lebih presisi karena lebih banyak variasi. Tabel 22 sendiri memberi MDE relatif **42% dari rerata outcome per SD indeks 3** dan **30% per SD indeks 5**, dengan SD yang berbeda. Untuk keputusan substantif, laporkan selang pada dosis yang lazim dan skala bersama. [Tabel 22](laporan_promotor_2026-11-24b/tab_pilih.tex) · [Uji selisih q07](../1.%20dofiles/q07_dekomposisi_indeks3.py#L118) · [Skala MMI USGS](https://pubs.usgs.gov/gip/earthq4/severity_text.html)

**Perbandingan bertahap mengubah lebih dari fungsi jarak.** §4 mengatakan semua indeks “hanya berbeda” dalam $c_{iq}$, padahal bobot waktu, jendela historis, dukungan jarak, dan konversi magnitudo ikut berbeda. Jelaskan bahwa seluruh ukuran memakai kerangka penjumlahan yang sama. Jika ingin mengisolasi nilai tambah PGA, tambahkan satu perbandingan dengan cakupan gempa, radius, horizon waktu, dan sampel yang disamakan. Uji juga apakah stok membawa informasi tambahan dibanding guncangan maksimum, terbaru, atau hitungan gempa. Koefisien stok total saja tidak memisahkan efek akumulasi dari satu gempa besar. Model interaksi baru × lama menghasilkan 0,01 dengan p RI 0,946. Pertahankan pertanyaan tentang adaptasi sebagai pertanyaan terbuka, dengan ukuran ketidakpastian. Susenas dapat menilai kanal tertentu setelah desain utama jelas. [§4](laporan_promotor_2026-11-24b/laporan_promotor.tex#L75) · [§7](laporan_promotor_2026-11-24b/laporan_promotor.tex#L262)

## Pembaruan hasil untuk versi promotor berikutnya

Semua baris memakai indeks 3, FE satuan dan provinsi × gelombang. Koefisien dalam poin persentase per SD stok mentah masing-masing sampel. Jika membandingkan besarnya perbedaan secara substantif, gunakan tambahan kolom per $g$ atau SD referensi bersama.

| Sampel dan proses | Semua gelombang, koefisien (p RI) | Tanpa 2021, koefisien (p RI) |
|---|---:|---:|
| KRB tinggi, P0 | −1,133 (0,030) | −0,709 (0,142) |
| 77.147 satuan seimbang berlokasi tanpa restriksi peta, P0 | −0,092 (0,767) | −0,027 (0,935) |
| PU 2010 ≥0,40 g, P0 | −0,136 (0,850) | +0,145 (0,840) |
| PU 2010 ≥0,25 g, P0 | −0,349 (0,412) | −0,301 (0,494) |
| KRB tinggi, P4, pergeseran kalender per zona | −1,111 (0,041) | −0,711 (0,143) |
| KRB tinggi, P5, pergeseran kalender bersama | −1,111 (0,218) | −0,711 (0,286) |
| KRB tinggi, P6, hanya rangkaian pascabaseline | −2,537 (0,085) | −0,636 (0,749) |

Peta PU 2010 mendahului rangkaian yang dipermutasi pada P6, sedangkan P0 masih mempertukarkan rangkaian lebih lama. Karena itu, q15 dengan P0 menilai kepekaan terhadap definisi populasi. Hasil q18 akan menilai kombinasi periode identifikasi dan peta yang mendahuluinya. Log yang diperiksa terakhir mencatat 1.600 dari 2.000 tarikan. Hasil penuh belum tersedia saat penilaian ini. Pembacaan q18 masih perlu mempertimbangkan ketercakupan panel, penanggalan wawancara, sensor rangkaian dekat batas katalog, dan diagnostik proses. Perbedaan nilai p KRB dan nasional menunjukkan hasil sensitif terhadap definisi sampel, sedangkan penyebabnya perlu diuji. [q15 di log keputusan](log_deviasi_v3.md#L348) · [q16](../5.%20output/tables/q16_1_proses.csv) · [q17](../5.%20output/tables/q17_semua/q06_1_model.csv) · [q18](../2.%20log/q18_populasi_predetermined.log)

## Koreksi dokumentasi sebelum kompilasi

| Lokasi | Koreksi yang diminta |
|---|---|
| §2, sampel KRB | Definisikan ambang “sedikitnya separuh anggota 2011 **yang punya kelas KRB**”. Kode membuang kelas kosong sebelum membentuk pembilang dan penyebut. Tulis terpisah data seluruh panel dan sampel KRB. |
| §6 dan Gambar 2 | Tulis “dua set 2.000 katalog dari aturan penugasan yang sama”, dengan seed 20261210 untuk estimasi paparan harapan dan 20261212 untuk RI q06. Ganti panah berlabel “katalog yang sama dipakai lagi”. |
| §6, rangkaian | Ubah deskripsi “gempa utama bersama gempa pendahulu dan susulannya” menjadi “gempa utama dan susulan yang terkelompok”. Implementasi mensyaratkan selisih waktu anggota terhadap kepala ≥0. |
| §7, TWFE dan RI | Hapus penjelasan bahwa perbedaan jumlah bintang terjadi karena TWFE menganggap tiap desa independen. Tabel membandingkan spesifikasi dan prosedur inferensi yang berbeda. |
| §8, catatan Tabel 7 | Tulis bahwa koefisien lead memakai SD komponen guncangan baru N yang digeser satu gelombang, sedangkan koefisien stok memakai SD stok G. |
| §9, interpretasi umur dan radius | Jelaskan bahwa koefisien per SD dalam masing-masing spesifikasi tidak langsung menguji perbedaan respons per unit PGA. Laporkan jarak yang dipakai dan dukungan data di luar ambang sebelum membuat klaim tidak bergantung radius. |
| §13, agenda | Ganti langkah lama tentang 78.237 satuan dengan 77.147 satuan berlokasi untuk benchmark nasional. Susun ulang agenda dengan status q15, q16, q17 dan q18. |

Sumber implementasi untuk pemeriksaan ulang. [Aturan sampel dan seed q06](../1.%20dofiles/q06_indeks_bertahap_2011.py#L46) · [Pengelompokan rangkaian](../1.%20dofiles/p14_paparan_v41.py#L45) · [Lead dan skala q06](../1.%20dofiles/q06_indeks_bertahap_2011.py#L408) · [Sumber laporan](laporan_promotor_2026-11-24b/laporan_promotor.tex)

## Susunan ringkasan untuk pertemuan

Pindahkan **keputusan yang diminta** dari halaman 24 ke halaman pertama. Gunakan dua halaman untuk keputusan dan bukti. Halaman pertama memuat hasil KRB, nasional dan tanpa 2021, serta keputusan tentang sampel dan periode identifikasi. Halaman kedua menampilkan perbandingan indeks 3 dan 5 dan diagnostik utama. Pertahankan uraian seismologi, tabel lengkap, dan pencocokan Stata sebagai lampiran teknis. Peninjauan visual menunjukkan teks dan bagan terbaca, tetapi kotak utama padat, ringkasan terbelah antarhalaman, dan beberapa tabel memerlukan pembesaran.

Contoh kalimat pembuka:

> Pada 18.819 satuan desa KRB tinggi, tambahan satu simpangan baku stok PGA prediksi berkaitan dengan 1,13 poin persentase lebih rendah pada peluang melaporkan perkelahian massal. Estimasi untuk panel nasional berlokasi adalah −0,09 poin, dan estimasi KRB tanpa 2021 adalah −0,71 poin. Saya mengusulkan agar keputusan tentang desain utama didasarkan pada pembandingan KRB dan panel nasional dengan sampel yang didefinisikan memakai peta PU 2010 untuk rangkaian pascabaseline 2011.

Contoh pertanyaan kepada promotor:

> Apakah Bapak setuju menjadikan desain pasca-PODES 2011 dengan peta PU 2010 sebagai kandidat utama, dengan keputusan akhir bergantung pada diagnostik pengacakan dan ketahanan hasil tanpa 2021?

## Penilaian versi b

| Komponen | Skor | Dasar |
|---|---:|---|
| Judul | 9/10 | Paparan, outcome dan cakupan PODES jelas. |
| Ringkasan | 7/10 | Angka utama lengkap untuk analisis lama. Benchmark nasional dan keputusan untuk promotor belum ada di halaman pertama. |
| Pertanyaan dan pembukaan | 15/20 | Pertanyaan relevan dan unit dijelaskan. Estimand stok, interaksi pengalaman dan outcome yang dilaporkan perlu dibedakan lebih awal. |
| Metode dan identifikasi | 8/15 | Alur BH mudah diikuti. Diagnostik klaster, penugasan dan definisi sampel membatasi klaim. |
| Hasil | 10/15 | Banyak pemeriksaan yang informatif. Ketidakkonsistenan Tabel 17, penggunaan bintang, dan absennya bukti terbaru membebani pembacaan. |
| Penulisan | 12/15 | Uraian indeks dan ilustrasi konkret. Ringkasan mengulang deretan lima temuan dan tertunda menuju keputusan. |
| Tabel dan gambar | 8/10 | Bagan pengukuran dan visual aktual versus harapan membantu. Tabel inferensi perlu penyelarasan statistik dan format. |
| Kesimpulan dan arahan | 3/5 | Batas kausal diakui. Enam permintaan arahan sebaiknya dipadatkan menjadi satu keputusan utama. |
| **Total** | **72/100** | **Skor editorial laporan kemajuan ini.** |

Prioritas dinyatakan selesai ketika Tabel 15 benar secara komputasi, Tabel 17 dan teks menyampaikan hasil yang sama, halaman pertama memuat pembanding nasional, dan setiap klaim identifikasi menyebut populasi, periode penugasan, serta ketidakpastian yang berlaku. Skor identifikasi naik setelah bukti desain membaik. Skor penulisan bisa naik segera dengan menyesuaikan klaim terhadap bukti.
