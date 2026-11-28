# Tahap F: respons terhadap laporan wasit (`E_referee_WD.md`)

Dibuat 12 November 2026. Sasaran: World Development (Tier C menurut `publication-bar.md`); JDE tidak dikejar. Naskah: `6. paper/main.tex` (509 baris, 48 halaman, 0 rujukan tak terdefinisi, 0 kotak overfull di atas 10 pt, abstrak 247 kata menurut texcount). Nomor baris di bawah merujuk `main.tex` versi ini.

Yang tidak berubah: τ (PAP pers. 2, inferensi plasebo-waktu beku) tetap estimand dan uji konfirmatori satu-satunya; aturan tafsir PAP §14 dipakai apa adanya (null berbatas, batas dari selang yang lebih lebar). Keenam skrip beku cocok dengan `PAP_v2_kode.sha256` sebelum dan sesudah sesi; `PAP_v2.md` cocok dengan hash-nya; semua CSV dalam `HASIL_BEKU_v2.sha256` masih cocok (yang berbeda hanya 9 tabel `.tex` dan 5 gambar yang dibangun ulang). Manifest baru: `HASIL_BEKU_v2_1.sha256` (60 berkas, `shasum -c` 60 OK).

Kode baru atau berubah (tidak ada yang beku): `c10_eksplorasi_wasit.py` (baru; mengimpor `c02_estimasi.py` tanpa menyuntingnya dan tanpa menimpa log bekunya), `c05_gambar.py`, `c07_tabel.py`, `c00_master.sh` (langkah c10 dan nama manifest). Log: `2. log/c10_eksplorasi_wasit.log`.

## 1. Hasil eksploratif baru (dicatat di `log_deviasi_v2.md` pukul 00:38 sebelum dijalankan)

Semua dari `c10_*.csv`; satuan poin persen.

**1.1 Lead per episode** (`c10_lead_per_episode.csv`, `c10_level_per_gelombang.csv`; Tabel A5, Gambar 4). Semua lead sama persis dengan `c02_per_episode.csv`.

| Episode | Level T per gelombang (%) | Level C (%) | Lead k=−2 (SE satuan) | τ_e (SE satuan) |
|---|---|---|---|---|
| Palu 2018 | 5,0 / 10,0 / 9,7 / 25,2 / **11,8** / 2,7 | 1,1 / 2,0 / 1,9 / 4,6 / **3,5** / 1,8 | +12,42 (3,64) | −7,38 (2,62) |
| Sumatera Barat 2009 | 4,0 / **3,4** / 5,1 | 17,5 / **11,7** / 4,2 | −5,29 (11,10) | +9,16 (6,11) |
| Lombok 2018 | 1,2 / 4,6 / 8,6 / 6,7 / **5,1** / 0,0 | 3,5 / 3,2 / 5,2 / 1,9 / **2,5** / 2,0 | +2,16 (3,58) | −4,59 (2,63) |
| Maluku 2023 | 0 / 0 / 4,8 / 4,8 / **2,4** / 2,4 | 9,2 / 14,6 / 17,1 / 19,0 / **11,7** / 11,4 | −4,84 (6,07) | +0,33 (2,21) |

(Cetak tebal = gelombang pra.) Temuan yang perlu diketahui Billy: **pembacaan wasit atas Palu terbalik tandanya.** Lead didefinisikan sebagai beda T−C pada Y(gelombang lead) − Y(gelombang pra). +12,42 berarti beda T−C pada 2014 lebih besar 12,4 poin daripada pada 2018. Lonjakannya ada di gelombang 2014 (T 25,2%), bukan di gelombang pra 2018. Beda T−C 2018 (8,3) setara dengan 2008 dan 2011 (8,0 dan 7,8); beda 2021 (0,9) adalah yang terkecil dari enam gelombang. Jadi polanya bukan "lonjakan pra lalu berbalik" melainkan beda yang turun 12,4 poin pada pasangan sebelum gempa dan turun lagi 7,4 poin pada pasangan gempa. Di Sumatera Barat lead-nya juga searah dengan τ_e: 20 satuan pembanding turun 17,5 → 11,7 → 4,2. Naskah menulis apa adanya: pada Palu dan Sumatera Barat (dan lebih lemah di Lombok) pasangan gempa melanjutkan gerak yang sudah terlihat pada pasangan sebelumnya; tren diferensial seperti itu membiaskan τ_e ke arah kontrasnya sendiri; karena dua kontras negatif dan satu positif, dekatnya rata-rata ke nol sebagian adalah saling hapus (baris 321). Selang RI 95% per episode tidak bisa dibentuk (paling banyak lima pasangan plasebo per episode) dan CV3 tidak terdefinisi untuk satu episode; yang dilaporkan SE beda rata-rata tingkat satuan, dengan catatan bahwa itu bukan ketidakpastian tingkat guncangan.

