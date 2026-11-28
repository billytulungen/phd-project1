# Tahap C1: sampel PAP v2 pada CW2, kode estimasi, dan daya uji dari pasangan plasebo

Dibuat 11 November 2026. Skrip `v2_fable/1. dofiles/c00_konfig.py`, `c01b_mmi_alt_titik.py`, `c01_sampel.py`, `c02_estimasi.py`, `c03_honestdid.do`, `c04_boottest.do`; log di `v2_fable/2. log/`; tabel di `v2_fable/5. output/tables/`. Semua angka di bawah berasal dari run bersih 11 Nov 2026 (c01b 72 s, c01 10 s, c02 mode plasebo 244 s, c03 dan c04 < 1 menit). Sasaran tier yang dinilai: Tier B (bawaan `publication-bar.md`); penilaian jujur di `B_rantai_desain.md` bagian 12 tidak berubah oleh tahap ini.

Pernyataan: tidak ada estimand yang dihitung pada pasangan pra/sesudah aktual. Luaran konflik hanya dibaca di pasangan plasebo (seed pseudo-aktual 1, seed RI 20261111). Mode `--mode aktual` diuji dan menolak (keluar dengan kode 2, pesan `REFUSED`) karena `PAP_v2.md` dan `PAP_v2.sha256` belum ada. Pengaman di kode: `Pasangan` menolak pasangan aktual untuk episode mana pun tanpa PAP beku, dan di mode plasebo lead yang akan mereproduksi kontras aktual diasersi tidak ada.

## 1. Tabel episode pada CW2 (aturan PAP §4, eksposur dan jadwal saja)

Jumlah satuan sesudah aturan 5 (DKI) dan 6 (pencemaran 36 bulan) pada pasangan aktual; C = IV–V di provinsi yang memuat satuan T episode. h_e = bulan dari gempa utama ke awal jendela ingatan gelombang sesudah; K = jumlah gelombang pra yang tersedia (lead).

| ep | Episode | Gempa utama | Pra→sesudah | h_e | T | C | C jauh | VI | VII | VIII+ | K | COVID | Tahap 1 teramati | Utama |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | Yogyakarta 2006 | 26 Mei 2006 | 2005→2008 | 10,9 | 28 | 1.966 | 2 | 295 | 28 | 0 | 0 | — | ya | ya |
| 84 | Sumatera Barat 2009 | 30 Sep 2009 | 2008→2011 | 6,0 | 436 | 20 | 2.991 | 444 | 350 | 86 | 1 | — | ya | ya |
| 121 | Pidie Jaya 2016 | 6 Des 2016 | 2014→2018 | 4,8 | 536 | 2.489 | 0 | 564 | 410 | 126 | 3 | — | ya | ya |
| 128 | Lombok 2018 | 5 Agu 2018 | 2018→2021 | 21,9 | 85 | 198 | 715 | 282 | 82 | 3 | 4 | sesudah | tidak | ya |
| 129 | Palu 2018 | 28 Sep 2018 | 2018→2021 | 20,1 | 215 | 453 | 900 | 159 | 172 | 43 | 4 | sesudah | tidak | ya |
| 148 | Cianjur 2022 | 21 Nov 2022 | 2021→2024 | 5,3 | 67 | 683 | 0 | 82 | 51 | 16 | 5 | pra | tidak | ya |
| 149 | Maluku 2023 | 9 Jan 2023 | 2021→2024 | 3,7 | 21 | 268 | 0 | 92 | 21 | 0 | 5 | pra | ya | ya |
| 150 | Sumatera Utara 2023 | 24 Apr 2023 | 2021→2024 | 0,3 | 7 | 1.877 | 17 | 47 | 7 | 0 | 5 | pra | ya | tidak (T < 10) |
| 78 | Sulawesi Utara 2008 | 16 Nov 2008 | 2008→2011 | 16,5 | 2 | 262 | 542 | 171 | 2 | 0 | 1 | — | ya | perluasan VI |
| 94 | Jawa Tengah 2011 | 24 Apr 2011 | 2011→2014 | 23,3 | 4 | 903 | 1 | 27 | 4 | 0 | 2 | — | ya | perluasan VI |
| 114 | Maluku Utara 2015 | 27 Jul 2015 | 2014→2018 | 21,2 | 1 | 605 | 169 | 26 | 1 | 0 | 3 | — | ya | perluasan VI |

Tuban 2024 dibuang aturan 3 (jendela sesudah memuat 11 bulan pra-gempa). Tabel lengkap, termasuk jumlah R (< IV), ≥ VII,5, provinsi T, fase, dan bendera v1, ada di `5. output/tables/C1_tabel_episode.csv`.

