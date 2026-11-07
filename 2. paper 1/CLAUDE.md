# Paper 1: Gempa Bumi dan Konflik Komunal Desa

Berkas ini adalah pedoman kerja Paper 1. Standar umum disertasi ada di `../CLAUDE.md`, `../.claude/rules/`, dan `../.claude/rules/publication-bar.md`. Sasaran bawaannya Tier B (jurnal top field). Kalau ada pertentangan, berkas ini yang berlaku untuk Paper 1.

## 0. Rujukan standar

| Rujukan | Mengatur | Lokasi |
|---|---|---|
| Nasrudin, *Philosophy and Introduction to Econometrics* (Ekonometrika I S3 FEB UI, Pertemuan 1) | Pertanyaan, estimand, identifikasi, dan desain berbasis penugasan | `../5. main literature/12 Disertasi, proposal, dan bahan kuliah/Nasrudin (2026) Philosophy and Introduction to Econometrics (…).pdf` |
| Bellemare (2022), *Doing Economics*, MIT Press | Struktur dan isi naskah, identifikasi, hasil, klaim, sasaran jurnal, replikasi | `../5. main literature/09 Penulisan dan praktik riset/Bellemare (2022) Doing Economics - …pdf` |
| Bellemare (2020), *How to Write Applied Papers in Economics* | Versi awal Bab 2 buku, dengan beberapa aturan yang hanya ada di sini | `../5. main literature/09 Penulisan dan praktik riset/Bellemare (2020) …pdf` |
| `publication-bar.md` | Hal yang tidak dibahas Bellemare: inferensi dengan sedikit guncangan, pra-tren, HonestDiD, hasil nol, magnitudo | `../.claude/rules/` |

Rujukan halaman Bellemare di bawah memakai nomor halaman PDF buku ("B hlm"), atau nomor halaman working paper ("WP hlm"). Rujukan Nasrudin memakai nomor slide.

## 1. Pertanyaan empiris

Paper ini menjawab satu pertanyaan sempit (B hlm 18, 50 cat. 2): apa yang terjadi pada konflik sesudah sebuah gempa kuat? Tujuannya kausal, yaitu perubahan konflik akibat guncangan dibandingkan keadaan tanpa guncangan itu (Nasrudin slide 12). Kebaruan boleh datang dari pertanyaan, dari strategi empiris, atau dari keduanya (B hlm 19). "Pertama di Indonesia" tidak dipakai sebagai kontribusi.

Keputusan G0 (7 Nov 2026, `quality_reports/keputusan_desain.md`):
- **Desain utama:** global berbasis grid, dengan luaran kekerasan terorganisasi (UCDP GED). Estimandnya rata-rata per gempa dengan bobot sama. Intensitas guncangan di dalam gempa dipakai sebagai dosis, dan limpahan ke sel tetangga ikut diuji.
- **Desain pendamping:** desa Indonesia (PODES), dengan luaran konflik komunal yang dilaporkan kepala desa.
- **Mekanisme:** diuji dengan Susenas yang punya ID desa.

Ketujuh unsur di bawah wajib ditetapkan di PAP sebelum luaran dipasangkan dengan paparan (Nasrudin slide 13). Estimand ditetapkan lebih dulu, baru estimator (slide 15).

| Unsur | Yang harus diputuskan dan dibela |
|---|---|
| Unit | Global: sel grid 0,5° × waktu. Indonesia: desa dengan garis keturunan administratif yang konsisten antargelombang, termasuk penanganan pemekaran dan penggabungan. |
| Populasi | Desa mana yang menjadi sasaran kesimpulan, dan mengapa |
| Luaran | Global: kejadian UCDP GED (definisi, presisi lokasi dan waktu). Indonesia: butir konflik PODES, dengan bunyi pertanyaan dan jendela ingatan dicek per gelombang. |
| Perlakuan | Ukuran guncangan dari ShakeMap: ambang atau dosis, waktu terhadap pencacahan, dan penanganan gempa berulang |
| Pembanding | Diturunkan dari aturan penugasan (bagian 3), bukan dari kebiasaan |
| Horizon | Gelombang PODES ke berapa sesudah gempa, dan berapa bulan sejak gempa |
| Estimand | Rata-rata per gempa dengan bobot sama, per waktu peristiwa dan per pita intensitas. Rata-rata per penduduk terpapar menjadi estimand sekunder. |

