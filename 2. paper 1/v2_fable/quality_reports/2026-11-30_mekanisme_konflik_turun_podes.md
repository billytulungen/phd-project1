# Mekanisme yang cocok bila perkelahian massal turun: pemetaan ke kuesioner PODES 2011–2024

Tanggal: 30 November 2026. Pemicu: Billy, "coba cek mekanisme yang cocok jika konfliknya turun di kuesioner podes 2011-2024".

Status: **pemetaan saja**. Tidak ada estimasi, dan tidak ada luaran yang dipasangkan dengan paparan.

Sumber:
- Layout desa PODES 2011, 2014, 2018, 2021, 2024 dan teks kuesioner PODES 2011 (`0. dataset/kuesioner/Pendataan Potensi Desa (PODES)/`), karena label layout 2011 tidak lengkap.
- Daftar "data yang tidak didiseminasikan" 2018, 2021, 2024.
- Skrip ekstraksi label: scratchpad sesi, `podes_labels.py`. Hasilnya hanya teks label, tanpa mikrodata.

## 0. Peringatan sebelum dipakai

1. **Ini dibuat sesudah tanda efeknya diketahui.** Kerangka konseptual v2 (`B_kerangka_konseptual.md`) memuat empat mekanisme, M-A sampai M-D. Hanya M-C (kehadiran negara) dan M-D (kohesi) yang memprediksi konflik turun. Mekanisme lain di bawah, terutama gangguan kapasitas mobilisasi, ditambahkan sesudah hasil terlihat. Karena itu statusnya eksploratif. Setiap uji harus dicatat di log deviasi sebelum dijalankan dan dilaporkan apa pun hasilnya (`CLAUDE.md` Paper 1 §7.6 dan §10.4).
2. **Klaim utamanya sendiri belum mapan.** Laporan promotor 30 Nov menyimpulkan bahwa hasil yang didukung bukti saat ini adalah asosiasi negatif, bukan efek kausal. Di populasi PU 2010, data tidak informatif. Uji mekanisme tidak bisa menyelamatkan klaim utama. Paling jauh, uji itu memberi bukti "sejalan" atau "tidak sejalan".
3. **Butir yang hanya terisi bila ada perkelahian tidak bisa menjadi luaran mekanisme.** Contohnya penyebab, penyelesaian, dan penengah. Kalau gempa mengubah apakah perkelahian terjadi, sampel yang menjawab butir itu ikut berubah (seleksi sesudah perlakuan). Butir semacam ini hanya bisa dipakai deskriptif.

## 1. Mekanisme yang memprediksi penurunan, dan butirnya

Kode butir ditulis menurut gelombang, dalam urutan 2011 / 2014 / 2018 / 2021 / 2024. Tanda "=" berarti kode sama dengan gelombang sebelumnya.

### M-C. Kehadiran negara dan aparat keamanan (ada di kerangka v2)

Sesudah gempa, polisi, TNI, dan pemerintah daerah hadir di desa yang rusak. Biaya kekerasan kolektif naik, dan perkelahian lebih cepat dilerai.

| Butir | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? | Prediksi |
|---|---|---|---|---|---|---|---|
| Pembangunan/pemeliharaan pos keamanan lingkungan (setahun terakhir) | R1308a | R1304A | = | = | = | Ya, 5 gelombang | + |
| Pembentukan regu keamanan | R1308b | R1304B | = | = | = | Ya | + |
| Penambahan anggota hansip/linmas | R1308c | R1304C | = | = | = | Ya | + |
| Jumlah anggota linmas/hansip | R1310 | R1305 | = | = | = | Ya; awas nol palsu (memori audit 29 Sep) | + |
| Pos polisi di desa | R1309b (ada/jarak) | R1306A | = (+ jumlah dipakai/tidak) | = | = | Ada/tidak sebanding; jumlah hanya 2018+ | + |
| Keamanan dari inisiatif warga | – | R1304E | = | = | = | 2014+ | + (lebih dekat ke M-D) |
| Aparat keamanan sebagai penengah perkelahian | R1302b | R1302B | = | = | = | Ya, tetapi **bersyarat** ada perkelahian | deskriptif |
| Bantuan bencana dari TNI/Polri | R602b k12 | – | – | – | – | **hanya 2011** | – |

Catatan: Babinsa dan Babinkamtibmas hanya tercatat di kuesioner kecamatan 2014, sehingga tidak bisa dipakai.

### M-D. Kohesi sesudah bencana, atau "komunitas terapeutik" (ada di kerangka v2)

Pengalaman bersama dan kerja sama memulihkan desa menaikkan norma kerja sama dan menurunkan toleransi terhadap kekerasan internal.

