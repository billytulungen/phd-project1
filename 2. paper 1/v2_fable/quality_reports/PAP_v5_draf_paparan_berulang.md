# DRAF Amandemen PAP (calon PAP v5): Paparan gempa berulang dan konflik komunal desa

Status: **DRAF, belum dibekukan.** Ditulis 17 November 2026 atas instruksi Billy ("ya lakukan") setelah diskusi menjadikan paparan kumulatif sebagai kontribusi. Dibekukan hanya oleh Billy; saat dibekukan, hash SHA-256 dicatat di `PAP_v5.sha256` sebelum kode baru ditulis, dan kode mencatat hashnya sendiri di `PAP_v5_kode.sha256`. PAP_v2, PAP_v3, PAP_v4, dan PAP_bulanan_v1 tidak diubah. A1/D22 tetap hasil utama untuk pertanyaan "satu guncangan kuat"; amandemen ini menambah pertanyaan kedua, tidak menggantikan yang pertama.

Bagian bertanda **[KEPUTUSAN BILLY]** harus diputuskan sebelum pembekuan.

## 0. Yang sudah terlihat sebelum draf ini ditulis

Draf ini ditulis sesudah banyak hasil eksploratif terlihat. Semuanya tercatat di `log_deviasi_v3.md` dan harus diungkapkan di naskah:

- D56–D60: TWFE kontinu dengan indeks promotor (episentral, lantai 10 km, umur kontinu): B11 −0,73 per SD, RI p 0,02; bobot negatif 56%; indeks turun pada 68% satuan-gelombang karena gempa lama memudar.
- D61: dosis gempa baru terasa (dCdH non-biner): ℓ=0 −0,23 (p 0,73), keseimbangan gagal (p 0,047). Tidak kausal.
- D62/D62a: tingkat paparan seimbang terhadap karakteristik 2005 (p 0,84), lintasan tidak seimbang (p < 0,001); kontrol X × gelombang B11 −0,57.
- D64–D67, D72–D73: radius 25–200 km, rumus harfiah, akumulasi tahunan dan bulanan, tiga definisi jarak. Indeks bulanan hiposentral B11 −0,85 per SD (RI p 0,052); episentral tanpa lantai ≈ 0; frekuensi gempa dalam radius ≤ 100 km membawa hubungan, Richter/d² ≈ 0 bila keduanya bersama.
- D76: rumus promotor + hiposentral + radius MMI V (Allen): B11 −0,40 (RI p 0,21).
- D77: rumus promotor + hiposentral + radius 100 km (dijalankan 17 Nov, hasil di log).
- D74: paparan berkedalaman: PGA prediksi Zhao B11 −0,54 (RI p 0,051; provinsi × gelombang −0,31, p 0,31; plasebo −0,20, p 0,19); MMI ShakeMap −0,84 (plasebo −0,27).
- D68–D69: desain MMI ≥ VI biner; audit status perlakuan; lonjakan k = −2 terutama dari kohort 2021 (Palu, Lombok, Ambon).

- D79 (tanpa luaran): Mc katalog ≤ 5,0 di semua periode (1990–94: 5,0; 1995–2024: 4,7), aturan kenaikan ambang tidak terpicu; F dan I dibangun (`4. cleandata/p39_FI_B11.parquet`), korelasi di dalam desa 0,17 (komponen baru 0,17).

Yang **belum** terlihat dan menjadi bagian konfirmatori amandemen ini:
1. Model gabungan frekuensi (jumlah rangkaian gempa dalam 100 km) dan intensitas (suku rumus promotor dalam 100 km), hanya dari katalog, dengan efek tetap provinsi × gelombang, dalam bentuk distributed lag komponen baru, beserta RI-nya.
2. Uji keseimbangan lintasan dan plasebo untuk ukuran-ukuran di §2 dalam bentuk yang ditetapkan di sini.
3. Luaran pemegang (holdout) di §6, bila datanya tersedia.

## 1. Pertanyaan dan estimand

Pertanyaan: apakah paparan gempa yang **berulang** memengaruhi laporan perkelahian massal desa secara berbeda dari satu guncangan kuat, dan apakah yang menentukan adalah **frekuensi** gempa di sekitar desa atau **intensitas** guncangannya?

Estimand utama (panel 2011–2024, KRB tinggi, satuan seimbang):
- θ_F(ℓ): perubahan peluang laporan (pp) pada gelombang ℓ = 0, 1, 2 sesudah tambahan satu rangkaian gempa dalam 100 km (berbobot umur) sejak pencacahan sebelumnya, dengan intensitas tetap.
- θ_I(ℓ): perubahan pada gelombang ℓ akibat tambahan satu SD suku Richter/r² dalam 100 km, dengan jumlah gempa tetap.
- Tafsiran: dengan efek tetap satuan, frekuensi yang diidentifikasi adalah penyimpangan frekuensi gempa terbaru dari rata-rata desa itu sendiri, bukan iklim bahaya jangka panjang (terserap efek tetap). Klaim tentang desa yang "terbiasa gempa" tidak didukung desain ini.
- Identifikasi berasal dari **waktu** gempa (bagian yang plausibel acak), bukan lokasinya: semua paparan dikurangi paparan yang diharapkan dari 2.000 sejarah tandingan (Borusyak dan Hull 2023, skema S3).

