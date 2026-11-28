# Butir Susenas 2011–2025 untuk uji mekanisme Paper 1

23 November 2026. Laporan ini memetakan butir Susenas yang dapat menguji lewat jalur mana guncangan baru (F) berhubungan dengan turunnya laporan perkelahian massal di PODES 2011–2024. Data mikro Susenas tidak dibuka. Bahannya: peta kuesioner 29 Oktober (berkas 00–04 di `3. paper 2/6. proposal/susenas_kuesioner_2026-10-29/`), `s01_susenas_qa.md`, `PAP_v5.md`, `hasil_pap_v5.md`, daftar kolom di `1. dofiles/s01_susenas_bangun.py`, teks kuesioner resmi Kor 2011–2025 (PDF BPS di `0. dataset/kuesioner/` dan `0. dataset/susenas/`, dibaca ulang dengan pdftotext untuk butir sekolah, jendela rujukan, dan Kor 2024–2025), serta dokumen resmi BPS tentang jadwal lapangan (daftar di bagian 7). Tanggal gempa dicek pada `4. cleandata/p14_gempa_rangkaian.csv` (waktu UTC); berkas itu tidak memuat nama tempat, jadi nama episode dicocokkan lewat tanggal dan magnitudo. Hal yang tidak saya lihat di kuesioner atau dokumen resmi ditandai BELUM TERVERIFIKASI.

Satu batas berlaku untuk seluruh laporan. Semua uji di bawah bersifat eksploratori. Butir mekanisme diukur sesudah guncangan, sehingga hasilnya paling jauh dapat disebut sejalan atau tidak sejalan dengan suatu jalur; ia tidak membuktikan mediasi. Hasil utama PODES sendiri belum lolos sebagai efek kausal (plasebo tidak bersih).

## 1. Susenas per tahun

Kolom "RT di berkas proyek" adalah jumlah rumah tangga pada berkas yang benar-benar dipakai membangun panel desa (QA s01). Kolom terakhir menjawab apakah kode desa ada di berkas yang dimiliki proyek.

| Tahun | Survei yang dilaksanakan | Waktu pencacahan | RT di berkas proyek | Kode desa di berkas proyek |
|---|---|---|---|---|
| 2011 | Kor + Modul Konsumsi, triwulanan | Maret, Juni, September, Desember; sasaran 75.000 RT per triwulan, 300.000 setahun | tidak ada berkas | tidak ada (Kor 2011 hanya di Lab DepIE) |
| 2012 | Kor + Modul Konsumsi triwulanan; MSBP 2012 (ada di inventaris Lab, bulan BELUM TERVERIFIKASI) | empat triwulan, digabung dalam satu berkas tanpa penanda triwulan | 286.113 | ada |
| 2013 | Kor + Modul Konsumsi triwulanan; modul lain BELUM TERVERIFIKASI | empat triwulan, digabung | 284.063 | ada |
| 2014 | Kor + Modul Konsumsi triwulanan; Hansos pada Triwulan 3 | empat triwulan, digabung; Hansos September (sasaran 75.000 RT) | 285.399 | ada untuk Kor; Hansos tidak dimiliki |
| 2015 | Kor + KP Maret; MSBP September | Maret (sasaran 300.000 RT, 34 provinsi, 511 kabupaten/kota); September | 285.908 | ada untuk Kor |
| 2016 | Kor + KP Maret; modul September BELUM TERVERIFIKASI | Maret | 291.414 | ada |
| 2017 | Kor + KP Maret (memuat Blok XVIII Bencana Alam); Hansos September | Maret: 99,4% RT dikunjungi pertama kali bulan Maret (variabel bulan kunjungan ada di berkas 2017) | 297.276 | ada |
| 2018 | Kor + KP Maret; MSBP September | Maret; September (contoh di kuesioner: 15 September 2018) | 295.155 | ada; blok korban kejahatan tidak ada di berkas |
| 2019 | Kor + KP Maret; MKP September | Maret; September | 315.672 | ada (435 RT tanpa kode) |
| 2020 | Kor + KP Maret; Hansos September (panel dari RT Maret 2020, estimasi provinsi) | Maret; September | 334.229 | ada |
| 2021 | Kor + KP Maret; MSBP + KP September (RT Maret didatangi ulang) | Maret; September | 340.032 | ada (465 RT tanpa kode); berkas hanya memuat kerja, migrasi, kejahatan |
| 2022 | Kor + KP Maret; MKP September | Maret; September | 339.584 | ada (1.087 RT tanpa kode); berkas tipis seperti 2021 |
| 2023 | Kor + KP Maret; Hansos 2023 tidak terlaksana karena pemblokiran anggaran | Maret; pelaksanaan Susenas September 2023 tanpa modul BELUM TERVERIFIKASI | 341.802 | ada (1.095 RT tanpa kode); berkas tipis |
| 2024 | Kor + KP "Maret"; MSBP September | 19 Februari–9 Maret 2024 (dimajukan karena Ramadan), sasaran 345.000 RT; MSBP 20–30 September 2024 | 343.479 | ada lewat hasil merging BPS, id desa dibangun ulang, 100% tertaut; MSBP tidak dimiliki |
| 2025 | Kor + KP "Maret"; September: satu kuesioner gabungan MSBP + MKP + Hansos, dengan KP | 8–27 Februari 2025, sasaran 345.000 RT; September 6–16 September 2025, subsampel SUPAS 2025 | 343.460 | ada, tetapi sekitar 8% desa status kota/desanya bentrok dengan PODES; tidak dipakai di PAP v5 karena katalog berakhir 30 April 2024 |

