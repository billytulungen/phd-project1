# Audit endogenitas dan ancaman identifikasi: spesifikasi utama A1

Tanggal: 15 November 2026. Sasaran: Tier B (JDE). Semua angka dari skrip yang dijalankan dan lognya (`d24`–`d33`, `m01`–`m02`); satuan poin persentase (pp) kecuali disebut lain. Selang = CV3 buang-satu-gempa, t(E*−1). Entri log deviasi: A1, D9, D10–D17.

Spesifikasi A1: satuan CAS26-R di KRB kelas 3–4 (46.882), perlakuan = gelombang pertama yang melihat MMI ≥ VI, pembanding = provinsi × gelombang yang sama, dCdH, paparan pertama (FE) utama. Hasil: semua sel ℓ=0 +2,63 [−3,25; 8,51]; aturan overlap ≥ 30 ℓ=0 −0,52 [−2,56; 1,51], ℓ=1 −1,77 [−4,13; 0,59]; dasar 6,0%. Desain praregistrasi (PAP v3): −0,23 [−4,87; 4,41].

"Gempa adalah peristiwa alam" bukan argumen identifikasi (CLAUDE.md Paper 1 §4): waktu gempa plausibel acak terhadap kalender sensus; lokasi tidak; intensitas di dalam satu gempa ditentukan jarak, kedalaman, dan tanah, yang berkorelasi dengan pesisir, lembah, dan kota.

## Ringkasan status