**1.2 Kemiringan pembalikan beda pra** (`c10_kemiringan_pembalikan.csv`; Tabel A6). Regresi perubahan beda T−C dalam pasangan plasebo atas beda di awal pasangan; SE jackknife episode.

| Varian | Kemiringan | SE | Selang t |
|---|---|---|---|
| 30 sel plasebo, efek tetap episode | −0,92 | 0,14 | [−1,26; −0,58] |
| 21 sel sebelum gempa, efek tetap episode (5 episode) | −0,95 | 0,22 | [−1,57; −0,33] |
| 30 sel, tanpa efek tetap episode | −0,20 | 0,16 | [−0,59; 0,18] |
| pasangan aktual, lintas 7 episode | −0,71 | 0,35 | [−1,56; 0,15] |

Tafsir: rata-rata beda per episode bertahan (kemiringan −0,20), sedangkan simpangan beda dari rata-rata episodenya berbalik hampir penuh dalam satu pasangan (−0,92). Naskah tidak lagi mengutip v1 untuk angka ini dan tidak lagi menulis "plausibly permanent"; yang ditulis adalah trade-off: beda pertama membuang bagian yang bertahan dan terpapar bagian sementara, estimator bersyarat sebaliknya, dan estimand pra-spesifikasi ketiga (baseline rata-rata semua gelombang pra, −0,18 [−2,99; 2,34]) merata-ratakan bagian sementara (baris 229). Pilihan beku tetap.

**1.3 Varian inferensi plasebo-waktu** (`c10_ri_varian.csv`; Tabel 4 Panel B).

| Varian | Estimasi | Selang 95% | p |
|---|---|---|---|
| Beku (2.000 undian, terpusat) | −0,47 | [−3,79; 2,68] | 0,775 |
| Tak-terpusat (estimasi ± kuantil simpangan terpusat) | −0,47 | [−3,71; 2,76] | 0,808 (distribusi apa adanya) |
| Enumerasi penuh 25.600 kombinasi, terpusat | −0,47 | [−3,79; 2,76] | 0,785 |
| Hanya pasangan sebelum gempa, terpusat (6 episode; Yogyakarta gugur) | −0,57 | [−4,46; 1,60] | 0,410 |
| Hanya pasangan sebelum gempa, tak-terpusat | −0,57 | [−3,60; 2,46] | 0,812 |
| Enam episode yang sama, semua pasangan | −0,57 | [−4,24; 2,93] | 0,763 |

Satu episode gugur (Yogyakarta: keempat pasangan plasebonya sesudah gempa). Sumatera Barat hanya punya satu pasangan sebelum gempa (kontras +5,29), sehingga ia masuk setiap kombinasi sebagai konstanta: rata-rata plasebo naik ke +0,86 dan dispersinya tidak ikut. Karena itu varian "sebelum gempa" meremehkan ketidakpastian dan selang terpusatnya bergeser ke bawah; naskah menyatakan ini dan tidak memakainya sebagai batas (baris 289).