Tiga hal tentang waktu perlu dicatat. Pertama, berkas 2012–2014 menggabungkan empat triwulan tanpa variabel triwulan, sehingga tanggal acuan setiap rumah tangga tidak pasti dalam rentang sekitar sembilan bulan; PAP v5 memakai rata-rata paparan pada empat tanggal. Kedua, sejak 2024 "Susenas Maret" sebenarnya dicacah Februari sampai awal Maret, dan kuesionernya ikut bergeser: butir tempat tinggal lima tahun lalu merujuk "Februari 2019" pada Kor 2024 dan "Februari 2020" pada Kor 2025, sedangkan Kor 2023 merujuk "Maret 2018". Tanggal acuan 1 Maret di PAP v5 karena itu terlambat sampai tiga minggu untuk 2024 dan lebih dari sebulan untuk 2025. Ketiga, tanggal wawancara hanya saya ketahui ada di berkas 2017; untuk tahun lain belum dicek pada header.

Ukuran sampel modul September tidak tercetak di dokumen yang tersedia, kecuali 2014 (75.000) dan catatan lama proyek untuk MSBP 2018 (sekitar 75 ribu). Semua berkas modul yang beredar umum hanya membawa kode provinsi dan kota/desa, dan proyek tidak memegang satu pun berkas modul.

## 2. Jendela rujukan Susenas terhadap jendela PODES

Butir perkelahian massal PODES merujuk "setahun terakhir" sebelum pencacahan. Tabel ini menempatkan putaran Kor terdekat dan jendela rujukan butir kejahatannya, satu-satunya butir Kor yang jendelanya berubah antartahun.

| PODES (jendela 12 bulan) | Kor terdekat sebelum PODES | Jarak ke awal PODES | Jendela butir korban kejahatan Kor itu | Kor sesudahnya yang menutup jendela PODES |
|---|---|---|---|---|
| April 2011 (Apr 2010–Apr 2011) | Kor 2011 Triwulan 1 (tidak dimiliki) | sekitar 1 bulan | setahun terakhir | Kor 2012 (gabungan triwulan) |
| April 2014 (Apr 2013–Apr 2014) | Kor 2014 gabungan triwulan | tidak pasti | setahun terakhir, bergulir menurut triwulan | — |
| 2–31 Mei 2018 (Mei 2017–Mei 2018) | Kor Maret 2018 | 2 bulan | 1 Januari–31 Desember 2017 (blok tidak ada di berkas proyek) | Kor Maret 2019: kalender 2018 |
| 2–30 Juni 2021 (Jun 2020–Jun 2021) | Kor Maret 2021 | 3 bulan | kalender 2020 | Kor Maret 2022: kalender 2021 |
| 2–31 Mei 2024 (Mei 2023–Mei 2024) | Kor 19 Feb–9 Mar 2024 | 2–2,5 bulan | kalender 2023 | Kor Februari 2025: kalender 2024 |

Butir status (bekerja seminggu terakhir, lapangan usaha, sekolah, bahan bangunan, kepemilikan rumah) mengukur keadaan pada bulan pencacahan. Butir "setahun terakhir" (bantuan pemda, PKH sejak 2021, BLT Desa, kekurangan air minum, kerawanan pangan, PIP) menutup kira-kira Maret t−1 sampai Maret t. Pengeluaran makanan merujuk seminggu terakhir; pengeluaran bukan makanan merujuk sebulan atau setahun terakhir. Jadi Kor 2018, 2021, dan 2024 mengukur keadaan rumah tangga dua sampai tiga bulan sebelum kepala desa ditanya, dan jendela "setahun terakhir" Kor tahun itu hampir berimpit dengan sepuluh bulan pertama jendela PODES. Ini memungkinkan regresi Susenas yang memakai F dan S persis seperti regresi PODES, pada tahun yang sama.

## 3. Episode gempa terhadap putaran Susenas dan PODES

Angka adalah bulan sesudah gempa (tanda minus berarti sebelum gempa). Tanggal dari katalog proyek (UTC).

