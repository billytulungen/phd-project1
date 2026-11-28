# Tahap A2: lineage desa Cassidy, Merdikawati & Velayudhan (2026) sebagai crosswalk Paper 1

Dibuat 13 November 2026. Analisis eksploratif, dicatat di `log_deviasi_v2.md` (baris 13 Nov 04:13) sebelum ada angka yang dihitung. Skrip `v2_fable/1. dofiles/a02_cassidy2026.py` (SHA-256 `61f682f4…d014a`), log `v2_fable/2. log/a02_cassidy2026.log` (basis mutakhir) dan `a02_cassidy2026_basis_tahapA.log` (basis Tahap A), tabel `v2_fable/5. output/tables/A2_*.csv`, berkas audit berkode di `v2_fable/4. cleandata/A2_*.parquet` (tidak dibagikan). Perhitungan buta luaran: yang dibaca hanya kode desa, gelombang, nama, dan ada-tidaknya rekaman PODES. Berkas d3 SILASTIK 2008 (bagian 12–14) tidak pernah dibuka. τ tidak dihitung ulang.

## Keputusan

Menurut aturan pemilihan Tahap A yang diterapkan apa adanya pada sembilan crosswalk, **CAS26 menggantikan CW2 sebagai crosswalk beratrisi terendah yang lolos pagar mutu**. Pada basis rekaman mutakhir, atrisi kumulatif CAS26 0,31% (214 dari 69.957 desa basis) melawan CW2 0,45% (317). Selisih 0,15 poin persen berada di luar pita seri 0,10 poin persen, jadi pemecah seri tidak diperlukan; kalaupun diperlukan, pangsa tergabung CAS26 (0,25%) jauh di bawah CW2 (2,92%). Pada basis Tahap A yang asli urutannya sama: CAS26 0,35% (246 dari 69.955), CW2 0,50% (347).

**CW2+CAS tidak diadopsi.** Ia menurunkan atrisi CW2 sebesar 0,25 poin persen (ke 0,20%, 143 desa), melewati ambang 0,2 poin persen, tetapi memperburuk satu metrik pagar: pangsa tergabung naik dari 2,94% ke 3,01% pada proksi uji nama (dan dengan itu melewati batas 3,0%). Aturan pra-registrasi mensyaratkan tidak ada metrik pagar yang memburuk, jadi ia gugur.

Sesuai catatan di log deviasi, CAS26 tidak menggantikan CW2 di estimand utama v2 (PAP beku). Ia ditulis sebagai crosswalk usulan untuk versi berikutnya di `v2_fable/4. cleandata/CROSSWALK_USULAN_v3.txt` (berkas `A2_crosswalk_cas26.parquet`, SHA-256 `c3e97bab…b668b`). `CROSSWALK_TERPILIH.txt` tidak disentuh.

## Perubahan definisi rekaman (instruksi Billy, 13 November)

Tabel utama evaluasi ini memakai himpunan "punya rekaman PODES" yang diselaraskan dengan berkas PODES terbaru. Dua gelombang berubah, lima lainnya tetap dari `podes_desa_gelombang.parquet`.

PODES 2005 dibaca dari `podes05_gab.dta`: 69.957 rekaman. Basis Tahap A berisi 69.955, dan selisih dua rekaman itu sudah dirunut. Dua kode di berkas sumber cacat karena nomor desa digabung tanpa nol di depan (panjang 8 dan 9 digit); menurut master wilayah SILASTIK keduanya adalah Prai Kalala dan Winu Muru di Kecamatan Paberiwai, Sumba Timur. Prai Kalala sudah masuk basis Tahap A dengan kode yang benar. Winu Muru, bila kodenya ditambah nol, bertabrakan dengan Kananggar, desa lain di kecamatan yang sama yang punya rekaman sendiri; Tahap A membuang keduanya. Di sini keduanya dimasukkan: Kananggar dengan kodenya sendiri, Winu Muru dengan kode yang dipakai PODES 2008 dan berkas PODES 2005 milik Cassidy untuk desa bernama sama. Pasangan `duplikat05` (18 desa berisi identik) tidak berperan dalam selisih ini; semuanya sudah ada di basis Tahap A dan tetap dihitung sebagai rekaman. Basis yang dipakai sebagai utama adalah 69.957 karena itulah populasi rekaman 2005 yang sebenarnya; kolom pembanding pada 69.955 desa lama juga dilaporkan.

