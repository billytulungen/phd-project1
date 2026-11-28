# Hasil PAP v4 (15 November 2026)

PAP: `PAP_v4.md` (sha256 548f1983…, beku 07:48). Kode: `PAP_v4_kode.sha256`. Log deviasi: baris PAP v4, D18, dan koreksi d35 di `log_deviasi_v3.md`.

## 1. Resentering waktu gempa (§4, `d34_rekentering_waktu_v4.py`)

Lokasi dan jejak 153 episode ditahan tetap. Waktunya digeser seragam dalam [1990, 2025), lalu panel A1 dibangun ulang dengan aturan d10 per tarikan. Ada 1.000 tarikan, dan tarikan dengan offset nol mereproduksi d10 dan d24 persis.

**Diagnostik tanpa luaran:**
- V_c = 1,19, jadi gerbang lolos.
- μ satuan berpindah teramati 0,35, satuan lain 0,10.
- Tarikan rata-rata menghasilkan 5.430 satuan berpindah, sedangkan yang teramati 3.043.

Hasil dalam pp, dengan selang = τ_rc ± t(16)·SD tarikan:

| Kolom | Horizon | τ̂ | rata-rata tarikan | τ_rc | selang | p RI |
|---|---|---|---|---|---|---|
| overlap ≥ 30 (utama) | ℓ=0 | −0,52 | −0,08 | −0,45 | [−1,86; 0,97] | 0,44 |
| overlap ≥ 30 | ℓ=1 | −1,77 | −0,01 | −1,76 | [−3,47; −0,06] | 0,043 |
| overlap ≥ 30 | plasebo e=−2 | +1,74 | −0,12 | +1,86 | [0,27; 3,45] | 0,028 |
| semua sel | ℓ=0 | +2,63 | +0,11 | +2,52 | [0,44; 4,61] | 0,037 |
| semua sel | ℓ=1 | +2,90 | +0,27 | +2,63 | [−0,41; 5,67] | 0,082 |
| semua sel | plasebo e=−2 | +0,15 | −0,31 | +0,45 | [−1,78; 2,69] | 0,55 |

Bias lokasi yang dikoreksi resentering kecil, yaitu rata-rata tarikan yang mendekati nol. Yang berubah hanya inferensinya.

Aturan tafsir PAP v4 §3:

| Kolom | Syarat terpenuhi | Syarat gagal | Label |
|---|---|---|---|
| Overlap ℓ=1 | 1 (selang tidak memuat nol), 4 (tanda stabil) | 2 (plasebo p 0,028), 3 (θ* 3,17 > 1,76) | "bukti awal" |
| Semua sel ℓ=0 | 1, 2, 3 | 4 (tanda bergantung pada gempa 84, Sumbar 2009) | "bukti awal" |

Kolom semua sel bukan kolom utama.

## 2. Kepekaan D18 (`d34b_rekentering_kepekaan_v4.py`; dicatat sesudah d34 terlihat)

**(a) RI bersyarat.** Hanya 285 tarikan yang jumlah satuan berpindahnya dalam ±25% dari jumlah teramati. SD tarikan menyusut tajam ketika jumlah satuan berpindah membesar (ℓ=0 overlap: 0,95 → 0,42), jadi SD tanpa syarat terlalu kecil. Dengan syarat:

| Kolom | Horizon | τ_rc | selang | p |
|---|---|---|---|---|
| overlap | ℓ=1 | −1,83 | [−3,83; 0,17] | 0,070 |
| overlap | plasebo | +1,91 | [0,15; 3,67] | 0,032 |
| semua sel | ℓ=0 | +2,40 | [−0,47; 5,27] | 0,12 |

Selang setiap efek kini memuat nol, sedangkan plasebo tetap positif.

**(b) Keseimbangan acak.** Waktu gempa teramati tidak konsisten dengan waktu acak pada kovariat 2005. Uji gabungan p 0,015. Butir yang menonjol: pencurian p 0,006, penganiayaan p 0,001, perkelahian massal 2005 p 0,036, dan pesisir p 0,024. Satuan yang benar-benar terguncang dalam panel punya kejahatan dan konflik dasar yang lebih tinggi daripada yang diharapkan dari kecenderungan guncangannya.

**Bacaan.** Plasebo positif berarti satuan terguncang sudah turun sebelum guncangan. Bersama ketidakseimbangan kejahatan dan konflik dasar, polanya adalah regresi ke rata-rata. Angka negatif di ℓ=1 tidak bisa dipisahkan dari lanjutan tren itu. Kalau tren linear pra-guncangan diteruskan, tandanya bahkan berbalik. Klaim kausal tidak tercapai.

## 3. Uji pelaporan PODES vs SNPK (§5, `d35_snpk_pelaporan_v4.py`)

