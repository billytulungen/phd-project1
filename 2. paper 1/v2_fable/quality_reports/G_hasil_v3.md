# G. Hasil PAP v3 dan naskah v3

Tanggal 13 November 2026. Sasaran penilaian: Tier B sebagai bawaan `publication-bar.md`; penilaian jujurnya tetap Tier C (World Development, major revision), karena hasilnya null berbatas dengan batas selebar satu setengah kali dasar. Semua angka di bawah berasal dari run hari ini; sumber tiap angka ada di tabel jejak di bagian 12.

## 1. Yang dijalankan

PAP v3 (`PAP_v3.md`, hash 4f318fd5…72dd) dan lima skrip beku (`PAP_v3_kode.sha256`) cocok dengan hash-nya sebelum dan sesudah run; tidak ada yang disunting. `d02_estimasi_v3.py --mode aktual` berjalan 37 detik, lalu `d03_honestdid_v3.do _v3` dan `d04_boottest_v3.do _v3` dari folder do-file. Ketiga log dibaca: tidak ada `r(`, Traceback, atau REFUSED. Jalur L3 di d03, yang belum pernah teruji dengan data, berjalan (lima episode, empat koefisien). Satu peringatan numpy "mean of empty slice" di d02 muncul pada baris yang memang tidak punya episode buang-satu; tidak memengaruhi angka.

Master baru `1. dofiles/d00_master_v3.sh` menjalankan d01 → d02 → d03/d04 → d08 → d09 → d07 → d05, lalu menulis `HASIL_BEKU_v3.sha256` dari daftar 45 berkas yang ditulis satu per satu (bukan glob). Master dijalankan penuh empat kali; `shasum -c` 45 dari 45 cocok, dan CSV estimasi, HonestDiD, dan boottest identik byte demi byte antar-run. Manifest v2 (`HASIL_BEKU_v2_2.sha256`) tetap cocok seluruhnya, karena semua tabel dan gambar v3 ditulis ke nama baru berakhiran `_v3`.

## 2. Verifikasi independen

`d08_cek_independen_v3.py` ditulis dari teks PAP saja (jadwal §3.2, aturan §4, persamaan 2 dan 6a, aturan lead §7), tanpa mengimpor d0x, c11, atau z_audit. Ia menghitung ulang τ, τ_e ketujuh episode beserta jumlah T dan C, SE CV3, selang t(6), p, rentang buang-satu, serta lead −2 pada L1 dengan keenam komponennya. Hasil: 27 dari 27 besaran sama sampai empat desimal, dan τ Stata d04 (−0,2307184) sama dengan τ Python. `d09` menambah cek untuk semua 20 sel lead per episode: nilai dan jumlah satuannya cocok dengan `d02_komposisi_lead_v3.csv`.

## 3. Angka utama

τ = −0,23 pp, SE CV3 1,90, selang 95% t(6) [−4,87; 4,41], p 0,907, pada dasar 3,11% (−7% dasar). WCR-C Webb [−4,38; 4,55] (p 0,903) dan Rademacher terenumerasi [−4,18; 4,65] (p 0,891). Selang CV3 paling lebar, tetapi batas atasnya paling rendah; naskah karena itu menyatakan batas kenaikan sebagai 142% dasar (CV3) sampai 150% (batas atas terbesar, 4,65 pp). Batas bawah di bawah minus dasar, jadi tidak ada penurunan yang tersingkir. Rentang buang-satu [−1,79; 0,88].

MDE yang dipatok sebelum estimasi 5,45 pp: 120% dasar plasebo (4,54) dan 175% dasar aktual. SE aktual (1,90) lebih besar daripada yang diantisipasi dari sel plasebo (1,63), sehingga MDE pada SE aktual 6,36 pp, sekitar dua kali dasar.

Sebaran acuan plasebo (25.600 penugasan): rata-rata −0,20, SD 1,57, p 0,987, selang inversi [−2,98; 2,92], dengan cakupan terukur 0,77 lawan 0,947 untuk CV3. Hanya muncul di Tabel 4 Panel C dan lampiran.

Per episode: Yogyakarta +0,10; Sumatera Barat +9,14; Pidie Jaya −1,39; Lombok −4,09; Palu −6,91; Cianjur +0,47; Maluku +1,07. Sampel: 1.412 satuan T dan 6.089 satuan C.

## 4. Pra-tren dan HonestDiD