PODES 2008 adalah `podes08.dta` (75.378) ditambah 32 desa Puncak Jaya dari pesanan SILASTIK 52400. Berkas d1 dan d2 masing-masing memuat 39 baris yang sama, 7 di antaranya sudah ada di `podes08.dta`, sehingga tambahan bersihnya 32, semuanya di kabupaten 9411. Jumlahnya 75.410, sama dengan jumlah rekaman 2008 Cassidy dan identik dengan daftar `podes_keys` 2008. Untuk uji crosswalk yang dihitung hanya keberadaan rekaman.

Akibat langsung perubahan ini: 32 desa Papua yang di Tahap A terhitung atrisi 2008 kini teramati, dan dua desa Sumba Timur masuk basis tetapi tidak punya baris 2005 di CW2, IND03, dan B12 (P14, C13, A3, S1 memuat satu dari dua; Cassidy memuat keduanya), sehingga terhitung atrisi "tanpa satuan" di crosswalk itu. Untuk CW2 hasil bersihnya 347 − 32 + 2 = 317.

## Kecocokan kode

Kode `id_podesYYYY` Cassidy dicocokkan ke kode PODES kita sebelum apa pun dihitung (`A2_cocok_kode.csv`). Semua kode sepuluh digit. Untuk 2011, 2014, 2018, 2021, dan 2024 kedua himpunan identik (78.609, 82.190, 83.931, 84.096, 84.276 rekaman). Untuk 2008, jumlahnya sama (75.410) tetapi empat rekaman berbeda kode kecamatan: berkas Cassidy menulis 9428032, berkas kita 9426031, dengan nomor desa yang sama. Keempatnya dipetakan ke kode kita supaya beda format tidak terbaca sebagai atrisi; sesudah itu himpunan 2008 identik. Pemetaan ini bertumpu pada nomor desa, karena nama keempat desa itu kosong di berkas kunci 2008 kita. Dampaknya hanya pada A_2008 empat desa basis yang garis keturunannya memang berakhir pada 2008.

Untuk 2005, Cassidy memuat 70.612 rekaman: 69.956 dari 69.957 rekaman kita, ditambah 656 rekaman PODES 2005 Nias yang tidak kita miliki (442 berkode kabupaten 1201, 214 berkode 1214). Rekaman Nias itu tidak masuk basis dan tidak dinilai. Mereka tetap ada di partisi sebagai penghubung baris, dan tidak mengubah apa pun: partisi yang dibangun hanya dari rekaman yang kita miliki punya jumlah satuan dan semua metrik atrisi yang sama. Satu desa basis kita tidak ada di Cassidy: satu dari dua desa bernama sama di sebuah kecamatan di Jeneponto. Ia terhitung "tanpa satuan" untuk CAS26.

## Dari lineage pecah-ke-depan ke partisi berjangkar 2005

Berkas `podes_lineage_2005_2025` berisi 85.931 baris, satu per garis keturunan; desa hasil pemekaran mendapat baris sendiri yang mengulang rekaman induknya sebelum pemekaran. Baris yang memegang rekaman yang sama (gelombang dan `id_podes` sama) disatukan dengan komponen terhubung, sehingga satu satuan CAS26 adalah induk beserta semua pecahannya, konsep yang sama dengan satuan CW2. Hasilnya 71.106 satuan, 69.470 di antaranya memuat desa basis.

CAS26 jauh lebih halus daripada CW2. Rata-rata satuan memuat 1,007 desa basis (CW2 1,027), 98,91% desa basis sendirian di satuannya (CW2 95,64%), dan satuan terbesar memuat 10 desa basis (CW2 67). Hanya 274 satuan CAS26 memuat dua desa basis atau lebih, mencakup 760 desa; di CW2 ada 1.213 satuan seperti itu dengan 3.053 desa. Atrisi CAS26 yang lebih rendah jadi tidak dibeli dengan penggabungan.

