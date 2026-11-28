# Pre-Analysis Plan v6 (DRAF, belum dibekukan): Gempa berulang dan konflik di PODES

Status: **DRAF, diperbarui 2026-11-23**, belum dibekukan. Disusun atas arahan Billy (22 Nov): indeks tetap menjadi kontribusi karena menangkap gempa yang berulang, jarak, dan kedalaman; luarannya PODES, bukan SNPK. Pembaruan 23 Nov (D91, keputusan Billy): indeks utama memakai kernel guncangan GMPE (PGA), indeks promotor menjadi pembanding terkunci; gempa masuk sejak 1 Januari 2000; panel utama B11 dengan B05 dan B08 sebagai panel pendamping terkunci; setiap angka diberi rujukan dan status (§13). Sesudah Billy menyetujui, berkas ini dibekukan dengan hash SHA-256 di `PAP_v6.sha256` sebelum kode estimasi ditulis. Hash kode dicatat di `PAP_v6_kode.sha256` sebelum kode dijalankan. PAP v2–v5 tidak diubah.

## 0. Yang sudah terlihat sebelum draf ini ditulis

Semua tercatat di `log_deviasi_v3.md`.

**Luaran PODES (perkelahian massal) dengan indeks total sudah terlihat berkali-kali.**
- D73, D77, D80–D83: indeks promotor total, B11. D83 (C × gelombang) −0,58 per SD (p RI 0,131).
- D88: dengan kontrol PODES 2000 (C00), −0,67 (p RI 0,122); tanpa 2021 −0,29 (p 0,50); keseimbangan per variabel gagal untuk k08 (p 0,001) dan log_pop 2005 (p 0,021).
- D88b: Oster.
- D49, D72–D77: varian dosis kumulatif, jarak, kedalaman, dan radius, semuanya pada indeks total.
- D92 (23 Nov, atas permintaan Billy untuk laporan promotor, eksploratif): TWFE luaran pada tiga stok total satu per satu, yaitu MMI ShakeMap, indeks promotor, dan **indeks usulan total §2** (h = 6, MMI ≥ V), panel B11, B08, B05. Indeks usulan total karena itu sudah dipasangkan dengan luaran sebelum pembekuan; hasilnya di `5. output/tables/p58_twfe.csv`. Pemecahan z_max/z_ulang tidak diestimasi di D92.
- D96 (23 Nov, atas permintaan Billy, eksploratif): TWFE luaran pada **indeks Allen total** (Σ 2^(−a/6)·max(0, MMI − 5), ambang V dan sel ambang VI; indeks dari D95), panel 2011–2024, 17.505 satuan, tanpa kontrol PODES. Indeks Allen total karena itu sudah dipasangkan dengan luaran sebelum pembekuan; hasilnya di `5. output/tables/p63_twfe_allen.csv`. Pemecahan z_max/z_ulang tidak diestimasi di D96.
- D99 (23 Nov, atas permintaan Billy, eksploratif): TWFE luaran pada **guncangan baru F, stok lama S, dan interaksi F×S** (pemecahan indeks Allen menurut waktu, konstruksi D98), termasuk pemecahan F 12 bulan, tanpa rangkaian April 2010, tanpa Sumatra, dan plasebo guncangan masa depan; panel 2011–2024, 17.505 satuan, tanpa kontrol PODES. Uji gempa berulang (β3) dan β1 karena itu **tidak lagi konfirmatori**; hasilnya di `5. output/tables/p68_*.csv`.

**Yang belum pernah diestimasi** adalah pemecahan indeks menjadi sumbangan rangkaian gempa terbesar dan sumbangan rangkaian lain (§2). Status PAP ini karena itu **konfirmatori terhadap pemecahan, bukan terhadap luaran**. Karena z = z_max + z_ulang dan hasil indeks total sudah terlihat, arah gabungan kedua koefisien sebagian bisa diduga; naskah wajib menyatakannya.

**SNPK.** Uji K0 PAP v5 (+0,49; himpunan RI −6,4% s.d. +11,8%) tetap hasil terdaftar dan tetap dilaporkan di naskah; PAP ini tidak memakai SNPK.

## 1. Pertanyaan

Dengan guncangan terbesar yang pernah mengenai sebuah desa dibuat sama, apakah tambahan gempa yang berulang mengubah peluang desa melaporkan perkelahian massal?

Hipotesis H1 (dua sisi): koefisien komponen berulang ≠ 0. Arah yang diduga penulis (Billy, 22 Nov): **negatif**, yaitu gempa berulang menurunkan konflik. Dasar teorinya dicari di literatur dan dicatat sebelum pembekuan (§13), bukan diturunkan dari hasil yang sudah terlihat. Uji tetap dua sisi dan arah positif dilaporkan sama menonjolnya, karena hasil PODES total (negatif) dan SNPK (positif) yang sudah terlihat berlawanan arah.

## 2. Ukuran paparan