Lead −2/−3/−4/−5 = +1,84 [−3,69; 7,37] / +0,85 [−0,60; 2,30] / −0,72 [−2,12; 0,69] / −1,00 [−6,96; 4,97], pada 6/5/5/4 episode. T1 (lead −2 pada L1, t(5)): p 0,431. T3 (Hotelling pada L3): T² 7,00, p 0,492 dari F(3,2); dengan acuan χ²(3) p 0,072. Keduanya tidak menolak pada 5%. Daya gabungan 0,36 terhadap tren 50% dasar dan 0,75 terhadap 100% (0,21 dan 0,52 bila beda level menetap).

HonestDiD relative magnitudes, kovarians jackknife. L1 (τ −0,29, dasar 3,62): M̄ 0 [−4,75; 4,18]; 0,5 [−6,58; 4,59]; 1 [−9,18; 4,92]. L3 (τ −2,17, dasar 3,68): [−5,13; 0,79]; [−7,97; 1,49]; [−11,35; 2,52]. Yang lebih lebar pada M̄ 0,5 dan 1 adalah L1, dan itulah yang dikutip naskah. Titik patah nol M̄ = 0 pada keduanya; titik patah +100% dasar M̄ = 0 (L1) dan 1,2 (L3).

Satu hal yang perlu dilihat: smoothness pada L3 dengan M = 0 memberi [−2,21; −0,50], menyingkirkan nol. Ini akibat tiga lead L3 yang naik menuju gempa (−0,72; +0,85; +2,72) diproyeksikan lurus ke depan, dengan kovarians empat koefisien dari lima episode. Naskah melaporkannya di teks sebagai deskripsi jalur pra-periode, bukan bukti efek negatif; pada M = 0,005 selangnya sudah [−2,45; 0,74].

Studi peristiwa komposisi tetap (R12): lead −4/−3/−2 = −0,72/+0,54/+2,10; τ −1,71 [−5,15; 1,73].

## 5. τ^A, tahap pertama, mekanisme, heterogenitas

τ^A = −1,69, SE CV3 1,40, [−5,12; 1,75], p 0,274; buang-satu [−2,38; −0,41]; terpusat pada rata-rata plasebo per episode −1,28; rata-rata minimum dan maksimum per episode −3,12 dan +1,20. Identitas (5a) berlaku persis di tujuh episode. Berlabel sekunder, tanpa aturan tafsir.

Tahap pertama (empat episode): F_T 49,99 pp, SE 9,98, [18,2; 81,7], p satu sisi 0,008; pita VI 34,0, VII 47,0, VIII+ 86,0 (dua episode). C lawan R 14,4 (SE 10,3). Korban jiwa 24,6.

Mekanisme: M-A +8,80 [−1,32; 18,92], p 0,077, q BH 0,232, WCR-C p 0,069; M-B +0,25 [−0,61; 1,11], p 0,488, q 0,488; M-C −2,32 [−12,77; 8,14], p 0,441, q 0,488 (tiga episode). Tidak ada yang lolos. Deskriptif: penganiayaan −2,44 [−4,59; −0,28], satu-satunya baris yang selangnya tidak memuat nol, di luar keluarga uji; bantuan pusat +61,2 dan kabupaten +51,6 (dua episode); musyawarah −0,20 per desa; fase awal +1,88, fase akhir −5,50.

Heterogenitas: riwayat konflik −2,28 [−6,21; 1,65], q 0,412; multietnis +2,98 [−8,64; 14,61], q 0,538; zona bahaya (deskriptif) −4,73 [−11,31; 1,85].

## 6. Ketahanan yang menggeser angka

Semua selang CV3 memuat nol. Yang bergeser lebih dari 1,7 pp dari τ: klasifikasi pasti −5,11 [−25,67; 15,45] (empat episode); ShakeMap alternatif −3,23 [−7,92; 1,47] (lima); bebas COVID +2,62 [−11,53; 16,76] (tiga); uji langsung 2021→2024 +2,03 (SE 1,21; p permutasi 0,375). Uji langsung 2018→2021 −0,75 (SE 1,87; p 0,975). Tanpa Sumatera Barat −1,79 [−5,06; 1,48]. Pembanding seluruh jejak −1,23. R7 CW2: τ −0,47 [−5,25; 4,31] pada dasar 3,57; spesifikasi v1 −1,42. R11 −0,71 [−6,35; 4,93].