Dari membaca `4_merge_podes.do` dan `crosswalks/manual_podes/`: tautan Cassidy berasal dari rantai crosswalk resmi BPS (1998–2013, 2010–2015, 2013–2018, 2014–2021, 2021–2024) yang dicocokkan ke tiap gelombang lewat kode dan nama, ditambah ratusan koreksi yang ditulis langsung di do-file, crosswalk manual penulis per pasangan gelombang (1.048 tautan unik 2005→2008, 895 untuk 2008→2011, 381 untuk 2011→2014, 264 untuk 2014→2018, 3 untuk 2021→2024), dan `reclink2` untuk sisa PODES 2005 dan 2008. Pencocokan kabur itu mensyaratkan kode yang sama persis dan skor nama minimal 0,97, jadi ia hanya menoleransi salah eja nama pada kode yang sama, bukan menautkan lintas kode. Do-file tidak dijalankan. `cross_1998_2024.csv` tidak dipakai karena lineage sudah memuat semua yang diperlukan.

## Hasil

Tabel utama, basis mutakhir (69.957 desa basis; angka dalam persen desa basis). Kedelapan crosswalk Tahap A dinilai ulang pada basis ini. Pagar mutu enam crosswalk pertama dan IND03 sama dengan Tahap A, karena uji nama tidak bergantung pada definisi rekaman; untuk CAS26 dan CW2+CAS dihitung dengan proksi `podes_keys` pada kerangka uji yang identik (46.492 desa uji).

| Crosswalk | Uji nama lolos / terpisah / tergabung | Lolos pagar | A_2008 | A_2011 | A_2014 | A_2018 | A_2021 | A_2024 | **1 − R** | Desa atrisi | Basis tanpa satuan | Desa basis per satuan | Basis sendirian | C_2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CW2 | 98,89 / 0,47 / 2,92 | ya | 0,32 | 0,31 | 0,26 | 0,27 | 0,31 | 0,34 | **0,45** | 317 | 2 | 1,027 | 95,64 | 96,92 |
| IND03 | 99,37 / 0,47 / 7,19 (proksi) | tidak | 0,31 | 0,30 | 0,26 | 0,27 | 0,31 | 0,34 | 0,43 | 303 | 2 | 1,057 | 90,85 | 97,04 |
| B12 | 98,17 / 0,47 / 1,84 | ya | 1,39 | 1,38 | 1,33 | 1,33 | 1,37 | 1,49 | 1,60 | 1.120 | 918 | 1,021 | 96,63 | 95,34 |
| P14 | 95,97 / 3,55 / 0,33 | tidak | 1,54 | 1,69 | 1,72 | 1,74 | 1,78 | 2,01 | 2,01 | 1.405 | 1 | 1,006 | 98,99 | 94,36 |
| C13 | 94,64 / 1,78 / 1,77 | tidak | 2,94 | 2,90 | 2,86 | 2,86 | 2,89 | 2,91 | 3,05 | 2.131 | 1.321 | 1,019 | 96,69 | 93,06 |
| A3 | 95,05 / 0,23 / 0,04 | tidak | 3,34 | 3,41 | 3,62 | 3,66 | 3,67 | 3,69 | 3,69 | 2.579 | 1.322 | 1,006 | 99,07 | 89,28 |
| S1 | 89,00 / 6,86 / 0,00 | tidak | 7,48 | 7,79 | 7,72 | 8,55 | 8,44 | 8,49 | 9,82 | 6.869 | 1.983 | 1,000 | 100,00 | 87,00 |
| CAS (repro lama, 2005–2014) | tidak dapat dinilai | tidak dapat dinilai | 1,95 | 1,95 | 1,91 | — | — | — | tidak terhitung | — | 1.044 | 1,005 | 99,22 | — |
| **CAS26** | 99,68 / 0,32 / 0,25 (proksi) | ya | 0,22 | 0,22 | 0,20 | 0,20 | 0,20 | 0,20 | **0,31** | 214 | 1 | 1,007 | 98,91 | 97,73 |
| CW2+CAS | 99,53 / 0,42 / 3,01 (proksi) | tidak (tergabung) | 0,13 | 0,12 | 0,08 | 0,08 | 0,08 | 0,09 | 0,20 | 143 | 0 | 1,028 | 95,50 | 97,07 |