Temuan tambahan yang melemahkan satu klaim: untuk τ^A, rata-rata plasebo −0,32 (semua pasangan) dan **−1,37 pada pasangan sebelum gempa**, padahal estimasi aktual pada enam episode itu −1,34 (selang terpusat [−1,42; 1,48], p 0,96). Tanda negatif τ^A yang "stabil di semua buang-satu" muncul sama besarnya pada periode tanpa gempa. Naskah sekarang menulis bahwa kestabilan itu bukan bukti efek negatif (baris 291, abstrak tetap memuat kalimat ketergantungan yang diwajibkan PAP §14.5).

**1.4 Batas menurut prosedur** (`c10_batas_inferensi.csv`). Batas atas kenaikan sebagai % dasar 3,57: plasebo-waktu 75,0; tak-terpusat 77,3; normal 82,4; jackknife CV3 t(6) 120,5 (4,31 pp); WCR-C 124,7 (4,46 pp). Batas bawah di bawah −100% pada semua. Daya pra-tren 0,34 dan 0,92 adalah terhadap tren 2,28 dan 4,55 pp = 64% dan 127% dasar 3,57. MDE 4,88 pp = 107% dasar pasangan plasebo (4,55) = 137% dasar 3,57.

## 2. Respons butir demi butir

### §2 Layar desk-reject
| Butir wasit | Perubahan |
|---|---|
| Kalimat akhir abstrak dan "no mechanism survives" terbaca sebagai null tak informatif; janji pembuka (menyelesaikan sengketa tanda) tidak ditepati | Abstrak (baris 35), paragraf pertanyaan (47) dan kontribusi (59) ditulis ulang: paper memvalidasi ukuran guncangan terhadap laporan kepala desa dan memberi estimasi berbatas yang informatifnya terbatas, serta menyatakan klaim mana yang bisa dan tidak bisa didisiplinkan sensus desa. Pembuka tidak lagi menjanjikan tanda. |
| Caruso dan Miller (2015), Kirchberger (2017) | Tidak ada di `references.bib` maupun `paper1.bib`; tidak dikutip. |

### §3.1 Hasil konfirmatori tidak membedakan posisi; "bound" berlebihan
| Permintaan | Perubahan |
|---|---|
| Tulis ulang hook dan kontribusi | Baris 45–59 dan 383–393 (kesimpulan). Kata "separates the present design" dibuang. |
| Estimand pra-spesifikasi berdampingan, tanpa menaikkan status | Tabel 4 (`tab_T2_utama.tex`) disusun ulang: baris (1) τ primer; baris (2)–(7) berlabel "pre-specified secondary estimands (not confirmatory)": τ^A, baseline semua gelombang pra, bobot invers varians, bobot n_T, perluasan VI 11 episode, spesifikasi lama; kolom selang sebagai % dasar. Wasit meminta gambar; yang dibuat tabel (sesuai mandat Tahap F). |
| Nyatakan sekali di intro bahwa selang memuat semua besaran efek terbitan | Baris 55, merujuk Limitations (367). |

### §3.2 Identifikasi
| Butir | Perubahan |
|---|---|
| Lead per episode disembunyikan rata-rata; Palu +12,42 | Subbagian 6.3 baru "Pre-periods: averages and single episodes" (305–333), Gambar 4 (level T dan C per gelombang, tujuh panel), Tabel A5. Paragraf Palu, Sumatera Barat, Lombok di baris 321. Lihat 1.1 untuk koreksi arah pembacaan. |
| "Gaps permanent" vs "mostly reverse"; kemiringan dikutip dari v1 | Diestimasi ulang (1.2); teks estimator ditulis ulang (229); kalimat "plausibly permanent" dihapus. |
| Keseimbangan (1,10 SD zona rawan; −0,39 multietnis) membuat tren berbeda masuk akal | Dinyatakan di baris 195 dan 361. |
| Daya uji terhadap dasar 3,57 | 64% dan 127% di intro (57), hasil (307), Limitations (369), Tabel 5. |
| Sumatera Barat: 20 satuan; minimum 10 terlalu rendah | Diakui di 255, 293, 339, 377. Minimum pembanding lebih tinggi tidak dijalankan sebagai analisis baru: dengan minimum > 20, hanya Sumatera Barat yang gugur, dan itu sama dengan R1 yang sudah pra-spesifikasi (−2,08 [−5,32; 1,26]), yang kini disebut di teks utama. |
| COVID: uji langsung tidak menguji interaksi pandemi × pemulihan | Baris 249, 341, 375: "does not support a pure pandemic explanation; an interaction … is not tested". Teks juga menyebut bahwa p uji langsung diambil dari distribusi plasebo τ walau memakai 4 dan 3 episode. |
| Horizon campuran | Baris 211 dan 373. |
| HonestDiD per episode atau tanpa Palu | **Tidak dikerjakan** (lihat bagian 4). |