| Butir | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? | Prediksi |
|---|---|---|---|---|---|---|---|
| Gotong royong untuk kepentingan umum | R808 "kerja bakti sejak Jan 2011" (ya/tidak) | R807A "kebiasaan" + R807B "kegiatan sejak Jan 2014" | R809A (3 kategori: sebagian besar / sebagian kecil / tidak ada) | R808A | R808A | **Tidak sebagai satu seri.** 2018–2024 sebanding; 2011 dan 2014 rumusannya lain | + |
| Gotong royong membantu warga yang tertimpa musibah | – | – | R809B | R808B | R808B | 2018–2024 | + (paling dekat ke kanal) |
| Jumlah kegiatan musyawarah desa setahun | – | – (hanya ada/tidak BPD, R302) | R302C (2017) | R1603C (2020) | R1603C (2023) | 2018–2024 saja | + |
| Gotong royong sebagai upaya antisipasi bencana | R603a3 | – | – | – | – | hanya 2011 | – |
| Lembaga kemasyarakatan: PKK, karang taruna, lembaga adat | R804 (jenis lain) | – | R811A–C | R809A–C | R809A–C | 2018–2024 | + |
| Kelompok kegiatan olahraga | – | R903x K3 | R901x K3 | = | = | 2014–2024 | ambigu (lihat M-E) |

Prediksi D di kerangka v2 hanya memakai musyawarah desa 2018+. Itu tetap butir yang paling bersih. Gotong royong membantu warga yang tertimpa musibah (2018+) adalah tambahan yang paling dekat ke kanal ini.

### M-E. Gangguan kapasitas mobilisasi (tidak ada di kerangka v2; eksploratif)

Kekerasan kolektif membutuhkan kelompok yang bisa berkumpul dan berkoordinasi (primitif 1 di kerangka v2). Sesudah gempa, warga sibuk membangun kembali, sebagian pindah, dan sarana berkumpul serta berkomunikasi rusak. Prediksi khasnya: kekerasan kolektif turun, tetapi kejahatan individual tidak ikut turun.

| Butir | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? | Prediksi |
|---|---|---|---|---|---|---|---|
| Kejahatan individual: pencurian, penganiayaan, dan lain-lain (ada/tidak + tren) | R1303 kode 01–10 | R1303A01–A09 | R1303A01–A11 | R1303A01–A09 | r1303a1–a9 | Ya, 5 gelombang. Daftar jenis sedikit berubah (trafficking, korupsi) | pencurian tidak turun; kolektif turun |
| Perkelahian per jenis: antar kelompok, antar desa, dengan aparat keamanan, dengan aparat pemerintah, pelajar, antar suku | R1301b1–b7 | = | = | = | = | Ya | Jenis yang butuh koordinasi lintas desa turun paling banyak |
| Kekuatan sinyal telepon seluler | R1007 | R1005B | ada (kode belum dicek) | ada | ada | Ya, tetapi **kode 2011 dan 2014 terbalik** (memori `project_mech_mobilization`) | − sementara |
| Pekerja migran (TKI/PMI): ada/tidak, jumlah | R402a/b | R403A/B | R402A/B | = | = | Ya. 2014+ punya kode "tidak tahu" (jadikan kosong) | + bila keluar desa |
| Jumlah keluarga (proksi penduduk) | R401c | tidak dirilis | **tidak dirilis** (R401A–D) | tidak dirilis | tidak dirilis | Hanya 2011 | – |
| Jumlah keluarga pengguna listrik PLN + non-PLN + tanpa listrik (proksi jumlah keluarga) | R501a/b (tanpa butir "bukan pengguna") | R501A1/A2/B | = | = | = | 2014–2024 sebanding; 2011 tanpa keluarga nonlistrik. Proksi, bukan sensus | − bila penduduk pindah |

Catatan: butir penduduk R401A–D tidak didiseminasikan BPS untuk 2018, 2021, dan 2024. Perpindahan penduduk hanya bisa didekati dengan proksi jumlah keluarga pengguna listrik dan dengan TKI.

### M-F. Penyelesaian konflik yang lebih efektif (eksploratif, deskriptif)

Tokoh masyarakat, tokoh agama, atau aparat lebih aktif menengahi sesudah gempa. Perkelahian lebih cepat didamaikan, sehingga yang dilaporkan lebih sedikit atau lebih ringan.

| Butir | 2011 | 2014 | 2018 | 2021 | 2024 | Catatan |
|---|---|---|---|---|---|---|
| Perkelahian paling sering: sudah didamaikan? (semua / sebagian / tidak) | R1302a | R1302A | = | = | = | Bersyarat ada perkelahian, jadi hanya deskriptif |
| Penengah: aparat keamanan / aparat pemerintah / tokoh masyarakat / tokoh agama / lainnya / tidak ada | R1302b | R1302B | = | = | = | Sama |
| Korban meninggal atau luka per jenis | R1301b k3–k4 | = | = | = | = | Intensitas bersyarat; hanya deskriptif |