| # | Ancaman | Arah bias | Bukti di tangan | Remedi dengan data yang ada | Status |
|---|---|---|---|---|---|
| 1 | Seleksi lokasi guncangan | Searah beda tren wilayah rawan vs lainnya; tidak diketahui ex ante | Keseimbangan 2005 dalam provinsi: \|nd\| maks 0,19, uji gabungan p 0,22 (`d24_keseimbangan_2005_v3.csv`); tanpa provinsi s.d. 0,42. Plasebo ambang (D13): pita V vs belum ≥ V, ℓ=0 +0,32 [−0,64; 1,28], ℓ=1 −0,48 [−2,37; 1,41], 4.473 satuan, 40 gempa. Rata-rata sebaran pengacakan waktu +0,13 / +0,69 (overlap) | Pembatasan KRB 3–4; pembanding provinsi × gelombang; plasebo ambang. Rekentering Borusyak–Hull: rencana tertulis, belum dijalankan | Sebagian |
| 2 | Pra-tren diferensial dan regresi ke rata-rata | Negatif bila T mulai lebih tinggi lalu turun | Plasebo e=−2 +1,74 [−1,73; 5,21] (overlap): T sudah turun relatif C sebelum gempa, lebih besar dari efek ℓ=0. Daya Roth: tren 2,18 pp/gelombang terdeteksi hanya 50%. HonestDiD M̄=1: ℓ=0 [−6,41; 4,69], ℓ=1 [−7,74; 3,62]. D15 (pembanding disamakan status luaran pra): ℓ=0 +0,05 [−1,26; 1,35], ℓ=1 −0,84 [−2,68; 1,01] | D15; HonestDiD; daya uji | Sebagian (tidak bisa dibuktikan; tanda negatif tidak bisa dibedakan dari lanjutan tren) |
| 3 | Guncangan bersamaan (COVID 2021; tsunami/likuefaksi; bantuan) | Negatif untuk kohort 2021 bila pandemi menurunkan laporan secara proporsional | D16a tanpa kohort 2021: −0,14 [−2,11; 1,83], −1,30 [−4,58; 1,98]; D16b tanpa gelombang 2021: −0,35 [−2,51; 1,81], −2,13 [−4,93; 0,66]. Tanpa Palu −0,16 / −1,24; tanpa Lombok −1,00 / −2,22 | D16; buang-satu-gempa | Sebagian (interaksi pandemi × rekonstruksi tak teruji; tsunami dan bantuan = bagian dari perlakuan → limitasi) |
| 4a | Patahan kuesioner: formulir nagari/jorong Sumbar 2011 | Positif bagi satuan yang gelombang sesudahnya menggabung banyak responden | TERVERIFIKASI dari PDF kuesioner dan berkas mentah: butir 1101a sama bunyinya di formulir nagari dan jorong; 648 nagari + 3.631 jorong di 11 kabupaten (1302–1312); nilai nagari = "ada di salah satu jorong" untuk 648/648. 346 dari 599 satuan berpindah dan 11 dari 11 pembanding sel Sumbar 2011 memakai formulir ini. Satuan formulir nagari 4,2 → 7,0 → 5,0% (2008, 2011, 2014) vs formulir desa 1,9 → 2,0 → 3,5%. BELUM TERVERIFIKASI: apakah gabungan itu aturan BPS atau penyuntingan; besar efek formulir | D10: luaran 2011 formulir nagari dikosongkan → sel gugur di ℓ=0: −0,52 [−2,74; 1,69]; ℓ=1 tidak tersentuh (2008→2014) | Ditangani untuk ℓ=0; ℓ=1 lewat aturan overlap |
| 4b | Patahan DKI 2008→2011 | — | 4,5% dan 3,0% (2005, 2008), lalu 18–27%; provinsi lain 2–4%. Penyebab BELUM TERVERIFIKASI | DKI dikeluarkan seluruhnya (sudah sejak d10) | Ditangani dengan pengecualian; sebabnya limitasi |
| 4c | Jendela ingatan vs waktu gempa | Menuju nol untuk efek yang selesai sebelum jendela dibuka | Jendela dibuka 1,6–28,9 bulan sesudah gempa (median 8,2); gempa yang memotong jendela/ambigu ≤ 61 hari dibuang (d10) | Sudah di desain | Ditangani; efek bulan-bulan pertama = limitasi |
| 4d | Pelaporan kepala desa berubah sesudah bencana | Dua arah | D14: berbatasan laut +0,33 [−1,46; 2,12]; status kelurahan −0,16 [−0,33; 0,00] (±4 satuan); pencurian −1,15 [−5,36; 3,06]; penganiayaan +0,31; perampokan −0,52: tidak ada pergeseran serentak. Luaran kosong +0,72 (SE 1,17). Desa melaporkan gempa +22,1 [8,9; 35,3] | D14 | Sebagian (perubahan definisi "perkelahian massal" di kepala responden tidak bisa dilihat → limitasi) |
| 5 | Positivitas/overlap (Sumbar 2011) | Satu sel menentukan tanda | 599 berpindah vs 11 pembanding; bobot dCdH 19,7% vs TWFE 0,7%; kontras +15,4. FAKTA BARU: 11 dari 11 pembanding itu sendiri terguncang MMI 5,65–5,99 oleh gempa yang sama (median 5,80), semuanya < 50 km dari satuan berpindah | Aturan overlap ≥ 30; D11a (pita V) dan D10 membuang sel yang sama dengan alasan yang tidak memakai luaran | Ditangani |
| 6 | Limpahan/SUTVA; carryover | Negatif bila konflik pindah ke pembanding; positif bila bantuan menenangkan | D11a pita V: −0,41 [−2,69; 1,88], −1,86 [−4,13; 0,42]; D11b 25 km: −0,39 [−2,75; 1,98], −2,00; D11c 50 km: +0,19 [−2,61; 3,00], −1,94. FE menyensor pada guncangan berikutnya; AB di samping (ℓ=1 −0,21 [−4,37; 3,95]) | D11 | Sebagian (limpahan seprovinsi tidak terhapus → limitasi) |
| 7 | Komposisi/atrisi | Tidak diketahui | Atrisi crosswalk 0,31%; luaran kosong tidak berbeda (p ≥ 0,31, D9 f); falsifikasi pesisir/kelurahan ≈ 0 | D9, D14 | Ditangani |
| 8 | MMI dimodelkan (galat klasifikasi) | Tidak bertanda (perlakuan biner: bukan galat klasik, tidak boleh klaim atenuasi) | SD ShakeMap untuk satuan 5,5–6,5: median 1,3 MMI. D12 (≥ 6,5 vs < 5,5): +0,17 [−3,12; 3,46], ℓ=1 −1,82 [−5,37; 1,74]; 1.234 dari 3.043 satuan dibuang, E* = 10 | D12; cek manipulasi +22 pp | Sebagian (kerusakan tidak teramati untuk kebanyakan gempa → limitasi) |
| 9 | Guncangan berulang | Mencampur efek | FE (sensor) vs AB | Sudah di desain | Ditangani |
| 10 | Sedikit guncangan efektif | Selang terlalu sempit | E* = 17 dari 41 gempa. CV3 t(16). D17 pengacakan waktu antargempa (2.000 permutasi): p 0,61 (ℓ=0), 0,30 (ℓ=1) overlap; 0,23 / 0,41 semua sel | CV3 + RI waktu | Sebagian (ketergantungan antargempa segelombang; pertukaran waktu antargempa adalah asumsi) |
| — | Kausalitas terbalik | — | Konflik tidak menyebabkan gempa; intensitas dimodelkan tanpa informasi desa; laporan kerugian hanya dipakai sebagai tahap pertama | — | Tidak relevan untuk perlakuan |
| — | Desain berinformasi hasil | Tidak bertanda | A1 diputuskan sesudah D8c; aturan overlap ditulis sesudah sel Sumbar diketahui; alasan pengukuran dan pita V dicari karena sel itu sudah dicurigai | Diungkap di naskah; hasil praregistrasi selalu berdampingan | Limitasi |