### §3.3 Inferensi
| Butir | Perubahan |
|---|---|
| Namai "placebo-in-time"; bukan re-randomisasi perlakuan | Subbagian 5.5 ditulis ulang (259–267); istilah "Fisher interval", "RI" dibuang dari teks, tabel dan gambar. |
| 8 dari 30 pasangan plasebo sesudah gempa | Baris 263; Tabel A6 mendaftar ke-30 pasangan dengan posisi sebelum/sesudah; catatan Tabel 4. |
| Selang berpusat pada rata-rata plasebo (−0,55, bukan −0,47) | Baris 263 dan 285; varian tak-terpusat di Tabel 4 Panel B. |
| Pertukaran antarpasangan yang membawa patahan; undian independen padahal pasangan aktual dipakai bersama | Baris 263. |
| Varian hanya pasangan sebelum gempa | 1.3; Tabel 4 Panel B; baris 289. |
| Pakai selang terlebar atau beri alasan | Aturan beku §14.2 dipertahankan (batas dari selang plasebo-waktu τ). Di sampingnya teks, abstrak dan kesimpulan kini menyatakan batas jackknife/WCR (120–125% dasar) dan merumuskan: di atas kira-kira 125% tersingkir oleh semua prosedur pra-spesifikasi; 75–125% hanya oleh selang plasebo-waktu (289, 391). |
| "3,6 guncangan efektif" hanya untuk bobot satuan | Abstrak tidak lagi menyebutnya; baris 191 dan catatan Tabel 4: 7 episode pada bobot sama, 3,59 pada bobot n_T. Baris "effective shocks" dihapus dari tabel utama. |
| M-C 64 nilai plasebo | Baris 353. |

### §4 Butir sekunder
| # | Perubahan |
|---|---|
| 1 M-C: yang diuji perpindahan, bukan kehadiran negara; "certifies" | Kerangka (88): kehadiran negara dinyatakan tidak diuji; kalimat "certifies" dihapus; hasil (353): "not detected … cannot exclude it" dengan MDE 7,2 pp. |
| 2 Urutan fase tidak ada di Bagian 3 | Ada di `B_kerangka_konseptual.md` (baris 27 dan tabel prediksi) dan PAP §10 H; kini ditulis di Bagian 3 butir M-D (89). Hasil (357) memakai "the framework implies". |
| 3 Tahap pertama: 4 dari 7; VIII+ dua episode; Maluku tidak monoton | Abstrak, intro (53), hasil (281), kesimpulan (387). |
| 4 Sitasi argumen pengapit | Ding dan Li (2019) tidak ada di kedua berkas bib; tidak dikutip. Kata "bracket the truth" dihapus; yang tersisa pernyataan arah bias masing-masing estimator (229). Terbuka untuk Billy. |
| 5 Tiga "baseline" | "baseline" = 3,57 (195); "six-episode baseline" = 4,17; "placebo-pair baseline" = 4,55 (267). |
| 6 Kontras melebihi dasar | Baris 345. |
| 7 Dua baris "lebih negatif" terlalu panjang di intro | Dikeluarkan dari intro; tiga kalimat di Robustness (343), satu di Limitations (371). |
| 8 Deklarasi AI; batas abstrak | Placeholder dipertahankan (tugas penulis). Abstrak 247 kata. Batas abstrak dan panjang World Development belum diverifikasi. |

