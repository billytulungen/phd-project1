# Session Log: Tahap C1 — sampel, kode estimasi, daya uji dari pasangan plasebo
Date: 2026-11-11
Plan: perintah orkestrator (Tahap C1) di `2026-11-11_v2_fable_orkestrasi.md`

## Goal
Mengimplementasikan sampel dan estimator PAP v2 pada CW2, menghitung ulang tabel episode, dan menghitung MDE serta daya uji pra-tren hanya dari pasangan plasebo; tidak ada estimand yang dihitung pada pasangan aktual.

## Approach
Satu modul konstanta (`c00_konfig.py`), satu skrip sampel (`c01_sampel.py`, rata-rata anggota ketat + longgar + maksimum v1), satu skrip estimasi (`c02_estimasi.py`) dengan mode `plasebo`/`aktual`; `aktual` menolak bila hash PAP_v2.md tidak cocok dengan `PAP_v2.sha256`. HonestDiD dan boottest di Stata (`c03`, `c04`), diuji pada keluaran plasebo.

## Decisions Log
- [09:05] Tanggal episode = tanggal gempa utama (`main_event`, dari `mmi_gempa_ringkas.time_utc`), bukan `episode.start` (gempa pertama); sesuai PAP §3.3. Kejadian terakhir = `episode.end`.
- [09:05] Satu konstanta bulan: jendela pencemaran memakai `pd.DateOffset(months=36)` (bulan kalender), bukan 30 hari × 36 (v1) atau 365,25/12. Horizon h_e dalam bulan = hari / (365,25/12).
- [09:10] KRB: `cc_4` cocok kode 2011 (97,7%), vintage peta tidak terverifikasi → moderator 3 dilaporkan deskriptif (aturan PAP §11.3). Kelas tinggi = `krb_majority == 4`; 0 dibaca kosong.
- [09:10] ShakeMap alternatif (folder `alt`) ada untuk gempa Yogyakarta, Sumbar, Pidie Jaya, Lombok, Palu; tidak ada untuk Cianjur, Maluku, Sumut 2023. R5 versi alternatif hanya mencakup 5 episode.
- [09:15] Pasangan plasebo yang layak per episode: bukan aktual, jendela sesudah tidak memuat gempa (PAP §6.1), DAN aturan 4 (≥10 T, ≥10 C) terpenuhi sesudah pencemaran ulang (gempa sendiri sebagai pencemar). Syarat ketiga tidak tertulis di PAP; tanpa syarat itu pasangan tepat sesudah pasangan aktual selalu menghasilkan NaN (semua T tercemar gempa sendiri). Dicatat untuk keputusan pembekuan.
- [09:15] Lead di undian plasebo tidak boleh melintasi gempa (gelombang lead dan gelombang pra plasebo harus di sisi yang sama dari gempa); kalau tidak, lead = minus kontras aktual. Diterapkan sebagai aturan + asersi di mode plasebo.
- [09:06] c01 jalan bersih (10 s). Aturan PAP §4 1–6 pada CW2 memberi 7 episode utama: Sumatera Utara 2023 (ep 150) turun dari 18 ke 7 satuan T karena 11 satuan tercemar episode 145 (13 Mar 2022, MMI 6,4) di jendela [Jun 2017, Mei 2024]; masuk sampel perluasan VI (n_T6 54). Tabel Tahap B dihitung sebelum pencemaran, jadi bukan kesalahan kode.
- [09:06] Sumbar 2009: C provinsi sama hanya 20 satuan (37 mentah; 17 tercemar Solok Mar 2007), 2.991 C jauh. Lolos aturan 4 tetapi rapuh. C jauh (M-C) ≥ 10 hanya untuk Sumbar, Lombok, Palu.
- [09:06] conf_any_max (aturan maksimum v1) mereproduksi podes_satuan_gelombang.conf_any persis (asersi lolos).
- [09:07] samep (provinsi sama) di c02 didefinisikan dari satuan T mentah episode (tidak bergantung pasangan), agar himpunan C tidak berubah antarundian; c01 diselaraskan.
- [09:12] c02 mode aktual MENOLAK tanpa PAP_v2.md/PAP_v2.sha256 (log: REFUSED, exit 2). Mode plasebo 20 undian jalan bersih dalam 5 s; run penuh 2×2.000 undian dijalankan di latar belakang.
- [09:15] MCP stata-mcp tidak bisa meneruskan argumen suffix dan memblokir `do`; c03/c04 dijalankan batch `stata-mp -b` dari folder do-file (path berspasi dipecah batch Stata bila dipanggil dari folder lain).
- [09:16] c03 HonestDiD jalan bersih pada keluaran plasebo (RM, RM grid halus, SD; kovarians RI dan jackknife). c04: `vce(jackknife, cluster(e))` gagal (dummy episode kolinear) → jackknife manual; τ Stata = τ Python (−2,237 pp), SE CV3 2,122 = Python 2,122.
- [09:18] c02 plasebo penuh selesai (244 s): SD RI τ 1,74 pp → MDE 4,88 pp (107% dasar plasebo 4,55); τ^A SD 1,00 → MDE 2,80 (62%); daya pra-tren 0,34 (tren 50% dasar), 0,92 (100%). Keseimbangan 2005: multietnis −0,40, KRB tinggi +1,19 beda standar.
- [09:19] RI M-D tidak layak sebagaimana dirancang (71 nilai unik dari episode lain); usulan CV3 utama dicatat di PAP §13 dan C1_daya_uji.md bagian 7.
- [09:20] Verifikasi independen pandas untuk Palu (plasebo 2014→2018): τ, ANCOVA, lead −2 sama persis dengan kode; 0 baris tercemar tersisa.
- [09:22] c03/c04 dijalankan ulang pada keluaran 2.000 undian: bersih. PAP §4, §6, §13 disunting (dicatat di C1_daya_uji.md bagian 8). C1_kode_siap.md ditulis.

## Session End
Status: Done (C1). Tidak ada estimand pasangan aktual yang dihitung; mode aktual menolak.
Open questions:
- Keputusan pembekuan: dua klarifikasi aturan (kelayakan pasangan plasebo dengan aturan 4; lead tidak melintasi gempa), inferensi M-D, kalimat faktual §5.4, §7, §9, §10, §14.6 yang ikut berubah karena 7 episode.
- Sumbar 2009 dengan 20 satuan C provinsi sama: tetap di himpunan utama menurut aturan; R1/R8 menjadi penting.
- Skrip gambar (c05) dan master belum ditulis (Tahap C2/D).
LEARN tags:
- [LEARN:stata] Batch `stata-mp -b do` memecah path berspasi; jalankan dari folder do-file dengan nama relatif. `vce(jackknife, cluster)` gagal dengan dummy klaster; pakai loop manual.
- [LEARN:design] Aturan pencemaran bisa mengubah himpunan episode (Sumut 2023 gugur); tabel episode harus dihitung sesudah pencemaran sebelum PAP beku.