Sesudah koreksi cakupan (SNPK berakhir Desember 2014), sampel bersama hanya 349 satuan berpindah dari 15 gempa, dengan E_s* = 4. Gerbang gagal, jadi hanya hitungan yang dilaporkan. Ancaman 4d (perubahan pelaporan) tetap menjadi limitasi.

Run pertama memberi S = 0 palsu untuk 2018–2024. Hasilnya dicatat di log deviasi dan tidak dipakai.

## 4. Pedoman PODES 2011 (verifikasi dokumen)

Sumber utama:
- `0. dataset/podes/PODES/PODES 2011/PODES 2011 Nagari/Pedoman Pencacah Podes 2011.pdf`;
- `.../PODES 2011/Layout_Podes_2011.xls`, yang saya cek sendiri;
- Buku 3 Pedoman Pencacah PODES 2008 (Drive).

**Terverifikasi:**
- Pedoman pencacah 2011 tidak memuat aturan "nagari diisi dari rekap jorong", dan tidak memuat instruksi khusus untuk DKI.
- Responden nagari dan jorong diwawancarai terpisah.
- Formulir nagari 2011 hanya memuat ada/tidak dan penyelesaian. Rincian jenis, jumlah, dan korban hanya ada di formulir jorong.
- Layout pengolahan BPS, sheet "Jorong --> New Nagari", memetakan 1101a jorong ke 1301a "Keberadaan kejadian perkelahian massal" nagari baru. Keterangannya: "Conditional 1 == Jika 1 jorong berkode ada, maka di nagari dianggap ada". Ini aturan konstruksi data BPS, bukan aturan pencacahan, dan cocok dengan temuan 648/648.
- Pada 2014 susunannya terbalik: butir perkelahian massal ada di formulir nagari, dan formulir jorong tidak memuatnya.
- Definisi berubah secara nasional dari 2008 ke 2011. Penyebab yang disebut pada 2008: perebutan harta, kekuasaan, perempuan, ideologi, olahraga, keramaian. Pada 2011: saling ejek, salah paham, kenakalan remaja, dendam lama. Bunyi pertanyaan juga berubah dari "Apakah pernah terjadi … Ya/Tidak" menjadi "Kejadian … Ada/Tidak ada".

**BELUM TERVERIFIKASI:**
- apakah r1101a di berkas nagari mentah ditimpa dengan aturan agregasi itu;
- penyebab lonjakan DKI sejak 2011;
- definisi di pedoman 2014, karena pedomannya tidak ditemukan.

Yang perlu diminta ke BPS: Pedoman Pengawas dan Pedoman Pengolahan PODES 2011, serta Pedoman Pencacah PODES 2014.

**Implikasi untuk desain:**
- Perubahan definisi 2011 berlaku nasional, jadi diserap efek tetap provinsi × gelombang, kecuali dampaknya berbeda menurut ciri desa (misalnya perkotaan; satuan terguncang lebih perkotaan, +0,18 SD).
- Untuk Sumbar 2011, luaran sel nagari dibangun dari jorong, dan sumber butirnya berpindah lagi pada 2014. Ini alasan keempat untuk aturan overlap, sekaligus pembenaran D10.

## 5. Sumber pra-tren dan penanganan regresi ke rata-rata (D19, D20; `d36_regresi_rata_rata_v4.py`)

Keduanya deviasi yang dicatat sebelum kode ditulis (log deviasi, 09:01).

**D19 (diagnosis, penugasan teramati, CV3 t(16), overlap 30).** Level luaran sebelum guncangan (pp, berbobot dCdH):

| | F−2 | F−1 |
|---|---|---|
| Satuan berpindah | 7,97 | 6,04 |
| Pembanding sel | 5,19 | 5,06 |
| Kohort 2021: berpindah / pembanding | 13,14 / 5,94 | 9,15 / 7,85 |

Kalau pembanding disamakan status luaran F−2 (sel provinsi × status F−2):
- plasebo k=−2: −0,57 [−3,40; 2,26] (A1: +1,74);
- ℓ=0: −0,63 [−2,48; 1,22];
- ℓ=1: −1,89 [−4,17; 0,40], p 0,10, tanda stabil.

Plasebo A1 dibawa gempa 128 dan 129 (Palu), keduanya kohort 2021. Tanpa salah satunya, plasebo turun ke 0,67 atau 0,86.

**Bacaan.** Penurunan sebelum guncangan adalah regresi dari level F−2 yang tinggi, terpusat di kohort 2021.

**D20 (estimator D15 + resentering waktu, RI bersyarat, 285 tarikan, overlap 30).**
- ℓ=0: +0,10 [−1,46; 1,67], p 0,87.
- ℓ=1: −0,85 [−2,69; 1,00], p 0,26, tanda stabil.