## 2. Alur kerja dan gerbang

Alurnya mengikuti Nasrudin slide 10: pertanyaan ekonomi → teori dan estimand → proses pembangkit data → asumsi identifikasi → estimasi dan inferensi → diagnostik dan ketahanan → interpretasi ekonomi → revisi. Alur ini boleh berulang, tetapi setiap revisi dicatat dan alasannya ditulis.

| Gerbang | Isi | Boleh melihat luaran? |
|---|---|---|
| G0 Pertanyaan | Tujuh unsur di bagian 1, kerangka konseptual, prediksi yang akan diuji | Tidak |
| G1 Data dan pengukuran | Kuesioner dan layout per gelombang, crosswalk desa, paparan per gempa, perlakuan data kosong | Hanya sebaran luaran tanpa paparan |
| G2 Desain | Rantai penugasan (bagian 3), keseimbangan, daya uji dan efek terkecil yang bisa dideteksi, jumlah guncangan efektif | Tidak |
| G3 PAP | PAP dibekukan Billy, lalu hash dicatat | Tidak |
| G4 Estimasi | Persis seperti PAP | Ya |
| G5 Diagnostik dan ketahanan | Yang ada di PAP. Analisis tambahan dicatat dulu di log deviasi. | Ya |
| G6 Interpretasi dan naskah | Klaim sesuai bagian 7 | Ya |

Bagian naskah yang tidak butuh data ditulis lebih dulu: sebagian besar intro, kerangka teori, dan kerangka empiris (B hlm 129).

## 3. Rantai desain berbasis penugasan

Rantai ini ditulis di `quality_reports/` sebelum PAP. Setiap mata rantai diisi untuk kasus gempa dan desa (Nasrudin slide 22, 34–35):

1. Aturan penugasan: siapa menerima guncangan, kapan, dan mengapa. Pisahkan bagian yang plausibel acak (misalnya waktu kejadian) dari yang tidak (misalnya lokasi, yang ditentukan geologi).
2. Variasi pengidentifikasi: bagian variasi mana yang dipakai, dan berapa banyak guncangan independen yang sebenarnya ada.
3. Asumsi: tren paralel, eksogenitas bersyarat, atau asumsi lain yang dibutuhkan. Bedakan asumsi yang bisa diuji dari yang tidak.
4. Pembanding: observasi mana yang membentuk kontrafaktual, dan mengapa mereka layak.
5. Estimand: efek untuk siapa, pada margin apa, dan pada horizon berapa.
6. Diagnostik: keseimbangan, pra-tren beserta daya ujinya, plasebo waktu dan tempat, manipulasi, dan kepekaan.

Selisih teramati sama dengan ATT ditambah bias seleksi (Nasrudin slide 20). Desain harus menjelaskan mengapa bias seleksi itu nol atau bisa dikoreksi. Parameter teridentifikasi kalau data teramati, ditambah asumsi yang dinyatakan, cukup untuk menentukannya secara unik (slide 21). Pertanyaan pertama selalu "variasi apa yang mengidentifikasi parameter", bukan "estimator apa" (slide 22).

## 4. Identifikasi dan ancaman

Bagian identifikasi naskah wajib memuat hal-hal berikut (B hlm 28–29):