Untuk kesinambungan, basis Tahap A yang asli (69.955 desa; skrip salinan mereproduksi semua angka Tahap A kedelapan crosswalk persis, dan proksi uji nama CW2 persis):

| Crosswalk | A_2008 | A_2011 | A_2014 | A_2018 | A_2021 | A_2024 | 1 − R | Desa atrisi |
|---|---|---|---|---|---|---|---|---|
| CW2 | 0,36 | 0,31 | 0,26 | 0,27 | 0,31 | 0,34 | 0,50 | 347 |
| CAS26 | 0,27 | 0,22 | 0,20 | 0,20 | 0,20 | 0,20 | 0,35 | 246 |
| CW2+CAS | 0,17 | 0,12 | 0,08 | 0,08 | 0,08 | 0,09 | 0,25 | 175 |

Retensi tertimbang satuan pada basis mutakhir: CW2 99,54%, CAS26 99,69%, CW2+CAS 99,79%. Cakupan balik CAS26 lebih tinggi di semua gelombang (98,16% pada 2008, 97,70% pada 2014, 97,73% pada 2024) dibanding CW2 (97,82%, 96,61%, 96,92%).

Soal pagar. Angka pagar CW2 berasal dari uji arsip (98,89 / 0,47 / 2,92), sedangkan CAS26 dari proksi, dan Tahap A menunjukkan proksi longgar 0,40–0,47 poin persen pada pangsa lolos. Kesimpulan tidak bergantung pada itu: pada proksi yang sama CW2 mencetak 99,36 / 0,47 / 2,94 dan CAS26 99,68 / 0,32 / 0,25, lebih baik di ketiga metrik. Kerangka proksi memuat 677 desa Nias tanpa data, dan sebagian besar punya satuan di CAS26 lewat rekaman Nias Cassidy; bila rekaman yang tidak kita miliki itu dibuang dari peta kode, CAS26 masih lolos (98,86 / 0,32 / 0,25). Memasukkan CAS26 ke pengelompokan provinsi uji nama tidak mengubah satu angka pun. Varian 2005→2014: CW2 99,49 / 0,42 / 3,14; CAS26 99,74 / 0,26 / 0,39.

Sisa atrisi CAS26 (214 desa pada basis mutakhir): Papua 77, Sumatera Utara 19, Nusa Tenggara Timur 16, Sumatera Selatan 12, Jawa Barat 10, Sulawesi Selatan 10, Sulawesi Tenggara 9. Menurut pola, 110 hilang permanen sejak 2008, 54 hilang pada satu gelombang saja, 21 di beberapa gelombang, 16 sejak 2014. Hanya 111 dari 214 juga teratrisi di CW2; 103 sisanya dipertahankan CW2 (Nusa Tenggara Timur 16, Sumatera Selatan 9, Sumatera Utara 8, Papua 7), hampir semuanya kasus satuan CW2 memuat rekaman yang tidak dimuat satuan CAS26.

## Berapa dari 347 kehilangan CW2 yang dipulihkan CAS26

Dihitung pada basis Tahap A agar merujuk ke 347 desa yang sama (`A2_pemulihan_347_basis_tahapA.csv`). "Diamati CAS26" berarti satuan CAS26 desa itu punya rekaman di semua gelombang yang hilang di CW2. "Lolos aturan" berarti ada rekaman penerus di CAS26 dengan kemiripan nama ≥ 0,6 di kabupaten garis keturunan yang sama. "Pulih" berarti desa itu teramati di keenam gelombang sesudah isian.