## 2. Ukuran paparan (dikunci)

Struktur rumus promotor dipertahankan: penjumlahan atas gempa, akumulasi bulanan, t' = blok 30,4375 hari mundur dari awal pencacahan, bobot e^{−θ(t−t')} dengan θ = ln2/72 (waktu paruh 6 tahun), jendela 180 bulan. Gempa: ComCat M ≥ 5 sejak 1990 (8.774 gempa).

Semua bahan dari katalog (keputusan Billy 17 Nov: tidak memakai MMI dalam bentuk apa pun, untuk menjaga eksogenitas): magnitudo M_k, episentrum, kedalaman h_k, dan waktu; letak desa tetap (titik representatif poligon HDX 2020). Jarak r_ik = √(e_ik² + h_k²) (hiposentral; e = jarak episentral). Batas jarak: e_ik ≤ R dengan **R = 100 km** ditetapkan ex ante dari literatur seismologi: jangkauan guncangan merusak (MMI VI) menurut Allen et al. (2012) ±25 km (M6), 44 km (M6,5), 76 km (M7), 132 km (M7,5); ShakeMap Indonesia r90 30/45/76/163 km (M6–6,5 s.d. M7,5–8); panjang patahan Wells & Coppersmith (1994) 13/49/97 km (M6/7/7,5); 99,64% gempa katalog M < 7,5. R = 100 km mencakup jangkauan guncangan merusak hampir semua gempa (juga dipakai Bentzen 2019); kepekaan R = 50 km (cukup untuk M < 6,5, 97% gempa) dan 150 km. Radius dipakai sebagai angka tetap; MMI tidak masuk ke indeks.