**Syarat (keputusan Billy, 23 Nov).** Indeks hanya dibangun dari katalog gempa dan data geologi atau tapak yang tidak berubah waktu. Tidak ada unsur dari luaran, penduduk, bangunan, atau apa pun yang bisa dipengaruhi gempa. Indeks mengukur guncangan di titik satuan, bukan kerusakan.

**Indeks utama** (stok guncangan yang meluruh dan melompat lagi setiap ada guncangan baru):

z_it = Σ_q 2^(−a_iq / h) · PGA_iq · 1{MMI_iq ≥ V}, untuk gempa q dengan 1 Januari 2000 ≤ tanggal_q < awal pencacahan gelombang t.

- a_iq = umur gempa dalam tahun (kontinu, hari/365,25) pada awal pencacahan gelombang t. Setiap gempa ditempatkan terhadap tanggal pencacahan.
- PGA_iq = percepatan tanah puncak median (g) di titik satuan menurut Zhao et al. (2006); MMI_iq = intensitas dari PGA itu menurut Worden et al. (2012). Keduanya dari kernel yang sudah ada (`p17_kernel_tiga_v4.npz`; dibangun p12/p14/p17, tidak dihitung ulang).
- h = 6 tahun (waktu paruh), ambang V. Dasar dan statusnya di §13.
- Tanpa jendela maksimum. Literatur tidak memberi umur potong, sehingga hanya peluruhan yang menurunkan bobot gempa lama. Gempa tertua (Januari 2000) berbobot 0,06 pada gelombang 2024.
- Katalog: USGS ComCat M ≥ 5. Dalam kernel ada 8.774 gempa 1990–2024, 6.262 di antaranya sejak 2000, dalam 4.380 rangkaian Gardner–Knopoff.

**Cara jarak dan kedalaman masuk** (dibaca dari kode `p12_paparan_gmpe.py`):
1. Rezim tektonik tiap gempa (kerak, antarmuka subduksi, intraslab) ditentukan dari kedalaman hiposenter terhadap kedalaman lempeng Slab2 di episentrum, dengan aturan USGS STREC.
2. Jarak: gempa kerak memakai jarak ke bidang patahan yang diharapkan (tabel ps2ff, Thompson & Worden 2018, × jarak episentral); gempa antarmuka menambahkan kedalaman di bawah 20 km, √(R_rup² + max(0, kedalaman − 20)²); gempa intraslab memakai jarak hiposentral √(jarak episentral² + kedalaman²).
3. Zhao et al. (2006): ln PGA = a·M + b·r − ln(r + c·e^{dM}) + e·(kedalaman − 15)·1{kedalaman ≥ 15} + suku rezim + suku tapak. Kedalaman dipotong di 125 km. Kelas tapak dari Vs30 USGS di titik satuan.

Jadi jarak melemahkan PGA lewat b·r − ln(r + c·e^{dM}); kedalaman masuk lewat rezim, lewat jarak, dan lewat suku kedalaman; magnitudo masuk secara eksponensial (a·M), tidak linear. Pada pasangan satuan–gempa yang masuk indeks, korelasi Spearman PGA dengan jarak episentral di dalam kelompok magnitudo adalah −0,37 (M 5–6), −0,67 (M 6–7), dan −0,34 (M ≥ 7) (log p56).

**Pemecahan.** Untuk tiap rangkaian Gardner–Knopoff s, z_its = Σ_{q∈s} 2^(−a_iq/h) · PGA_iq · 1{MMI_iq ≥ V}. Maka:
- z_max_it = max_s z_its (sumbangan rangkaian terbesar);
- z_ulang_it = z_it − z_max_it (sumbangan semua rangkaian lain).

z_ulang = 0 berarti stok satuan itu pada gelombang t hanya berasal dari satu rangkaian.

**Rekentering.** μ_max dan μ_ulang adalah rata-rata masing-masing komponen atas 2.000 katalog tandingan yang sama (permutasi tanggal awal rangkaian di dalam zona Slab2, selisih waktu di dalam rangkaian dipertahankan, seed 20261210, draw() p41). Regresor: z̃_k = (z_k − μ_k) / SD(z_k), SD atas sampel estimasi panel yang bersangkutan.

**Pembanding terkunci (bukan indeks utama): indeks promotor.** Definisi D83/p54 tanpa perubahan: Σ_q e^{−θ a_iq} M_q / r_iq² · 1{jarak episentral ≤ 100 km}, r hiposentral, a dalam blok bulanan 30,4375 hari, θ = ln2/72, paling lama 180 blok, gempa sejak 1 Januari 2000. Dipecah dan direkenter dengan cara yang sama. Dilaporkan di samping indeks utama pada setiap tabel; tidak memberi label. Alasannya menjadi pembanding: faktor magnitudo linear dan radius 100 km tidak punya dasar literatur (§13), dan hasil luaran dengan indeks ini sudah terlihat (§0).

