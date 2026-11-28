# Session Log: perbandingan estimator DiD lengkap (D8)
Date: 2026-11-14
Plan: quality_reports/plans/2026-11-14_estimator_lengkap_did.md

## Goal
Semua estimator DiD utama (TWFE statis/ES, Sun–Abraham, ETWFE, Gardner, BJS, CS, dCdH, stacked, LP-DiD) pada panel paparan d10 yang sama, pembanding nasional (satuan+gelombang) dan provinsi (satuan+provinsi×gelombang), inferensi jackknife buang-satu-gempa.

## Approach
Satu do-file berparameter (desain, episode dibuang) dijalankan 23 kali paralel; ringkasan, cek kesetaraan aljabar, dan aturan baca D4 di Python. Dicatat di log deviasi (D8) sebelum run.

## Decisions Log
- Uji jalan ab/0: semua estimator jalan (~10 menit). Galat sintaks ETWFE (`"statis"` dibandingkan angka) diperbaiki sebelum run penuh.
- ETWFE vs BJS selisih 0,01 pp: bobot ETWFE menghitung observasi diperlakukan dari satuan tanpa observasi tak-terperlakukan (efek tak teridentifikasi; BJS autosample membuangnya). Bobot diselaraskan dengan aturan BJS; bukan perubahan estimand.
- csdid long2: label Tm2 = k = −2 (dicek: sama dengan LP-DiD pre2 dan plasebo_1 dCdH).
- dCdH placebo_2 ≠ CS Tm3 (0,78 vs 0,96, AB nasional): dCdH membatasi plasebo ℓ pada switcher yang efek ℓ-nya terestimasi (komposisi), bukan galat.
- twowayfeweights: 0 bobot negatif (pembanding tidak pernah terguncang ~64 rb satuan mendominasi). Bacon: 99,2% bobot dari "never vs timing".
- 05:00 Lima Stata paralel membuat Mac (RAM 8,6 GB, swap 8,3 GB terpakai) thrash; batch dihentikan, diulang NPAR=2 (05:03). Sampel penuh fe/ab selesai 05:13, tanpa galat.
- 05:15 ETWFE (sel kohort×gelombang) ≠ BJS: N selisih ≤ 0,013 pp (panel tak seimbang: sensor FE, kosong 2008); P selisih besar (FE ℓ=2 +0,81 vs −1,16) karena dummy kohort×gelombang tidak jenuh terhadap efek tetap provinsi×gelombang (efek dipaksa sama antarprovinsi dalam kohort). Kesetaraan Wooldridge butuh sel jenuh pada tingkat FE dan panel seimbang. Bukan galat; dilaporkan apa adanya. Gardner = BJS (selisih ≤ 3e-4 pp).
- 06:25 D8 seluruh Indonesia selesai (23 run, 0 galat, 0 estimator gagal). 72 sel aturan baca: p<0,05 = 0 (p min 0,22), BH = 0, pra-tren p>0,10 = 60 (gagal: 12 sel keluarga imputasi nasional, p 0,02/0,09), MDE pra ≤ |efek| = 0 (MDE 2,5–10 pp vs |efek| ≤ 1,8), lolos = 0.
- Temuan: (i) CS notyet = dCdH = LP-DiD (≤ 2e-7 pp), juga versi provinsi LP-DiD = dCdH trends_nonparam; BJS = Gardner (≤ 3e-4 pp); ETWFE sel g×t ≠ BJS (N 0,013 pp; P sampai 2 pp). (ii) FE × P: estimator per-satuan +1,4 s.d. +1,75, TWFE ES/stacked −1,5/−1,7; sebab Sumbar 2009 (450 T vs 21 C dalam provinsi; C 11,1→4,0, T 3,3→4,9; DiD +8,7); tanpa Sumbar semua −1,6 s.d. −2,1. (iii) keluarga imputasi nasional lebih negatif (−1,61 vs −0,85) karena PT-ALL memakai semua gelombang pra, sementara lead −2 nasional +3 pp. (iv) TWFE: 0 bobot negatif; Bacon 99,2% "tidak pernah vs bertahap".
- 07:0x Billy: "perlu diingat samplenya dibatasi KRB". PAP v3 memakai KRB sebagai moderator, bukan pembatas; D3–D8 seluruh Indonesia. D8b dicatat di log deviasi, d21b membangun flag satuan KRB ≥ 3 (46.882 dari 69.819; reproduksi krb_high d01 persis); hampir semua satuan terguncang di KRB (37 tanpa kelas), yang terbuang terutama pembanding zona rendah (22.937). Run KRB 23 pekerjaan dimulai 07:03.
- 07:57 D8b KRB selesai (23 run, 0 galat). 0/72 lolos; p min 0,25; menyerap×provinsi −1,23 s.d. −1,65, tanda stabil, tanpa Palu ≈ −0,4; paparan pertama×provinsi berbalik karena Sumbar (12 pembanding KRB). Klaim teks dicek ke keluaran; dua dikoreksi sebelum kompilasi: (a) "tanpa Palu semua ≈ 0" tidak berlaku untuk paparan pertama×provinsi (+4,9); (b) bobot kohort Sumbar sepertiga, bukan 40%; (c) sebaran zona rendah: Jateng/Jatim terbanyak, bukan Kalimantan. ETWFE jenuh = BJS ditulis sebagai teori (tidak dijalankan).
- 08:02 PDF penjelasan 17 hlm bersih. m00 diberi langkah D8/D8b.