Perubahan yang dihasilkan aturan, bukan pilihan: himpunan utama menjadi 7 episode, bukan 8. Sumatera Utara 2023 kehilangan 11 dari 18 satuan T karena episode 145 (13 Maret 2022, MMI satuan maksimum 6,4) jatuh di jendela pencemaran pasangan 2021→2024 [Jun 2017, Mei 2024]; sisanya 7 < 10. Tabel Tahap B dihitung sebelum pencemaran dan sebelum pembatasan provinsi, jadi angkanya 18. Episode ini tetap ada di himpunan v1 (spesifikasi §5.4 memakai aturan v1) dan di sampel perluasan VI (54 satuan MMI ≥ 6). Guncangan efektif dengan bobot satuan 1/Σ s_e² = 3,59 (Pidie Jaya 39%, Sumatera Barat 31% satuan T).

Hal lain dari tabel yang perlu diketahui sebelum pembekuan:

- Sumatera Barat 2009 lolos aturan 4 dengan 20 satuan C provinsi sama (37 mentah; 17 tercemar episode Solok 6 Maret 2007). Hampir seluruh jejak IV–V-nya (2.991 satuan) ada di Sumut, Riau, Jambi, Bengkulu. Kontras Sumbar bersandar pada 20 satuan pembanding.
- C jauh ≥ 10 hanya di Sumatera Barat, Lombok, Palu, sehingga M-C bersandar pada 3 episode.
- Lead −4 tersedia untuk Pidie Jaya, Lombok, Palu, Cianjur, Maluku (5 episode); lead −3 untuk 5 episode yang sama; lead −2 untuk 6 (ditambah Sumbar). HonestDiD dihitung atas 6 episode berlead, bukan 7.
- Tahap pertama teramati kuesioner bencana gelombang sesudah untuk 4 episode utama: Yogyakarta, Sumatera Barat, Pidie Jaya, Maluku 2023 (Sumut 2023 keluar dari himpunan utama).
- M-D (musyawarah, 2018+) tersedia untuk 4 episode utama: Lombok, Palu, Cianjur, Maluku.
- Tanggal episode = tanggal UTC gempa utama (konsisten dengan 04d); untuk Yogyakarta waktu setempat jatuh 27 Mei. Tidak ada aturan yang berubah karenanya.

## 2. Panel luaran dan atribut (c01)

Panel satuan×gelombang CW2: 480.775 satuan-gelombang, 68.992 satuan. Luaran satuan = pangsa desa anggota yang melapor, ketat (semua anggota mengisi) dan longgar (`_lg`); `conf_any_max` (aturan maksimum v1) diasersi identik dengan `podes_satuan_gelombang.conf_any` dari 02b di setiap satuan-gelombang. Pangsa satuan beranggota > 1 desa: 1,8% (2005) sampai 11,9% (2024). Panel B12 (R7): 481.983 satuan-gelombang, 69.122 satuan; paparan B12 dipetakan lewat desa anggota 2005 ke satuan CW2 (maksimum atas satuan CW2 yang tertaut), bukan dihitung ulang dari poligon.

KRB: 76.328 dari 77.472 desa berkas KRB tertaut (97,7% lewat kode 2011); 67.809 satuan punya kelas; kelas tinggi (`krb_majority` = 4) 25,6% satuan. Vintage peta tidak dapat dipastikan mendahului gempa, jadi moderator 3 dilaporkan deskriptif (aturan PAP §11.3).

ShakeMap alternatif peringkat 1 (R5): tersedia untuk semua gempa anggota Yogyakarta, Sumatera Barat, Pidie Jaya, Lombok, Palu; tidak ada untuk Cianjur, Maluku 2023, Sumut 2023. R5 versi alternatif mencakup 5 episode. MMI titik tersedia untuk semua.

## 3. Pasangan plasebo yang layak dan dua klarifikasi aturan

Pasangan plasebo per episode utama (`c02_pasangan_plasebo_PLASEBO.csv`): Yogyakarta {2011→2014, 2014→2018, 2018→2021, 2021→2024}; Sumatera Barat {2005→2008, 2014→2018, 2018→2021, 2021→2024}; Pidie Jaya {2005→2008, 2008→2011, 2011→2014, 2021→2024}; Lombok dan Palu {2005→2008, 2008→2011, 2011→2014, 2014→2018}; Cianjur dan Maluku {2005→2008, 2008→2011, 2011→2014, 2014→2018, 2018→2021}. Setiap episode punya 4–5 pasangan; distribusi RI τ atas 7 episode memuat 1.930 nilai unik dari 2.000 undian.