**Sifat indeks utama yang sudah dicek tanpa luaran** (D91, `p56_indeks_v6_g2.py`, 15.304 satuan):
- Uji mainan: satu satuan dengan dua rangkaian. Stok nol sebelum gempa pertama, turun dengan waktu paruh tepat 6 tahun, lalu melompat dari 0,105 ke 0,188 pada rangkaian kedua; z_ulang nol selama hanya ada satu rangkaian dan positif sesudah ada dua.
- Kernel tersimpan memang PGA untuk pasangan dengan MMI prediksi ≥ 5 (minimum 5,000); total PGA dengan bobot p17 sama dengan berkas p17 (selisih 8,9e-16).
- Korelasi dengan indeks ShakeMap USGS (bobot waktu sama pada max(0, MMI − 5)): Pearson 0,84–0,86 dan Spearman 0,86–0,87 pada ketiga panel. Indeks promotor terhadap ShakeMap: Pearson 0,57–0,64.
- Korelasi indeks utama dengan indeks promotor: Pearson 0,69 (B05), 0,73 (B08), 0,74 (B11); sesudah rekentering dan bersih dari efek tetap serta C00 × gelombang 0,66; 0,74; 0,75.

| Deskriptif (paparan saja) | B05 | B08 | B11 |
|---|---|---|---|
| Pangsa satuan-gelombang z > 0 | 66,5% | 68,2% | 69,8% |
| Pangsa satuan-gelombang z_ulang > 0 | 37,4% | 40,3% | 42,3% |
| Pangsa itu di antara z > 0 | 56,3% | 59,0% | 60,6% |
| Pangsa indeks yang berasal dari z_ulang | 36,5% | 39,6% | 42,1% |
| Korelasi z̃_max dan z̃_ulang | 0,48 | 0,43 | 0,34 |
| Korelasi yang sama, bersih dari efek tetap dan C00 × gelombang | 0,51 | 0,54 | 0,55 |
| Rangkaian efektif z²/Σ z_s², median (p90) | 1,55 (3,24) | 1,64 (3,46) | 1,71 (3,64) |
| Pangsa satuan dengan z_ulang naik sedikitnya sekali di dalam panel | 46,1% | 39,9% | 29,7% |
| Rangkaian yang menyumbang z_ulang | 315 | 315 | 315 |
| Rangkaian efektif pada variasi pengidentifikasi z_ulang | 10,8 | 9,7 | 8,3 |
| Rangkaian untuk 50% / 90% variasi itu | 4 / 22 | 4 / 15 | 3 / 12 |
| Pangsa variasi z_ulang dari rangkaian sebelum gelombang awal panel (hanya meluruh di dalam panel) | 48,6% | 72,3% | 93,5% |

Variasi pengidentifikasi adalah variasi dalam-satuan yang bersih dari efek gelombang dan C00 × gelombang; sumbangan rangkaian s adalah ⟨z_s, Mz⟩/⟨Mz, Mz⟩. Pada B11, lima rangkaian terbesar untuk z_ulang adalah Aceh M9,1 Desember 2004 (18,9%), Sumatera M7,4 Februari 2008 (16,5%), Nias M8,6 Maret 2005 (15,6%), Sumatera M7,8 April 2010 (11,5%), dan M7,2 Mei 2010 (9,2%). Semuanya terjadi sebelum pencacahan 2011. **Akibat untuk tafsir:** pada B11, β_ulang hampir seluruhnya diidentifikasi oleh meluruhnya stok gempa berulang 2002–2010 di Sumatera, bukan oleh gempa berulang baru di dalam panel. Naskah wajib menyatakannya, dan tafsir "gempa berulang yang baru" hanya boleh disandarkan pada B05 (separuh variasi dari rangkaian di dalam panel).

## 3. Luaran dan sampel