Plasebo D20 tidak sah sebagai uji, karena sel disamakan pada Y_{F−1}.

Keseimbangan 2005 di dalam sel D20 GAGAL (gabungan p 0,035). Butir yang tidak seimbang: pencurian (z 2,90), penganiayaan (2,97), log penduduk (2,13), jumlah SD (2,01), pesisir (−1,98). Konflik 2005 seimbang (p 0,17). Satuan yang benar-benar terguncang dalam panel lebih padat, lebih banyak sekolah, dan lebih tinggi kejahatannya daripada yang dihasilkan waktu acak, juga di dalam sel provinsi × luaran tertunda. Ini ciri penugasan dengan sekitar 17 gempa efektif. Mengondisikan pada luaran tertunda tidak menghapusnya.

**Kurung** (aturan dipatok sebelum run). A1 = tren paralel, D20 = ketakbergantungan bersyarat luaran tertunda.

| Horizon | Kurung titik (pp) | Himpunan terbatas (pp) |
|---|---|---|
| ℓ=0 | [−0,47; 0,10] | [−2,21; 1,67] |
| ℓ=1 | [−1,83; −0,85] | [−3,83; 1,00] |

Dasar luaran ≈ 6,2 pp. Karena keseimbangan D20 gagal, aturan memberi: "kurung saja, dengan catatan ketidakseimbangan sisa". Tidak ada klaim efek.

Hasil yang bisa ditulis: di bawah salah satu dari dua asumsi identifikasi, kenaikan konflik lebih dari sekitar 1,0–1,7 pp (16–27% dasar) tersingkir pada horizon ℓ=0 dan ℓ=1. Penurunan lebih dari 2,2 pp (ℓ=0) atau 3,8 pp (ℓ=1) juga tersingkir. Rujukan kurung (Angrist dan Pischke 2009; Ding dan Li 2019) belum dicek ke teks aslinya.

## 6. ATT keseluruhan (D21; `d37_att_agregat_v4.py`, `d37_csdid_att_v4.do`)

ATT dCdH = rata-rata ℓ=0 dan ℓ=1, dibobot jumlah satuan berpindah. Satuan pp.

| Kolom | ATT | CV3 t(16) | Resentering bersyarat | Tanda buang-satu |
|---|---|---|---|---|
| overlap ≥ 30 (utama) | −1,09 | [−3,09; 0,92], p 0,27 | [−2,68; 0,53], p 0,15 | stabil |
| semua sel | +2,76 | [−4,48; 9,99], p 0,43 | [−0,69; 5,49], p 0,12 | tidak stabil (tanpa Sumbar 2009: −0,53) |

csdid (spesifikasi d30, klaster kabupaten, BUKAN tingkat penugasan):

| Sampel | ATT | Tp0 | Tp1 |
|---|---|---|---|
| Semua sel | +4,32 (p 0,062) | +2,95 (p 0,009) | +2,97 (p 0,30) |
| Tanpa Sumbar 2011 | −0,51 (p 0,56) | −0,12 | −1,68 (p 0,083) |

Satu-satunya angka positif yang signifikan adalah t=0 pada csdid semua sel dengan klaster kabupaten. Angka itu seluruhnya dibawa sel Sumbar 2011.

## 7. Estimator gabungan penanganan bias (D22; `d38_estimator_gabungan_v4.py`)

Estimator ini menggabungkan tiga hal:
- sel provinsi × status luaran F−2 (regresi ke rata-rata);
- penyesuaian regresi luaran untuk ke-13 kovariat 2005 (ketidakseimbangan sisa);
- resentering waktu dengan RI bersyarat (lokasi, sedikit guncangan).

Aturan berhentinya dicatat sebelum run: D22 adalah spesifikasi penanganan terakhir untuk PODES.

Kolom overlap ≥ 30 (utama), dalam pp:

| | τ_rc | Selang | p |
|---|---|---|---|
| Plasebo k=−2 | +0,81 | [−0,67; 2,29] | 0,22 |
| ℓ=0 | +0,04 | [−1,67; 1,74] | 0,96 |
| ℓ=1 | −1,45 | [−3,42; 0,51] | 0,14 |
| ATT | −0,63 | [−2,23; 0,98] | 0,37 |

Pra-tren kini lolos. Menurut PAP v4 §3, labelnya **nol berbatas**: efek di antara sekitar −3,4 dan +1,7 pp (dasar sekitar 6%).

Kolom semua sel (samping) tidak bisa dibaca:
- plasebo +4,73, p 0,004;
- tandanya berbalik tanpa gempa Sumbar 2009.