| Episode (tanggal katalog) | Putaran sebelum | Putaran sesudah, dalam bulan | PODES berikutnya |
|---|---|---|---|
| Pidie Jaya, 6 Des 2016, M6,5 | Hansos Sep 2014, MSBP Sep 2015, Kor Mar 2016 | Kor Mar 2017 (+3, Blok XVIII bencana), Hansos Sep 2017 (+9), Kor Mar 2018 (+15), MSBP Sep 2018 (+21) | Mei 2018 (+17): di luar jendela 12 bulan, masuk "F lebih awal" |
| Lombok, 28 Jul–19 Agu 2018, M6,4–6,9 | MSBP Sep 2015, Hansos Sep 2017, Kor Mar 2018, PODES Mei 2018 | MSBP Sep 2018 (+1 sampai +2), Kor Mar 2019 (+7), MKP Sep 2019 (+13), Kor Mar 2020 (+19), Hansos Sep 2020 (+25), Kor Mar 2021 (+31), MSBP Sep 2021 (+37) | Juni 2021 (+34): "F lebih awal" |
| Palu, 28 Sep 2018, M7,5 | Kor Mar 2018; MSBP Sep 2018 (urutan terhadap wawancara tidak diketahui) | Kor Mar 2019 (+5), MKP Sep 2019 (+12, butir "rumah terkena gempa"), Kor Mar 2020 (+17), Hansos Sep 2020 (+24), Kor Mar 2021 (+29), MSBP Sep 2021 (+36) | Juni 2021 (+32): "F lebih awal" |
| Ambon, 25 Sep 2019, M6,5 | MSBP Sep 2018, Kor Mar 2019; MKP Sep 2019 (urutan tidak diketahui) | Kor Mar 2020 (+5), Hansos Sep 2020 (+12), Kor Mar 2021 (+17), MSBP Sep 2021 (+24) | Juni 2021 (+20): "F lebih awal" |
| Mamuju–Majene, 14 Jan 2021, M6,2 | Hansos Sep 2020, Kor Mar 2020 | Kor Mar 2021 (+2), MSBP Sep 2021 (+8), Kor Mar 2022 (+14), MKP Sep 2022 (+20) | Juni 2021 (+5): di dalam jendela 12 bulan |
| 25 Feb 2022, M6,1 (Pasaman Barat menurut tanggal; nama BELUM TERVERIFIKASI di berkas) | Kor Mar 2021, MSBP Sep 2021 | Kor Mar 2022 (0 sampai +1), MKP Sep 2022 (+7), Kor Mar 2023 (+13), Kor Feb 2024 (+24) | Mei 2024 (+26): "F lebih awal" |
| Cianjur, 21 Nov 2022, M5,6 | Kor Mar 2022, MKP Sep 2022 (−2) | Kor Mar 2023 (+3 sampai +4), Kor Feb–Mar 2024 (+15), MSBP Sep 2024 (+22), Kor Feb 2025 (+27) | Mei 2024 (+17): "F lebih awal" |
| Maluku (Tanimbar), 9 Jan 2023, M7,6 | MKP Sep 2022, Kor Mar 2022 | Kor Mar 2023 (+2), Kor Feb–Mar 2024 (+13), MSBP Sep 2024 (+20), Kor Feb 2025 (+25) | Mei 2024 (+16): "F lebih awal" |
| 22 Mar 2024 (M6,4) dan 27 Apr 2024 (M6,1) | Kor Feb–Mar 2024 (selesai 9 Maret, jadi murni sebelum gempa) | MSBP Sep 2024 (+5 sampai +6), Kor Feb 2025 (+10 sampai +11) | Mei 2024 (+0 sampai +1): di dalam jendela 12 bulan |

Pola yang menentukan: hampir semua episode besar sesudah 2014 jatuh lebih dari 12 bulan sebelum PODES berikutnya, yaitu kelompok tempat hubungan negatif di PODES lebih kuat. Untuk kelompok ini putaran Kor yang relevan adalah yang berjarak satu sampai tiga tahun dari gempa (Kor 2018 untuk Pidie Jaya; Kor 2020–2021 untuk Lombok, Palu, Ambon; Kor 2024 untuk Cianjur dan Tanimbar), bukan putaran pertama sesudah gempa. Putaran pertama (+2 sampai +7 bulan) mengukur fase darurat, yang tidak diamati PODES pada episode-episode itu. Kor 2024 selesai sebelum gempa Maret–April 2024, sehingga untuk dua gempa itu ia hanya berfungsi sebagai pengamatan pra-guncangan.

## 4. Butir per jalur

Arah prediksi ditulis sebagai respons butir terhadap F, lalu akibatnya bagi konflik. "Panel" berarti panel desa × tahun yang sudah dibangun (s01). "Di berkas, belum diekstrak" berarti butirnya ada di kuesioner tahun itu dan blok sejenis terbukti ada di berkas, tetapi keberadaan kolomnya sendiri belum dicek pada header.