Dua aturan yang tidak tertulis di PAP tetapi diperlukan agar kode berjalan sesuai maksud §6.1, diterapkan di c02 dan dicatat di sini untuk keputusan pembekuan:

1. Pasangan plasebo yang layak harus memenuhi aturan 4 (≥ 10 T dan ≥ 10 C) sesudah pencemaran ulang dengan gempa episode sendiri sebagai pencemar. Tanpa syarat ini, pasangan tepat sesudah pasangan aktual (misalnya 2011→2014 untuk Sumbar) selalu kehilangan semua satuan T dan menghasilkan NaN, sehingga jumlah episode per undian berubah-ubah. Dengan syarat ini, semua 2.000 undian memuat 7 episode.
2. Lead tidak boleh melintasi gempa: gelombang lead dan gelombang pra plasebo harus berada di sisi yang sama dari gempa. Tanpa aturan ini, lead −3 pada pasangan plasebo dua gelombang sesudah gempa sama dengan minus efek dua gelombang, dan efek sebenarnya masuk ke distribusi nol. Di mode plasebo aturan ini juga diasersi.

Usulan: tambahkan satu kalimat untuk masing-masing di §6.1 dan §7 saat pembekuan.

## 4. SD RI pasangan plasebo dan MDE (PAP §13)

2.000 undian, seed 20261111; setiap undian memberi setiap episode satu pasangan plasebo yang layak, pencemaran dihitung ulang, dan seluruh vektor estimand dihitung. MDE = 2,80 × SD (daya 80%, α 5%, dua sisi). Dasar plasebo = rata-rata bobot sama episode dari rata-rata luaran desa T di gelombang pra plasebo, dirata-ratakan atas undian; untuk konflik 4,55 pp. Satuan: poin persen, kecuali M-D (jumlah musyawarah per desa).

| Estimand | SD RI | MDE | Dasar plasebo | MDE % dasar | Nilai unik | Catatan |
|---|---|---|---|---|---|---|
| τ (2), 7 episode | 1,74 | 4,88 | 4,55 | 107 | 1.930 | rujukan v1: SD 1,56, MDE 4,4 (112%) |
| τ^A (5), pengapit ANCOVA | 1,00 | 2,80 | 4,55 | 62 | 1.930 | lebih presisi, sesuai McKenzie bila autokorelasi rendah |
| τ pada 6 episode berlead (HonestDiD) | 2,07 | 5,79 | 4,55 | 127 | 1.930 | tanpa Yogyakarta |
| τ bobot n_T (sekunder) | 3,21 | 8,99 | 4,55 | 197 | 1.930 | didominasi Pidie Jaya dan Sumbar |
| Spesifikasi v1 pada CW2 (§5.4), 8 episode | 1,45 | 4,05 | — | — | 1.977 | luaran maksimum anggota, C seluruh jejak |
| Dosis VI vs C | 1,65 | 4,62 | 4,55 | 102 | 1.930 | |
| Dosis VII vs C | 1,51 | 4,24 | 4,55 | 93 | 1.930 | |
| Dosis VIII+ vs C | 5,89 | 16,5 | 4,55 | 362 | 240 | hanya 3 episode dengan ≥ 10 satuan VIII+ |
| Lead −2 | 1,59 | 4,46 | 4,55 | 98 | 1.930 | |
| Lead −3 | 2,98 | 8,35 | 4,55 | 183 | 1.284 | 1.992 undian valid |
| Lead −4 | 5,31 | 14,9 | 4,55 | 326 | 190 | 1.865 undian valid |
| C vs R (terasa vs hampir tidak) | 1,28 | 3,58 | 3,90 (dasar C) | 79 | 1.930 | |
| M-A Δ(pencurian) − Δ(penganiayaan) | 3,75 | 10,5 | 44,6 (pencurian) | 24 | 1.930 | |
| M-B sebab harta/kebijakan | 0,69 | 1,93 | 0,28 | 678 | 1.896 | luaran sangat langka |
| M-C C dekat vs C jauh | 2,56 | 7,17 | 4,55 | 157 | 64 | 3 episode × 4 pasangan; resolusi p 1/64 |
| M-D Δ musyawarah per desa | 1,99 | 5,56 | 7,00 | 79 | 71 | 1.766 undian valid; lihat bagian 7 |
| M-B'' perkelahian dengan aparat | 0,14 | 0,39 | 0,02 | 2.020 | 1.376 | deskriptif |
| Δ pencurian; Δ penganiayaan | 4,27; 2,61 | 11,9; 7,30 | 44,6; 6,79 | 27; 107 | 1.930 | deskriptif |
| Heterogenitas: selisih riwayat; multietnis; KRB | 9,12; 3,66; 8,65 | 25,5; 10,3; 24,2 | 4,55 | 561; 225; 532 | 1.893; 1.930; 1.009 | T berriwayat sedikit |
| R8 dicocokkan | 2,28 | 6,39 | 4,55 | 140 | 1.835 | |
| R11 baseline rata-rata pra | 1,37 | 3,85 | 4,55 | 85 | 1.930 | |