1. Penjelasan intuitif mengapa hasilnya berpeluang kausal, dan mengapa desain ini lebih dekat ke klaim kausal daripada literatur terdekat. Kalau desainnya hanya "plausibly exogenous", jelaskan mengapa tetap yang terbaik.
2. Kausalitas terbalik, heterogenitas tak teramati, dan galat ukur, dibahas satu per satu: relevan atau tidak, cara menanganinya, dan arah bias yang tersisa. Contoh yang harus dipikirkan:
   - perubahan pelaporan konflik sesudah gempa;
   - wilayah rawan gempa yang berbeda tren;
   - MMI yang dimodelkan, bukan diukur.

   Perlakuan biner tidak mungkin punya galat ukur klasik, jadi jangan mengklaim atenuasi (WP hlm 16 cat. 8).
3. SUTVA: limpahan ke desa lain dan ke periode lain. Uji bila bisa (B hlm 29).
4. Kejujuran: akui masalah dan arah biasnya.

"Gempa adalah peristiwa alam" bukan argumen identifikasi. Eksogenitas teoretis tidak sama dengan Cov(D, ε | x) = 0 (B hlm 50 cat. 7). Variabel penjelas tidak di-lag dengan tujuan membuatnya eksogen (B hlm 173 cat. 11).

## 5. Estimasi dan inferensi

1. Setiap persamaan ditulis eksplisit dan bernomor (B hlm 25). Subskripnya dari level terkecil ke terbesar: desa, kecamatan, kabupaten, gelombang. Huruf Latin untuk variabel, huruf Yunani untuk koefisien, dan notasi estimand tidak dipakai ulang.
2. Estimator disebut namanya, misalnya LPM untuk luaran biner (B hlm 26). Hipotesis nol dinyatakan sebagai kesamaan.
3. Inferensi menyebut robust terhadap apa, klaster di level apa dan mengapa, serta bobot yang dipakai (B hlm 26–27). Inferensi dilakukan di level penugasan, yaitu gempa. Kalau guncangan efektifnya sedikit, pakai inferensi randomisasi atau wild cluster bootstrap. Jumlah klaster dan guncangan efektif dilaporkan (`publication-bar.md`).
4. Kredibilitas didahulukan dari presisi. Galat baku tidak memperbaiki confounding, pengukuran yang buruk, atau desain yang tidak sah (Nasrudin slide 24).
5. Uji pra-tren dilaporkan bersama daya ujinya (Roth 2022). Kepekaan terhadap pelanggaran tren dilaporkan dengan HonestDiD. Lolos uji pra-tren bukan validasi.
6. Semua kolom dalam satu tabel memakai sampel estimasi yang sama (B hlm 35).

## 6. Data dan pengukuran

1. Bagian data menjawab semua pertanyaan pembaca: sumber, waktu pencacahan per gelombang, pengumpul, populasi, ukuran sampel, atrisi (termasuk karena pemekaran), dan perlakuan data kosong (B hlm 20).
2. Perkenalkan semua variabel yang dipakai, dan hanya itu. Buat tabel deskripsi variabel yang memuat bunyi pertanyaan PODES per gelombang dan satuannya (B hlm 20–22). Periksa apakah definisi luaran membuka kausalitas terbalik (WP hlm 10).
3. Tabel keseimbangan, terguncang vs pembanding, memakai variabel pra-periode. Pada data observasional, tujuannya menunjukkan seberapa tidak seimbang datanya (B hlm 23). Tampilkan juga sebaran intensitas guncangan.
4. Statistik deskriptif dibahas dalam beberapa kalimat saja: hanya luaran, perlakuan, dan variabel identifikasi. Pakai present tense, level (bukan log), dan maksimal tiga desimal (B hlm 23–24).
5. Kosong bukan nol. Nol hanya untuk jawaban nol atau nol struktural, dan setiap pengisian nilai harus dibuktikan dari kuesioner.
6. Patahan formulir atau definisi antargelombang dicatat dan ditangani di desain, bukan ditemukan sesudah melihat hasil.
7. Tidak ada ID desa atau mikrodata mentah di keluaran yang dibagikan.

## 7. Hasil dan klaim