- **Luaran:** y_it = 100 bila kepala desa melaporkan perkelahian massal dalam 12 bulan sebelum pencacahan (sama dengan D83).
- **Panel utama: B11** (gelombang 2011, 2014, 2018, 2021, 2024). Alasan desain: pekerjaan lanjutan menautkan ID desa Susenas, yang tersedia sejak 2011.
- **Panel pendamping terkunci: B08** (2008–2024, 6 gelombang) dan **B05** (2005–2024, 7 gelombang). Spesifikasi, gerbang, dan kepekaan yang sama dijalankan dan dilaporkan penuh untuk keduanya. Label §6 hanya diberikan dari B11. Bila tanda β_ulang di B05 atau B08 berlawanan dengan B11, naskah menyatakannya di teks utama.
- **Sampel:** satuan panel seimbang, KRB kelas 4, dengan C00 dan 14 karakteristik lengkap (aturan p49): 15.304 satuan yang sama di ketiga panel. Rata-rata y: 3,25% (B11), 3,21% (B08), 3,02% (B05).
- **Gempa sejak 1 Januari 2000.** Alasan desain, bukan seismologi: data mulai dengan PODES 2000, yang kontrolnya (C00) diukur pada 1999, sebelum gempa mana pun yang masuk indeks. Katalog M ≥ 5 sudah lengkap sebelum 2000 (Mc ≤ 4,7 sejak 1995), jadi 2000 bukan titik putus mutu katalog. Akibatnya paparan terpotong di kiri: gelombang 2005 hanya melihat 5,25 tahun gempa, gelombang 2024 melihat 24,3 tahun. Pemotongan ini sama untuk semua satuan dan ikut berlaku di setiap katalog tandingan, sehingga masuk ke μ.
- **Kontrol C00 × gelombang** (kontrol baik, diukur 1999 sebelum indeks mulai): k00 (perkelahian massal PODES 2000), log rata-rata penduduk per desa 1999, pangsa desa perkotaan 1999. C00 pra-perlakuan untuk ketiga panel.
- **Karakteristik keseimbangan per panel (§5.2).** B11: 14 karakteristik. B08: 13 (k08 dibuang karena menjadi luaran gelombang awal panel). B05: 12 (k05 dan k08 dibuang karena luaran di dalam panel). Pada B05, karakteristik 2005 diukur sesudah gempa 2000–2005 yang masuk indeks; keseimbangan B05 karena itu dibaca sebagai deskripsi, bukan uji pra-perlakuan.

## 4. Spesifikasi utama

y_it = α_i + λ_t + β_max z̃_max,it + β_ulang z̃_ulang,it + C00_i′γ_t + ε_it

- **Koefisien yang diuji:** β_ulang. β_max dilaporkan, tetapi tidak diberi label.
- **Inferensi utama:** RI, 5.000 katalog tandingan (seed 20261212). Kedua komponen dihitung ulang di setiap tarikan, p dua sisi untuk β_ulang, dan himpunan 95% dengan inversi uji di bawah efek konstan (z̃_max dikeluarkan lewat FWL).
- **RI bersyarat:** 10% tarikan terdekat pada vektor ketimpangan (k00, lpop00), seperti p49.
- **SE klaster kabupaten** dilaporkan di samping.

## 5. Gerbang identifikasi (dihitung dan dicetak sebelum β dibaca)

1. **Plasebo:** komponen berulang dan komponen terbesar dari gempa pada selang sesudah pencacahan t sampai pencacahan berikutnya, masing-masing terekentering, ditambahkan ke model; gelombang 2024 dibuang. Lolos bila p RI plasebo komponen berulang ≥ 0,10.
2. **Keseimbangan:** kemiringan z̃_ulang (bersih dari C00 × gelombang) per satuan atas gelombang terhadap 14 karakteristik (10 karakteristik 2005, k05, k08, log_pop 2005, urban 2005). Lolos bila R² gabungan p RI ≥ 0,10. Korelasi per variabel dilaporkan.

## 6. Aturan baca (dikunci)

1. **"Gempa berulang menaikkan peluang perkelahian massal (kausal bersyarat)":** β_ulang > 0, p RI < 0,05, dan kedua gerbang lolos.
2. **"Gempa berulang menurunkan peluang perkelahian massal (kausal bersyarat)":** β_ulang < 0, p RI < 0,05, dan kedua gerbang lolos. Dilaporkan sama menonjolnya.
3. **Selain itu:** laporkan β_ulang, himpunan RI, dan rentang efek yang tersingkir dalam pp dan % rata-rata. Kalimat "tidak ada efek" tidak dipakai.
4. **Gerbang gagal:** hasil apa pun disebut "tidak bisa ditafsirkan sebagai efek gempa berulang", dan gerbang yang gagal disebut.

"Kausal bersyarat" berarti bersyarat pada C00 × gelombang dan pada asumsi bahwa tanggal awal rangkaian dapat dipertukarkan di dalam zona Slab2.

**Ketergantungan pada 2021.** Varian tanpa 2021 selalu dilaporkan. Kalimat "tidak bergantung pada masa COVID" hanya ditulis bila varian itu bertanda sama dan titiknya berada di dalam himpunan RI kolom utama. Bila tidak, naskah menyatakan bahwa hasilnya bergantung pada gelombang 2021.

## 7. Kepekaan yang dikunci (semua dilaporkan, tidak ada yang lain; tidak memberi label)

