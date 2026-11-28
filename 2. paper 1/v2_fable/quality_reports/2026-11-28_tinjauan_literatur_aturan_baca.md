# Tinjauan literatur: aturan baca klaim kausal D140

Tanggal: 28 Nov 2026. Pemicu: pertanyaan Billy, "siapa yang buat aturannya, dan bagaimana kalau sesuai literatur?", lalu "cek kembali secara deep seluruh literature yang ada tanpa terkecuali".

## Asal aturan

Bunyi aturan D140: "klaim kausal hanya bila RF PU040 spek 2 P6 p RI < 0,05 DAN tanda sama tanpa 2021 dan tanpa Palu".

- Aturan ini dirumuskan Claude saat menulis entri D140, pukul 07:31, sebelum kode dibuat.
- Penilaian eksternal hanya meminta tiga sampel ditampilkan dalam satu tabel. Penilaian itu tidak merumuskan aturan klaim.
- Billy tidak pernah menyetujui bunyi aturan ini kata per kata.

## Cakupan penyisiran

Total 1.145 berkas disaring: 747 PDF (seluruh folder `5. main literature` kecuali `_duplikat_versi_lain`) dan 398 berkas cache markdown.

| Kelompok | Folder | Disaring | Relevan |
|---|---|---|---|
| A | 03 Metodologi | 80 | 24 |
| B | 09, 11, 12, 99 | 43 | 20 |
| C | 10 Buku teks | 30 | 18–20 |
| D | 01 Bencana | 182 | 115 (81 kuat) |
| E | 02, 06, 07 | 120 | 46 |
| F | 04, 05 | 226 | 50 |
| G | 08 + cache markdown | 464 | 21 (388 duplikat PDF) |

Catatan cakupan:
- PDF pindaian sudah di-OCR: Skidmore & Toya 2002, Pande 2003, Redding 2020, dan Fearon & Laitin 2003.
- Wald 1999 tersedia lewat cache markdown.
- Tidak disaring: 45 berkas `_duplikat_versi_lain`, karena isinya versi lain dari PDF yang sudah ada. Chicago Manual of Style edisi 18 juga tidak disaring, karena berupa pindaian 1.208 halaman; edisi 17 disaring.
- Ledger per berkas dan temuan dengan kutipan ada di `lit_aturan_baca_20261128/`. Kutipan yang dipakai di bawah sudah dicek ulang ke teks sumber (lihat kolom "cek").

## Temuan

| No | Temuan | Sumber (hlm PDF) | Cek |
|---|---|---|---|
| 1 | Kausalitas berasal dari desain, bukan signifikansi. Tidak ada satu sumber pun yang menjadikan p < 0,05 syarat tafsiran kausal. | Verbeek 2017 hlm 77 ("statistical tests provide very little guidance"); Angrist & Pischke 2009 hlm 26–27, 32; Cunningham 2021 hlm 177; Wooldridge 2010 hlm 919; Heckman & Pinto 2022 hlm 3; Borusyak & Hull 2023 hlm 12, 22 | Verbeek, Cunningham: agen |
| 2 | Signifikansi dipakai sebagai bukti bahwa efek ada. | Angrist & Pischke 2015 hlm 59; Roth et al. 2023 hlm 21; Bellemare 2020 hlm 16 dan 2022 hlm 27; Imbens 2021 (untuk null berprior kuat, p kecil "necessary") | Roth, Bellemare, Imbens: dicek |
| 3 | Untuk pertanyaan estimasi, yang dilaporkan adalah besaran, ketidakpastian, dan kekokohan identifikasi; p "essentially irrelevant". | Imbens 2021 (cache md, bag. estimasi); ASA lewat Wasserstein & Lazar 2016, dikutip Imbens | dicek |
| 4 | Ambang 0,05 adalah konvensi. Yang krusial adalah aturan ditetapkan lebih dulu. | Huntington-Klein 2021 hlm 70 cat. 28; Greene 2018 hlm 158 ("decided upon in advance") | Greene: dicek |
| 5 | Hasil tak presisi bukan nol. Dengan daya rendah, hasil tak signifikan tidak informatif. | Angrist & Pischke 2015 hlm 61, 162 (RF kecil, bukan RF tak presisi); Abadie 2020 hlm 200; Imbens 2021 ("true zeros"); Glewwe & Todd 2022 hlm 377 (MDE) | AP, Abadie: dicek |
| 6 | Konsistensi desain guncangan butuh banyak guncangan yang tidak terkonsentrasi. | Borusyak & Hull 2023 hlm 17 ("a large number of exogenous shocks is essentially necessary"); Ahlfeldt et al. 2017 hlm 21–22 (≤ 5 area perlakuan membuat SD > rata-rata) | dicek |
| 7 | RI memberi cakupan yang benar pada sampel hingga, tetapi untuk sharp null. Selang diperoleh lewat inversi uji. | Borusyak & Hull hlm 18, cat. 27, 29, 31 | hlm 18 dicek |
| 8 | Lolosnya uji keseimbangan, plasebo, atau pra-tren bukan bukti eksogenitas. | Borusyak & Hull hlm 24 cat. 36; Roth 2022; Roth et al. 2023 hlm 2; de Chaisemartin & D'Haultfœuille 2026 hlm 40 | agen |
| 9 | Membuang satu peristiwa adalah sensitivitas yang dilaporkan, bukan gerbang biner. Tanda dari sub-estimasi yang tak presisi lemah sebagai bukti. Tanda yang berbalik bisa berarti heterogenitas. | Wooldridge 2018 hlm 157, 340, 673; Huntington-Klein hlm 240; Goodman-Bacon hlm 3; Goldsmith-Pinkham et al. hlm 15, 19; Barone & Mocetti 2014 hlm 2; Voth (Bisin & Federico 2021) hlm 298 ("reverse p-hacking") | Wooldridge, Voth: dicek |
| 10 | Preseden bencana untuk dominasi satu peristiwa: laporkan, lalu persempit klaim. | Belloc et al. 2016 hlm 24 (gempa 1117 "a strong driver", tanda tetap); Cavallo et al. 2013 hlm 2 (efek dari "two events" yang diikuti revolusi; klaim umum dicabut); Lu et al. 2023 hlm 9; Nardulli et al. 2015 lewat Koubi 2019 | Belloc, Cavallo: dicek |
| 11 | Guncangan bersamaan diperlakukan sebagai keputusan desain ex ante atau sensitivitas, tidak pernah sebagai gerbang. Argumen "rata-rata hilang" butuh sampel besar. | Nunn & Qian 2014 hlm 9; Muñoz-Morales & Singh 2023 hlm 3; Becerra et al. 2014 hlm 15 cat. 11; Rambachan & Roth hlm 30 | agen |
| 12 | Praktik terbitan lebih longgar daripada aturan D140: p < 0,10 sering diterima, null ditulis "no effect", leave-one-out dilaporkan hanya bila lolos. | Bazzi & Gudgeon 2020 hlm 61–62; Amarasinghe et al. 2026 hlm 25; Olken 2007; Logan 2017; Porcelli & Trezzi 2019 | Bazzi & Gudgeon: dicek |