## Apa yang berubah karena remedi

Tidak ada remedi yang menghasilkan efek yang bisa dibedakan dari nol, dan tidak ada yang menggeser bacaan. Yang berubah adalah dasar untuk memilih kolom utama: sel Sumbar kohort 2011 kini gugur karena tiga alasan yang masing-masing tidak memakai luarannya (11 pembanding; kesebelas pembanding itu terguncang 5,65–5,99 oleh gempa yang sama; formulir pencacahan 2011 berbeda). Kolom "semua sel" (+2,63) karena itu tidak mengidentifikasi efek pada ℓ=0. Dengan aturan overlap, ℓ=0 berada di antara −0,52 dan +0,19 di semua remedi (batas atas selang 1,35–3,46), ℓ=1 antara −2,13 dan −0,84; semua selang memuat nol. Separuh tanda negatif ℓ=1 hilang bila pembanding disamakan status luaran pra (regresi ke rata-rata).

## Limitasi yang tersisa (masuk naskah §6.11)

1. Tren paralel tidak bisa diuji pada besaran yang relevan; satuan terguncang sudah turun relatif pembandingnya sebelum gempa (+1,74), dan estimasi lebih kecil daripada lanjutan tren itu. Efek dibatasi, tidak ditandai.
2. Lokasi tidak acak; rekentering belum dijalankan.
3. COVID × rekonstruksi (Lombok, Palu) tidak teruji dengan sensus; tsunami, likuefaksi, bantuan = bagian dari estimand.
4. Besar efek formulir nagari tidak diketahui; sel dikeluarkan, bukan dikoreksi. Sebab patahan DKI tidak diketahui.
5. Limpahan seprovinsi.
6. MMI dimodelkan; kerusakan tidak teramati untuk kebanyakan gempa.
7. Luaran = satu jawaban ya/tidak tentang 12 bulan, tiap 3–4 tahun; efek sebelum jendela dibuka tak terlihat; perubahan definisi di kepala responden tak terlihat.
8. 17 gempa efektif; ketergantungan antargempa.
9. Spesifikasi utama dan aturan overlap dipilih sesudah hasil terlihat.

## Tujuh pertanyaan swa-audit (Nasrudin slide 32)

1. Pertanyaan: apa yang terjadi pada konflik komunal desa sesudah guncangan gempa kuat.
2. Estimand: efek rata-rata guncangan ≥ VI pertama pada satuan terguncang di KRB 3–4, pada gelombang sensus pertama dan kedua sesudah gempa (bobot per satuan); praregistrasi: rata-rata tujuh gempa berbobot sama, ≥ VII vs IV–V.
3. Data: PODES tujuh gelombang, satuan garis keturunan 2005 (Cassidy), ShakeMap; DKI dan satuan pra-panel dibuang.
4. Variasi pengidentifikasi: waktu gempa terhadap kalender sensus, di dalam provinsi dan kelas bahaya; 41 gempa, 17 efektif.
5. Tak teruji: tren paralel sesudah gempa; tidak adanya guncangan lain yang datang bersama gempa; kestabilan pelaporan.
6. Diagnostik terpenting: plasebo e=−2 dan dayanya; tabel sel overlap; plasebo ambang; donat.
7. Generalisasi: desa Indonesia di zona bahaya sedang/tinggi, 2005–2024, jendela 2–29 bulan dan satu gelombang berikutnya.

## Penilaian tingkat (jujur)

Belum Tier B. Desainnya kini kredibel sebagai nol berbatas (batas kenaikan 25% dasar di bawah tren paralel; 78% dasar bila pelanggaran sebesar perubahan pra terbesar), tetapi (i) spesifikasi utama dipilih sesudah hasil, (ii) pra-tren searah dan lebih besar dari efek, (iii) tidak ada bukti mekanisme. Siap untuk Tier C (mis. World Development; kuartil SJR tahun kirim belum dicek). Tiga hal yang paling menaikkan peluang ke Tier B: (1) rekentering Borusyak–Hull dengan inferensi randomisasi (menjawab seleksi lokasi dengan desain); (2) luaran bertanggal (SNPK, ACLED, per sumber) sebagai validasi luaran dan untuk jendela 0–12 bulan; (3) PAP baru yang membekukan A1 + aturan overlap + remedi sebelum data PODES berikutnya atau sebelum rekentering dijalankan.