Estimator alternatif: tumpukan Wing et al. +1,01; jendela seimbang −0,26 dan +1,13; tipe Callaway–Sant'Anna −0,85, −0,83, +2,12; tipe imputasi −1,61 dan −1,17; kemiringan MMI +0,02 dan −0,11. Tidak ada yang mengubah bacaan.

## 7. Aturan tafsir §14 yang berlaku

Aturan 2 berlaku: selang memuat nol, jadi null berbatas. Aturan 3: tidak ada mekanisme dan tidak ada moderator yang memenuhi tiga syarat, jadi "tidak terbukti". Aturan 4 tidak terpicu (T1 dan T3 tidak menolak); pernyataan daya tetap ditulis. Aturan 5 tidak terpicu (rentang buang-satu dan selang sama-sama memuat nol). Aturan 6 tidak terpicu (tahap pertama positif). Aturan 7: kalimat hasil utama memakai bentuk yang dipatok, termasuk selang HonestDiD M̄ 0,5 berlabel deskriptif.

## 8. Deviasi yang dicatat (`log_deviasi_v3.md`)

V: cek independen d08 (verifikasi, tanpa besaran baru). D1: pangsa T dan C per gelombang per episode (`d09`), eksploratif-deskriptif, dicatat sebelum dijalankan; dipakai untuk kolom rata-rata pra di Tabel 3, Gambar 4, dan alinea Palu, Sumatera Barat, Lombok. D2: titik patah +100% dasar dibaca dari grid halus d03, batas dalam persen dasar, dan MDE pada SE aktual. Entri D2 ditulis sesudah sebagian grid L1 tampil di layar ketika keluaran d03 diperiksa, jadi tidak sepenuhnya mendahului pembacaan; itu ditulis di log dan di Lampiran B naskah.

## 9. Naskah

`6. paper/main.tex` ditulis ulang ke v3 (versi lama disimpan sebagai `main_v2_2_arsip.tex`): abstrak, pendahuluan, data (alinea metode Cassidy dari A4), kerangka empiris (lead sebagai selisih panjang berpasangan, τ^A sekunder dengan identitas, CV3 dan WCR-C sebagai inferensi, acuan plasebo dengan cakupannya), hasil, keterbatasan (ditambah butir "rencana tidak buta"), kesimpulan, dan lampiran. Lampiran B memuat riwayat v1 → v2 → 13 November → v3 dengan apa yang sudah terlihat pada tiap langkah, termasuk bahwa crosswalk diadopsi sesudah τ-nya terlihat. Lampiran C memuat perubahan kode Cassidy dan perbandingan dengan lineage terbitan. Lampiran D adalah PAP v3 ringkas dengan hash dan aturan yang berlaku. Placeholder deklarasi AI dipertahankan.

Kompilasi `bangun.sh`: 51 halaman, 0 galat, 0 rujukan atau sitasi tak terdefinisi, 0 overfull di atas 10 pt. Semua halaman bertabel atau bergambar dibaca (9–11, 13, 20–24, 27–28, 34–42), plus keempat belas tabel di `uji_kompilasi_tabel_v3.pdf`.

ai-sweep: pemindai register (`PASSAGE_SCANNER`) tidak terpasang, jadi yang berjalan lapis mekanis ditambah baca tangan; sapuan berstatus INCOMPLETE menurut aturannya sendiri. Satu FAIL register ("notably") diperbaiki; tidak ada FAIL tersisa. Dua belas hipotesis plumbing dilaporkan, tidak dipotong, karena tanpa operator skill melarang pemotongan: L104 (lineage lama sebagai crosswalk kedua), L235 ("An earlier version of the plan described τ^A as a bracket"), L273 (riwayat inferensi plasebo-waktu), L301, L355, dan alinea Lampiran B dan D. Usul saya KEEP untuk semuanya karena PAP §0 dan tugas ini meminta riwayat itu diungkap; satu yang layak dipertimbangkan untuk dipangkas dari teks utama adalah kalimat "bracket" di L235.

## 10. Abstrak baru