| Sebab di CW2 | Atrisi CW2 | Diamati CAS26 di semua gelombang hilang | Lolos aturan nama + kabupaten | Pulih di CW2+CAS |
|---|---|---|---|---|
| Papua, rekaman 2008 hanya di SILASTIK | 32 | 0 | 0 | 0 |
| Papua lainnya | 134 | 64 | 53 | 48 |
| Mamasa (7323 → 7603) | 24 | 23 | 23 | 23 |
| Sulawesi Selatan lainnya | 14 | 9 | 6 | 6 |
| Muara Enim | 22 | 22 | 22 | 22 |
| Sumatera Selatan lainnya | 11 | 8 | 8 | 8 |
| Buru | 23 | 22 | 22 | 22 |
| Sumatera Utara | 25 | 14 | 16 | 12 |
| Provinsi lain | 62 | 42 | 32 | 31 |
| **Jumlah** | **347** | **204** | **182** | **172** |

Ke-32 desa SILASTIK tidak bisa dipulihkan crosswalk mana pun pada definisi Tahap A karena rekaman 2008-nya memang tidak dihitung; pada basis mutakhir mereka teramati di CW2 maupun CAS26, dan dari 317 atrisi CW2 yang tersisa CAS26 mengamati 206 dan aturan memulihkan 174. Tiga gugus tautan terlewat yang dicatat Tahap A (Mamasa, Muara Enim, Buru) hampir seluruhnya tertutup: 67 dari 69 desa. Papua tetap sumber utama sisa atrisi di kedua crosswalk.

Kandidat isian seluruhnya lolos syarat kabupaten segaris; yang menyaring adalah nama (874 dari 1.325 pasangan desa-gelombang-rekaman lolos pada basis Tahap A). Dari isian yang diterima, 419 menempelkan rekaman yang di CW2 tidak punya satuan, 128 menggabungkan satuan CW2 yatim (tanpa desa basis), dan 327 menggabungkan dengan satuan CW2 lain yang sudah memuat desa basis. Golongan terakhir inilah yang menaikkan pangsa tergabung dan menggugurkan CW2+CAS.

## Kesesuaian CW2 dan CAS26

Di antara 69.954 desa basis yang diberi satuan oleh keduanya, 96,52% (67.523) punya rekan sesatuan desa basis yang sama persis di kedua partisi, dan 94,72% (66.263) punya keanggotaan penuh yang sama persis, yaitu himpunan rekaman tujuh gelombang yang identik (`A2_kesesuaian_cw2_cas26.csv`).

Ketidaksesuaian menurut jenis, dalam jumlah desa basis. Pada 2.379 desa satuan CW2 lebih kasar: satuan CAS26-nya himpunan bagian murni dari satuan CW2. Pada 47 desa sebaliknya, CAS26 lebih kasar. Pada 5 desa kedua satuan bersilang. Di antara 67.523 desa yang rekan basisnya sama, 974 berbeda karena satuan CAS26 memuat rekaman gelombang kemudian yang tidak dimuat CW2 (penerus atau pecahan yang terlewat CW2), 188 karena satuan CW2 memuat rekaman tambahan, dan 98 karena masing-masing memuat rekaman yang tidak dimuat yang lain. Dalam hitungan satuan: 974 dari 1.213 satuan CW2 yang memuat dua desa basis atau lebih (2.384 desa) dipecah CAS26 menjadi beberapa satuan, sedangkan hanya 22 dari 274 satuan CAS26 seperti itu (52 desa) dipecah CW2.

Pada uji nama, 46.141 dari 46.492 desa uji lolos di keduanya. CAS26 meloloskan 132 desa yang di CW2 terpisah dan 59 yang kembarannya tanpa satuan di CW2; sebaliknya 53 desa yang lolos di CW2 terpisah di CAS26, dan 87 terpisah di keduanya.

## Perbaikan CW2 yang ditunjukkan crosswalk Cassidy

Semua hitungan dari run basis mutakhir kecuali disebut lain. Ini daftar temuan, bukan perubahan yang sudah dilakukan; CW2 tidak diubah.