1. Provinsi × gelombang.
2. Tanpa gelombang 2021.
3. Himpunan D83 C × gelombang (k05, k08, log_pop, urban 2005), hanya B11, sampel 17.333.
4. Tanpa kontrol (sampel yang sama).
5. **Kisi waktu paruh dan ambang (terkunci):** h ∈ {1, 2, 3, 6, 9, 12} tahun × ambang {V, VI}, yaitu 11 sel selain sel utama (h = 6, V). Asal titik kisi: 1 tahun = horizon literatur konflik; 2 dan 12 = ujung rentang Gignoux & Menéndez (2016); 3 = jendela Cameron & Shah (2015); 9 = Gallagher (2014) dan ujung atas Atreya et al. (2013). Semua sel dilaporkan dalam satu tabel; tidak ada sel yang dipilih sesudah hasil terlihat. Korelasi z̃ sel kisi dengan sel utama (B11, bersih dari efek tetap dan C00 × gelombang): 0,77 (h = 1) sampai 0,995 (h = 9) pada ambang V, dan 0,72 sampai 0,94 pada ambang VI.
6. **Indeks promotor** (pembanding terkunci §2), dipecah dengan cara yang sama.
7. **Panel pendamping B08 dan B05** (§3), untuk kolom utama dan kepekaan 1, 2, 4, 5, 6.
8. Ukuran keberulangan alternatif: N_ulang = jumlah rangkaian selain yang terbesar yang punya sedikitnya satu pasangan dengan MMI prediksi ≥ V sebelum pencacahan, berbobot keterkinian (2^(−a/h) dari gempa terkini rangkaian), terekentering.

## 8. Uji sekunder: jarak dan kedalaman (validasi ukuran, bukan konflik)

Luaran: kepala desa melaporkan bencana gempa sejak pencacahan sebelumnya (eq_rep_any), gelombang B11. Paparan: komponen baru (gempa sejak pencacahan sebelumnya) dipecah menjadi gempa dangkal (kedalaman ≤ 70 km) dan dalam (> 70 km), masing-masing terekentering. Prediksi: koefisien dangkal > dalam. Dilaporkan dengan p RI selisih kedua koefisien. Hasil ini hanya dipakai untuk menyatakan apakah unsur kedalaman dalam indeks sesuai dengan guncangan yang dilaporkan; tidak dipakai untuk klaim konflik.

## 9. Gerbang sebelum pembekuan (G2, tanpa pasangan paparan teramati–luaran)

Dihitung 23 Nov 2026 (D91; `p56_indeks_v6_g2.py`, sha256 24a6f868…; log `2. log/p56_indeks_v6_g2.log`). Luaran hanya dipakai menurut aturan D87: residual luaran teramati (bersih dari efek tetap dan C00 × gelombang) diregresikan pada paparan TANDINGAN terekentering dari 5.000 katalog (seed 20261212). MDE = 2,8 × SD sebaran nol (daya 80%, uji dua sisi 5%). Tidak ada koefisien atau korelasi paparan teramati dengan luaran panel, dan regresi plasebo belum dihitung.

| MDE (pp; % rata-rata y) | B05 | B08 | B11 (utama) |
|---|---|---|---|
| Indeks utama, β_ulang | 0,81 pp; 26,7% | 0,92 pp; 28,7% | 1,13 pp; 34,7% |
| Indeks utama, β_max | 0,46 pp; 15,1% | 0,47 pp; 14,5% | 0,53 pp; 16,3% |
| Indeks utama, indeks total (satu regresor) | 0,62 pp; 20,5% | 0,67 pp; 20,9% | 0,80 pp; 24,5% |
| Pembanding promotor, β_ulang | 1,32 pp; 43,7% | 1,52 pp; 47,4% | 1,89 pp; 58,2% |
| Pembanding promotor, β_max | 0,58 pp; 19,1% | 0,68 pp; 21,1% | 0,87 pp; 26,7% |
| Pembanding promotor, indeks total | 0,78 pp; 25,9% | 0,93 pp; 29,0% | 1,22 pp; 37,5% |

Cek identitas mengikat lolos: baris pembanding promotor mereproduksi D90 dan D90b (`p54_g2*.csv`) dengan selisih relatif ≤ 1,2e-15.

**Keseimbangan (R² gabungan kemiringan paparan terekentering terhadap karakteristik pra-periode; p RI dari 5.000 katalog).**

| Indeks utama | B05 (12 var.) | B08 (13 var.) | B11 (14 var.) |
|---|---|---|---|
| z̃_ulang | R² 0,013; p 0,335 | R² 0,015; p 0,267 | R² 0,015; p 0,295 |
| z̃_max | R² 0,013; p 0,451 | R² 0,013; p 0,490 | R² 0,013; p 0,501 |
| z̃ total | R² 0,011; p 0,587 | R² 0,013; p 0,497 | R² 0,016; p 0,333 |

Uji gabungan tidak menolak di panel mana pun (pembanding promotor: p 0,28–0,89). Per variabel, pada B11 dengan indeks utama: z̃_ulang berkorelasi dengan log penduduk 2005 (0,056; p 0,032), crime_assault 2005 (0,029; p 0,069), dan puskesmas (−0,017; p 0,079); z̃ total dengan log penduduk (0,063; p 0,021), k08 (0,036; p 0,035), crime_assault (0,037; p 0,016), puskesmas (−0,021; p 0,047), dan perkotaan (0,022; p 0,056). Dengan 14 variabel dan tiga komponen, sebagian p kecil diharapkan muncul secara kebetulan, tetapi log penduduk muncul di semua panel dan di kedua indeks; itu dicatat sebagai ketimpangan yang nyata dan menjadi alasan RI bersyarat §4 memakai lpop00.

