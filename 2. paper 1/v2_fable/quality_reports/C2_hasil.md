# Tahap C2: hasil estimasi PAP v2 pada pasangan aktual

Dibuat 11 November 2026. PAP v2 beku (`PAP_v2.md`, SHA-256 `01ff898e…b822`), keenam skrip beku cocok dengan `PAP_v2_kode.sha256` (diverifikasi `shasum -a 256` sebelum run; tidak ada yang disunting). Semua angka di bawah dibaca dari log run bersih 11 Nov 2026: `2. log/c02_estimasi.log` (236 s, exit 0, nol error), `c03_honestdid.log` dan `c04_boottest.log` (nol `r(`), `c08_cek_independen.log`, `c06_bh.log`, `c09_dekomposisi_v1.log`, serta CSV di `5. output/tables/`. Satuan: poin persen (pp) kecuali disebut lain; selang 95% adalah inversi uji Fisher dari inferensi randomisasi (RI) di level episode, 2.000 undian, seed 20261111; tanpa bintang. Sasaran tier yang dinilai: Tier B (bawaan `publication-bar.md`); penilaian jujur ada di bagian 12.

Kode baru Tahap C2 (bukan bagian hash beku, tidak mengubah estimand): `c05_gambar.py`, `c06_bh.py`, `c07_tabel.py`, `c08_cek_independen.py`, `c09_dekomposisi_v1.py`, `c00_master.sh`. Deviasi dan keterbatasan dicatat di `log_deviasi_v2.md` sebelum dijalankan (tiga butir, bagian 11).

## 1. Hasil utama

Kalimat hasil menurut PAP §14.7, dalam bahasa naskah:

> The estimate is −0.47 pp, 95% CI [−3.79; 2.68] (RI p = 0.78), on a treated pre-period baseline of 3.57 pp; under parallel trends it rules out increases in mass-fight reporting above 2.68 pp, or 75 percent of the baseline. The lower bound lies below the baseline, so the interval does not rule out any decrease, down to the complete disappearance of reported fights. Allowing post-earthquake trend violations up to M̄ = 0.5 of the largest pre-period change (six episodes with leads, baseline 4.17 pp), the robust interval is [−6.88; 6.26] pp, which rules out increases above 150 percent of that baseline; at M̄ = 1 it is [−10.83; 10.30] pp and rules out nothing below 247 percent.

Tabel utama (T2, `tab_T2_utama.tex`):

| | τ, pers. (2) | τ^A, pers. (5) | Spesifikasi v1 pada CW2 | τ bobot n_T |
|---|---|---|---|---|
| Estimasi (pp) | −0,474 | −1,380 | −1,423 | 0,905 |
| Dasar (rata-rata pra T, pp) | 3,574 | 3,574 | 3,909 | 3,574 |
| % dasar | −13,3 | −38,6 | −36,4 | 25,3 |
| p RI dua sisi | 0,775 | 0,304 | 0,360 | 0,974 |
| Selang 95% RI (Fisher) | [−3,790; 2,682] | [−2,952; 0,831] | [−4,128; 1,377] | [−5,565; 6,424] |
| Selang normal (±1,96 SD RI) | [−3,892; 2,944] | [−3,341; 0,581] | [−4,260; 1,413] | [−5,389; 7,200] |
| SD RI (tanpa destinasi 2018→2021) | 1,744 (1,697) | 1,001 (1,017) | 1,447 (1,345) | 3,212 (3,619) |
| SE CV3; selang t | 1,953; [−5,253; 4,305] | 1,149; [−4,192; 1,432] | 1,255; [−4,392; 1,546] | 3,981; [−8,836; 10,647] |
| WCR-C p; selang | 0,825; [−4,733; 4,456] | — | — | — |
| WCR-S p | 0,825 | — | — | — |
| Rentang buang-satu | [−2,079; 0,677] | [−2,044; −0,395] | [−1,911; −0,601] | [−2,824; 2,431] |
| E; guncangan efektif | 7; 3,59 | 7; 3,59 | 8; — | 7; 3,59 |
| N T; N C | 1.382; 6.069 | 1.382; 6.069 | 1.389; 12.534 | 1.382; 6.069 |