### 4a. Solidaritas dan kohesi sesudah bencana

Prediksi: partisipasi kegiatan bersama dan kepercayaan naik sesudah F, konflik turun. Literatur "therapeutic community" menempatkan kenaikan ini pada bulan-bulan pertama; kalau jalur ini yang bekerja, hubungan dengan konflik semestinya paling kuat di dalam jendela 12 bulan, berlawanan dengan pola PODES sejauh ini.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Gotong royong (kerja bakti, bakti sosial) | MSBP M1408 / M1606 / M1610–M1611 | 2015, 2018, 2021 | 3 bulan terakhir | ART ≥10 | tidak | 2021 dipisah jadi pertanyaan sendiri, contoh lebih luas, masa pembatasan COVID |
| Kegiatan kematian, keagamaan, arisan, olahraga, sosial lain | MSBP M1405–M1411 / M1603–M1609 / M1604–M1609 | 2015, 2018, 2021 | 3 bulan | ART ≥10 | tidak | 2021 menambah pilihan daring |
| Ikut rapat warga, memberi saran | MSBP M1403–M1404 / M1601–M1602 / M1602–M1603 | 2015, 2018, 2021 | setahun | ART ≥10 | tidak | 2021 menambah "biasanya" |
| Toleransi kegiatan dan pertemanan dengan suku/agama lain | MSBP M1609–M1610 / M1805–M1806 / M1811–M1812 | 2015, 2018, 2021 | sikap saat ini | KRT/pasangan | tidak | skala dibalik 2015 ke 2018 |
| Percaya tetangga, tokoh, perangkat desa; bantuan keuangan tetangga; membantu warga kena musibah | Hansos 2014 R1004–R1008, R1110–R1111, R1108B | 2014 saja | saat ini / setahun | responden | tidak | satu gelombang; hanya bisa menjadi pembeda pra-guncangan |

Kor tidak memuat butir partisipasi, gotong royong, atau kepercayaan pada tahun mana pun. Isi MSBP September 2024 dan kuesioner gabungan September 2025 BELUM TERVERIFIKASI. Jalur ini karena itu tidak bisa diuji dengan data yang dipegang proyek.

### 4b. Bantuan dan arus rekonstruksi

Dua prediksi yang berlawanan. Bila bantuan menambah sumber daya yang diperebutkan, konflik naik, terutama di tempat penerimaannya tidak merata. Bila bantuan meredakan keluhan, konflik turun, dan turunnya lebih besar di tempat cakupannya luas. Keduanya meramalkan penerimaan bantuan naik sesudah F, jadi yang membedakan adalah interaksi dengan cakupan, bukan tanda respons bantuan itu sendiri.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Bantuan pemerintah daerah: tunai rutin, tunai tidak rutin, tidak tunai, dengan nominal | Kor R1611–R1612 (2018), R2111–R2112 (2019), R2209–R2210 (2020), R2212 (2021), R2211 (2022–2024), R2009 (2025, kuesioner uji coba) | 2018–2025 | setahun | RT | bs_pemda 2018–2020 sudah dibangun, tetapi hanya masuk bs_any; 2021–2023 blok tidak ada di berkas; 2024–2025 belum diekstrak | bantuan bencana tidak dipisahkan; "tunai tidak rutin" yang paling dekat |
| PKH, KKS, BPNT | Kor, rincian di s01 | 2014, 2017–2020, 2024–2025 | pernah; setahun sejak 2021 | RT | sudah diuji (M2) | bukan bantuan bencana; "pernah" tidak peka waktu |
| BLT Desa, Padat Karya Tunai, beras Bapanas | Kor R2209 (2022–2024), R2007 (2025) | 2022 (bingkai COVID), 2023–2025 | setahun | RT | 2024–2025 ada (bs_bltdesa, bs_beras); PKT belum diekstrak | terlalu sedikit tahun |
| Sumber terbesar pembiayaan = kiriman; asal kiriman | Kor R1901 (2016, 2018), R2301 (2017), R2201 (2019), R2101 (2020–2024), R1901 (2025) | 2016–2025 | saat ini | RT | belum diekstrak | 2025 menambah kategori tabungan |
| Pemeliharaan dan perbaikan ringan rumah; barang tahan lama | KP Blok IV.2, kode 152/217 (2015–2016), 243/327 (2017), 195/279 (2018–2021), 204/289 (2022–2023) | tiap tahun | setahun (2015+); 3 bulan (2011–2014) | RT | tidak (berkas rinci KP tidak dimiliki) | rekal patah 2011 dan 2015; "ongkos tukang" hilang dari label 2015 |
| Sumber bantuan sosial termasuk dari rumah tangga lain | Hansos 2020 P706 | 2020 | setahun | RT | tidak | didominasi bantuan COVID |