1. Urutan spesifikasi bergerak dari paling hemat ke paling lengkap. Kestabilan tanda dan besaran dilaporkan (B hlm 30).
2. Magnitudo dilaporkan dalam satuan luaran dan relatif terhadap rata-rata dasar, dengan selang kepercayaan 95%, tanpa bintang (`publication-bar.md`; B hlm 51 cat. 12).
3. Hasil nol dilaporkan sebagai estimasi beserta selangnya, ditambah rentang efek yang tersingkir. Hasil nol tidak ditulis sebagai "tidak ada efek". Bellemare tidak membahas hal ini, jadi ikuti `publication-bar.md`.
4. Setiap uji ketahanan menjawab satu ancaman tertentu (B hlm 30–32). Bentuknya bisa:
   - ukuran luaran dan perlakuan alternatif;
   - plasebo dengan perlakuan palsu;
   - falsifikasi dengan luaran palsu;
   - analisis tren untuk DiD;
   - bentuk fungsional yang fleksibel.
5. Heterogenitas hanya untuk subkelompok yang dilandasi teori dan tercantum di PAP. Heterogenitas tidak dipakai untuk menyelamatkan hasil nol (B hlm 32).
6. Mekanisme ditetapkan ex ante di kerangka teori (B hlm 50 cat. 9). Mekanisme diuji dengan mediasi kalau asumsinya masuk akal. Kalau tidak, hasilnya diberi label deskriptif, dan mekanisme yang tidak bisa diuji ditulis beserta alasannya (B hlm 33).
7. Keterbatasan punya subbagian sendiri di akhir hasil, mencakup validitas internal, validitas eksternal, dan proksi (B hlm 33–34).
8. Tidak ada klaim yang melampaui desain atau hasil (B hlm 29, 37). Peneliti adalah ilmuwan, bukan advokat (WP hlm 19 cat. 11). Implikasi kebijakan disertai hitungan kasar biaya-manfaat dan siapa yang diuntungkan atau dirugikan (B hlm 37).
9. Desain yang kredibel belum otomatis menjawab validitas eksternal, mekanisme, perbedaan antarkonteks, atau efek keseimbangan. Batas-batas ini ditulis terbuka (Nasrudin slide 37).

## 8. Naskah

Naskah ditulis dalam bahasa Inggris akademik. Ketentuannya:

1. Struktur: Title, Abstract, Introduction, (Background), Conceptual Framework, Data and Descriptive Statistics, Empirical Framework, Results and Discussion (dengan subbagian Limitations), Conclusion, References, Appendix (B hlm 17). Tidak ada bagian tinjauan pustaka terpisah (B hlm 44). Background hanya berisi konteks seismik dan kelembagaan yang perlu (B hlm 44).
2. Kerangka konseptual menghasilkan "x menyebabkan y melalui m", tidak lebih dan tidak kurang. Prediksi yang tidak diuji tidak dimasukkan. Kerangka verbal yang baik lebih baik daripada model formal yang buruk (B hlm 19).
3. Pendahuluan mengikuti rumus Head dengan panjang ala Evans (B hlm 39–42):
   - hook dari dunia nyata, 1–2 paragraf;
   - pertanyaan riset sebagai kalimat pertama paragrafnya;
   - pendekatan, 1 paragraf;
   - hasil dengan magnitudo, 3–4 paragraf;
   - nilai tambah terhadap 5–10 studi terdekat, diceritakan sebagai sejarah intelektual;
   - peta jalan.

   Intro mulai ditulis begitu ada hasil, ditulis ulang setiap sesi, dan tidak boleh menjanjikan lebih dari isi paper (bait-and-switch, B hlm 41).
4. Judul tanpa nama teknik, dengan pola "Earthquakes and Communal Conflict: Evidence from …" (B hlm 38). Abstrak dirakit dari kalimat pertama hook, pertanyaan, dan nilai tambah, dan harus bisa dipahami nonekonom (B hlm 43). Istilah kunci dipakai konsisten di seluruh naskah (B hlm 113).
5. Tabel:
   - judulnya menyebut estimator, hubungan, dan sampel;
   - catatannya mendaftar kontrol dan metode inferensi;
   - baris N dan efek tetap;
   - nama variabel dalam bahasa biasa.

   Ujinya: dari tabel saja, bisakah regresinya ditulis ulang? (B hlm 34–36)