## Session End
Status: Done (D8 + D8b, PDF penjelasan). Belum: naskah v4 belum diperbarui dengan D8 (menunggu keputusan Billy), amandemen populasi KRB untuk PAP v3, commit.
LEARN:
- [LEARN:stata] Mac 8,6 GB: maksimal 2 Stata MP paralel untuk panel ~490 rb baris; 5 paralel = swap, lebih lambat.
- [LEARN:did] ETWFE sel kohort×gelombang ≠ BJS bila panel tak seimbang atau FE lebih halus (provinsi×gelombang); LP-DiD absorb(prov#t) = dCdH trends_nonparam(prov) persis.

## Lanjutan: ambang ≥ VI (D8c)
- 08:0x Billy: "mmi kan lebih besar sama dgn vi". PAP v3 T = ≥ VII (≥ VI hanya R4). D8c dicatat di log deviasi sebelum run. d10 diberi parameter D10_THR (bawaan 7: panel identik, assert_frame_equal). Panel VI: kohort 518/1.293/19/208/831/326; pra-panel ≥ VI dibuang 8.902 (Aceh 2004 pita VI ikut) → Pidie Jaya 2016 tinggal 208 satuan.
- 08:23 Validasi: d21 VI seluruh Indonesia mereproduksi sel VI kisi D4 (d13 tulis-tangan) untuk 12 angka dCdH sampai 4 desimal.
- KRB VI: 41 episode penentu (17 dengan ≥ 20 satuan) → 84 run jackknife, 3 paralel, ±3 jam (mulai 08:23). Estimasi titik penuh: nasional ℓ0 ≈ −1,05, ℓ1 ≈ −1,5; lead −2 nasional +1,5–1,7; provinsi terbelah lagi (dCdH/LP/BJS +2,6–2,9 vs TWFE ES −0,8, SA −0,55, stacked −0,19).
- 12:13 Run D8c selesai (84 job KRB VI + 2 validasi, 0 gagal). d23: dvreplikat tidak lagi dipatok 10+11 tetapi dihitung dari d21c (KV = 82); tab_kohort_vi baru (kohort FE = AB pada ambang VI).
- 12:20 Analisis buang-satu-gempa per episode (skrip scratchpad loo_vi.py, sumbar_vi.py): pemecah P = Sumbar 2009 (ep 84; 599 satuan di provinsi, 11 pembanding teramati); di N Palu tidak lagi dominan.
- 12:40 PDF penjelasan_estimator_did direstrukturisasi: KRB × VI utama, KRB × VII (PAP) dan Indonesia VII pembanding; 22 hlm, 0 error, 0 undefined. Klaim "kohort Sumbar 2007 juga sedikit pembanding" dibuang karena tidak diverifikasi.

## Session End (D8c)
Status: Done.
Open questions:
- Apakah ambang VI menjadi spesifikasi utama (perlu amandemen PAP v3, keputusan Billy).
- HonestDiD dengan batas dari lead e=-2 untuk pembanding N pada ambang VI belum dijalankan.
- Masuk naskah v4 atau tidak (belum diputuskan).
LEARN tags:
- [LEARN:did] Pada ambang VI, pemecahan estimator di pembanding provinsi tetap ditentukan Sumbar 2009 (sedikit pembanding sedangkan provinsi); estimator per satuan (dCdH/LP/BJS) membawa kontras itu, regresi tidak.
- [LEARN:kode] Jangan patok jumlah replikat jackknife di tabel (10+11); hitung dari daftar episode per populasi dan ambang.

## Lanjutan: amandemen A1 + D9 (malam 14 Nov)
- [20:42] Billy: ambang ≥ VI, desa di wilayah KRB 3–4, spesifikasi wave × province, cek pra-tren, balance test, dan perbaikan lain. "Wilayah 3,4" = kelas `krb_majority` 3–4 = populasi D8b/D8c (46.882 satuan), jadi tidak ada run estimator baru untuk efek utama; yang baru diagnostik. A1 dan D9 dicatat di log_deviasi SEBELUM run. Penaksir utama dipilih Claude: dCdH-P, paparan pertama (FE); alasan desain, bukan hasil. Keputusan ini diambil sesudah hasil D8c terlihat → wajib disebut di naskah.
- [20:44] d24: dCdH Python = did_multiplegt_dyn (|selisih| < 1e-7, d21 menyimpan float). Galat: (1) toleransi 1e-9 terlalu ketat; (2) penggabungan bobot pada putaran kedua membuat kolom `_x`; (3) statsmodels tidak ada di gis-env → OLS FWL + CR1 numpy. Semua diperbaiki dan dijalankan ulang.
- d25: makro bersarang `CX`s'' dan cond() mengembalikan "" di batch Stata → kovariat diam-diam tidak masuk (koefisien TP = X0 = X1). Ketahuan dari F(11, 331). Diganti cabang eksplisit; X0 60 suku, X1 78 suku. [LEARN:stata] cek jumlah regresor sesudah menambah kovariat lewat makro.
- Aturan overlap ≥ 30 hanya membuang satu sel: Sumbar kohort 2011 (gempa 84, 599 berpindah, 11 pembanding); sel itu memegang 19,7% bobot dCdH dan 0,7% bobot TWFE statis P.
- [21:39] d25 84 run jackknife selesai, 0 galat. [00:2x 15 Nov] d27/d28 dijalankan; PDF `quality_reports/penjelasan_spesifikasi_utama/penjelasan_spesifikasi_utama.pdf` (8 hlm, 0 galat). Tabel overlap dan tren bersyarat dilebarkan ulang sesudah dicek visual.

## Session End (A1/D9)
Status: Selesai (analisis + laporan). Naskah v4 BELUM diubah.
Open questions:
- Billy memutuskan kolom utama: overlap (≥ 30 pembanding, alasan positivitas, aturan dibuat sesudah D8c) atau semua sel.
- Sesudah itu: integrasi ke naskah v4 (bagian empiris, tabel keseimbangan, alur sampel, HonestDiD), PAP v3 tetap dilaporkan sebagai praregistrasi.
LEARN tags:
- [LEARN:stata] Makro bersarang `CX`s'' dan cond() dengan makro panjang bisa mengembalikan "" diam-diam di batch → kovariat tidak masuk; selalu cek jumlah regresor (F df) sesudah menambah kovariat.
- [LEARN:did] Dengan pembanding provinsi × gelombang, sel tanpa pembanding (Sumbar 2009: 599 vs 11) memegang bobot penuh di dCdH/CS/BJS tetapi hampir nol di TWFE; cek tabel overlap per provinsi × kohort sebelum membaca selisih antarestimator.
- [15 Nov 00:4x] d29 (studi peristiwa lima estimator; CS tulis-tangan = csdid persis sesudah syarat plasebo dCdH dilepas) dan d30 (csdid + dummy provinsi / provinsi × gelombang, identik satu sama lain dan dengan CS tulis-tangan). Billy minta "cek kembali hingga pretrend tidak signifikan tapi sesudahnya signifikan" → tidak dijalankan sebagai pencarian spesifikasi; dijelaskan ke Billy dengan angka D4/D5/D8 (0 sel lolos) dan daya uji.