### 4c. Pendapatan, konsumsi, dan biaya peluang

Prediksi baku: kehilangan pendapatan menurunkan biaya peluang berkonflik, konflik naik. Prediksi tandingan: lonjakan kerja rekonstruksi satu sampai tiga tahun sesudah gempa menaikkan kesempatan kerja laki-laki muda, konflik turun. Prediksi tandingan ini satu-satunya yang secara alami meramalkan hubungan lebih kuat untuk gempa yang lebih dari 12 bulan sebelum sensus.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Pengeluaran per kapita | exp_cap / KAPITA | 2012, 2013, 2015–2019, 2025 | makanan seminggu, bukan makanan sebulan/setahun | RT | sudah diuji (lexp) | rekal bukan makanan patah 2015; kosong 2014, 2020–2024 |
| Bekerja; pertanian | Kor, rincian di s01 | 2012–2025 | seminggu | ART 15+ | sudah diuji (kerja_share, tani_share) | — |
| Pangsa pekerja di konstruksi | butir lapangan usaha yang sama: B5R30 (2012–2014, 19 kategori), R1103 (2015–2016, 10 kategori), R804 (2017 seksi KBLI; 2018 26 kategori), R704 (2019), R705 (2020–2022, 2025), R706 (2023–2024; kode 11 = konstruksi pada 2024) | 2012–2025 | seminggu | ART 15+ | kolomnya sudah diekstrak untuk tani_share; variabel konstruksi belum dibuat | kode konstruksi berbeda di tiap rezim kategori; kode 2012–2017 BELUM TERVERIFIKASI |
| Jam kerja; status pekerjaan | Kor Blok ketenagakerjaan | 2012–2025 | seminggu | ART | di berkas, belum diekstrak | 2011–2014 jam seluruh pekerjaan |
| Kerawanan pangan (8 butir FIES) | Kor R1501– (2017), R1401– (2018), R1701–R1708 (2019–2024), R1501–R1508 (2025) | 2017–2025 | setahun | RT | belum diekstrak; ada tidaknya blok di berkas 2021–2023 BELUM TERVERIFIKASI | — |
| Penghasilan cukup dan cara menutup kekurangan (pinjam famili/tetangga, jual barang) | Kor B7R4A, B7R4B1–B9 | 2012–2014 | sebulan | RT | belum diekstrak | hilang sejak 2015 |
| Pendapatan bersih pekerjaan utama | Kor B5R29 | 2012–2014 | sebulan biasanya | ART bekerja | belum diekstrak | sejak 2015 pindah ke KP Blok V, tidak dirilis |

### 4d. Migrasi dan komposisi penduduk

Prediksi: kepergian laki-laki muda menurunkan konflik lewat komposisi, tanpa perubahan perilaku; kedatangan pekerja rekonstruksi dapat menaikkannya.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Tinggal di kabupaten lain 5 tahun lalu | Kor, rincian di s01 | 2012–2025 | 5 tahun | ART 5+ | sudah diuji (migran_kab_share, 2012–2021) | hanya pendatang, resolusi kabupaten; tingkat turun tajam 2022+ |
| Pangsa laki-laki 15–29 dan ukuran rumah tangga | Kor umur (sudah diekstrak) dan jenis kelamin (R405, belum diekstrak) | 2012–2025 | saat cacah | ART | belum dibuat | — |
| Rumah tangga pindah atau bangunan tidak ada lagi ("runtuh karena gempa") | Kor R203 kode 5 | kuesioner 2015–2025; layout 2017–2019; kolom R203 ada di berkas 2017 | masa pencacahan | RT sampel | belum diekstrak | berkas kemungkinan hanya RT berhasil dicacah (BELUM TERVERIFIKASI) |
| Migrasi keluar internasional dengan alasan pindah (kode 6 "bencana/kerusakan lingkungan") | Kor 2024 Blok XXIII R2309 | 2024 | sejak 1 Feb 2019 | RT | tidak | satu tahun; hanya ke luar negeri |

### 4e. Gangguan sekolah

Butir PODES mencakup perkelahian pelajar, yang pangsanya naik menjadi 28% desa pelapor pada 2024. Prediksi: bila sekolah rusak atau anak putus sekolah, pelajar lebih jarang berkumpul dan perkelahian pelajar turun; arah sebaliknya juga mungkin bila remaja menganggur. Uji yang lebih langsung ada di PODES sendiri (luaran tanpa desa yang hanya melaporkan perkelahian pelajar, sudah masuk daftar sensitivity). Susenas memberi sisi rumah tangganya.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Partisipasi sekolah (belum pernah / masih / tidak lagi), untuk umur 13–18 | Kor R.14 (2011–2014), Blok V (2015–2017), R610 (2018–2024), R611 (2025) | 2011–2025 | saat cacah | ART 5+ | belum diekstrak; blok individu, keberadaan di berkas BELUM TERVERIFIKASI | nomor rincian bergeser |
| Bersekolah pada tahun ajaran sebelumnya, jenjang dan kelas waktu itu | Kor Blok V (2017), Blok VI (2018–2023), R619 (2024), setara di 2025 | 2017–2025 | tahun ajaran t−2/t−1 | ART 5–24 | belum diekstrak | 2011–2014 hanya "kapan berhenti bersekolah" (R.23) |
| Alasan tidak/belum pernah atau tidak lagi bersekolah | Kor R.22 | 2011–2014 | — | ART | belum diekstrak | hilang sejak 2015 |