1. Tautan penerus yang terlewat pada penomoran ulang. Mamasa 2008 (23 desa), Buru 2008 dan 2018 (22), Muara Enim 2021 (22), Sumatera Selatan lain (8), Sumatera Utara (12), Sulawesi Selatan lain (6), Papua (48), provinsi lain (33): 174 desa basis pulih dengan aturan nama ≥ 0,6 di kabupaten segaris.
2. Dua desa basis tanpa baris 2005 di CW2 (Kananggar dan Winu Muru, Sumba Timur), akibat kode sumber yang cacat. CW2 punya satuan untuk Kananggar sejak 2008 tetapi tanpa anggota 2005; Winu Muru tanpa satuan di semua gelombang.
3. Tautan manual penulis yang dihormati CAS26 tetapi tidak oleh CW2: 481 dari 2.389 tautan yang kedua kodenya ada di PODES kita (`A2_tautan_manual_vs_cw2.csv`, `A2_tautan_manual_terlewat_cw2.csv`). Rinciannya: pada 310 tautan penerusnya tidak punya satuan CW2 (168 di antaranya 2014→2018, kebanyakan pemekaran dengan nama baru; 80 pada 2005→2008); pada 90 sisi awalnya sendiri tanpa satuan CW2; pada 29 penerus menjadi satuan yatim tanpa desa basis; pada 52 penerus dipasang CW2 ke satuan berbasis lain (30 di antaranya bernama mirip ≥ 0,6 dengan sisi awal, 28 terjadi pada 2005→2008). Golongan 52 itu yang paling perlu diperiksa karena menyangkut salah induk, bukan sekadar tautan kosong.
4. Rekaman gelombang kemudian yang yatim di CW2 tetapi masuk garis basis di CAS26: 361 (2008), 783 (2011), 1.022 (2014), 749 (2018), 734 (2021), 814 (2024). Dari 814 rekaman 2024, 647 tidak punya satuan CW2 sama sekali dan 175 berinduk pada desa yang teratrisi di CW2. Sebaliknya 108–132 rekaman per gelombang berbasis di CW2 tetapi yatim di CAS26.
5. Penggabungan berlebih. Satuan CW2 terbesar memuat 67 desa basis; yang terbesar di CAS26 memuat 10. Dari 1.213 satuan CW2 berisi dua desa basis atau lebih, 974 dipecah CAS26.
6. Empat rekaman 2008 berkode kecamatan berbeda antara berkas kita dan berkas Cassidy (9426031 melawan 9428032), tanpa nama di berkas kunci kita dan berstatus `keluar_papua05` di CW2. Perlu dicek ke MFD 2008 mana yang benar.

Arah sebaliknya juga ada dan dicatat supaya tidak timpang: 60 tautan manual tidak dihormati CAS26 sendiri (11 di antaranya disatukan CW2), dan 103 desa basis dipertahankan CW2 tetapi hilang di CAS26. Aturan pra-registrasi hanya mengatur isian ke arah CW2; isian ke arah CAS26 dari tautan CW2 tidak diuji di sini.

## Hal yang tampak janggal atau perlu diketahui

Angka README Cassidy (99,8% rekaman 2005 tertaut, 109 tidak tertaut) memakai definisi lain: tertaut ke sedikitnya satu gelombang lain. Pada definisi kita, teramati di keenam gelombang berikutnya, 214 desa basis hilang di CAS26. Keduanya tidak bertentangan.

CW2+CAS punya atrisi terendah dari semuanya (0,20%) dan gugur hanya karena pangsa tergabung naik 0,064 poin persen, kira-kira 30 desa uji. Itu penerapan aturan yang lurus, tetapi tipis; aturan tidak dilonggarkan.

Pagar CW2 dan CAS26 berasal dari sumber berbeda (arsip dan proksi). Perbandingan pada proksi yang sama sudah dilaporkan di atas dan memberi urutan yang sama.

Dua desa basis baru terhitung atrisi di CW2 semata karena tidak punya baris 2005. Tanpa keduanya atrisi CW2 pada 69.955 desa lama adalah 0,450% (315 desa); CAS26 pada populasi yang sama 0,306%. Urutan tidak berubah.

Kesimpulan ini hanya tentang atrisi dan mutu tautan. Apakah τ berubah dengan CAS26 belum dihitung dan tidak boleh diduga dari tabel ini.

