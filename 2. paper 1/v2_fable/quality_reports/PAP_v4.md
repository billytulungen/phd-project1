# Pre-Analysis Plan v4: Earthquakes and Communal Conflict: Evidence from Indonesian Villages

Dibekukan 15 November 2026 atas instruksi Billy ("Bekukan PAP v4"), oleh Claude atas delegasi. Hash SHA-256 berkas ini dicatat di `PAP_v4.sha256` sebelum kode analisis baru ditulis. Kode yang menjalankan §4 dan §5 memeriksa hash itu, lalu hash kodenya sendiri dicatat di `PAP_v4_kode.sha256` sebelum dijalankan. PAP_v2.md, PAP_v3.md, dan PAP_bulanan_v1.md tidak diubah.

Tujuan PAP ini dua:
1. mengunci spesifikasi utama A1 dan himpunan uji ancaman yang sudah dijalankan, supaya tidak ada varian baru sesudah ini;
2. mempraregistrasi dua analisis yang belum dijalankan: resentering waktu gempa (§4) dan uji pelaporan PODES terhadap SNPK (§5).

## 0. Yang sudah terlihat sebelum pembekuan

PAP ini ditulis sesudah banyak hasil terlihat. Semua yang di bawah ini sudah diketahui dan diungkapkan di naskah:

- Hasil PAP v3 (≥ VII, episodik, seluruh Indonesia): τ = −0,23 pp [−4,87; 4,41].
- D3–D8c: kisi paparan dan sebelas estimator (0 sel lolos sebagai bukti kausal).
- A1 dan D9 (`log_deviasi_v3.md`). dCdH-P paparan pertama:
  - semua sel: ℓ=0 +2,63 [−3,25; 8,51], ℓ=1 +2,90 [−6,11; 11,91];
  - aturan overlap ≥ 30: ℓ=0 −0,52 [−2,56; 1,51], ℓ=1 −1,77 [−4,13; 0,59];
  - plasebo e=−2 (overlap) +1,74 (p 0,30).
- D10–D17 (uji ancaman, `endogenitas_v3.md`), termasuk D17: permutasi label kohort antargempa, rata-rata sebaran +0,13 (ℓ=0) dan +0,69 (ℓ=1) dengan overlap, p 0,61 dan 0,30.
- Desain bulanan (`PAP_bulanan_v1.md` beserta amandemen per sumber):
  - SNPK +0,96 [−1,54; 3,46];
  - ACLED +0,48 [−0,33; 1,28];
  - menurut aturan bacanya, keduanya tidak kausal.

Yang BELUM terlihat:
- sebaran tarikan resentering waktu kontinu (§4) dan statistik apa pun yang dihitung darinya;
- luaran SNPK yang dipasangkan ke satuan CAS26-R dan gelombang PODES (§5).

Angka SNPK yang sudah terlihat: jumlah kejadian per provinsi × tahun, tanpa paparan, dan rentang tanggal per provinsi.

## 1. Spesifikasi utama (A1, dikunci)