### M-G. Berkurangnya hal yang diperebutkan (eksploratif, deskriptif)

Bila konflik sebelum gempa dipicu "keramaian" (olahraga, hiburan) atau kekuasaan lokal, dan acara serta kontestasi itu berhenti sesudah gempa, konflik turun.

| Butir | 2011 | 2014–2024 | Catatan |
|---|---|---|---|
| Penyebab per jenis perkelahian: harta / kekuasaan / asmara / ideologi / keramaian / ketidakpuasan kebijakan / lainnya | R1301b k5 (penyebab utama, satu kode) | R1301B k5 (boleh lebih dari satu, kode bit) | Bersyarat ada perkelahian; format 2011 berbeda |

### Penjelasan alternatif yang bukan mekanisme: perubahan pelaporan

Kepala desa yang sibuk menangani gempa bisa jadi kurang melaporkan, atau standarnya tentang apa yang disebut "perkelahian massal" berubah. Uji yang membedakan:

- **Kejahatan lain di butir yang sama (R1303).** Bila semua laporan turun bersama, pelaporan patut dicurigai. Bila pencurian tetap atau naik sementara perkelahian turun, pelaporan umum tidak menjelaskannya.
- **Desa yang melaporkan gempa sendiri (R601D).** Ini sekaligus tahap pertama.

| Butir | 2011 | 2014 | 2018 | 2021 | 2024 |
|---|---|---|---|---|---|
| Kejadian gempa yang dilaporkan desa | R601 b04 (ada/tidak) | R601D, kejadian dan korban jiwa per tahun 2011–2013 | 2015–2017 | 2020–2021 | 2023–2024 |
| Penduduk terdampak bencana | – | – | – | R602 (2020) | – |

## 2. Mekanisme lain yang dicek, dan alasan tidak bisa diuji

| Kanal | Masalah di PODES |
|---|---|
| Bantuan bencana meredam keluhan | Asal dan jenis bantuan bencana hanya ada di 2011 (R602b). Tanpa jumlah, tanpa seri |
| Program pemerintah dan dana desa | Butir berubah setiap gelombang: 2014 pemberdayaan R1401; 2018 R1601 (sebagian R1401 tidak dirilis); 2021–2024 BLT dana desa (kanal COVID) |
| Kesulitan ekonomi (M-A) | Ada satu butir yang sebanding: jumlah SKTM yang dikeluarkan desa setahun (2011 R712; 2014 R711B; 2018 R711B; 2021 R711; 2024 r710). Ini kanal biaya peluang, dengan prediksi konflik naik, bukan turun. Tetap berguna sebagai pembeda |
| Sumber penghasilan utama | 2011 R403; 2014 R404A; 2018+ R403A. Kategori kasar, jarang berubah |
| Kepercayaan dan modal sosial langsung | Tidak ada di PODES. Perlu Susenas Modul Ketahanan Sosial (bukan panel desa) |

## 3. Usulan: urutan prioritas bila ingin diuji

Urutannya menurut kecocokan dengan kerangka, keterbandingan butir, dan kebersihan luaran.

1. **Pembeda pelaporan dan pembeda individual vs kolektif: R1303 (kejahatan), 5 gelombang.** Butir ini paling informatif dan paling sebanding. Kalau pencurian dan penganiayaan tidak turun sementara perkelahian turun, penjelasan "semua laporan turun" melemah, dan kanal koordinasi (M-E) menguat. Ini juga Prediksi A di kerangka v2.
2. **M-C, keamanan lingkungan: R1304A–C, R1305, R1306A (R1308/1309/1310 di 2011), 5 gelombang.** Butirnya sudah ada di kerangka v2, dan rumusannya hampir sama di semua gelombang.
3. **M-D, musyawarah desa (2018+) dan gotong royong membantu korban musibah (2018+).** Hanya 3 gelombang, sehingga variasi pengidentifikasi lebih sedikit. Gempa Palu dan Lombok 2018 jatuh sesudah pencacahan 2018, sehingga masuk ke gelombang 2021.
4. **Perkelahian per jenis (R1301b k2).** Ini hanya dekomposisi luaran, bukan uji mekanisme, tetapi menunjukkan jenis mana yang turun.
5. **Penyelesaian, penengah, dan penyebab (R1302, R1301b k5):** tabel deskriptif saja, dengan peringatan seleksi.

## 4. Jebakan pengodean yang sudah diketahui

Dari memori proyek: `project_mech_coding_audit_20260929`, `project_mech_mobilization`, dan `project_crime_module_7waves_20260921`.