### 4f. Keamanan, kehadiran aparat, dan kejahatan

Prediksi keamanan: kehadiran aparat dan relawan sesudah bencana menurunkan konflik; pelaporan ke polisi naik dan rasa khawatir turun. Prediksi kejahatan: jalur biaya peluang meramalkan pencurian naik; jalur solidaritas meramalkan semua jenis turun.

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Korban kejahatan, gabungan | Kor, rincian di s01 | 2012–2017, 2019–2025 | setahun (2012–2014); Maret–Februari (2015–2017); kalender t−1 (2019+) | ART ke RT | sudah diuji (korban_any) | jenis patah 2015, jendela patah 2018; kosong 2018 |
| Korban menurut jenis (pencurian, penganiayaan, pencurian dengan kekerasan, pelecehan seksual) dan jumlah kejadian | Kor R607–R618 (2015–2016), R606–R616 (2017), R901–R911 (2019), R904–R914 (2020–2021), R905–R915 (2022–2025) | 2015–2025 | sama | ART | kolom 2015–2016 sudah pernah diekstrak; tahun lain belum | 2012–2014 satu kode jenis saja |
| Kejadian dilaporkan ke polisi | Kor JAHAT2 (2012–2014), R619–R620 (2015–2016), per jenis sejak 2018 | 2012–2025 | sama | ART korban | jahat2 dan kolom 2015–2016 sudah pernah diekstrak | penyebutnya kecil (korban 2–4% RT) |
| Khawatir berjalan sendirian malam hari di lingkungan | Kor 2025 R1622 (kuesioner uji coba) | 2025 | setahun | RT | belum; ada tidaknya di berkas BELUM TERVERIFIKASI | satu tahun, dan di luar katalog |
| Rasa aman; sarana pengamanan lingkungan (siskamling, hansip); percaya polisi | Hansos 2014 R1401–R1404, R1310; Hansos 2017 R1001–R1005, R1008; Hansos 2020 M801 | 2014, 2017, 2020 | setahun | responden / RT | tidak | hanya tiga butir rasa aman ada di ketiganya, arah skala berbalik |
| Berurusan dengan penegak hukum karena perkelahian atau sengketa tanah | Hansos 2017 P1006 | 2017 | setahun | RT | tidak | satu gelombang, sebelum Lombok dan Palu |

Kehadiran aparat sendiri (pos polisi, linmas, jarak ke pos) lebih baik diukur dari PODES; Susenas hanya memberi sisi pelaporan dan rasa aman.

### 4g. Kerusakan rumah (validasi tahap pertama, bukan mekanisme)

| Butir | Sumber, rincian | Tahun | Rujukan | Tingkat | Panel | Patahan |
|---|---|---|---|---|---|---|
| Pernah mengalami bencana alam; trauma | Kor 2017 R1801A–B | 2017 | setahun | pemberi informasi | sudah diuji (V1, V2) | tidak memisah gempa dari banjir |
| Rumah atau sekitarnya terkena gempa | MKP M1703D (2019), R1604D (2022) | 2019, 2022 | setahun | RT | tidak | hanya ya/tidak; butir paling tajam untuk Palu (+12) dan episode 2021–2022 |
| Pengalaman bencana | Hansos 2014 R901A (setahun), Hansos 2017 R926A (tiga tahun) | 2014, 2017 | 1 dan 3 tahun | responden / RT | tidak | jenis bencana tidak dipisah |
| Kekurangan air minum minimal 24 jam | Kor R1513 (2018), R1812 (2019–2024), R1612 (2025) | 2018–2025 | setahun | RT | belum diekstrak; blok perumahan ada di berkas 2018–2020, 2024–2025 | — |
| Atap, dinding, lantai; rumah milik sendiri | Kor, rincian di s01 | 2014, 2017–2020, 2024–2025 | saat cacah | RT | sudah diuji (V3) | kategori bergeser; lantai digabung 2025 |

## 5. Uji yang disarankan, berurutan