6. Kesimpulan terdiri dari ringkasan dengan kalimat baru, keterbatasan, implikasi yang tidak melampaui hasil, dan riset lanjutan (B hlm 36–37).
7. Lampiran memuat semua pekerjaan. Tidak ada "omitted for brevity" atau "available from the authors", dan tidak ada keluaran mentah perangkat lunak. PAP dilampirkan bersama naskah (B hlm 88–89).
8. Tulis untuk ekonom bergelar PhD di luar bidang ini (B hlm 45). Kutip secara jujur, termasuk temuan yang berlawanan (B hlm 94). Teks tidak disalin dari tulisan Billy yang lain (B hlm 115). Jalankan `/ai-sweep` sebelum naskah dibaca orang lain.

## 9. Sasaran jurnal dan pengiriman

1. Kategori jurnal dipilih sebelum menulis: jurnal ekonomi bidang (JDE) atau interdisipliner (World Development) (B hlm 82). JDE hanya layak kalau metodenya jelas lebih baik daripada artikel JDE terbaru tentang topik ini (WP hlm 39). Desain second-best berarti sasaran diturunkan, kecuali validitas eksternalnya jauh lebih baik (B hlm 50 cat. 6). Peluangnya dinilai jujur menurut `publication-bar.md`.
2. Kutip artikel lima tahun terakhir dari jurnal sasaran dan substitusi dekatnya (B hlm 45).
3. Paper dikirim setelah dipresentasikan, dan setelah komentar yang tersisa hanya bisa diakui di naskah, tidak bisa diperbaiki lagi (B hlm 78–79).

## 10. Replikasi dan kode

1. Satu master (`1. dofiles/00_master.do`) mereproduksi setiap tabel dan gambar di naskah dan lampiran secara berurutan (B hlm 90). Standarnya AEA Data Editor (`../.claude/rules/replication-protocol.md`).
2. Data mentah hanya dibaca lewat `00. input/`, yang berisi symlink ke `../0. dataset`. Data mentah tidak pernah diubah.
3. Setiap angka di naskah bisa dilacak ke skrip dan log yang dijalankan bersih. Seed dicatat. Skrip Python dijalankan dengan `-I`.
4. Setiap analisis di luar PAP dicatat di log deviasi sebelum dijalankan, dan dilaporkan apa pun hasilnya.

## 11. Swa-audit sebelum tiap gerbang

Jawab ketujuh pertanyaan ini secara tertulis untuk paper sendiri (Nasrudin slide 32):

1. Apa pertanyaan ekonominya?
2. Apa estimandnya?
3. Bagaimana data dihasilkan dan sampel dibentuk?
4. Variasi apa yang mengidentifikasi parameter?
5. Asumsi apa yang tidak bisa diuji langsung?
6. Bukti diagnostik dan ketahanan mana yang paling relevan?
7. Seberapa jauh hasilnya bisa digeneralisasi?

Tambahkan uji wasit internal: dari judul, abstrak, intro, kesimpulan, dan tabel saja, apakah jelas hubungan apa yang dicari? (B hlm 151)

## 12. Struktur folder

| Folder | Isi |
|---|---|
| `00. input/` | Symlink ke `../0. dataset`, hanya baca |
| `1. dofiles/` | Kode (Stata, Python) dan `00_master.do` |
| `2. log/` | Log setiap run |
| `3. temp/` | Perantara. Dihapus begitu hasilnya jadi data bersih. |
| `4. cleandata/` | Data bersih |
| `5. output/tables`, `5. output/figures` | Keluaran |
| `6. paper/` | Naskah dan lampiran |
| `quality_reports/` | Rantai desain, PAP, log deviasi, log sesi (`session_logs/`), rencana (`plans/`) |