- Kode sinyal seluler 2011 dan 2014 terbalik (1 = lemah, 2 = kuat).
- Gotong royong tidak bisa menjadi satu seri 2011–2024, karena empat rumusan berbeda.
- Jumlah linmas punya nol palsu bila dijumlah tanpa `min_count`.
- TKI kode "tidak tahu" (2014 R403A = 3; 2018+ R402A = 3) harus dijadikan kosong, bukan nol.
- Modul kejahatan ada di 2011 dan 2014 dengan konvensi nama kolom berbeda; dulu pernah hilang diam-diam saat diekstraksi.
- Kode 2024: nama kolom huruf kecil, dan R1303 memakai `r1303a1k3`, bukan `R1303A01K3`.
- Penyebab perkelahian 2011 berupa satu kode, sedangkan 2014+ boleh lebih dari satu (kode bit 1/2/4/8/16/32/64).

## 5. Bukti lama (desain lama; tidak dipakai sebagai dasar)

Di desain biner menyerap nb2005 (Juli 2026, memori `project_mechanism_fresh_podes`):
- pencurian naik +6 poin persentase dengan pra-tren bersih;
- penganiayaan datar;
- perkelahian massal turun.

Pola itu sejalan dengan M-E. Tetapi desainnya sudah ditinggalkan (perlakuan menyerap, kohort 2005 tanpa pra-periode), sehingga harus diuji ulang dengan desain stok terekentering sebelum dikutip.

## 6. Proksi modal sosial di PODES 2011–2024

Ditambahkan atas permintaan Billy ("social kapital juga tolong dicari proksinya"). Sumbernya sama: layout dan kuesioner, tanpa luaran.

PODES tidak menanyakan kepercayaan atau partisipasi individu. Yang tersedia adalah laporan kepala desa tentang **keberadaan dan jumlah kelompok, kebiasaan kerja sama, dan tindakan kolektif**. Preseden terdekatnya Olken (2009, *AEJ: Applied*). Ia memakai PODES 1990 dan 2003 dan mengukur modal sosial desa sebagai jumlah *jenis* organisasi sosial yang ada di desa (teks di `5. main literature/_teks_markdown/markitdown_literature_broad/62_olken_2009_*`).

Proksinya dikelompokkan menurut dimensi yang biasa dipakai literatur: struktural, normatif, tindakan kolektif, sarana berkumpul, dan keragaman.

### 6.1 Struktural: kepadatan kelompok dan organisasi

| Proksi | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? | Catatan |
|---|---|---|---|---|---|---|---|
| Kelompok kegiatan olahraga (10 jenis: sepak bola, voli, bulu tangkis, basket, tenis, tenis meja, futsal, renang, bela diri, bilyar) | – | R903A–J K3 | R901A–J K3 | = | = | **2014–2024, 4 gelombang** | Paling dekat ke ukuran Olken (jumlah jenis kelompok). Bisa dihitung sebagai "jumlah jenis kelompok olahraga yang ada" |
| Lembaga kemasyarakatan desa: PKK, karang taruna, lembaga adat, kelompok tani, lembaga pengelola air, pokmas (jumlah) | R804a–g (7 jenis organisasi; kategori lain) | – | R811A–F | R809A–F | R809A–F | **2018–2024**; 2011 kategorinya lain; 2014 tidak ada di tingkat desa | PKK dan karang taruna diwajibkan pemerintah, jadi hampir selalu ada. Variasinya kecil dan lebih mencerminkan kepatuhan administratif. Lembaga adat, kelompok tani, pengelola air, dan pokmas lebih informatif |
| Kelompok tani | R1701a (ada/tidak) | – | R811D (jumlah) | R809D | R809D | Ada/tidak bisa diturunkan untuk 2011 dan 2018–2024 | – |
| Koperasi aktif menurut jenis (KUD, Kopinkra, simpan pinjam, lainnya) | R1213 (koperasi aktif) | R1212A–D | R1205A1–A3 (tanpa KUD) | R1206A2–A4 | R1206A1–A4 | Simpan pinjam dan Kopinkra 2014–2024 | Koperasi simpan pinjam dekat dengan "arisan formal" (Olken memasukkan arisan sebagai kelompok sosial) |
| Posyandu aktif (dijalankan kader sukarela) | R705a–c (menurut frekuensi kegiatan) | R704K (ada, jumlah; tanpa frekuensi) | R705A–B (menurut frekuensi) | R705A–C (aktif + frekuensi) | R705A–C (+ R705E jumlah kader, 2024 saja) | Jumlah posyandu 5 gelombang; "aktif" tidak sebanding untuk 2014 | Proksi kerelawanan yang sering dipakai, tetapi juga digerakkan program kesehatan dan dana desa (kanal stunting 2021+) |

### 6.2 Normatif: kebiasaan kerja sama

| Proksi | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? |
|---|---|---|---|---|---|---|
| Gotong royong untuk kepentingan umum | R808 (kerja bakti sejak Januari, ya/tidak) | R807A (kebiasaan) + R807B (kegiatan sejak Januari) | R809A (3 kategori keterlibatan) | R808A | R808A | 2018–2024 saja. Empat rumusan berbeda sepanjang panel (memori audit 29 Sep) |
| Gotong royong membantu warga yang tertimpa musibah | – | – | R809B | R808B | R808B | 2018–2024 |