Daya uji mengikuti apa yang sudah terlihat di PAP v5 dengan indeks promotor: himpunan RI 95% untuk lexp sekitar ±2%, kerja_share sekitar ±1 poin persen, sedangkan butir bantuan dan kejahatan hanya menyingkirkan efek di luar kira-kira 9–25% rata-rata. Median rumah tangga per desa per tahun adalah 10, dan sampel utama berisi sekitar 12 ribu satuan yang teramati minimal dua tahun. Angka itu belum dihitung ulang untuk F dan S; variasi F jauh lebih jarang daripada indeks stok, jadi daya untuk F akan lebih rendah. Semua uji baru menambah keluarga uji dan perlu koreksi uji berganda serta entri deviasi sebelum dijalankan.

1. Regresi F dan S pada panel yang sudah ada, dengan luaran pasar kerja ditambah pangsa pekerja konstruksi. Baru untuk konstruksi; kerja_share dan tani_share sudah diuji tetapi belum dengan pemecahan F menurut jarak waktu. Bisa dikerjakan sekarang, karena kolom lapangan usaha sudah termasuk daftar ekstraksi semua tahun 2012–2024. Ini uji paling tajam antarjalur: lonjakan rekonstruksi meramalkan konstruksi dan kerja naik pada lag 13–36 bulan, kehilangan pendapatan meramalkan kerja turun pada lag 0–12 bulan, dan solidaritas tidak meramalkan apa pun di pasar kerja. Daya relatif baik karena butirnya ada di 13 tahun. Kelemahannya, pangsa konstruksi kecil dan dihitung dari sekitar 10 rumah tangga per desa.

2. Bantuan pemerintah daerah sebagai luaran tersendiri, bila mungkin rincian "tunai tidak rutin". Baru sebagai luaran sendiri; selama ini hanya terlarut di bs_any. Tahun 2018–2020 sudah ada di panel, 2024–2025 ada di berkas hasil merging BPS, sedangkan 2021–2023 memerlukan berkas rumah tangga dari Lab DepIE. Membedakan dua versi jalur bantuan lewat interaksi dengan cakupan atau ketimpangan penerimaan di dalam desa. Daya rendah: rata-rata hanya 4–6% rumah tangga, tiga sampai lima tahun, dan episode yang tertangkap praktis hanya Lombok, Palu, dan Ambon.

3. Sekolah: partisipasi sekolah umur 13–18 dan putus antartahun ajaran (2017–2025), dipasangkan dengan pemecahan luaran PODES menjadi perkelahian pelajar dan bukan pelajar. Baru. Layak dengan akses sekarang hanya jika blok pendidikan ada di berkas 2012–2023; ini harus dicek dulu pada header. Tajam untuk satu pertanyaan sempit: apakah turunnya perkelahian massal datang dari komponen pelajar. Daya sedang; partisipasi sekolah umur 13–18 tinggi dan variasinya kecil.

4. Komposisi: pangsa laki-laki 15–29 dan ukuran rumah tangga, bersama migran_kab_share yang sudah diuji. Sebagian baru. Bisa dikerjakan sekarang setelah kolom jenis kelamin ditambahkan ke ekstraksi. Hasil nol di sini menyingkirkan penjelasan "konflik turun karena orangnya pergi"; hasil negatif pada pangsa laki-laki muda akan melemahkan tafsir perilaku apa pun. Batasnya, Susenas hanya melihat yang tinggal, dan rumah tangga yang pindah keluar hilang dari sampel.

5. Deret MSBP 2015–2018–2021 (gotong royong, kegiatan kematian, rapat, toleransi), bila mungkin ditambah MSBP 2024. Baru, dan satu-satunya uji langsung untuk jalur solidaritas. Tidak bisa dikerjakan dengan akses sekarang: perlu berkas modul berkode kabupaten atau desa dari BPS atau Lab DepIE. Lombok adalah satu-satunya episode dengan gelombang sebelum, fase darurat, dan fase rekonstruksi, sehingga inferensinya bertumpu pada satu episode, titik 2021 tercampur pembatasan COVID, dan skala toleransi harus dibalik. Jalur ini saya taruh terakhir karena kelayakan, bukan karena kurang penting; tanpa data ini jalur solidaritas tetap tidak teruji dan tidak boleh diklaim.

Uji pelengkap yang murah: kejahatan menurut jenis dan pangsa yang dilaporkan ke polisi (2015–2025, sebagian kolom sudah pernah diekstrak; pencurian naik sejalan dengan biaya peluang, pelaporan naik sejalan dengan kehadiran aparat); kekurangan air minum 24 jam sebagai penanda fase darurat dan validasi paparan (2018–2020, 2024); kerawanan pangan FIES (2017–2025). Butir "rumah terkena gempa" MKP 2019 dan 2022 adalah validasi tahap pertama terbaik, tetapi juga memerlukan Lab DepIE atau BPS.