### §5 Audit angka
| Butir | Perbaikan |
|---|---|
| 8 "half the randomization SD" | "a placebo standard deviation of 1.00 against 1.74" (291). |
| 14 daya vs dasar | 64% / 127% (lihat §3.2). |
| 19 target −0,57 di Gambar A2 dan Tabel 5 | "estimate −0.57; less its placebo mean, −0.33" (433; kepala Panel B Tabel 5, dibaca dari `c02_honestdid_bV.csv`). Garis putus di Gambar A2 adalah dasar 3,57 (begitu kodenya); catatan lama menulis 4,17 dan sudah dibetulkan. |
| 25 2.982 vs 2.991 | Paragraf intro lama dihapus; 2.982 kini selalu "felt units of the whole footprint" (339, 462); 2.991 "other felt units" (189). |
| 28 tanda rata-rata vs maksimum | "0.25 points less negative (−0.47 against −0.73)" (345, 462). |
| 29 inversi Fisher 0,10 / 0,26 | Baris 462. |
| 37 penganiayaan −2,36 | Baris 349. |
| 44 label 3,6 | Lihat §3.3. |
| 46 "347 lineages" | "347 base villages" (100). |
| 52 hitungan Gambar 1 | Judul panel kini memakai N sampel estimasi dari `c02_per_episode.csv` (430 dan 1.958), sama dengan Tabel 3; Gambar A1 diberi catatan bahwa hitungannya sebelum syarat luaran tidak kosong. |
| 54 pusat selang | Baris 285. |
| 53 angka v1 tak bisa direproduksi di paket ini | Tetap hanya dari `PAP_v2.md` §0; kini hanya muncul di intro (−1,44 [−4,50; 1,62], sekali) dan Lampiran B. |
| 51 angka 18−11 dan 37−17 dari laporan, bukan CSV | Tidak berubah (masih terlacak hanya ke `C1_daya_uji.md`). |

### §6 Audit klaim
Setiap klaim berkelas "narrower" atau "not established" diturunkan ke inti yang bertahan: tahap pertama (4 episode; VIII+ 2; tidak monoton di Maluku, datar di Yogyakarta); batas 75% bergantung pada prosedur (120–125% pada jackknife/WCR); "gaps permanent" dihapus; lead "jointly indistinguishable" dilengkapi lead per episode; daya dinyatakan terhadap 3,57; COVID; bantuan +61 pp "in the two episodes"; perpindahan "not detected … cannot exclude"; fase; "placebo-in-time"; 3,6; kontribusi. Klaim berkelas "holds" tidak diubah isinya.

### §7 Penulisan, tabel, gambar
| Butir | Perubahan |
|---|---|
| Narasi rencana | Sebelum lampiran: "the plan" 2 kali, "pre-analysis plan" 3 kali (dulu 17 dan 6). Status berinformasi-hasil diceritakan sekali di intro (51) dan sekali di Lampiran B. Bagian 5.8 dan 6.4 lama dipindah ke Lampiran B. Catatan kaki judul dipendekkan. |
| Keberatan yang diantisipasi, register mesin | Kalimat-kalimat yang dikutip wasit dihapus atau ditulis ulang. |
| Kepadatan angka intro | Dari sekitar 45 menjadi 28 token angka termasuk tahun dan ujung selang; angka hasil inti sekitar 15. |
| Istilah | "unit" didefinisikan sekali di intro (49) dan dipakai seterusnya; treated/comparison units; "mass fight" untuk butir sensus; "conditional estimator"; "placebo-in-time interval"; "points" sesudah definisi pertama. |
| Catatan tabel lima baris berulang | `c07_tabel.py`: catatan sampel hanya di Tabel 3, catatan inferensi hanya di Tabel 4; tabel lain merujuk keduanya. |
| Tabel 3 Panel B dipaksa ke kolom Panel A | Dua tabular terpisah; tabel tidak lagi menyamping. |
| Tabel 4 SD dalam kurung | Kolom "Placebo SD" tanpa kurung, terpisah dari "CV3 SE". |
| Tabel 6 p = 0,000 dari dua episode | Dicetak "<0.001" dengan catatan b bahwa itu bukan uji tingkat tujuh episode. Satuan campuran di Panel B tidak diubah (baris M-D tetap berlabel "count"). |
| "PAP v2 §12", "v1", "CW2", "B12" di tabel | Diganti rujukan ke Lampiran C dan istilah netral; label kandidat crosswalk di Tabel A3 menjadi A–H. |
| Gambar 1 | Satu halaman penuh, dua panel per baris. |
| Gambar 2 label menimpa penanda | Hitungan T dan C dipindah ke label sumbu. |
| Gambar A1 anotasi menimpa batang | Dipindah ke judul panel. |
| Gambar 3 versi per episode | Gambar 4 baru. |
| Tabel menyamping berhuruf kecil | Tabel 3 kini tegak; Tabel 6, A1–A4 masih menyamping (catatan jauh lebih pendek). |