### 6.3 Tindakan kolektif dan tata kelola warga

| Proksi | 2011 | 2014 | 2018 | 2021 | 2024 | Sebanding? |
|---|---|---|---|---|---|---|
| Kegiatan warga menjaga keamanan lingkungan: pos, regu, tambah linmas | R1308a–c ("kegiatan warga") | R1304A–C | = | = | = | 5 gelombang. Juga butir M-C, jadi tidak bisa membedakan modal sosial dari kehadiran negara |
| Sistem keamanan dari inisiatif warga | – (R1308d: memeriksa warga luar yang masuk) | R1304E | = | = | = | 2014–2024. Butir paling murni "warga sendiri" di blok keamanan |
| Jumlah kegiatan musyawarah desa setahun | – | – | R302C | R1603C | R1603C | 2018–2024 |
| Dana pembangunan dari swadaya masyarakat (per jenis kegiatan) | – | – | R1601 kolom sumber dana (kode 4 = swadaya) | – | – | **Hanya 2018** |
| Gotong royong sebagai upaya antisipasi bencana | R603a3 | – | – | – | – | Hanya 2011 |
| Bantuan bencana dari warga sendiri atau lembaga kemasyarakatan | R602b k01, k10 | – | – | – | – | Hanya 2011 |

### 6.4 Sarana berkumpul

| Proksi | 2011 | 2014 | 2018 | 2021 | 2024 | Catatan |
|---|---|---|---|---|---|---|
| Ruang publik terbuka untuk warga | – | R901 (ada/tidak) | R808 (ada dikelola / ada tidak dikelola / tidak ada) | R807A (+ hijau/nonhijau) | R807A | 2014–2024 untuk ada/tidak |
| Balai desa / bangunan milik desa | – | R1503B (aset) | R1404C (ada dipakai / tidak dipakai / tidak ada) | R1402E | r1403e | Ada/tidak 2014–2024 |
| Jumlah masjid dan tempat ibadah lain | R803 | R803 | R803A–I | R803A–I | R803A–I | 5 gelombang |
| Taman bacaan masyarakat | – | R702F | R702F | R702C | R702C | 2014–2024 |

Perhatian: sarana fisik bisa **rusak langsung oleh gempa**. Penurunan di sini bisa berarti kerusakan, bukan melemahnya modal sosial. Butir "ada, tidak dipakai" (2018) dan "ada, tidak dikelola" sedikit membantu memisahkan keduanya.

### 6.5 Keragaman (modal sosial penghubung): moderator, bukan luaran

| Proksi | 2011 | 2014–2024 |
|---|---|---|
| Warga terdiri dari beberapa suku/etnis | R806 | R804A1 |
| Warga berkomunikasi dengan beberapa bahasa | – | R804B1 |
| Agama yang dianut warga (keberadaan per agama) | R801 | R801 (R801_1–6 di 2021) |

Butir ini ditetapkan dari gelombang 2011, sebelum guncangan pengidentifikasi, dan dipakai sebagai moderator. Desa multietnis sudah menjadi moderator 2 di kerangka v2.

### 6.6 Yang tidak bisa diukur dengan PODES

- **Kepercayaan, partisipasi individu, dan jejaring.** Ada di Susenas Modul Ketahanan Sosial (2014, 2017, 2020) dan Modul Sosial Budaya (2015, 2018, 2021). Kuesionernya ada di `0. dataset/kuesioner/`, tetapi menurut `2026-11-23_mekanisme_susenas.md` berkas modul yang beredar hanya membawa kode provinsi dan status kota/desa, dan proyek tidak memegang berkas modulnya. Jadi tidak bisa ditautkan ke paparan desa tanpa permintaan khusus ke BPS.
- **Arisan dan pengajian.** Tidak ditanyakan di PODES 2011–2024. Olken (2009) memakai survei Jawa tersendiri untuk itu.

### 6.7 Catatan teori sebelum dipakai