| Unsur | Isi |
|---|---|
| Populasi | Satuan CAS26-R yang mayoritas desa anggotanya berada di kelas KRB PVMBG 3 atau 4 (46.882 satuan). DKI dan satuan tanpa geometri dikeluarkan (d10). |
| Perlakuan | Gelombang PODES pertama yang melihat guncangan MMI ≥ VI sejak pencacahan 2005. Ini desain paparan pertama (FE): satuan disensor pada gelombang yang melihat guncangan ≥ VI berikutnya. Aturan waktu d10: guncangan yang memotong jendela ingatan atau ambigu ≤ 61 hari membuat satuan dibuang. Satuan yang terguncang ≥ VI dari April 2001 sampai pencacahan 2005 + 61 hari juga dibuang. |
| Pembanding | Satuan yang belum terguncang, di provinsi yang sama dan pada gelombang yang sama. |
| Luaran | Indikator perkelahian massal dalam 12 bulan sebelum pencacahan (`conf_any`). |
| Estimator | dCdH DID_ℓ dengan sel provinsi (`dcdh_g`, d31; setara Callaway–Sant'Anna belum-terguncang di dalam provinsi). |
| Horizon | ℓ = 0 (gelombang pertama sesudah guncangan) dan ℓ = 1. |
| Inferensi | CV3 buang-satu-gempa, t(E*−1), E* = 17. |
| Kolom utama | Aturan overlap: sel provinsi × kohort dengan < 30 pembanding teramati pada F−1 dikeluarkan. Kolom semua sel selalu dilaporkan di sampingnya. |

Alasan kolom utama. Aturan overlap hanya membuang sel Sumatera Barat kohort 2011, dan ada tiga alasan desain yang tidak memakai luaran:
1. Positivitas: 599 satuan berpindah lawan 11 pembanding.
2. Kesebelas pembanding itu sendiri terguncang MMI 5,65–5,99 oleh gempa yang sama.
3. Sel itu dicacah dengan formulir nagari/jorong di 11 kabupaten.

Aturan ini dirumuskan sesudah D8c terlihat. Urutan itu diungkapkan di naskah, dan kedua kolom selalu tampil.

Desain menyerap (AB) dan TWFE studi peristiwa-P dilaporkan di samping, tanpa mengubah kolom utama.

## 2. Uji ancaman yang dikunci (sudah dijalankan; tidak ada varian baru)

| Kode | Analisis |
|---|---|
| D9 | Keseimbangan, pra-tren beserta daya Roth, HonestDiD, overlap, bobot, tren bersyarat, atrisi |
| D10 | Luaran formulir nagari Sumbar 2011 dikosongkan |
| D11 | Donat pembanding: pita V, 25 km, 50 km |
| D12 | Donat ambang: ≥ 6,5 vs < 5,5 |
| D13 | Plasebo ambang pita V |
| D14 | Luaran falsifikasi |
| D15 | Pembanding disamakan status luaran pra |
| D16 | COVID: tanpa kohort 2021, tanpa gelombang 2021 |
| D17 | Permutasi label kohort antargempa |

Hasilnya dilaporkan seperti di `endogenitas_v3.md`. Pita, jarak, dan lebar yang sudah dipakai tidak boleh diganti, dan tidak ada pita, jarak, atau lebar lain yang diuji.

## 3. Aturan tafsir untuk A1 dan untuk §4

Efek dinyatakan kausal hanya bila keempat syarat ini terpenuhi pada kolom utama:
1. Selang 95% dari resentering waktu (§4) tidak memuat nol, dan p randomisasi < 0,05.
2. Plasebo terekentering e = −2 tidak berbeda dari nol (p > 0,10).
3. Batas ekuivalensi plasebo θ* = |π| + t₀,₉₅·SE lebih kecil dari |τ|.
4. Tanda τ tetap ketika gempa mana pun dibuang (CV3).

Bila syarat 1 terpenuhi tetapi ada syarat lain yang gagal, hasilnya disebut "bukti awal", dan syarat yang gagal disebut. Bila syarat 1 gagal, laporkan estimasi, selang, dan rentang efek yang tersingkir (nol berbatas), tanpa kalimat "tidak ada efek".

## 4. Resentering waktu gempa (Borusyak dan Hull 2023), belum dijalankan

**Gagasan.** Lokasi dan jejak guncangan setiap gempa ditentukan geologi, jadi tidak acak. Waktunya, pada skala bulan dan tahun, dianggap tidak bisa diramalkan.

**Asumsi.** Untuk setiap episode e, tanggal terjadinya bisa dipertukarkan secara seragam dalam ruang [1 Jan 1990, 1 Jan 2025), dengan jejak satuan dan MMI tetap. Tren luaran yang berkorelasi dengan lokasi rawan tidak lagi membiaskan estimasi, karena paparan harapan menyerap kecenderungan satuan untuk terguncang.

1. **Katalog.** Semua 153 episode di `c11_episode_CAS26.parquet` (April 1990–September 2024). Jejaknya adalah semua baris satuan × episode dengan MMI ≥ VI di `d01_guncangan_v3.parquet`, dibatasi ke populasi A1. Episode adalah klaster gempa utama dan susulan yang sudah ada. Satu episode digeser utuh: tanggal utama, awal, dan akhir bergeser dengan offset yang sama.

2. **Tarikan.** B = 1.000, seed 20261115. Tanggal utama baru setiap episode ditarik seragam dalam ruang di atas, independen antarepisode. Bila awal atau akhir yang tergeser jatuh di luar ruang, seluruh episode dililitkan (dikurangi panjang ruang), seperti proyek 13.

3. **Penugasan ulang.** Untuk setiap tarikan, panel A1 dibangun ulang dengan aturan d10 yang persis sama: wave_seeing, ambigu ±61 hari, memotong jendela ingatan, pembuangan pra-panel April 2001–pencacahan 2005 + 61 hari, paparan pertama, dan sensor pada guncangan berikutnya. Luaran teramati Y (`conf_any` tanpa sensor) ditahan tetap, sesuai hipotesis nol tajam. Statistik dihitung ulang dengan `dcdh_g`, sel provinsi, minc 0 dan 30, ℓ = 0, 1, dan plasebo 1.

4. **Cek identitas.** Tarikan dengan offset nol harus mereproduksi `d24_utama_v3.csv` sampai 1e-6. Kalau tidak, skrip berhenti.

5. **Estimasi terekentering.** τ_rc(ℓ) = τ̂(ℓ) − rata-rata_b τ̂_b(ℓ), dan sama untuk plasebo π_rc.
   - p randomisasi = pangsa tarikan dengan |τ̂_b − m| ≥ |τ̂ − m|, dengan m = rata-rata tarikan.
   - Selang 95% = τ_rc ± t₀,₉₇₅(E*−1) · SD_b. Ini aproksimasi normal di bawah nol, dan dilabeli begitu.
   - Dilaporkan untuk kolom overlap (utama) dan semua sel.
   - Selang CV3 untuk τ̂ tetap dilaporkan.

6. **Diagnostik sebelum membaca τ_rc.** Semuanya dihitung dari tarikan perlakuan saja, tanpa Y, dan dicetak lebih dulu di log:
   - μ_i = peluang satuan menjadi satuan berpindah (G > 0) di atas tarikan, beserta sebarannya;
   - pangsa varians terpusat V_c = Σ_i Var_b(1[G_b,i > 0]) / Σ_i (1[G_i > 0] − rata-rata)²;
   - keseimbangan kovariat 2005 (D9 a1, di dalam provinsi) terhadap 1[G > 0] dan terhadap 1[G > 0] − μ_i.

   Gerbang: bila V_c < 0,05, resentering dinyatakan tidak informatif. Estimasinya tetap dilaporkan di lampiran, tetapi tidak dipakai untuk syarat 1 di §3.

   Daya: 2,8 · SD_b dilaporkan sebagai efek terkecil yang terdeteksi (MDE) dan dibandingkan dengan rata-rata dasar 6,0%.

7. **Tidak dijalankan.** Resentering ruang, yaitu menggeser lokasi rekahan di zona sumber dengan GMPE. Alasannya: asumsi bahwa lokasi rekahan acak di dalam zona lebih lemah daripada asumsi waktu acak, dan mesinnya belum dibangun pada satuan CAS26-R. Desain menyerap (AB) juga tidak diresentering.

## 5. Uji pelaporan: PODES terhadap SNPK, belum dijalankan

**Ancaman yang dijawab.** Ancaman 4d: kepala desa mengubah cara melaporkan perkelahian massal sesudah gempa.

**Luaran pembanding.** S_iw = 1 bila SNPK mencatat ≥ 1 kejadian `jenis_kek` = 1 (konflik) yang kode kecamatannya (`kodebpskec1`, bukan 0) sama dengan salah satu kode kecamatan satuan i pada gelombang w, dengan tanggal kejadian dalam jendela ingatan [WIN_START_w, ENUM_START_w).
- Kode kecamatan satuan = 7 digit pertama kode desa anggotanya di crosswalk Cassidy pada gelombang w.
- S didefinisikan hanya bila provinsi satuan dicakup SNPK sepanjang jendela itu, menurut kodebpsprop dan tanggal minimum provinsi ≤ awal jendela. Itu berlaku untuk 18 provinsi PAP_bulanan_v1 pada gelombang 2008, 2011, dan 2014. Gelombang 2005 hanya berlaku bila provinsi tercakup sejak ≤ April 2004. Di luar itu S kosong.

**Sampel bersama.** Satuan-gelombang A1 dengan Y dan S sama-sama teramati, dengan pola sensor FE yang sama.

**Estimasi.** Rumus A1 persis (dCdH-P, minc 0 dan 30, ℓ = 0, 1, plasebo 1) untuk tiga luaran pada sampel bersama:
- τ_Y (PODES);
- τ_S (SNPK);
- τ_gap, dengan luaran Y − S.

Inferensi CV3 buang-satu-gempa di dalam sampel bersama, t(E_s* − 1).

**Gerbang sebelum estimasi.** Hitung jumlah gempa penentu dan satuan berpindah di sampel bersama. Bila E_s* < 5 atau satuan berpindah < 100, hanya hitungan itu yang dilaporkan.

**Tafsir (dikunci).** τ_gap adalah perubahan diferensial pelaporan PODES relatif terhadap konflik yang tercatat SNPK. Uji ini deskriptif dan bersifat validasi, bukan klaim kausal.
- SNPK bersumber dari media, sehingga liputannya sendiri bisa berubah sesudah gempa.
- Kategori konflik SNPK lebih luas daripada perkelahian massal.
- Ketidakcocokan vintage kode kecamatan membuat S tercatat 0 secara keliru dengan peluang yang sama di T dan C.

Bila τ_gap berbeda dari nol (selang tidak memuat nol), ancaman 4d diperlakukan sebagai terbukti relevan. Bila tidak, ditulis bahwa uji tidak mendeteksi perubahan pelaporan, beserta selangnya.

## 6. Pedoman PODES 2011

Pencarian pedoman pencacahan untuk formulir nagari/jorong dan untuk DKI adalah verifikasi dokumen, bukan analisis. Hasilnya hanya mengubah teks pengukuran di naskah. Hasilnya tidak mengubah sampel atau spesifikasi di §1–§5.

## 7. Deviasi

Analisis apa pun di luar §1–§5 dicatat di `log_deviasi_v3.md` sebelum dijalankan dan dilaporkan apa pun hasilnya. Kesalahan kode yang ditemukan sesudah run diperbaiki agar sesuai PAP ini. Perbaikannya dicatat sebelum run ulang, dan hasil sebelum perbaikan tetap tercatat.