> Do damaging earthquakes change communal violence in the villages they strike? Published estimates disagree in sign. I link modelled shaking intensity from USGS ShakeMaps to seven waves of Indonesia's village census (2005–2024), in which village heads report whether a mass fight occurred in the past year, and compare, within each of seven earthquakes, villages shaken at damaging intensity (VII or above) with villages in the same province that only felt it (IV–V). Villages are followed through splits and mergers with the crosswalk method of Cassidy et al. (2026). The exposure measure is validated first: in the four earthquakes that the census disaster question covers, reports of earthquake losses are 50 percentage points higher under damaging shaking. The analysis follows a pre-analysis plan that discloses earlier analyses of the same data. The effect on mass-fight reporting is −0.23 percentage points, with a 95 percent interval of [−4.87; 4.41] from a jackknife over the seven earthquakes, on a baseline of 3.11 percent. Under parallel trends this excludes increases above about one and a half times the baseline and excludes no decrease; the minimum detectable effect fixed before estimation, 5.5 points, is 175 percent of the baseline. Pre-period tests do not reject, but they have little power against trends worth half the baseline, and single earthquakes show pre-period swings as large as their estimates. No mechanism or heterogeneity test survives multiple-testing correction. With seven earthquakes, a triennial village census can discipline claims of very large increases in communal violence, not the moderate effects of either sign that earlier studies report.

## 11. Yang tampak janggal atau perlu keputusan

1. Uji langsung COVID berubah tanda dari v2: 2018→2021 kini −0,75 (v2 +0,36) dan 2021→2024 +2,03. Pola turun lalu naik itulah yang diharapkan dari efek pandemi diferensial, walau keduanya tak terbedakan dari nol dan penurunannya jauh lebih kecil daripada kontras Lombok dan Palu. Kalimat naskah saya ubah dari "tidak mendukung penjelasan pandemi murni" menjadi "tidak menetapkan dan tidak menyingkirkan".
2. Smoothness L3 pada M = 0 menyingkirkan nol (bagian 4). Dilaporkan, diberi konteks, tanpa klaim.
3. Kontras Palu sebagian besar kelanjutan penurunan dari puncak 2014 (T 24,3% → 11,2% → 2,6%); lead −2 Palu +11,75 lebih besar daripada kontrasnya (−6,91). Rata-rata lead tidak menolak karena episode lain meredamnya.
4. Maluku: 21 satuan T, tidak ada yang melapor di gelombang pra, sementara C 12,4%. Dasar 3,11% bertumpu pada episode-episode kecil seperti ini; naskah menyebutnya.
5. Sumatera Barat tetap bertumpu pada 20 satuan C dan menggeser rata-rata sekitar 1,5 pp.
6. Wing, Freedman dan Hollingsworth (2024) tidak ada di `references.bib` maupun `paper1.bib`. Saya verifikasi dari PDF lokal di `5. main literature/03 Metodologi ekonometrika/Difference-in-differences/` lalu menambahkan entrinya. Mohon dicek.
7. Definisi uji nama di catatan Tabel A3 saya ambil dari `A_atrisi_crosswalk.md` (nama unik di kelompok provinsi pada 2005 dan 2024). Arti persis "terpisah" dan "tergabung" saya tulis menurut pemahaman dari laporan itu, bukan dari kode a02; mohon dicek sebelum kirim.
8. Kalimat sasaran jurnal di PAP §13 tidak saya terjemahkan ke Lampiran D, karena itu penilaian internal.
9. Angka v2 yang tidak punya padanan v3 dibuang dari teks (misalnya 37 → 20 satuan C Sumatera Barat sebelum pencemaran, daftar provinsi tetangga, 2,2–3,4% desa tanpa satuan), bukan diperkirakan.
10. `bangun.sh` tidak diubah; komentarnya masih menyebut c05 dan c07, tetapi glob-nya sudah menyalin berkas `_v3`.
11. Belum dikerjakan: unggah OSF, deklarasi AI, `sinkron_drive.sh`, dan commit git (folder ini bukan repositori).

## 12. Jejak angka