Agar Susenas benar-benar sejajar dengan PODES, saya menyarankan spesifikasi pendamping yang hanya memakai Kor 2014, 2018, 2021, dan 2024 dengan F dan S yang sama persis dengan regresi PODES. Yang tersedia di keempat tahun itu pada panel sekarang hanya kerja, pertanian (dan konstruksi), serta migrasi; korban kejahatan kosong di 2018, dan blok perumahan serta bantuan kosong di 2021.

## 6. Yang BELUM TERVERIFIKASI

Keberadaan kolom yang belum diekstrak di berkas 2012–2023 (pendidikan, jenis kelamin, FIES, air minum, kejahatan per jenis di luar 2015–2016, tanggal wawancara di luar 2017) belum dicek pada header. Kode kategori konstruksi untuk 2012–2017 belum saya baca. Nomor rincian Kor 2025 berasal dari teks berlabel "Uji Coba 2 VSEN25.K"; R1602, R2002, R2005, dan R2007 cocok dengan nama kolom di berkas, sedangkan R1622 dan R2009 belum dicocokkan. Sasaran sampel resmi 2016–2023 dan sampel modul September selain 2014 tidak saya temukan di dokumen yang terbuka; angka 2011–2015 berasal dari katalog mikrodata BPS yang halamannya tidak dapat dibuka langsung hari ini (hanya terbaca lewat hasil penelusuran). Modul September 2011–2013 dan 2016, pelaksanaan Susenas September 2023, serta isi kuesioner MSBP 2024 dan kuesioner gabungan September 2025 belum terverifikasi. Jadwal lapangan 2024 dan 2025 berasal dari kerangka acuan kerja satu BPS kabupaten yang mengutip jadwal BPS Pusat, dan jadwal MSBP 2024 serta September 2025 dari halaman BPS daerah. Tanggal pencacahan persis Kor 2015–2023 selain "Maret" di sampul tidak terdokumentasi di bahan yang dibaca. Nama episode 25 Februari 2022 dan 22 Maret serta 27 April 2024 dicocokkan dari tanggal saja. Berkas modul apa yang benar-benar dipegang Lab DepIE dengan kode kabupaten atau desa belum dicek. Daya uji untuk F dan S pada luaran Susenas belum dihitung.

## 7. Sumber resmi BPS untuk jadwal dan pelaksanaan

- Kerangka Acuan Kerja Pelaksanaan Susenas Maret 2024, BPS Kabupaten Purbalingga (PPID BPS): pencacahan 19 Februari–9 Maret 2024. https://ppid.bps.go.id/upload/doc/KAK_Pelaksanaan_Pendataan_Survei_Sosial_Ekonomi_Nasional__Susenas__Maret_2024_1726807782.pdf
- Kerangka Acuan Kerja Pelaksanaan Susenas Maret 2025, BPS Kabupaten Purbalingga (PPID BPS): pencacahan 8–27 Februari 2025. https://ppid.bps.go.id/upload/doc/KAK_Pelaksanaan_Survei_Sosial_Ekonomi_Nasional__Susenas__Maret_2025_1749623201.pdf
- Laporan Kinerja Direktorat Statistik Ketahanan Sosial BPS 2023: Modul Hansos 2023 pada Susenas tidak terlaksana. https://ppid.bps.go.id/upload/doc/LAKIN_2023_Direktorat_Statistik_Ketahanan_Sosial_1710987569.pdf
- BPS Kabupaten Rembang, pelatihan Susenas MSBP dan Seruti Triwulan III 2024: pencacahan 20–30 September 2024. https://rembangkab.bps.go.id/en/news/2024/09/06/986/bps-kabupaten-rembang-gelar-pelatihan-susenas-msbp-dan-seruti-triwulan-iii-tahun-2024.html
- BPS Kabupaten Natuna, Pendataan Susenas September 2025: pencacahan 6–16 September 2025. https://natunakab.bps.go.id/id/news/2025/09/15/54/pendataan-susenas-september-2025.html
- BPS Kota Semarang, Pelaksanaan Susenas September 2025: kuesioner gabungan tiga modul, subsampel SUPAS 2025. https://semarangkota.bps.go.id/id/news/2025/09/06/305/pelaksanaan-susenas-september-2025.html
- BPS Kota Bekasi, Pencacahan Ruta Sampel Susenas Maret 2025: 345.000 rumah tangga. https://bekasikota.bps.go.id/en/news/2025/02/08/81/pencacahan-ruta-sampel-susenas-maret-2025.html
- Katalog mikrodata BPS, Susenas 2015 Maret dan Susenas 2014 Triwulan 3 (Modul): skema triwulanan 2011–2014 dan dua putaran sejak 2015 (halaman tidak dapat dibuka langsung pada 23 November 2026). https://repository.bps.go.id/mikrodata/index.php/catalog/653/ dan https://microdata.bps.go.id/mikrodata/index.php/catalog/625