1. **Arah prediksinya tidak tunggal.** Kerangka v2 (M-D) memprediksi kohesi naik dan konflik turun. Tetapi modal sosial yang mengikat ke dalam (*bonding*) juga menaikkan kapasitas kelompok untuk bertindak bersama, termasuk berkelahi (primitif 1 kerangka v2). Karena itu kenaikan kelompok tidak otomatis "sejalan" dengan konflik turun. Prediksinya perlu ditulis per proksi sebelum diuji: kelompok lintas warga (gotong royong, musyawarah) diprediksi naik, sedangkan kelompok yang bisa menjadi wadah mobilisasi (kelompok pemuda, olahraga) bisa turun di bawah M-E.
2. **Proksi terbaik menurut keterbandingan dan kedekatan ke teori:**
   - **(a)** jumlah jenis kelompok olahraga, 2014–2024: struktural, rumusan stabil, sejalan dengan Olken (2009);
   - **(b)** gotong royong membantu korban musibah dan jumlah musyawarah desa, 2018–2024: normatif dan tindakan kolektif, paling dekat ke M-D;
   - **(c)** keamanan dari inisiatif warga (R1304E), 2014–2024;
   - **(d)** lembaga adat, kelompok tani, pengelola air, dan pokmas, 2018–2024.
   PKK dan karang taruna sebaiknya tidak dipakai sendirian karena diwajibkan pemerintah.
3. **Indeks gabungan** (misalnya rata-rata z-skor (a)–(d), gaya Kling–Liebman–Katz) mengurangi masalah uji berganda. Tetapi isinya harus ditetapkan sebelum melihat hasil, dan hanya untuk gelombang yang semua butirnya ada (2018–2024). Akibatnya variasi pengidentifikasi tinggal tiga gelombang.
4. **Status**: modal sosial sebagai mediator tercantum di kerangka v2 hanya lewat musyawarah desa. Proksi lain di atas eksploratif dan wajib dicatat di log deviasi sebelum dijalankan.

## 7. Saringan: butir yang tersedia 2011–2024, atau minimal 2014–2024

Atas permintaan Billy ("yang memungkinkan 2011-2024 atau selemah-lemahnya 2014-2024"). Setiap butir dicek di layout, di kuesioner, dan untuk 2011 juga di nama kolom `podes11.dta`. Yang dibaca hanya nama kolom, tanpa isi data.

**Koreksi atas bagian 6.** Kelompok kegiatan olahraga (R903 K3, 10 jenis yang sama) dan koperasi per jenis (R1213a–d) ternyata ada di kuesioner dan data 2011. Keduanya tidak muncul di layout 2011 karena label layout itu tidak lengkap. Jadi keduanya tersedia untuk lima gelombang.

### 7.1 Lima gelombang (2011, 2014, 2018, 2021, 2024)

| Mekanisme | Butir | Kode 2011 → 2014 → 2018 → 2021 → 2024 | Catatan keterbandingan |
|---|---|---|---|
| Dekomposisi luaran | Perkelahian massal per jenis (antar kelompok, antar desa, dengan aparat keamanan, dengan aparat pemerintah, pelajar, antar suku) | r1301b1–b7 k2 → R1301B1–B7 K2 → = → = → = | Sama |
| Pembeda pelaporan dan kanal koordinasi (M-E) | Kejahatan, 9 jenis bersama (pencurian, pencurian dengan kekerasan, penipuan, penganiayaan, pembakaran, perkosaan, narkoba, perjudian, pembunuhan): ada/tidak + tren | r130301k…r130309k → R1303A01–A09 K3/K4 → = → = → r1303a1–a9 k3/k4 | Nama kolom 2011 terpotong. Trafficking (2011, 2018) dan korupsi (2018) dibuang supaya sebanding |
| Kehadiran negara / keamanan (M-C) | Kegiatan warga menjaga keamanan: membangun pos, membentuk regu, menambah linmas | r1308a–c → R1304A–C → = → = → = | Sama. Kode jawaban 2011 dan 2014+ perlu dicek (Ada = 1/3/5) |
| M-C | Jumlah anggota linmas/hansip | r1310 → R1305 → = → = → = | Nol palsu bila dijumlah tanpa `min_count` |
| M-C | Pos polisi di desa (ada/tidak) | r1309bk2 → R1306A → = → = → = | 2011 dalam blok sarana keamanan |
| Modal sosial struktural | **Kelompok kegiatan olahraga, 10 jenis (ada/tidak)** | r903ak3–jk3 → R903A–J K3 → R901A–J K3 → = → = | Sama 10 jenis. Bisa dijadikan "jumlah jenis kelompok", sejalan dengan Olken (2009) |
| Modal sosial struktural | Koperasi aktif: simpan pinjam, Kopinkra, lainnya | r1213b–d → R1212B–D → R1205A1–A3 → R1206A2–A4 → R1206A2–A4 | KUD tidak ditanyakan 2018, jadi dibuang. Kopinkra 2018 ditambah "usaha mikro" |
| Sarana berkumpul | Jumlah tempat ibadah (masjid, surau, gereja, pura, vihara, klenteng) | r803a–h → R803 → R803A–I → = → = | Bisa rusak langsung oleh gempa |
| Perpindahan (M-E) | Jumlah TKI laki-laki dan perempuan | r402a/b → R403B1/B2 → R402B1/B2 → = → = | 2014+ punya kode "tidak tahu" (jadikan kosong); 2024 per 1 Januari |
| Kesulitan ekonomi (M-A, pembeda) | Jumlah SKTM yang dikeluarkan desa (tahun kalender sebelumnya) | r712 → R711B → R711B → R711 → r710 | Sama |
| Koordinasi (M-E) | Sinyal telepon seluler (tidak ada / lemah / kuat) | r1007b → R1005B → ada → ada → ada | Kode 2011 dan 2014 terbalik terhadap 2018+ |
| Tahap pertama / pelaporan | Gempa dan korban jiwa yang dilaporkan desa | r601 b04 → R601D → = → = → = | 2011 ada/tidak; 2014+ per tahun |
| Moderator (bukan luaran) | Desa multietnis; agama yang dianut | r806, r801 → R804A1, R801 → = → = → = | Diambil dari 2011 |