Hasilnya null berbatas yang lebar. MDE yang ditulis di PAP §13 sebelum beku (4,88 pp, 107% dasar plasebo) sudah menyatakan bahwa kontras utama tidak berdaya terhadap efek seukuran dasar; estimasi aktual jatuh di tengah distribusi plasebo (rata-rata plasebo +0,08 pp, p 0,78). Pengapit ANCOVA jauh lebih presisi (SD RI 1,00 vs 1,74), bertanda negatif, dan selangnya [−2,95; 0,83] menyingkirkan kenaikan di atas 23% dasar dan penurunan lebih dari 83% dasar.

Per episode (`c02_per_episode.csv`, `c09_dekomposisi_v1.csv`):

| Episode | Pra→sesudah | n_T | n_C | T pra→sesudah (pp) | C pra→sesudah (pp) | τ_e | τ^A_e |
|---|---|---|---|---|---|---|---|
| Yogyakarta 2006 | 2005→2008 | 28 | 1.958 | 0,00→0,00 | 1,99→1,89 | +0,10 | −1,62 |
| Sumatera Barat 2009 | 2008→2011 | 430 | 20 | 3,45→5,11 | 11,67→4,17 | +9,16 | +2,60 |
| Pidie Jaya 2016 | 2014→2018 | 536 | 2.489 | 0,75→0,00 | 0,43→1,09 | −1,40 | −1,09 |
| Lombok 2018 | 2018→2021 | 85 | 198 | 5,10→0,00 | 2,53→2,02 | −4,59 | −1,95 |
| Palu 2018 | 2018→2021 | 215 | 453 | 11,85→2,71 | 3,53→1,77 | −7,38 | +0,63 |
| Cianjur 2022 | 2021→2024 | 67 | 683 | 1,49→2,99 | 2,93→3,95 | +0,47 | −0,95 |
| Maluku 2023 | 2021→2024 | 21 | 268 | 2,38→2,38 | 11,73→11,40 | +0,33 | −7,29 |

Buang-satu (`fig_F4_buang_satu.pdf`): tanpa Sumatera Barat −2,08; tanpa Palu +0,68; tanpa Lombok +0,21; tanpa episode lain −0,32 sampai −0,63. Dua episode fase akhir (Lombok, Palu, keduanya pasangan 2018→2021) menarik ke bawah, Sumatera Barat menarik ke atas.

## 2. Aturan tafsir PAP §14 yang terpicu (dihitung mekanis di `c06_bh.py`, `c06_aturan_tafsir.csv`)

1. §14.2 pengapit: τ̂ dan τ̂^A setanda (negatif) dan kedua selang memuat nol → **null berbatas**, batas dari selang yang lebih lebar, yaitu τ: [−3,79; 2,68] pp.
2. §14.4 pra-tren: uji Wald gabungan tidak menolak (W = 0,594, p = 0,898) dan daya terhadap tren 100% dasar 0,92 ≥ 0,5 → teks utama **tidak wajib memimpin dengan HonestDiD**; HonestDiD tetap dilaporkan, dan naskah wajib menyatakan bahwa uji tidak berdaya terhadap tren sebesar 50% dasar (daya 0,34).
3. §14.5 buang-satu: untuk τ, rentang [−2,08; 0,68] melintasi nol dan selang RI memuat nol → tidak ada pertentangan. Untuk τ^A, **kasus "sebaliknya" terpicu**: semua estimasi buang-satu negatif ([−2,04; −0,40]) padahal selang RI memuat nol; abstrak harus menyebut bahwa tanda negatif pengapit stabil terhadap pembuangan episode tetapi tidak terpisah dari nol.
4. §14.6 tahap pertama: F pada ≥ VII vs IV–V atas empat episode teramati = +50,6 pp, positif → **paparan tervalidasi** oleh laporan desa; klaim tidak diturunkan.
5. §14.3 keluarga mekanisme dan heterogenitas: **tidak ada yang terbukti** (bagian 5–6).

## 3. Diagnostik pra-tren dan HonestDiD (T3, `tab_T3_diagnostik.tex`; F2, F3)

Lead (rata-rata bobot sama atas episode yang memilikinya; k = −1 acuan):

| k | Estimasi | Selang RI | p RI | SD RI | SE CV3 | E |
|---|---|---|---|---|---|---|
| −5 | −2,17 | [−13,57; 2,70] | 0,237 | 5,03 | 1,26 | 4 |
| −4 | −1,31 | [−12,68; 11,23] | 0,851 | 5,31 | 1,11 | 5 |
| −3 | −0,31 | [−6,69; 4,91] | 0,759 | 2,98 | 0,80 | 5 |
| −2 | +0,55 | [−2,43; 3,73] | 0,696 | 1,59 | 2,64 | 6 |
| 0, 6 episode berlead | −0,57 | [−4,27; 3,51] | 0,878 | 2,07 | 2,31 | 6 |