**Bacaan G2.** MDE β_ulang pada B11 dengan indeks utama 34,7% rata-rata, di bawah ambang 50% (aturan lama §9). Desain hanya bisa mendeteksi efek sebesar kira-kira sepertiga rata-rata per SD z̃_ulang; efek yang lebih kecil tidak akan terbedakan dari nol dan harus dilaporkan sebagai selang, bukan sebagai "tidak ada efek". Angka ini tidak dipakai untuk memilih indeks, waktu paruh, ambang, atau panel.

## 10. Kode dan keluaran

- `1. dofiles/p54_g2_berulang.py` (G2 indeks promotor, D90/D90b)
- `1. dofiles/p56_indeks_v6_g2.py` (indeks utama, sifat, keseimbangan, G2, D91); `4. cleandata/p56_indeks_v6.parquet`; `5. output/tables/p56_{deskripsi,rangkaian,keseimbangan,g2,cek}.csv`
- `1. dofiles/p55_pap6_estimasi.py` (estimasi; ditulis sesudah pembekuan)
- Replikasi koefisien dengan reghdfe (`p55_reghdfe.do`)
- `5. output/tables/p55_*.csv`, `quality_reports/hasil_pap_v6.md`

## 11. Deviasi

Setiap perubahan sesudah pembekuan dicatat di `log_deviasi_v3.md` sebelum dijalankan. Galat kode diperbaiki tanpa mengubah spesifikasi dan dicatat.

## 12. Keputusan Billy sebelum pembekuan

Sudah diputuskan (23 Nov): indeks eksogen dan mengisolasi guncangan; gempa sejak 1 Januari 2000; panel utama B11 dengan B05 dan B08 pendamping terkunci; indeks menangkap gempa berulang, jarak, dan kedalaman sebagai stok yang meluruh dan melompat; setiap angka punya rujukan atau ditandai.

Masih perlu diputuskan:
1. Arah yang diduga (negatif) tetap diuji dua sisi: setuju?
2. Kontrol utama C00 (kontrol baik): setuju?
3. Ambang kedalaman 70 km untuk uji sekunder §8: setuju? (Dengan kernel GMPE, kedalaman sudah masuk lewat rezim, jarak, dan suku kedalaman.)
4. **Waktu paruh 6 tahun.** Titik ini tidak punya sumber (BELUM TERVERIFIKASI, §13). Dipertahankan karena sudah menjadi nilai proyek sejak D51 dan berada di dalam rentang literatur 2–12 tahun; kisi 1–12 tahun dikunci. Setuju, atau Billy menetapkan titik lain dengan alasan tertulis sebelum pembekuan?
5. **Ambang V sebagai utama, VI sebagai kepekaan.** Keduanya konvensi skala intensitas. Setuju?
6. **Tanpa jendela maksimum** (pengganti 15 tahun/180 blok, yang tidak punya sumber). Setuju?
7. **Tafsir B11.** 93,5% variasi pengidentifikasi z_ulang di B11 berasal dari rangkaian sebelum 2011, sehingga β_ulang di B11 mengukur meluruhnya stok gempa berulang lama, bukan gempa berulang baru. Pilihannya: (a) B11 tetap utama dengan tafsir itu ditulis terbuka dan B05 dipakai untuk tafsir gempa berulang baru; atau (b) Billy mengubah peran panel sebelum pembekuan. Tidak ada luaran yang dilihat untuk butir ini.
8. Aturan baca §5.2 dan §6 untuk panel pendamping: label hanya dari B11 (usul §3). Setuju?

## 13. Dasar literatur setiap angka (wajib sebelum pembekuan)

Atas permintaan Billy (22 dan 23 Nov), setiap angka dalam indeks dan desain diberi rujukan dan status. Rincian kutipan dan halaman: `quality_reports/2026-11-22_rujukan_angka_indeks.md`. Arti status: **didukung** = teks sumber (abstrak, halaman, atau kode resmi) menyatakan angka atau bentuk itu; **konvensi** = kelaziman bidang yang punya sumber, tetapi bukan ambang fisik; **asumsi** = pilihan penulis yang berada di dalam rentang literatur; **BELUM TERVERIFIKASI** = tidak ada sumber untuk angka itu sendiri. Tidak ada angka yang dipilih dari hasil. Semua DOI di tabel dicek ke Crossref (api.crossref.org) pada 23 Nov 2026: 30 dari 30 terdaftar, dengan penulis, tahun, jurnal, volume, dan halaman yang cocok.