### 7.2 Empat gelombang (2014–2024)

| Mekanisme | Butir | Kode 2014 → 2018 → 2021 → 2024 | Catatan |
|---|---|---|---|
| Modal sosial / tindakan kolektif | **Sistem keamanan dari inisiatif warga** | R1304E → = → = → = | Sama |
| Modal sosial normatif (M-D) | **Kebiasaan gotong royong untuk kepentingan umum (ada/tidak)** | R807A → R809A → R808A → R808A | 2014: "kebiasaan" saja, tanpa jendela waktu. 2018+: "kebiasaan dan keterlibatan selama setahun terakhir", 3 kategori; digabung jadi ada (1–2) / tidak (3). Rumusan berubah, jadi lemah |
| Sarana berkumpul | Ruang publik terbuka (ada/tidak) | R901 → R808 (1–2 = ada) → R807A → R807A | Definisi sama |
| Sarana berkumpul | Bangunan milik desa / balai desa | R1503B → R1404C → R1402E → r1403e | 2024 memasukkan lapangan olahraga ke definisi; hanya desa, bukan kelurahan |
| Sarana berkumpul | Taman bacaan masyarakat | R702F → R702F → R702C → R702C | Sama |
| Perpindahan (M-E) | Jumlah keluarga pengguna listrik PLN + non-PLN + bukan pengguna (proksi jumlah keluarga) | R501A1/A2/B → = → = → = | 2011 tidak punya "bukan pengguna" |
| Moderator | Desa multibahasa | R804B1 → = → = → = | – |

### 7.3 Tidak lolos saringan (hanya 2018–2024, atau ada celah)

| Butir | Gelombang | Masalah |
|---|---|---|
| Jumlah musyawarah desa | 2018–2024 | 2011 dan 2014 tidak ada (2014 hanya keberadaan BPD) |
| Gotong royong membantu korban musibah | 2018–2024 | Belum ditanyakan sebelum 2018 |
| Lembaga kemasyarakatan (PKK, karang taruna, lembaga adat, kelompok tani, pengelola air, pokmas) | 2018–2024 | 2011 kategorinya lain (r804, 7 jenis organisasi nirlaba); 2014 tidak ada di tingkat desa |
| Posyandu **aktif** | 2011, 2018, 2021, 2024 | 2014 hanya jumlah total tanpa aktivitas; 2018 tanpa yang tidak aktif. Jumlah total tidak sebanding |
| Kerja bakti / kegiatan gotong royong sejak Januari | 2011, 2014 | Diganti rumusan "kebiasaan dan keterlibatan" mulai 2018 |
| Jumlah pos polisi | 2018–2024 | 2011 dan 2014 hanya ada/tidak |

### 7.4 Ringkasan pilihan

- **Paling kuat (lima gelombang):**
  - kejahatan per jenis;
  - keamanan lingkungan (pos, regu, linmas);
  - **kelompok kegiatan olahraga** dan **koperasi**, sebagai proksi modal sosial struktural;
  - TKI;
  - SKTM.
- **Pelengkap (empat gelombang):**
  - **keamanan dari inisiatif warga** dan **kebiasaan gotong royong** (ada/tidak), sebagai proksi modal sosial normatif dan tindakan kolektif;
  - ruang publik.
- **Proksi kohesi yang paling dekat ke teori** (musyawarah desa dan gotong royong membantu korban musibah) hanya ada 2018–2024. Karena itu M-D di PODES hanya bisa diuji dengan butir yang lebih lemah. Ini keterbatasan yang perlu ditulis terbuka.

## 8. Hasil TWFE pertama (q25, D145, 30 Nov 2026; eksploratif)

Spesifikasi sama dengan q24: TWFE biasa, stok indeks 9/10/3 per SD, efek tetap F1/F3/F2, empat populasi, SE klaster kabupaten. Luaran = rata-rata anggota desa (×100 untuk biner). Hasil lengkap di `5. output/tables/q25/q25_hasil.csv` (1.044 sel); entri D145 hasil di log deviasi memuat angka pokoknya. Ringkasan yang dikunci sebelum hasil terlihat: indeks 9, F2.

