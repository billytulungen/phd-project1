# Rencana: empat definisi paparan dan DiD yang sesuai (D3, eksploratif)

Tanggal: 13 Nov 2026. Permintaan Billy: "gunakan beberapa jenis exposure, misalnya first exposure, absorbing, non absorbing, episodic, lalu gunakan did". Status: analisis di luar PAP v3, label D3 eksploratif, dicatat di `log_deviasi_v3.md` sebelum dijalankan; tidak masuk aturan tafsir PAP dan tidak menggantikan τ.

## Tujuan

Menunjukkan apakah bacaan utama (efek terbatas, tanda tak tentu) bergantung pada cara paparan gempa didefinisikan, dengan estimator DiD yang asumsinya cocok dengan struktur tiap definisi, dan dengan setiap gempa ditempatkan terhadap tanggal pencacahan PODES.

## Aturan bersama (dipatok sebelum run)

- Satuan: CAS26-R dalam cakupan (70.126), tanpa DKI (ID31) dan tanpa satuan geo_src = none. Luaran `conf_any` (aturan ketat anggota); kosong tetap kosong.
- Guncangan: `d01_guncangan_v3.parquet` (satuan × episode, MMI maksimum episode ≥ 6, tanggal episode). Ambang rusak MMI ≥ 7; pita VI = 6 ≤ MMI < 7.
- Waktu: gelombang yang pertama "melihat" guncangan s = gelombang pertama yang awal pencacahannya sesudah tanggal s. Jendela ingatan gelombang w = 12 bulan sebelum awal pencacahan w. Untuk tiap guncangan dicatat h = bulan dari gempa ke awal jendela gelombang itu.
  - Guncangan *memotong jendela* bila tanggalnya jatuh di dalam jendela 12 bulan gelombang itu (sebagian jendela sebelum gempa).
  - Guncangan *ambigu* bila jatuh ≤ 61 hari dari awal pencacahan mana pun (pencacahan ±1 bulan; hari awal 2005 belum terverifikasi).
- Pra-panel: satuan yang terguncang ≥ VII pada [Apr 2001, awal pencacahan 2005 + 61 hari] dibuang dari semua desain bertahap (meliputi Aceh Des 2004 dan Nias 28 Mar 2005, sehingga hasil tidak bergantung pada hari awal pencacahan 2005).
- Kabupaten: 4 digit pertama kode desa 2005 anggota satuan (modus; satuan Nias dari kode 2008). Dipakai untuk klaster.

## Empat definisi dan estimatornya

1. **Paparan pertama (FE).** G_i = gelombang yang pertama melihat guncangan ≥ VI pertama satuan sejak pencacahan 2005. Diperlakukan bila guncangan pertama itu ≥ VII. Satuan yang guncangan ≥ VI pertamanya hanya pita VI disensor sejak gelombang itu (bukan pembanding lagi). Satuan diperlakukan disensor sejak gelombang yang melihat guncangan ≥ VI berikutnya. Satuan yang guncangan pertamanya memotong jendela atau ambigu dibuang. Estimand: efek guncangan rusak pertama ℓ gelombang kemudian, tanpa guncangan lanjutan. Perlakuan menyerap dan biner.
2. **Menyerap (AB).** D_iw = 1 sejak gelombang yang pertama melihat guncangan ≥ VII sejak 2005; guncangan berikutnya (VI atau VII) dibiarkan. Satuan yang guncangan ≥ VII pertamanya memotong jendela atau ambigu dibuang. Estimand: efek pernah terguncang rusak, termasuk guncangan susulan; desain bertahap baku.
3. **Tidak menyerap (NA).** D_iw = 1 bila ada guncangan ≥ VII pada selang [awal pencacahan w−1, awal pencacahan w), selain itu 0; bisa nyala-mati-nyala. Varian NA-R: D_iw = 1 hanya bila guncangan ≥ VII jatuh di jendela ingatan 12 bulan gelombang w (efek tahun kejadian, horizon 0–12 bulan). Guncangan ambigu: satuan-gelombang itu dibuang.
4. **Episodik (EP).** Tujuh episode utama PAP v3 sebagai eksperimen terpisah yang ditumpuk (satuan × episode). T dan C serta aturan pencemaran persis PAP v3 pada pasangan (pra, sesudah). Baru: horizon ℓ = +1 (gelombang kedua sesudah gempa), dipakai hanya bila satuan tidak terguncang ≥ VI oleh episode lain sejak awal jendela pra − 36 bulan sampai awal pencacahan gelombang ℓ = +1. Lead −2 dan −3 dengan aturan lead PAP v3 §7.

## Estimator

- FE dan AB: did_multiplegt_dyn (de Chaisemartin dan D'Haultfœuille), csdid (Callaway dan Sant'Anna; pembanding belum diperlakukan, doubly robust tanpa kovariat), did_imputation (Borusyak, Jaravel dan Spiess). Spesifikasi utama dCdH memakai `trends_nonparam(adm1)` (pembanding di provinsi yang sama, paling dekat ke desain PAP); BJS memakai efek tetap satuan dan provinsi × gelombang. csdid hanya pembanding nasional. Efek ℓ = 0, 1, 2 dan plasebo 1–2.
- NA dan NA-R: did_multiplegt_dyn saja (estimator yang dibangun untuk perlakuan tidak menyerap), dengan dan tanpa `trends_nonparam(adm1)`.
- EP: beda pertama bertumpuk per episode, rata-rata bobot sama (estimand PAP) dan bobot jumlah T; ℓ = 0 harus mereproduksi τ = −0,23 pp.
- Inferensi: SE klaster kabupaten untuk FE/AB/NA. Untuk spesifikasi dCdH utama FE dan AB, jackknife buang satu episode (buang satuan diperlakukan yang guncangan pertamanya dari episode itu), CV3 dengan t(E−1). EP: CV3 atas episode, t(E−1).
- Horizon dilaporkan dalam bulan: untuk tiap ℓ, sebaran h (min, median, maks) atas satuan diperlakukan.

## Berkas

- `1. dofiles/d10_paparan_alternatif_v3.py`: membangun panel paparan (`4. cleandata/d10_panel_paparan_v3.dta`) dan tabel waktu guncangan; menjalankan EP.
- `1. dofiles/d11_did_paparan_v3.do`: dCdH, csdid, did_imputation untuk FE, AB, NA; jackknife.
- Keluaran: `5. output/tables/d10_*_v3.csv`, `d11_*_v3.csv`; log di `2. log/`.
- Tidak menyentuh PAP_v3, skrip di PAP_v3_kode.sha256, atau keluaran HASIL_BEKU_v3.

## Verifikasi

Jumlah satuan per kohort dan per aturan buang dicetak; τ EP ℓ = 0 = −0,23; log Stata dibaca tanpa r(…); dCdH titik utama dicocokkan dengan hitungan tangan 2×2 untuk satu kohort.

## Risiko

dCdH pada 490 rb observasi bisa lambat (jackknife dijalankan di latar belakang). Kohort 2008 tidak punya plasebo (hanya satu gelombang pra). Kohort 2021 jatuh pada masa COVID (pencacahan Jun 2021). Pembanding nasional di csdid jauh dari jejak gempa.