## Teks untuk lampiran data naskah

Comparison with Cassidy et al. (2026). After our crosswalk was built and the pre-analysis plan frozen, Cassidy, Merdikawati, and Velayudhan (2026) released an independent village lineage for PODES 2005–2025, constructed from the official BPS village crosswalks, the authors' manual corrections, and exact-code name matching. We convert their split-forward lineage into the unit we use, a 2005 village together with all of its later offshoots, by joining lineage rows that share a PODES record, and score it on the attrition definitions fixed for our own crosswalk. Village codes in the two sources coincide for every wave from 2011 onward and differ in four records in 2008; their file also contains 656 PODES 2005 records for Nias that ours lacks, which we exclude. Of the 69,957 villages with a PODES 2005 record in our data, 99.69 percent belong to a Cassidy et al. lineage observed in all six later waves, against 99.55 percent under our crosswalk; attrition in any single wave is 0.20–0.22 percent against 0.26–0.34 percent. Their lineages are also finer: 98.9 percent of base villages are alone in their lineage (95.6 percent in ours) and the largest lineage holds 10 base villages (67 in ours). On a name-matching test of 46,492 villages their lineage keeps 99.7 percent together, splits 0.3 percent, and lumps 0.2 percent; ours keeps 99.4 percent, splits 0.5 percent, and lumps 2.9 percent. The two partitions assign 96.5 percent of base villages to the same set of base villages and 94.7 percent to an identical set of records across the seven waves. Most disagreements are cases in which our lineage is coarser, or in which theirs attaches successor villages that ours leaves unlinked, notably after the renumbering of villages in Mamasa (2008), Buru (2008 and 2018), and Muara Enim (2021). The comparison was run without reference to any outcome variable.

Sitasi: Cassidy, Traviss, Nurina Merdikawati, and Tejaswi Velayudhan. 2026. "Decentralization and Development: Evidence from Indonesia's Village Law." Working paper. Data dan kode: *PODES Merge*, https://github.com/travisscassidy/podes-merge, DOI 10.5281/zenodo.24172713 (rilis 12 November 2026; kode MIT, crosswalk penulis dan `output/` CC BY 4.0). Tautan pra-2005 tidak dipakai di sini; bila dipakai, kutip juga Cassidy, Traviss. 2025. "Revenue Persistence and Public Service Delivery." *Economic Journal* 135 (670): 2017–2053.

Catatan untuk teks Inggris di atas: angka CW2 99,55 persen dan rentang 0,26–0,34 persen adalah angka basis mutakhir; naskah beku masih memakai 99,50 persen pada 69.955 desa. Bila paragraf ini dipakai, bagian data naskah harus memakai basis yang sama.

## Diverifikasi dan diasumsikan

Diverifikasi dari run: semua angka di atas berasal dari dua log a02 dan tabel CSV-nya; skrip salinan mereproduksi `A_atrisi_crosswalk.csv` untuk kedelapan crosswalk dan proksi uji nama CW2 secara persis (assert di kode); berkas zip Cassidy cocok dengan hash di manifesnya (`c1f6cade…2eb7`); CSV 208 MB dan 111 MB dibuka hanya di folder scratch dan sudah dihapus, yang tersimpan hanya `A2_cassidy2026_lineage_kode.parquet` (kode saja). Diasumsikan: pemetaan empat kode 2008 lewat nomor desa; kode Winu Muru diambil dari PODES 2008 dan berkas Cassidy; arti sumber tautan Cassidy dari pembacaan do-file, bukan dari menjalankannya; dan definisi "kabupaten garis keturunan yang sama" untuk aturan isian, yaitu kabupaten gelombang t yang menerima sedikitnya 1% rekaman tertaut desa basis kabupaten 2005 itu menurut CW2 atau CAS26, sejajar dengan ambang pengelompokan provinsi uji nama. Rincian operasional itu saya tetapkan sebelum melihat hasil isian, tetapi tidak tertulis di baris pra-registrasi; pada praktiknya syarat itu tidak mengikat (semua kandidat lolos).