| No | Angka atau pilihan | Nilai | Rujukan (penulis, tahun, jurnal, DOI) | Status |
|---|---|---|---|---|
| 1 | Ambang magnitudo katalog | M ≥ 5 | Woessner & Wiemer 2005, BSSA 95(2), 10.1785/0120040007 (Mc katalog global 4,3–5,0; koreksi +0,2); hitungan sendiri Mc ≤ 4,7 sejak 1995 | Didukung (kelengkapan katalog); bukan ambang kerusakan |
| 2 | Persamaan guncangan | PGA median Zhao et al. | Zhao et al. 2006, BSSA 96(3), 898–913, 10.1785/0120050122; koefisien dari kode resmi OpenQuake (`zhao_2006.py`, tersimpan di `00. input/gmpe_sumber`) | Didukung (kode resmi). Model dikembangkan dari data Jepang; pemakaian untuk Indonesia adalah asumsi, divalidasi terhadap ShakeMap (korelasi 0,84–0,86) |
| 3 | Suku kedalaman dan batasnya | e·(h − 15) untuk h ≥ 15 km; h dipotong 125 km | Zhao et al. 2006 (sama); kode OpenQuake | Didukung (kode resmi); halaman artikel belum dibaca |
| 4 | Jarak tanpa geometri patahan | Tabel rasio ps2ff: WC94, mekanisme tak diketahui, rasio aspek 1,7, zona seismogenik 0–20 km | Thompson & Worden 2018, BSSA 108(1), 371–379, 10.1785/0120170174; Wells & Coppersmith 1994, BSSA 84(4), 974–1002, 10.1785/BSSA0840040974 | Didukung (tabel resmi ps2ff, commit tercatat); pilihan parameter tabel = bawaan ShakeMap, konvensi |
| 5 | Rezim tektonik | Antarmuka bila selisih kedalaman dari lempeng ≤ 20 km; intraslab bila lebih dalam dari lempeng − 10 km; tanpa model lempeng: kerak bila ≤ 40 km | Garcia et al. 2012, BSSA 102(1), 185–203, 10.1785/0120110124; berkas konfigurasi USGS STREC (`strec.ini`); Hayes et al. 2018, Science 362(6410), 58–61, 10.1126/science.aat4723 | Didukung untuk 20 km dan 10 km (konfigurasi resmi). Batas 40 km tanpa model lempeng: BELUM TERVERIFIKASI (aturan p12) |
| 6 | Kelas tapak | Vs30 USGS di titik satuan, lima kelas Zhao | Heath et al. 2020, Earthquake Spectra 36(3), 1570–1584, 10.1177/8755293020911137; Wald & Allen 2007, BSSA 97(5), 1379–1395, 10.1785/0120060267 | Didukung (sumber data); Vs30 mosaik global (sebagian dari kemiringan topografi) adalah proksi, 760 m/s untuk nilai kosong adalah asumsi |
| 7 | Konversi PGA ke MMI | MMI = −1,60 + 3,70·log10(PGA cm/s²) | Worden et al. 2012, BSSA 102(1), 204–221, 10.1785/0120110156; konstanta dari kode resmi ShakeMap (`wgrw12`) | Didukung (kode resmi); dikalibrasi di California |
| 8 | Ambang intensitas utama | MMI ≥ V (PGA ≥ 0,062 g) | Wald et al. 1999, Earthquake Spectra 15(3), 557–564, 10.1193/1.1586058: hubungan PGA–MMI berlaku untuk V ≤ MMI ≤ VIII (abstrak, dicek di Crossref) | Konvensi (batas bawah rentang kalibrasi); nilai proyek sejak D51 |
| 9 | Ambang intensitas kepekaan | MMI ≥ VI (PGA ≥ 0,116 g) | USGS 1989, *The Severity of an Earthquake*: VI = "Damage slight" | Konvensi (tingkat terendah yang disebut merusak) |
| 10 | Waktu paruh utama | h = 6 tahun | Tidak ada studi yang menaksir waktu paruh. Rentang horizon: Gignoux & Menéndez 2016, JDE 118, 26–44, 10.1016/j.jdeveco.2015.08.004 (pulih 2–5 tahun, untung 6–12 tahun); Gallagher 2014, AEJ Applied 6(3), 206–233, 10.1257/app.6.3.206 (9 tahun); Atreya et al. 2013, Land Economics 89(4), 577–596, 10.3368/le.89.4.577 (4–9 tahun); Bin & Landry 2013, JEEM 65(3), 361–376, 10.1016/j.jeem.2012.12.002 (5–6 tahun); Hanaoka et al. 2018, AEJ Applied 10(2), 298–330, 10.1257/app.20170048 (masih ada pada tahun ke-5) | **BELUM TERVERIFIKASI** sebagai titik; asumsi di dalam rentang 2–12 tahun. Horizon di literatur adalah waktu sampai efek hilang, bukan waktu paruh; bila dibaca sebagai waktu hilang, waktu paruh yang tersirat lebih pendek (tercakup kisi 1–3 tahun) |
| 11 | Kisi waktu paruh | 1, 2, 3, 6, 9, 12 tahun | 1: Kreutz 2012, International Interactions 38(4), 482–502, 10.1080/03050629.2012.697404 (jendela 12 bulan) dan Berrebi & Ostwald 2011, Public Choice 149, 383–403, 10.1007/s11127-011-9868-x (tahun berikutnya); 2 dan 12: Gignoux & Menéndez 2016; 3: Cameron & Shah 2015, JHR 50(2), 484–515, 10.3368/jhr.50.2.484; 9: Gallagher 2014, Atreya et al. 2013 | Asumsi: titik kisi diambil dari horizon yang dilaporkan literatur, lalu dipakai sebagai waktu paruh |
| 12 | Jendela maksimum | Tidak ada (indeks utama) | Tidak ditemukan sumber untuk umur potong (15 tahun hanya sedikit di atas horizon terpanjang 12 tahun, Gignoux & Menéndez 2016) | Pilihan desain: potongan tanpa sumber dibuang. Pembanding promotor tetap 180 blok (BELUM TERVERIFIKASI) |
| 13 | Awal katalog indeks | 1 Januari 2000 | Alasan desain: PODES 2000, C00 diukur 1999. Di Giacomo et al. 2018, ESSD 10(4), 1877–1899, 10.5194/essd-10-1877-2018 dan Woessner & Wiemer 2005 tidak menjadikan 2000 titik putus | Alasan desain (bukan seismologi); pemotongan kiri dinyatakan di §3 |
| 14 | Rangkaian gempa | Jendela Gardner–Knopoff: 10^(0,1238M+0,983) km; 10^(0,5409M−0,547) hari (M < 6,5), 10^(0,032M+2,7389) hari (M ≥ 6,5) | Gardner & Knopoff 1974, BSSA 64(5), 1363–1367, 10.1785/BSSA0640051363; rumus dari kode resmi OpenQuake (Pagani et al. 2014, SRL 85(3), 692–702, 10.1785/0220130087) | Didukung (kode resmi). Catatan: Luen & Stark 2012, GJI 189(1), 691–700, 10.1111/j.1365-246X.2012.05400.x menunjukkan katalog hasil jendela GK belum tentu Poisson |
| 15 | Strata permutasi | Zona Slab2; gempa di luar lempeng satu zona | Hayes et al. 2018 (geometri) | Geometri didukung; pemakaian sebagai strata permutasi adalah konstruksi penulis (asumsi) |
| 16 | Keterpertukaran tanggal awal rangkaian | Permutasi di dalam zona | Michael 2011, GRL 38(21), L21301, 10.1029/2011GL049443; Shearer & Stark 2012, PNAS 109(3), 717–721, 10.1073/pnas.1118525109 (M ≥ 7 global tak terbedakan dari Poisson) | Asumsi; dukungan literatur hanya untuk M ≥ 7 dan skala global |
| 17 | Rekentering | μ dari 2.000 katalog tandingan; RI 5.000 | Borusyak & Hull 2023, Econometrica 91(6), 2155–2185, 10.3982/ECTA19367 (metode) | Metode didukung; jumlah tarikan 2.000 dan 5.000 konvensi proyek (D83) |
| 18 | MDE | 2,8 × SD sebaran nol | 2,8 = 1,96 + 0,84 (uji dua sisi 5%, daya 80%) | Konvensi statistik (D87) |
| 19 | Pembanding promotor: bentuk M/r² | M linear, 1/r² | Bagian 1/r²: penyebaran geometris (rujukan_angka_indeks butir 3). Bagian M linear: tidak ditemukan | 1/r² didukung lewat turunan; M linear **BELUM TERVERIFIKASI** |
| 20 | Pembanding promotor: radius | 100 km episentral | Allen et al. 2012, J. Seismology 16(3), 409–433, 10.1007/s10950-012-9278-7 mendukung radius yang bergantung magnitudo, bukan 100 km | **BELUM TERVERIFIKASI** |
| 21 | Pembanding promotor: waktu paruh dan jendela | 72 bulan; 180 blok | Sama dengan butir 10 dan 12 | **BELUM TERVERIFIKASI** |
| 22 | Uji sekunder §8: batas kedalaman | 70 km | USGS, *Determining the Depth of an Earthquake* (dangkal 0–70 km) | Konvensi klasifikasi |
| 23 | Arah dugaan | Negatif, diuji dua sisi | Literatur terbelah (rujukan_angka_indeks butir 10) | Hipotesis; bukan konsensus |

Yang tidak bisa dibaca dari teks lengkap pada sesi ini dan hanya bersandar pada kode resmi atau abstrak: halaman artikel Zhao et al. (2006), Thompson & Worden (2018), Garcia et al. (2012), Heath et al. (2020), dan Worden et al. (2012). Sebelum naskah mengutip kalimat dari artikel-artikel itu, teksnya harus dibaca.