- **Kokoh:** jumlah SKTM bertanda negatif di semua sel. Untuk indeks 9 F2, koefisiennya −0,10 sampai −0,20 dalam asinh, kira-kira −10% sampai −18% per SD stok. Arahnya berlawanan dengan prediksi kesulitan ekonomi (M-A). SKTM adalah keluaran administrasi desa, jadi penurunan ini bisa berarti layanan terganggu atau digantikan program bantuan, bukan berarti kesejahteraan naik.
- **Sejalan dengan M-E (koordinasi):** perkelahian antar desa negatif di semua 36 kombinasi indeks × FE × populasi, dan perkelahian pelajar negatif di KRB.
- **Melemahkan pembeda pelaporan:** pencurian di KRB juga turun (−1,73 poin persentase per SD, p 0,04). Penjelasan "semua laporan turun" belum bisa disingkirkan di KRB.
- **Lemah:**
  - keamanan lingkungan (regu, inisiatif warga) positif, tetapi p 0,06–0,12;
  - kebiasaan gotong royong berganti tanda menurut efek tetap.
- **Nol:** proksi modal sosial struktural (kelompok olahraga, koperasi, tempat ibadah, ruang publik).

Catatan (30 Nov, sesudah bagian 8 ditulis): Billy menegaskan bahwa indeks yang disepakati adalah 9 dan 10 (PGA dan MMI ShakeMap). Lampiran D laporan promotor karena itu memakai 24 sel (indeks 9 dan 10 × 3 efek tetap × 4 populasi), bukan 36. Indeks 3 tetap ada di `q25_hasil.csv` sebagai pembanding. Pola pokoknya tidak berubah:
- perkelahian antar desa negatif di 24/24 sel;
- kejahatan harta juga turun (13/24);
- regu keamanan naik (16/24);
- SKTM turun (24/24).

## 9. Baterai semua mekanisme (q37–q38, D154; 30 Nov 2026; eksploratif)

**Cakupan:** 117 butir dalam 14 keluarga, gabungan q33, q35, dan q37. Q37 menambah 64 butir baru:
- barang publik: pendidikan, kesehatan, air, sanitasi, energi, layanan;
- tata kelola;
- ekonomi lokal;
- informasi;
- respons bencana;
- lingkungan;
- tahap pertama dan plasebo.

Kode butir diverifikasi di kuesioner, layout, dan frekuensi data.

**Spesifikasi sel terkunci:**
- populasi PU ≥ 0,40 g, indeks 10, efek tetap provinsi × gelombang;
- basis asli tiap butir;
- koefisien per 1 SD stok bersama (basis 2011);
- q BH per keluarga.

Hasil lengkap ada di `5. output/tables/q38/q38_ringkas.csv`, angka pokok di D154 hasil.

**Lolos penyaringan dan bertahan di FE kabupaten × gelombang:**

| Butir | Efek per SD | Dengan FE kab × gelombang | Arah hubungan dengan perkelahian (deskriptif) | Tafsir |
|---|---|---|---|---|
| Gotong royong umum, mayoritas warga | −3,58 | −2,46 (p 0,065) | + (p 0,059) | Kapasitas aksi kolektif turun. Sejalan dengan penurunan perkelahian |
| Jalan bisa dilalui roda 4 sepanjang tahun | −1,91 | −1,59 (p 0,059) | ≈ 0 (p 0,70) | Isolasi fisik, tetapi tidak berhubungan dengan perkelahian di dalam satuan |
| Jalur evakuasi bencana | +6,66 | +4,41 (p 0,004) | − (p 0,057) | Perhatian negara/LSM sesudah gempa. Sejalan dengan penurunan |
| RPJMDes berlaku | +2,54 | +2,01 (p 0,020) | − (p 0,47) | Perencanaan desa naik; hubungan dengan perkelahian lemah |

**Hanya bergerak antarkabupaten** (hilang dengan FE kab × gelombang): 4G, penerangan jalan, pangsa keluarga PLN, gas memasak, pendidikan kepala desa, TV, telepon kabel.

**Tidak berarah:**
- barang publik kesehatan dan pendidikan;
- ekonomi lokal (kecuali KUK);
- keamanan dan aparat;
- sebagian besar butir modal sosial (lembaga, musyawarah, koperasi, kelompok olahraga).

**Peringatan:**
- **Plasebo kekeringan gagal** (+1,95, p 0,04). Desa yang terguncang melaporkan lebih banyak bencana secara umum, termasuk yang tidak terkait gempa.
- **Pelaporan kejahatan tidak turun menyeluruh.** Narkoba naik (+2,22, q 0,01), pencurian tidak berubah, pembunuhan turun.
- **Langkah dua hanya deskriptif.** Ini bukan analisis mediasi.