- **F_it (frekuensi)** = Σ_{t'} e^{−θ(t−t')} Σ_{s∈S_t'} 1{e_{i,s} ≤ R}: jumlah **rangkaian** gempa (gempa utama beserta susulannya menurut Gardner dan Knopoff 1974, jendela OpenQuake, sama dengan skema S3) yang episentrum gempa utamanya berada dalam R km, ditempatkan pada tanggal gempa utama. Satu rangkaian dihitung satu kali.
- **I_it (intensitas, suku rumus promotor)** = Σ_{t'} e^{−θ(t−t')} Σ_{k∈K_t'} (M_k / r_ik²) · 1{e_ik ≤ R}.
- **Kelengkapan katalog (diperiksa sebelum estimasi, tanpa luaran):** magnitudo kelengkapan Mc per periode lima tahun (kelengkungan maksimum dan stabilitas nilai b Gutenberg–Richter) untuk ComCat di wilayah Indonesia. Bila Mc > 5,0 pada periode mana pun dalam jendela, ambang magnitudo dinaikkan ke Mc terbesar untuk seluruh periode (satu angka), sebelum F dan I dihitung.
- Komponen baru F^baru, I^baru: hanya gempa sejak awal pencacahan sebelumnya. Komponen depan (plasebo): gempa sesudah awal pencacahan gelombang t sampai pencacahan berikutnya.

Ukuran pembanding (dilaporkan, bukan dasar klaim): P1 indeks promotor hiposentral tanpa radius (D73). Ukuran yang memakai MMI atau PGA (D74, D76) tidak dipakai, sesuai keputusan Billy 17 Nov untuk menjaga eksogenitas.

## 3. Spesifikasi utama

y_it = 100 × ada desa anggota yang melapor perkelahian massal (PODES), panel B11 (17.505 satuan), gelombang dengan semua lead dan lag (2011–2021 untuk distributed lag).

y_it = α_i + λ_{p(i)t} + Σ_{ℓ∈{−1,0,1,2}} [ θ_F(ℓ) F̃^baru_{i,t−ℓ} + θ_I(ℓ) Ĩ^baru_{i,t−ℓ} ] + ε_it

- F̃, Ĩ = komponen baru dikurangi harapannya (rekentering BH, S3, 2.000 tarikan), lalu dibagi SD masing-masing pada panel; ℓ = −1 adalah komponen depan (plasebo).
- Efek tetap satuan dan **provinsi × gelombang** (utama; ditetapkan karena gempa dan respons bantuan bervariasi per provinsi). Versi satuan + gelombang dilaporkan di samping.
- Inferensi utama: RI dengan 2.000 sejarah tandingan S3 (benih ditetapkan saat pembekuan); p dua sisi untuk tiap koefisien, uji gabungan (θ_F(0), θ_F(1), θ_F(2)) dan (θ_I(0), θ_I(1), θ_I(2)) dengan statistik Wald yang distandarkan oleh sebaran tarikan. Galat baku klaster kabupaten dilaporkan di samping.

## 4. Hipotesis dan aturan baca (ditetapkan sebelum hasil)

- **Gerbang 1 (plasebo):** uji gabungan RI untuk θ_F(−1) dan θ_I(−1) harus p ≥ 0,10.
- **Gerbang 2 (keseimbangan lintasan):** regresi perubahan F̃^baru dan Ĩ^baru pada 13 karakteristik 2005 dan laporan konflik 2005/2008 (dengan efek tetap provinsi × gelombang); uji gabungan RI harus p ≥ 0,10.
- **H1 (frekuensi):** θ_F(0) ≠ 0. Klaim kausal hanya bila gerbang 1 dan 2 lolos dan RI p < 0,05.
- **H2 (frekuensi lawan intensitas):** θ_F(0) dan θ_I(0) dibandingkan; klaim "frekuensi, bukan intensitas" hanya bila H1 lolos, θ_I(0) tidak berbeda dari nol, dan selisih θ_F(0) − θ_I(0) berbeda dari nol pada RI p < 0,05.
- Bila gerbang gagal: hasil dilaporkan sebagai asosiasi, tanpa bahasa kausal. Bila H1 gagal: dilaporkan sebagai nol berbatas (interval dan efek yang tersingkir).
- **Daya uji:** sebelum estimasi, dari sebaran 2.000 tarikan dihitung efek terkecil yang terdeteksi (80%, α 5%) untuk θ_F(0), θ_I(0), dan selisihnya; dilaporkan bersama hasil. Bila MDE selisih melebihi 50% rata-rata dasar, H2 dinyatakan tidak dapat diuji dengan presisi yang berguna, apa pun estimasinya.
- Tidak ada pencarian spesifikasi: ambang, waktu paruh, jendela, sampel, dan efek tetap tidak diubah sesudah pembekuan. Kepekaan di §5 tidak dapat menyelamatkan hasil utama.

## 5. Kepekaan (dikunci, semua dilaporkan)

1. Waktu paruh 3 dan 10 tahun; jendela 10 tahun.
2. Radius 50 km.
3. Ukuran pembanding P1.
4. Panel B08 dan B05.
5. Efek tetap satuan + gelombang.
6. Tanpa kohort gempa Palu/Lombok/Ambon 2018–2019 (buang satuan dengan F^baru > 0 dari gempa tersebut) karena D68a menunjukkan tingkat konflik pra-gempa yang jauh lebih tinggi.
7. Estimator tahan heterogenitas untuk gempa baru pertama dalam 100 km (dCdH non-biner, sel provinsi), sebagai pembanding bentuk TWFE.

## 6. Luaran pemegang (holdout), konfirmatori

**[KEPUTUSAN BILLY]** Luaran dari sumber lain yang belum pernah dipasangkan dengan paparan kumulatif, dianalisis terpisah per sumber (SNPK dan ACLED tidak digabung). Status data (dicek 17 Nov): (a) SNPK sudah dipasangkan ke satuan dan gelombang PODES untuk uji pelaporan PAP v4 §5 (`d35_snpk_pelaporan_v4.py`), tetapi cakupan SNPK berhenti sebelum gelombang 2018, sehingga dalam panel 2011–2024 hanya gelombang 2011 dan 2014 yang terisi; (b) ACLED Indonesia (mulai 2015) baru tersedia per episode (`g5_07_acled_indonesia.py`), panel satuan × gelombang 2018–2024 belum dibangun. Usul: bangun panel ACLED satuan × gelombang (kerusuhan dan kekerasan terhadap warga sipil, jendela 12 bulan sebelum pencacahan) sebelum pembekuan, tanpa melihat hubungannya dengan paparan; bila tidak layak, bagian ini dihapus.

## 6b. Hasil cek pesaing (17 Nov, contribution-scout; semua baris BELUM TERVERIFIKASI teks lengkapnya)

Ukuran saja bukan kontribusi (Bai dan Li 2021, WD; Shui et al. 2025, IZA DP 17925; Gignoux dan Menéndez 2016, JDE). Pertanyaan frekuensi lawan intensitas terbuka sebagian: Buonanno et al. (2023, EJPE) untuk modal sipil Italia menemukan magnitudo yang penting, frekuensi cekung; belum ada studi untuk kekerasan dengan variasi di dalam desa. Sasaran realistis sekarang Tier C (World Development); JDE bila H2 teruji dengan daya cukup. Laporan: `2026-11-17_contribution_scout_paparan_kumulatif.md`.

## 7. Atribusi dan penulisan

Ukuran paparan berangkat dari usulan promotor (rumus "ide exposure"). Kontribusi ditulis sebagai jawaban atas pertanyaan guncangan berulang (frekuensi lawan intensitas), bukan sebagai ukuran baru. **[KEPUTUSAN BILLY]** Cara atribusi kepada promotor di naskah.

## 8. Kode dan keluaran yang direncanakan

- `p36_paparan_berulang.py`: F, I, komponen baru/depan, harapan S3, RI, gerbang 1–2, H1–H2, kepekaan 1–6.
- `p36_dcdh.do`: kepekaan 7.
- Keluaran: `5. output/tables/p36_*.csv`, gambar distributed lag F dan I, log `2. log/p36_*.log`.