Varian tanpa destinasi 2018→2021 (2.000 undian, seed 20261112): SD τ 1,70, τ^A 1,02, τ berlead 2,02, bobot n_T 3,62, v1 1,35, dosis VI 1,67, VII 1,46, lead −2 1,45. Mengeluarkan pasangan COVID tidak mengubah SD secara berarti.

Bacaan: MDE τ (4,9 pp, 107% dasar) melampaui 100% dasar, jadi abstrak harus menyatakannya (§13). Pengapit ANCOVA jauh lebih presisi (62%), konsisten dengan temuan v1 bahwa beda level pra hampir tidak bertahan antargelombang. Keluarga mekanisme: hanya M-A yang punya MDE di bawah dasar luarannya (24%); M-B secara praktis tidak berdaya (luaran 0,3%); M-C kasar; M-D lihat bagian 7.

## 5. Daya uji pra-tren (PAP §7)

Uji Wald gabungan atas (β̄_{-4}, β̄_{-3}, β̄_{-2}) dengan kovarians dari distribusi RI vektor (1.865 undian yang memuat ketiga lead). Daya terhadap tren linear diferensial δ_k = γ(k+1) yang menggeser τ sebesar γ:

| Tren | γ (pp) | Daya menolak pada 5% | Peluang lolos | E[τ̂ | lolos] (pp) |
|---|---|---|---|---|
| 50% dasar | 2,28 | 0,34 | 0,66 | 2,92 |
| 100% dasar | 4,55 | 0,92 | 0,08 | 6,88 |

Menurut aturan §7 dan §14.4, daya terhadap tren 100% dasar (0,92) di atas 50%, jadi uji pra-tren informatif pada skala itu dan teks utama tidak wajib memimpin dengan HonestDiD; terhadap tren 50% dasar daya hanya 0,34, dan bila lolos, nilai harapan τ̂ (2,9 pp) lebih besar daripada biasnya (2,3 pp): lolos uji pada tren sebesar itu justru menyeleksi estimasi yang lebih bias (Roth 2022). Kalimat ini layak masuk naskah.

Uji kode: Wald pada vektor pseudo-aktual W = 1,72, p = 0,63 (nilai plasebo, tidak ditafsirkan).

## 6. Uji kode HonestDiD (c03) dan boottest (c04)

Keduanya dijalankan pada keluaran plasebo (suffix `_PLASEBO`) dan berjalan bersih (nol `r(` di log). c03: relative magnitudes M̄ ∈ {0; 0,5; 1; 1,5; 2} dan grid halus 0–4 (titik patah), smoothness M ∈ {0; 0,005; 0,01; 0,02}, pada kovarians RI dan jackknife (R12); keluaran `c03_honestdid_PLASEBO.csv`, `c03_honestdid_titik_patah_PLASEBO.csv`. c04: regresi bertumpuk (3) berbobot 1/(2n_Te), 1/(2n_Ce) menghasilkan τ identik dengan rata-rata bobot sama Python (−2,2371 pp pada penugasan pseudo-aktual); SE CV3 Stata 2,122 = Python 2,122; WCR-C p 0,361 dengan selang [−7,21; 2,38], WCR-S p 0,361 (t(6), 7 klaster). `vce(jackknife, cluster)` gagal karena dummy episode kolinear ketika klasternya dibuang; diganti loop jackknife manual.

## 7. Hal yang tampak keliru atau perlu keputusan sebelum pembekuan