Wald gabungan (−4, −3, −2; kovarians RI dari 1.865 undian): W = 0,594, p = 0,898. Daya (Roth 2022, dari PAP §13, tidak diubah): terhadap tren linear yang menggeser τ 50% dasar (γ = 2,28 pp) daya 0,34 dan E[τ̂ | lolos] = 2,92 pp; terhadap 100% dasar (γ = 4,55) daya 0,92 dan E[τ̂ | lolos] = 6,88 pp. Lolosnya uji karena itu hanya informatif terhadap tren besar.

HonestDiD pada τ atas 6 episode berlead (−0,57 pp; koefisien terpusat pada rata-rata plasebo):

| Himpunan | Kovarians RI | Kovarians jackknife (R12) |
|---|---|---|
| RM M̄ = 0 | [−4,47; 3,81] | [−4,92; 4,27] |
| RM M̄ = 0,5 | [−6,88; 6,26] | [−6,83; 5,28] |
| RM M̄ = 1 | [−10,83; 10,30] | [−9,56; 6,94] |
| RM M̄ = 1,5 | [−14,96; 14,48] | [−12,36; 8,75] |
| RM M̄ = 2 | [−19,18; 18,79] | [−15,16; 10,56] |
| SD M = 0; 0,5; 1; 2 pp | [−6,19; 5,26]; [−6,26; 5,50]; [−6,41; 6,10]; [−6,81; 7,56] | [−2,65; 2,76]; [−2,83; 3,02]; [−3,27; 3,54]; [−4,27; 4,70] |
| Titik patah memuat nol | 0 | 0 |
| Titik patah memuat +100% dasar (4,17 pp) | 0,2 | 0 |

Lead −4 dan −5 lebar karena hanya lima dan empat episode yang memilikinya; SD RI lead −4 (5,3) tiga kali SD τ.

## 4. Tahap pertama dan validasi (A2, `tab_A2_tahap_pertama.tex`; F5)

Level laporan "gempa dengan kerugian" di gelombang sesudah, pita dikurangi C provinsi sama, empat episode yang gempanya ada di jendela bencana gelombang sesudah (Yogyakarta→2008, Sumbar→2011, Pidie Jaya→2018, Maluku→2024). Distribusi RI tidak terdefinisi untuk kontras ini (pasangan plasebo tidak pernah memuat gempa di jendela bencananya; dicatat di log deviasi), jadi ketidakpastian yang dilaporkan adalah SE jackknife CV3 atas empat episode.

| Kontras | Estimasi (pp) | Rata-rata C sesudah | SE CV3 | E |
|---|---|---|---|---|
| VI vs IV–V | 33,97 | 20,35 | 9,91 | 4 |
| VII vs IV–V | 47,48 | 20,35 | 8,46 | 4 |
| VIII+ vs IV–V | 86,29 | 13,71 | — | 2 |
| ≥ VII (T) vs IV–V | 50,56 | 20,35 | 9,44 | 4 |
| IV–V vs < IV | 14,26 | 20,35 | 10,38 | 4 |
| Korban jiwa gempa, T vs C | 24,44 | 1,80 | 15,35 | 4 |

Per episode F_T: Yogyakarta 53,8; Sumatera Barat 59,5; Pidie Jaya 65,8; Maluku 2023 23,2. Prediksi F^{VIII+} > F^{VII} > F^{VI} > 0 terpenuhi pada gabungan dan pada Sumbar (8,0 < 50,7 < 95,4) dan Pidie Jaya (44,5 < 62,3 < 77,2); Yogyakarta datar (53,4 ≈ 53,8), Maluku 2023 terbalik (VI 29,9 > VII 23,2, 21 satuan T). Dua hal yang mengejutkan: tahap pertama Sumatera Barat kuat (+59,5), padahal C1 memperkirakan lemah karena formulir nagari dan v1 melihat −3,1; selisihnya berasal dari pembanding (20 satuan provinsi sama di sini vs 2.991 satuan luar provinsi di v1). Kontras C vs R pada luaran konflik (plasebo dosis) −0,84 [−3,39; 1,67], p 0,49.

## 5. Mekanisme (T4, `tab_T4_mekanisme.tex`; BH di `c06_bh.csv`)

Keluarga BH (M-A, M-B, M-C), aturan §14.3:

| Kode | Luaran | Estimasi | Dasar | Selang RI | p RI | q BH | Buang-satu | Status |
|---|---|---|---|---|---|---|---|---|
| M-A | Δ(pencurian) − Δ(penganiayaan) | +8,43 | 43,8 (pencurian) | [0,11; 14,97] | 0,046 | 0,138 | [5,47; 11,26] | tidak terbukti (q ≥ 0,10) |
| M-B | sebab harta/kebijakan | +0,59 | 0,12 | [−0,57; 2,05] | 0,290 | 0,416 | [−0,09; 0,82] | tidak terbukti |
| M-C | C dekat vs C jauh (3 episode) | −2,19 | 5,91 | [−6,77; 2,97] | 0,416 | 0,416 | [−3,71; 0,31] | tidak terbukti (tanda berlawanan) |

M-A adalah satu-satunya uji yang bertanda sesuai prediksi, lolos buang-satu, dan punya p RI di bawah 0,05, tetapi q BH 0,138 tidak lolos ambang 0,10 yang dibekukan; menurut PAP ia dilaporkan "tidak terbukti", bukan "terbantah". Komponennya (deskriptif M-A'): Δ pencurian +6,07 [−3,59; 12,95] (p 0,285), Δ penganiayaan −2,37 [−7,92; 2,20] (p 0,276; dasar 7,72), Δ(pencurian) − Δ(perkelahian) +6,58 [−3,48; 14,05].

Deskriptif lain: M-D Δ musyawarah −0,21 musyawarah per desa (dasar 6,27; SE CV3 0,42; 4 episode; RI pelengkap p 0,95, 71 nilai unik dari episode lain). M-B' bantuan pemerintah pusat di gelombang sesudah T−C +60,8 pp (rata-rata C 14,8; selang RI [45,4; 70,4], p < 0,001, 2 episode: Yogyakarta, Sumbar); bantuan kabupaten +50,8 [33,7; 79,0]. M-B'' perkelahian dengan aparat +0,008 pp (dasar 0,00; 5 episode). H fase: awal (5 episode, jendela ≤ 12 bulan) +1,73 [−1,27; 5,18], p 0,258, dasar 1,61; akhir (Lombok, Palu) −5,99 [−14,95; 1,31], p 0,066, dasar 8,47. Pola fase sama dengan v1: kedua episode fase akhir adalah yang menarik hasil ke bawah, dan keduanya berpasangan 2018→2021.

## 6. Heterogenitas (T5, `tab_T5_heterogenitas.tex`)

| Moderator | τ(Z=1) | τ(Z=0) | Selisih | Selang RI selisih | p RI | q BH | Buang-satu | E |
|---|---|---|---|---|---|---|---|---|
| Riwayat perkelahian (prediksi +) | −1,57 | +0,28 | −1,85 | [−23,95; 12,06] | 0,467 | 0,934 | [−2,55; −0,68] | 7 |
| Multietnis (prediksi +) | +0,31 | −2,54 | +2,86 | [−7,17; 7,21] | 0,995 | 0,995 | [−1,42; 4,96] | 6 |
| Zona KRB tinggi (deskriptif) | −1,90 | +1,64 | −3,97 | [−26,13; 5,61] | 0,258 | — | [−5,30; −1,82] | 5 |

Tidak ada moderator yang terbukti. Selisih riwayat bertanda berlawanan dengan prediksi dan selangnya sangat lebar (satuan T berriwayat sedikit: 13,8% T punya riwayat). Multietnis bertanda sesuai tetapi p 0,995. Satuan T jauh lebih sering berada di zona KRB tinggi (0,77 vs 0,37) dan lebih jarang multietnis (0,54 vs 0,69), seperti dicatat C1.

## 7. Ketahanan (A1, `tab_A1_ketahanan.tex`)

| Kode | Perubahan | Estimasi | Selang RI | p RI | E | Buang-satu |
|---|---|---|---|---|---|---|
| — | τ utama | −0,47 | [−3,79; 2,68] | 0,775 | 7 | [−2,08; 0,68] |
| R1 | tanpa Sumatera Barat | −2,08 | [−5,32; 1,26] | 0,270 | 6 | [−2,59; −1,02] |
| R2 | tanpa kelurahan | +0,03 | [−3,51; 3,44] | 0,985 | 7 | [−1,52; 0,97] |
| R3 | 3 episode bebas COVID (dasar 1,40) | +2,62 | [−2,93; 7,72] | 0,270 | 3 | [−0,65; 4,63] |
| R3 | uji langsung pasangan 2018→2021 | +0,37 | [−2,95; 3,52] | 0,888 | 4 | [−0,80; 2,49] |
| R3 | uji langsung pasangan 2021→2024 | +1,93 | [−1,39; 5,08] | 0,300 | 3 | [0,98; 2,91] |
| R4 | T ≥ VI | +1,02 | [−2,05; 4,17] | 0,521 | 7 | [−0,59; 1,89] |
| R4 | T ≥ 7,5 | −0,92 | [−6,98; 4,08] | 0,644 | 5 | [−3,36; 1,60] |
| R4 | perluasan VI (11 episode) | +0,44 | [−2,37; 3,20] | 0,781 | 11 | [−0,59; 0,90] |
| R5 | klasifikasi pasti (MMI ± SD) | −5,11 | [−11,90; −0,09] | 0,049 | 4 | [−7,76; 1,25] |
| R5 | ShakeMap alternatif | −3,40 | [−8,36; 0,37] | 0,074 | 5 | [−4,41; −2,23] |
| R5 | MMI titik | −0,91 | [−4,66; 2,36] | 0,509 | 7 | [−2,14; 0,21] |
| R6 | tanpa dua terbesar | −2,22 | [−6,01; 1,71] | 0,332 | 5 | [−2,89; −0,92] |
| R6 | bobot invers varians | −0,67 | [−2,03; 0,62] | 0,437 | 7 | [−1,48; −0,11] |
| R7 | crosswalk B12 | −0,51 | [−3,60; 2,65] | 0,804 | 7 | [−2,06; 0,64] |
| R7 | maksimum anggota (v1) | −0,73 | [−5,34; 4,28] | 0,854 | 7 | [−1,99; 0,41] |
| R7 | longgar | −0,47 | [−3,81; 2,68] | 0,772 | 7 | [−2,08; 0,68] |
| R7 | anggota tunggal | −2,20 | [−7,43; 5,11] | 0,754 | 7 | [−2,90; −0,90] |
| R8 | C seluruh jejak | −1,44 | [−4,33; 1,52] | 0,397 | 7 | [−2,01; −0,54] |
| R8 | dicocokkan | −1,93 | [−4,91; 3,61] | 0,792 | 7 | [−3,37; −0,70] |
| R8 | strata pesisir | −0,33 | [−3,72; 2,65] | 0,784 | 7 | [−1,91; 0,87] |
| R9 | pencemaran 24 / 48 bulan | −0,53 / −0,47 | [−3,82; 2,40] / [−4,26; 2,39] | 0,694 / 0,621 | 7 | — |
| R10 | isian kosong (dasar 0,20) | −0,26 | [−0,64; 0,04] | 0,092 | 7 | [−0,30; −0,07] |
| R10 | kematian (dasar 0,33) | −0,53 | [−1,63; 0,36] | 0,251 | 7 | [−0,62; −0,32] |
| R11 | baseline rata-rata pra | −0,18 | [−2,99; 2,34] | 0,818 | 7 | [−2,17; 1,47] |

Yang menggerakkan hasil: (i) Sumatera Barat (R1: −2,08; R8 seluruh jejak: −1,44); (ii) klasifikasi pasti R5 −5,11 [−11,90; −0,09], p 0,049, hanya 4 episode dan rentang buang-satunya melintasi nol ([−7,76; 1,25], SE CV3 6,40); ShakeMap alternatif −3,40, p 0,074. Keduanya menyaring ke satuan yang paling jelas terguncang, dan arah negatifnya sejalan dengan dosis VIII+ (−3,62, didorong Palu −21,5). Semua baris lain berada di dalam ±2,3 pp dari τ dan semua selang memuat nol. Uji langsung COVID (+0,37 dan +1,93) tidak mendukung penjelasan bahwa pasangan 2018→2021 sendiri menurunkan laporan, sama dengan temuan v1.

Dosis (A4): VI +1,76 [−1,28; 5,04] p 0,276; VII +0,05 [−2,77; 2,80] p 0,994; VIII+ −3,62 [−15,31; 6,36] p 0,518 (4 episode: Sumbar +8,70, Pidie Jaya −0,66, Palu −21,50, Cianjur −1,02); kemiringan −0,29 pp per MMI [−1,55; 1,09]. Tidak ada gradien dosis yang terbaca.

## 8. Keseimbangan (T1 Panel B)

Beda standar T−C atas kovariat 2005: pesisir +0,13; pertanian −0,06; multietnis −0,39; kelurahan +0,17; perkotaan +0,13; SD per desa +0,05; puskesmas −0,06; pasar −0,04; log penduduk +0,06; jarak hiposentral −4,20 (mekanis, 60 vs 158 km); zona KRB tinggi +1,10 (0,77 vs 0,37). Luaran pra: perkelahian pra T 3,57% vs C 4,97% (−0,08); riwayat perkelahian 13,8% vs 16,5% (−0,09). Ketidakseimbangan multietnis dan KRB harus disebut di naskah; keduanya tidak dipakai sebagai kontrol (spesifikasi utama tanpa kovariat, sesuai PAP).

## 9. Perbandingan dengan v1 (−1,44 [−4,50; 1,62])

Spesifikasi v1 yang dihitung ulang pada CW2 oleh kode v2 memberi −1,423 [−4,128; 1,377] (normal: [−4,26; 1,41]); pada B12 −1,462 [−4,105; 1,296]. Crosswalk-nya sama, jadi angka v1 tereplikasi sampai 0,02 pp; selisih lebar selang berasal dari aturan kelayakan pasangan plasebo v2 (SD RI 1,45 vs 1,56 di v1) dan dari inversi Fisher vs selang normal (hampir sama lebarnya di sini).

Dari −1,42 (v1) ke −0,47 (τ v2), dekomposisi `c09_dekomposisi_v1.py` menunjukkan:

1. **Pembanding provinsi sama** adalah hampir seluruh selisih. Dengan aturan v2 lainnya tetap, C seluruh jejak memberi −1,439 (R8). Hampir semua dari Sumatera Barat: 20 satuan C provinsi sama turun dari 11,67% ke 4,17% (sementara T naik 3,45→5,11), sehingga τ_Sumbar = +9,16; dengan 2.982 satuan C seluruh jejak (2,96→2,61) τ_Sumbar = +2,01. Selisih 7,15 pp dibagi 7 episode = +1,02 pp pada τ. Episode lain berubah < 0,2 pp (Lombok +0,18, Palu −0,57).
2. **Rata-rata anggota vs maksimum**: R7 maksimum anggota −0,73 vs −0,47; pengaruhnya −0,25 pp.
3. **7 vs 8 episode**: Sumatera Utara 2023 pada aturan v1 = −0,85; menghapusnya menggeser spesifikasi v1 dari −1,42 (8) ke −1,51 (7 episode). Kecil.
4. **Selang Fisher vs normal**: [−3,79; 2,68] vs [−3,89; 2,94]; perbedaan kecil karena distribusi plasebo hampir simetris.

Jadi, hasil v2 lebih dekat ke nol daripada v1 karena satu episode dengan pembanding sangat kecil (20 satuan) dan level pra pembanding yang tinggi (11,7%, tiga kali T). Aturan PAP (≥ 10 C) terpenuhi, tetapi kontras Sumbar bersandar pada perubahan dua-tiga satuan pembanding. Ini kelemahan desain pembanding provinsi sama yang sudah ditandai C1 butir 3 dan harus dinyatakan di naskah; R1 (tanpa Sumbar, −2,08 [−5,32; 1,26]) dan R8 (seluruh jejak, −1,44 [−4,33; 1,52]) adalah pembacaan pendampingnya. Tidak ada aturan PAP yang mengizinkan mengganti pembanding sesudah melihat hasil, dan ini tidak dilakukan.

## 10. Verifikasi

1. Hash: `PAP_v2.md` = `01ff898e52aad04d0fdce8d49c6da335ce4abab38a66415d1dbfbddedb04e822`; keenam skrip cocok dengan `PAP_v2_kode.sha256` (shasum -a 256, 11 Nov 09:40).
2. Log dibaca penuh; grep `error|refused|traceback|assert|r\(` nol di `c02_estimasi.log`, `c03_honestdid.log`, `c04_boottest.log` (satu kecocokan di c04 adalah komentar "computed by hand because").
3. `c08_cek_independen.py` (hanya membaca keluaran c01; tanggal pencacahan ditulis ulang dari PAP §3.2; pencemaran, pembanding provinsi, strata ANCOVA dihitung sendiri tanpa mengimpor c02): τ −0,473633, τ^A −1,380042, lead −2 +0,553648, dasar 3,573829, τ_e dan τ^A_e ketujuh episode, n_T dan n_C ketujuh episode, serta τ Stata c04 (−0,4736328) **semua sama sampai 4 desimal** (selisih 0,0 pada 6 desimal; exit 0). Bentuk tertutup regresi bertumpuk berbobot = −0,4736.
4. `c09`: spesifikasi v1 per episode (8 episode) sama persis dengan c02 (asersi lolos); N T 1.389, N C 12.534.
5. Stata c04: τ −0,4736328 pp = Python; SE CV3 1,953042 = Python 1,953; SE CR1 1,954.
6. RI aktual memakai undian yang sama dengan mode plasebo (SD τ 1,744 = C1), sehingga MDE PAP §13 tidak berubah.
7. Tabel LaTeX terkompilasi (`uji_kompilasi_tabel.pdf`, pdflatex exit 0; sisa overfull ≤ 5 pt); jumlah satuan T/C dikoreksi ke 7 episode utama (1.382 / 6.069) sesudah versi pertama keliru menjumlahkan episode perluasan.
8. `c00_master.sh` dijalankan penuh 09:42–09:49 (7 menit 11 detik; `2. log/c00_master.log`, exit 0): cek hash → a01 (64 s) → c01b (60 s) → c01 (9 s) → c02 aktual (250 s) → c03/c04 → c08 → c09 → c06 → c05 (32 s) → c07 → kompilasi → manifest.
9. Determinisme: SHA-256 `c02_estimasi.csv`, `c02_per_episode.csv`, `c03_honestdid.csv`, `c04_boottest.csv`, `c06_bh.csv` sebelum dan sesudah run master identik; keenam PDF gambar identik pada run ulang c05 (metadata tanggal dibuang). Manifest `HASIL_BEKU_v2.sha256` memuat 51 berkas (CSV Tahap A dan C, 9 tabel `tab_*.tex`, 6 gambar).

## 11. Deviasi dan keterbatasan kode beku (`log_deviasi_v2.md`)

1. RI satu sisi untuk F^{VII+} (PAP §9) tidak dapat dibentuk: pasangan plasebo tidak pernah memuat gempa di jendela bencananya, jadi semua `p_ri` baris `F_*` kosong. Dilaporkan SE CV3 atas 4 episode. Bukan analisis baru; keterbatasan desain §6.1 yang sudah tercatat di C1 butir 6.
2. Dekomposisi deskriptif komponen τ_e (`c09`) untuk menjelaskan selisih dengan v1; tanpa p-value.
3. Titik patah HonestDiD "memuat +100% dasar" dibaca dari grid halus c03 (M̄ 0,2 RI; 0 jackknife); c03 hanya mengekspor titik patah "memuat nol".

Tidak ada analisis eksploratif lain. Tidak ada estimand yang diubah.

## 12. Penilaian tier yang jujur

Yang dicapai: desain berbasis penugasan dengan estimand per gempa, RI di level episode, pra-tren tidak menolak dengan daya yang dilaporkan, HonestDiD, tahap pertama tervalidasi, dua belas uji ketahanan yang masing-masing menjawab satu ancaman, mekanisme dan heterogenitas dengan koreksi uji berganda, replikasi penuh lewat satu master, dan verifikasi independen. Yang tidak dicapai: hasil adalah null yang tidak informatif terhadap efek seukuran dasar (selang [−3,8; 2,7] pada dasar 3,6; MDE 107% dasar); jumlah guncangan efektif 3,6; satu episode (Sumbar) bersandar pada 20 pembanding; dua episode yang membawa tanda negatif bertepatan dengan pasangan COVID, walaupun uji langsung tidak mendukung penjelasan COVID; tidak ada mekanisme yang lolos BH, dan M-A hanya "menarik" (p 0,046, q 0,138).

Tier yang realistis sekarang: **Tier C** (World Development, JDS, EDCC) sebagai paper null berbatas yang dikerjakan rapi, dengan kontribusi pada desain (pembanding dari aturan penugasan, inferensi dengan sedikit guncangan, pengapit ANCOVA) dan pada pengukuran (crosswalk beratrisi 0,5%, validasi paparan). Tier B (JDE) membutuhkan daya yang tidak dimiliki data ini: kenaikan ke ≥ 15 episode atau luaran yang lebih sering (ACLED/SNPK bulanan) atau desain global yang dirancang G0. Tiga hal yang paling menaikkan peluang: (1) pengapit ANCOVA sebagai estimand yang dilaporkan setara dengan τ, karena presisinya dua kali lipat dan tandanya stabil (perlu dibela ex ante lewat argumen regresi ke rata-rata yang sudah ada di PAP §5.3); (2) menambah episode dengan menurunkan ambang satuan T hanya bila aturannya ditetapkan di PAP baru, bukan sekarang; (3) menulis kelemahan Sumbar dan hubungan fase akhir–COVID secara terbuka di Limitations.

## 13. Hal yang mengejutkan atau rapuh

1. Pembanding Sumatera Barat: 20 satuan, level pra 11,7% (T 3,5%), turun 7,5 pp; menggeser τ +1,0 pp sendirian.
2. Pengapit τ^A: semua tujuh estimasi buang-satu negatif ([−2,04; −0,40]) sementara selang RI memuat nol (§14.5 "sebaliknya"). Demikian pula spesifikasi v1 ([−1,91; −0,60]) dan R8 seluruh jejak ([−2,01; −0,54]).
3. R5 klasifikasi pasti −5,11 [−11,90; −0,09] (p 0,049; 4 episode) dan ShakeMap alternatif −3,40 (p 0,074): penyaringan ke satuan yang pasti terguncang memberi tanda negatif lebih kuat; sejalan dengan VIII+ −3,62 dan Palu −21,5. Dengan 4–5 episode dan rentang buang-satu R5 pasti yang melintasi nol, ini bukti awal paling banyak, dan tidak masuk keluarga konfirmatori mana pun.
4. Tahap pertama Sumatera Barat kuat (+59,5) berlawanan dengan dugaan C1 dan temuan v1 (−3,1); Maluku 2023 lemah (23,2) dan tidak monoton.
5. Bantuan pemerintah pusat ke desa T +60,8 pp (2 episode) sangat kuat, tetapi perkelahian bersebab harta/kebijakan (M-B, dasar 0,12%) praktis tidak pernah terjadi; perebutan bantuan tidak terbaca di luaran PODES.
6. M-D: Δ musyawarah −0,21 per desa dengan SE 0,42; RI-nya tidak bermakna (71 nilai unik dari episode lain).
7. R10 isian kosong −0,26 pp [−0,64; 0,04], p 0,092, dasar 0,20: desa T sedikit lebih jarang kosong sesudah gempa; kecil, tetapi arah "pencatatan lebih lengkap di T" layak disebut.
8. Lead −5 hanya 4 episode (Cianjur, Maluku, Lombok, Palu) dan SD RI 5,0; tidak dipakai di Wald sesuai PAP (K = 3).

## 14. Keluaran yang dihasilkan

Tabel (`5. output/tables/`): `tab_T1_episode_keseimbangan.tex`, `tab_T2_utama.tex`, `tab_T3_diagnostik.tex`, `tab_T4_mekanisme.tex`, `tab_T5_heterogenitas.tex`, `tab_A1_ketahanan.tex`, `tab_A2_tahap_pertama.tex`, `tab_A3_atrisi_crosswalk.tex`, `tab_A4_dosis.tex`; dokumen uji `uji_kompilasi_tabel.tex/.pdf`. CSV: `c02_estimasi.csv`, `c02_per_episode.csv`, `c02_keseimbangan.csv`, `c02_pratren_wald.csv`, `c02_daya_pratren.csv`, `c02_mde.csv`, `c02_honestdid_bV.csv`, `c02_tumpukan.csv`, `c02_pasangan_plasebo.csv`, `c03_honestdid.csv`, `c03_honestdid_titik_patah.csv`, `c04_boottest.csv`, `c06_bh.csv`, `c06_aturan_tafsir.csv`, `c08_cek_independen.csv`, `c09_dekomposisi_v1.csv`, `c09_v1_per_episode.csv`.

Gambar (`5. output/figures/`): `fig_F1_peta_episode.pdf` (peta 7 episode, pita MMI satuan, satuan tercemar diarsir, inset Indonesia), `fig_F1b_sebaran_mmi.pdf` (histogram MMI satuan per episode), `fig_F2_studi_peristiwa.pdf` (lead −5…0, selang RI), `fig_F3_honestdid.pdf` (RM dan SD, kovarians RI dan jackknife), `fig_F4_buang_satu.pdf` (τ_e dan τ_(−e)), `fig_F5_tahap_pertama.pdf` (F per pita, 4 episode).

Master: `1. dofiles/c00_master.sh` (cek hash → a01 → c01b → c01 → c02 aktual → c03/c04 → c08 → c09 → c06 → c05 → c07 → kompilasi → manifest `HASIL_BEKU_v2.sha256`). Log per langkah di `2. log/`.