| Angka di naskah | Nilai | Sumber |
|---|---|---|
| τ, SE, selang, p, dasar, buang-satu | −0,23; 1,90; [−4,87; 4,41]; 0,907; 3,11; [−1,79; 0,88] | `d02_estimasi_v3.csv` baris `tau`; dicek `d08_cek_independen_v3.csv` |
| WCR-C Webb, Rademacher | [−4,38; 4,55] p 0,903; [−4,18; 4,65] p 0,891 | `d04_boottest_v3.csv` baris `tau`; `d04_boottest_v3.log` |
| Batas atas dalam % dasar | 142; 146; 150 | `d07_angka_naskah_v3.csv` |
| Acuan plasebo τ | −0,20; 1,57; 0,987; [−2,98; 2,92] | `d02_estimasi_v3.csv` kolom `acuan_*` |
| Cakupan acuan dan CV3 | 0,768; 0,947 | `d02_cakupan_v3_PLASEBO.csv` |
| MDE; MDE pada SE aktual | 5,45 (120%; 175%); 6,36 | `d02_mde_v3.csv`; `d07_angka_naskah_v3.csv` |
| τ_e tujuh episode; N_T, N_C | lihat bagian 3; 1.412; 6.089 | `d02_per_episode_v3.csv` |
| τ^A dan komponennya | −1,69 [−5,12; 1,75]; −1,28; −3,12; +1,20 | `d02_estimasi_v3.csv`; `d02_ancova_dekomposisi_v3.csv`; `d02_estimasi_v3.log` |
| Spesifikasi v1; bobot n_T | −1,23 [−4,10; 1,65]; +1,01 [−8,71; 10,73] | `d02_estimasi_v3.csv` `tau_v1`, `tau_bobot_T` |
| Lead, T1, T3 | lihat bagian 4 | `d02_estimasi_v3.csv` `lead_m*`; `d02_pratren_v3.csv` |
| Daya pra-tren | 0,36; 0,75; 0,21; 0,52; E[τ̂ \| lolos] 1,7 | `d02_daya_pratren_v3.csv` |
| HonestDiD L1, L3; smoothness | lihat bagian 4 | `d03_honestdid_v3.csv`; `d03_honestdid_titik_patah_v3.csv`; `d03_honestdid_v3.log` |
| Level per gelombang (Palu, Sumbar, Lombok, Maluku) | lihat log deviasi D1 | `d09_level_per_gelombang_v3.csv` |
| Lead per episode dan komposisi; 17 dari 538 | Tabel A5 | `d02_komposisi_lead_v3.csv` |
| Tahap pertama | 50,0 (10,0) [18,2; 81,7] p 0,008; 34,0; 47,0; 86,0 | `d02_estimasi_v3.csv` `F_*`; `d02_per_episode_v3.csv` |
| Mekanisme, q BH, WCR-C | lihat bagian 5 | `d02_estimasi_v3.csv`; `d02_bh_v3.csv`; `d04_boottest_v3.csv` |
| Heterogenitas | lihat bagian 5 | `d02_estimasi_v3.csv` `HET_*`; `d02_bh_v3.csv` |
| Ketahanan R1–R12, dosis | lihat bagian 6 | `d02_estimasi_v3.csv` `R*`, `dosis_*` |
| Estimator alternatif | lihat bagian 6 | `d02_alternatif_v3.csv` |
| Keseimbangan | 0,54 lawan 0,70; 0,77 lawan 0,37; dst. | `d02_keseimbangan_v3.csv` |
| Sel plasebo: 30, 8 sesudah gempa, 6 berbagi gelombang; ρ_C 0,09 | — | `d02_sel_plasebo_v3.csv` |
| Atrisi crosswalk; uji nama | 214 (0,31%); 317 (0,45%); 99,68/0,32/0,25 | `v3_kerja/tabel/A4_atrisi_crosswalk.csv`, `A4_uji_nama_proxy.csv` |
| Kesesuaian lineage (21 pasangan; 74.706 lawan 74.050; 656) | — | `v3_kerja/tabel/A4_kesesuaian_pasangan_rekaman.csv`; `A4_crosswalk_cassidy_v3.md` |
| Perubahan kode Cassidy (63 baris ditambah, 43 diganti; 13 import; 21 assert; 1.868 dari 10.666) | — | `A4_crosswalk_cassidy_v3.md` bagian 2–3; `v3_kerja/cassidy_run/DIFF_terhadap_paket.diff` |
| 70.126 satuan; 489.363 satuan-gelombang; 0,4% → 11,6%; 3.043 satuan C jauh | — | `PAP_v3.md` §3.4, §4, §15.3; `d01_sampel_v3.log` |
| Riwayat v1 dan v2 di Lampiran B | — | `PAP_v3.md` §0.1; `Z_audit_estimator.md` |

Angka yang saya ambil dari PAP dan laporan A4, bukan dari CSV yang saya baca langsung hari ini, ada di tiga baris terakhir tabel; diff kode Cassidy sendiri tidak saya buka.