1. RI untuk M-D tidak layak sebagaimana dirancang. Luaran musyawarah hanya ada 2018–2024, sehingga satu-satunya pasangan plasebo dengan luaran di kedua gelombang adalah 2018→2021 dan 2021→2024. Untuk Lombok dan Palu (aktual 2018→2021) pasangan 2021→2024 tercemar gempa sendiri; untuk Cianjur dan Maluku (aktual 2021→2024) hanya 2018→2021 yang tersisa. Distribusi RI M-D (71 nilai unik, 1.766 undian valid) terbentuk dari episode lain (Yogyakarta, Sumbar, Pidie Jaya pada pasangan 2018+), bukan dari komposisi episode M-D. Usulan: M-D dilaporkan dengan SE CV3 (jackknife atas 4 episode) dan RI sebagai pelengkap berlabel, atau dikeluarkan dari keluarga BH dan diberi label deskriptif. Perlu diputuskan di PAP.
2. M-C bersandar pada 3 episode dengan 4 pasangan plasebo masing-masing: 64 nilai RI, resolusi p 1/64. Masih bisa dilaporkan, tetapi selang Fisher-nya kasar.
3. Sumatera Barat 2009 memakai 20 satuan C provinsi sama. Aturan PAP terpenuhi; R1 (tanpa Sumbar) dan R8 (C seluruh jejak) menjadi lebih penting dari yang diperkirakan Tahap B.
4. §5.4 menyebut spesifikasi v1 dihitung "pada crosswalk CW2 yang dipakai v1, dan pada crosswalk Tahap A"; keduanya CW2, jadi satu angka. Kode menghitung v1 pada CW2 (`tau_v1_cw2`) dan, sebagai tambahan murah, pada B12 (`tau_v1_b12`). Kalimat §5.4 perlu disesuaikan saat pembekuan.
5. Kalimat faktual yang ikut berubah karena himpunan 7 episode dan belum disunting (di luar §4, §6, §13 yang diizinkan): §7 "7 episode berlead" → 6; §9 daftar episode teramati tahap pertama (5) → 4, tanpa Sumatera Utara 2023; §10 M-D "(5)" → 4 dan M-A/M-A' "8 episode" → 7, M-B "(7)" → 6, M-B'' "7 episode" → 6; §14.6 "lima episode teramati" → empat; §2 tabel "Populasi" tidak berubah.
6. Tahap pertama tidak bisa diuji di mode plasebo: jendela bencana gelombang sesudah pasangan plasebo tidak pernah memuat gempa episode (semua F_* kosong). Jalur kodenya sama dengan kontras lain, tetapi baru terjalankan di mode aktual.
7. Keseimbangan kovariat 2005 (diizinkan G2, tanpa luaran; `c02_keseimbangan_PLASEBO.csv`, 7 episode, 957 T vs 4.994 C): multietnis T 0,52 vs C 0,68 (beda standar −0,40); zona KRB tinggi 0,77 vs 0,36 (+1,19); jarak hiposentral 62 vs 160 km (−3,8, mekanis); pesisir −0,06; kelurahan +0,12; penduduk +0,12; lainnya |d| < 0,1. Ketidakseimbangan multietnis dan KRB relevan untuk heterogenitas 2–3 dan harus disebut di naskah.
8. Penugasan pseudo-aktual (seed 1) yang dipakai untuk menguji jalur kode: Yogyakarta 2014→2018, Sumbar 2021→2024, Pidie Jaya 2005→2008, Lombok 2014→2018, Palu 2014→2018, Cianjur 2008→2011, Maluku 2008→2011. Nilai-nilai "estimasi" di `c02_estimasi_PLASEBO.csv` adalah kontras plasebo dan tidak ditafsirkan. Satu pemeriksaan replikasi: kontras plasebo Palu 2014→2018 = −12,4 pp, sesuai nilai yang dilihat v1 (−12,6) pada aturan agregasi yang sedikit berbeda.
9. Verifikasi independen: τ, ANCOVA, dan lead −2 untuk satu episode dihitung ulang langsung dengan pandas dari panel c01 dan sama persis dengan keluaran `Pasangan`; tidak ada baris tercemar yang tersisa di himpunan bersih.
10. KRB dibaca dari berkas desa GADM (kode 2011); vintage peta PVMBG tidak terverifikasi, sehingga heterogenitas 3 deskriptif.

## 8. Perubahan C1 pada `PAP_v2_draf.md`

Hanya tiga tempat yang disunting, sesuai mandat:

1. §4, paragraf sesudah aturan 1–6: himpunan 8 episode diganti 7 episode dengan jumlah T/C per episode, alasan gugurnya Sumatera Utara 2023 (aturan 6 lalu 4), statusnya di sampel perluasan VI dan di himpunan v1, serta catatan 20 satuan C Sumbar.
2. §6, kalimat pertama: "E = 8" → "E = 7" dan guncangan efektif "3,6" diberi keterangan CW2 sesudah pencemaran (3,59).
3. §13: diisi angka SD RI, MDE, dasar plasebo, daya uji pra-tren, dan varian tanpa 2018→2021, ditambah catatan M-D.

Bagian lain tidak diubah; butir 5 di bagian 7 mendaftar kalimat yang masih harus disesuaikan saat pembekuan.