## Koreksi atas jawaban Claude sebelumnya

1. "Hanya Borusyak & Hull yang ada di folder" itu keliru. Imbens 2021 dan Abadie 2020 ada di cache markdown. Wasserstein & Lazar 2016 dikutip oleh Imbens dan Verbeek. Young 2019 dikutip oleh Cunningham. Olken 2015 dikutip oleh Glewwe & Todd. Amrhein, Greenland & McShane 2019 tidak ada.
2. "−2,79 tetap estimasi kausal" terlalu kuat. Yang benar: uji sharp null-nya sah untuk sampel hingga. Tetapi estimasi rata-rata per gempa bersandar pada sekitar 10,7 rangkaian efektif, dengan Palu memegang 25%. Itu persis kondisi yang diperingatkan Borusyak & Hull di hlm 17.
3. Bellemare, standar penulisan proyek ini, memang mengaitkan "evidence of a causal effect" dengan penolakan H0. Artinya, aturan D140 tidak bertentangan dengan Bellemare. Yang tidak cocok dengan literatur yang lebih luas adalah labelnya, "klaim kausal", untuk sesuatu yang sebenarnya klaim bahwa efek berarah itu ada.

## Bunyi aturan yang sesuai literatur (D140a, dicatat 28 Nov 2026 13:40; hasil q21b di log deviasi)

- (a) **Tafsiran kausal estimand** ditentukan oleh uji desain: keseimbangan, lead, dan proses. Semuanya lolos, dengan catatan daya.
- (b) **Klaim efek berarah** dibuat bila uji RI untuk β = 0 menolak pada 5% yang sudah ditetapkan. Selain itu, RF dilaporkan dengan selang RI hasil inversi uji.
- (c) **Sensitivitas** tanpa 2021 dan tanpa Palu dilaporkan beserta selangnya. Bila arah utama hanya ada karena satu gempa atau satu gelombang, klaim dipersempit.
- (d) **Hasil nol** informatif hanya untuk rentang yang disingkirkan selang.

Usulan ini tidak mengubah ambang, spesifikasi, maupun vonis q21. Karena hasilnya sudah terlihat, D140a hanya mengubah label dan menambah pelaporan.

## Vonis q21 menurut bacaan literatur

Bacaan literatur tidak mengubah substansi vonis. Tidak ada bukti efek berarah: p RI 0,534, MDE 11,5. Kerapuhan terhadap Palu dan 2021 dilaporkan sebagai sensitivitas. Sub-estimasinya pun tak presisi (SE sekitar 2,8–3,0), jadi pembalikan tanda tidak bisa dibaca sebagai bukti efek berlawanan.

Estimasi nasional (U0) nyaris nol, dengan selang IV [−1,96; 2,61]. Ini satu-satunya hasil nol yang bisa disebut informatif.

## Selang RI RF (q21b, D140a hasil)

Selang 95% hasil inversi uji, per 1 SD stok, spesifikasi 2. Model nolnya efek aditif konstan.

| Sampel | PU040 (utama) | U0 nasional |
|---|---|---|
| 2011–2024 | [−7,23; 5,06] | [−1,61; 1,88] |
| Tanpa 2021 | [−3,75; 7,89] | [−1,62; 2,96] |
| Tanpa Palu | [−3,94; 6,37] | [−0,98; 2,16] |

Semua selang memuat nol dan saling tumpang tindih. Pembalikan tanda pada sampel tanpa 2021 dan tanpa Palu masih berada di dalam ketidakpastian.