## 3. ai-sweep
`ai_sweep.py main.tex`: 0 FAIL frasa stok; pemindai register (`PASSAGE_SCANNER`) tidak terpasang sehingga lapisan register dibaca manual (dua kalimat tentang dokumen dibuang, tiga klaim tanpa dasar dibuang: "small relative to what most data sets can detect", "one of the few sources", "widely used"). Tiga hipotesis plumbing dilaporkan, tidak dipotong (tanpa operator): baris 51 (paragraf status berinformasi-hasil di intro, diwajibkan mandat), baris 291 (perbandingan τ^A dengan plasebonya; subjeknya temuan), baris 466 (deviasi di Lampiran B). Billy yang memutuskan; entri lama di `main.keeps.md` tidak diubah.

## 4. Yang tidak terselesaikan dan risiko yang tersisa

1. HonestDiD per episode atau tanpa Palu tidak dijalankan: butuh skrip Stata baru di luar empat analisis yang dimandatkan. Bisa dikerjakan dengan entri log baru.
2. Rujukan untuk argumen arah bias dua estimator (Ding dan Li 2019) belum ada di bib terverifikasi.
3. Batas abstrak dan panjang World Development, kuartil SJR tahun pengiriman, dan deklarasi AI: belum.
4. Uji kehadiran aparat secara langsung (wasit §4.1) tidak dikerjakan; naskah menyatakannya tidak diuji. Ketersediaan butir pos polisi per gelombang PODES belum diverifikasi.
5. Tiga hipotesis plumbing ai-sweep menunggu putusan penulis.
6. Tabel 1 dan 2 masih ditulis tangan di `main.tex`.
7. `c00_master.sh` sudah memuat langkah c10 dan nama manifest baru tetapi tidak dijalankan ujung ke ujung dalam sesi ini (c02 tidak dijalankan ulang; c10, c05, c07 dijalankan satu per satu).
8. `sinkron_drive.sh` belum dijalankan; belum ada commit.

Risiko substantif sesudah revisi (penilaian jujur, Tier C):
- Lead per episode kini terbuka dan memperlemah klaim batas: pada Palu dan Sumatera Barat pasangan gempa melanjutkan gerak pra-gempa. Wasit yang keras bisa menyimpulkan tren paralel gagal pada episode yang menggerakkan rata-rata; tidak terjawab dengan PODES.
- Batas kenaikan yang tahan lintas prosedur hanya sekitar 125% dasar, wilayah yang tidak dibela siapa pun. Peluang desk-reject di World Development tetap nyata; kontribusi yang bertahan adalah validasi ukuran guncangan (empat dari tujuh episode) dan pernyataan terukur tentang apa yang bisa diidentifikasi sensus desa.
- Tanda negatif τ^A kini terbukti muncul juga pada plasebo pra-gempa, jadi tidak ada lagi petunjuk arah.
- Tahap pertama tidak teramati untuk Lombok, Palu, Cianjur; tumpang-tindih pandemi; satu responden ya/tidak per tiga tahun: tidak terjawab dengan data ini.
- Tidak siap untuk Tier B.
