# Hasil PAP v5 (gerbang G4)

Dibangun 2026-11-22 09:57 oleh `1. dofiles/p47_pap5_estimasi.py` (sha256 da530c6f26fa…, tercatat di `PAP_v5_kode.sha256`; log `2. log/p47_pap5_estimasi.log`). PAP `PAP_v5.md` sha256 930cefd0eb09…, diperiksa sama dengan `PAP_v5.sha256`. Tarikan μ 2,000 (seed 20261210), RI 5,000 (seed 20261212), tarikan yang sama dengan D83. Semua hasil di bawah dilaporkan apa pun arahnya. Semua koefisien per SD indeks terekentering (z − μ) di sampel estimasi masing-masing; konflik dalam poin persen (indikator × 100), Susenas dalam satuan aslinya (pangsa 0–1, lexp log rupiah).

## 1. Cek identitas

Semua cek mengikat lolos (skrip berhenti bila tidak). Tabel lengkap: `5. output/tables/p47_cek_identitas.csv`.

| cek | nilai | lolos_s |
|---|---|---|
| (v) L0+L1+L2+Sisa = index at the target date, max |diff| | 0.000 | lolos |
| (i) z at PODES dates = p40_mu_B11 z | 0.000 | lolos |
| (i) mu at PODES dates = p40_mu_B11 mu | 0.000 | lolos |
| (iii) z at new dates = p46_paparan_satuan z (abs) | 0.000 | lolos |
| (iii) mu at new dates = p46_paparan_satuan mu (abs) | 0.000 | lolos |
| (iii) z kecamatan snpk_kec2011 = p46 | 0.000 | lolos |
| (iii) mu kecamatan snpk_kec2011 = p46 | 0.000 | lolos |
| (iii) z kecamatan acled_adm3 = p46 | 0.000 | lolos |
| (iii) mu kecamatan acled_adm3 = p46 | 0.000 | lolos |
| (iii) Allen index at PODES dates = p43 (B11) | 0.000 | lolos |
| (iii) Allen mu at PODES dates = p43 (B11) | 0.000 | lolos |
| (iv) sample sizes = p46_d87_mde.csv (59 specifications), max |diff| | 0.000 | lolos |
| (iv) SD of the observed index in each sample = D87 (relative) | 0.000 | lolos |
| (v) this FWL = p46 Group/null_draw, 28 designs matched to D87, first 5 draws, max relative |diff| | 0.000 | lolos |
| (iv) SD of the null distribution = D87 (relative, all matched specifications) | 0.000 | lolos |
| (ii) D83 joint balance R2 = p41_keseimbangan | 0.000 | lolos |
| (ii) D83 joint balance RI p = p41_keseimbangan | 0.000 | lolos |
| (ii) D83 imbalance vector = p41 (k05, k08, log_pop) | 0.000 | lolos |
| (ii) D83 b = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 se_kab = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 p_ri = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 lo_ri = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 hi_ri = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 p_ri_bersyarat = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 lo_ri_bersyarat = p41_estimasi B11_N_C | 0.000 | lolos |
| (ii) D83 hi_ri_bersyarat = p41_estimasi B11_N_C | 0.000 | lolos |

## 2. K0: SNPK kecamatan, indikator ≥ 1 kejadian a_komunal (luaran primer, diuji sendirian)

Sampel 2,879 kecamatan, 36,518 kecamatan-tahun (1998–2014), 255 klaster kabupaten; rata-rata luaran 21.96%.

β = 0.494 pp per SD (2.2% rata-rata), SE klaster kabupaten 0.388, p RI 0.6066, himpunan RI 95% [-1.411; 2.596] pp, p RI bersyarat 0.5860 (himpunan bersyarat [-1.232; 2.239]). Keseimbangan gabungan: R² 0.0226, p RI 0.6514. Plasebo F (lag terdistribusi): β 0.080, p RI 0.8504. MDE dari sebaran nol 2.78 pp (PAP: 2,78).

Aturan baca §6: aturan 1 (mendukung PODES) tidak; aturan 2 (berlawanan) tidak; aturan 4 (plasebo atau keseimbangan gagal) tidak. Label: **estimasi tidak cukup tepat untuk klaim kausal**. Efek < -1.411 atau > 2.596 tersingkir (-6.4% dan 11.8% rata-rata). Efek −17% rata-rata (besaran D83) = -3.73 pp; himpunan RI menyingkirkannya.

Lag terdistribusi K0 (per SD tiap komponen; C0 dilaporkan, tidak dipakai untuk aturan baca):

| komponen | b | se_kab | p_ri | n_obs |
|---|---|---|---|---|
| F | 0.080 | 0.101 | 0.850 | 33,639.000 |
| C0 | 0.105 | 0.143 | 0.825 | 33,639.000 |
| L0 | 0.215 | 0.184 | 0.676 | 33,639.000 |
| L1 | 0.332 | 0.176 | 0.527 | 33,639.000 |
| L2 | 0.244 | 0.257 | 0.687 | 33,639.000 |
| S | 0.412 | 0.458 | 0.801 | 33,639.000 |

## 3. Keluarga sekunder: p RI mentah dan Westfall–Young

| keluarga | kode | luaran | b | pct_rata | p_ri | p_wy | lo_ri | hi_ri | mde |
|---|---|---|---|---|---|---|---|---|---|
| K | K1 | b_konflik | -0.3267 | -1.1489 | 0.7392 | 0.9814 | -2.5591 | 1.5957 | 2.8939 |
| K | K2 | a_komunal | 0.0410 | 5.0247 | 0.8368 | 0.9814 | -0.4156 | 0.4729 | 0.5759 |
| K | K3 | a2_kerusuhan | 0.1145 | 7.6952 | 0.6142 | 0.9600 | -0.4041 | 0.5914 | 0.6483 |
| K | K4 | b_kekerasan | 0.1497 | 6.9349 | 0.5644 | 0.9600 | -0.4528 | 0.7467 | 0.7739 |
| K | K5 | c_protes | 0.4141 | 7.9862 | 0.3260 | 0.8086 | -0.5059 | 1.0937 | 1.1603 |
| K | K6 | korban_any | 0.0004 | 1.5230 | 0.7580 | 0.9814 | -0.0024 | 0.0030 | 0.0036 |
| M1 | M1 | lexp | 0.0010 | 0.0075 | 0.9136 | 0.9876 | -0.0210 | 0.0236 | 0.0285 |
| M1 | M1 | kerja_share | -0.0032 | -0.4731 | 0.1412 | 0.4320 | -0.0070 | 0.0013 | 0.0060 |
| M1 | M1 | tani_share | 0.0006 | 0.1346 | 0.8840 | 0.9876 | -0.0079 | 0.0076 | 0.0106 |
| M1 | M1 | food_share | -0.0032 | -0.5397 | 0.4120 | 0.8208 | -0.0129 | 0.0057 | 0.0120 |
| M2 | M2 | bs_any | 0.0078 | 1.8821 | 0.5086 | 0.8530 | -0.0190 | 0.0367 | 0.0364 |
| M2 | M2 | bs_pkh | 0.0082 | 6.7277 | 0.1770 | 0.4746 | -0.0045 | 0.0192 | 0.0167 |
| M2 | M2 | bs_kks | 0.0008 | 0.5001 | 0.9080 | 0.9774 | -0.0156 | 0.0160 | 0.0205 |
| M2 | M2 | bs_bpnt | 0.0021 | 1.8463 | 0.8336 | 0.9774 | -0.0234 | 0.0287 | 0.0344 |
| M3 | M3 | migran_kab_share | -0.0009 | -2.0767 | 0.5254 | 0.5254 | -0.0043 | 0.0020 | 0.0040 |
| V | V1 | bencana_alami | 0.0449 | 19.4396 | 0.3558 | 0.7222 | -0.6250 | 0.7149 | 0.1563 |
| V | V2 | bencana_trauma | 0.0619 | 50.9516 | 0.1678 | 0.4158 | -0.4680 | 0.5917 | 0.1236 |
| V | V3 | lantai_tanah | 0.0001 | 0.4167 | 0.9462 | 0.9462 | -0.0052 | 0.0053 | 0.0067 |
| V | V3 | atap_rapuh | -0.0025 | -11.4057 | 0.4100 | 0.7222 | -0.0098 | 0.0054 | 0.0100 |
| V | V3 | rumah_milik | 0.0046 | 0.5637 | 0.1278 | 0.4158 | -0.0017 | 0.0102 | 0.0085 |

## 4. Aturan baca dan label per luaran

| kode | luaran | p_ri | p_wy | p_plasebo_F | p_keseimbangan | label | mekanisme | validasi | tidak_bergantung_covid | catatan |
|---|---|---|---|---|---|---|---|---|---|---|
| K0 | SNPK kecamatan a_komunal | 0.6066 |  | 0.8504 | 0.6514 | estimasi tidak cukup tepat untuk klaim kausal |  |  |  |  |
| K1 | b_konflik | 0.7392 | 0.9814 | 0.5994 | 0.6514 |  |  |  |  |  |
| K2 | a_komunal | 0.8368 | 0.9814 | 0.5840 | 0.0442 |  |  |  | tidak | kurang daya (MDE relatif ACLED a_komunal 71%) |
| K3 | a2_kerusuhan | 0.6142 | 0.9600 | 0.6636 | 0.0442 |  |  |  | ya |  |
| K4 | b_kekerasan | 0.5644 | 0.9600 | 0.4842 | 0.0442 |  |  |  | ya |  |
| K5 | c_protes | 0.3260 | 0.8086 | 0.7432 | 0.0442 |  |  |  | ya |  |
| K6 | korban_any | 0.7580 | 0.9814 | 0.8294 | 0.3922 | estimasi tidak cukup tepat untuk klaim kausal |  |  | ya |  |
| M1 | lexp | 0.9136 | 0.9876 | 0.9934 | 0.2480 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M1 | kerja_share | 0.1412 | 0.4320 | 0.8310 | 0.3408 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M1 | tani_share | 0.8840 | 0.9876 | 0.8552 | 0.3410 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M1 | food_share | 0.4120 | 0.8208 | 0.9232 | 0.4894 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M2 | bs_any | 0.5086 | 0.8530 | 0.8532 | 0.2898 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M2 | bs_pkh | 0.1770 | 0.4746 | 0.2446 | 0.2898 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M2 | bs_kks | 0.9080 | 0.9774 | 0.4922 | 0.2850 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M2 | bs_bpnt | 0.8336 | 0.9774 | 0.1432 | 0.5014 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| M3 | migran_kab_share | 0.5254 | 0.5254 | 0.6236 | 0.3980 | estimasi tidak cukup tepat untuk klaim kausal | estimasi beserta MDE (syarat jalur tidak terpenuhi) |  | ya |  |
| V1 | bencana_alami | 0.3558 | 0.7222 |  |  |  |  | tidak tervalidasi (butir mencakup semua bencana alam) |  |  |
| V2 | bencana_trauma | 0.1678 | 0.4158 |  |  |  |  |  |  |  |
| V3 | lantai_tanah | 0.9462 | 0.9462 | 0.9162 | 0.2898 | estimasi tidak cukup tepat untuk klaim kausal |  |  | ya |  |
| V3 | atap_rapuh | 0.4100 | 0.7222 | 0.7882 | 0.2898 | estimasi tidak cukup tepat untuk klaim kausal |  |  | ya |  |
| V3 | rumah_milik | 0.1278 | 0.4158 | 0.4284 | 0.2898 | estimasi tidak cukup tepat untuk klaim kausal |  |  | ya |  |

Rentang efek yang tersingkir (kolom utama):

- K0 SNPK kecamatan a_komunal: efek < -1.411 atau > 2.596 tersingkir (-6.4% dan 11.8% rata-rata)
- K1 b_konflik: efek < -2.559 atau > 1.596 tersingkir (-9.0% dan 5.6% rata-rata)
- K2 a_komunal: efek < -0.416 atau > 0.473 tersingkir (-51.0% dan 58.0% rata-rata)
- K3 a2_kerusuhan: efek < -0.404 atau > 0.591 tersingkir (-27.2% dan 39.7% rata-rata)
- K4 b_kekerasan: efek < -0.453 atau > 0.747 tersingkir (-21.0% dan 34.6% rata-rata)
- K5 c_protes: efek < -0.506 atau > 1.094 tersingkir (-9.8% dan 21.1% rata-rata)
- K6 korban_any: efek < -0.002 atau > 0.003 tersingkir (-8.7% dan 11.0% rata-rata)
- M1 lexp: efek < -0.021 atau > 0.024 tersingkir (-0.2% dan 0.2% rata-rata)
- M1 kerja_share: efek < -0.007 atau > 0.001 tersingkir (-1.0% dan 0.2% rata-rata)
- M1 tani_share: efek < -0.008 atau > 0.008 tersingkir (-1.9% dan 1.8% rata-rata)
- M1 food_share: efek < -0.013 atau > 0.006 tersingkir (-2.2% dan 1.0% rata-rata)
- M2 bs_any: efek < -0.019 atau > 0.037 tersingkir (-4.6% dan 8.8% rata-rata)
- M2 bs_pkh: efek < -0.004 atau > 0.019 tersingkir (-3.7% dan 15.7% rata-rata)
- M2 bs_kks: efek < -0.016 atau > 0.016 tersingkir (-10.1% dan 10.3% rata-rata)
- M2 bs_bpnt: efek < -0.023 atau > 0.029 tersingkir (-20.1% dan 24.6% rata-rata)
- M3 migran_kab_share: efek < -0.004 atau > 0.002 tersingkir (-9.6% dan 4.4% rata-rata)
- V1 bencana_alami: efek < -0.625 atau > 0.715 tersingkir (-270.4% dan 309.2% rata-rata)
- V2 bencana_trauma: efek < -0.468 atau > 0.592 tersingkir (-385.4% dan 487.3% rata-rata)
- V3 lantai_tanah: efek < -0.005 atau > 0.005 tersingkir (-15.6% dan 16.0% rata-rata)
- V3 atap_rapuh: efek < -0.010 atau > 0.005 tersingkir (-45.3% dan 24.8% rata-rata)
- V3 rumah_milik: efek < -0.002 atau > 0.010 tersingkir (-0.2% dan 1.3% rata-rata)

## 5. Semua estimasi statis (kolom utama, kepekaan §7, Allen, satuan deskriptif)

| kode | sumber | tingkat | luaran | kolom | bentuk | paparan | b | se_kab | p_ri | lo_ri | hi_ri | p_ri_bersyarat | rata_y | n_unit | n_obs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K0 | snpk | kecamatan | a_komunal | utama | biner_x100 | promotor | 0.4937 | 0.3880 | 0.6066 | -1.4106 | 2.5965 | 0.5860 | 21.9590 | 2,879.0000 | 36,518.0000 |
| K0 | snpk | kecamatan | a_komunal | log1p | log1p | promotor | 0.0038 | 0.0044 | 0.7256 | -0.0177 | 0.0281 | 0.7320 | 0.2417 | 2,879.0000 | 36,518.0000 |
| K1 | snpk | kecamatan | b_konflik | utama | biner_x100 | promotor | -0.3267 | 0.5443 | 0.7392 | -2.5591 | 1.5957 | 0.7060 | 28.4353 | 2,879.0000 | 36,518.0000 |
| K1 | snpk | kecamatan | b_konflik | log1p | log1p | promotor | -0.0076 | 0.0106 | 0.7024 | -0.0564 | 0.0346 | 0.7040 | 0.3382 | 2,879.0000 | 36,518.0000 |
| K0 | snpk | kecamatan | a_komunal | allen | biner_x100 | allen | 0.2107 | 0.3112 | 0.8166 | -1.4869 | 2.1320 |  | 21.9590 | 2,879.0000 | 36,518.0000 |
| K0 | snpk | kecamatan | a_komunal | prov_tahun | biner_x100 | promotor | -0.1750 | 0.3806 | 0.8284 | -1.6125 | 1.5855 |  | 21.9590 | 2,879.0000 | 36,518.0000 |
| K1 | snpk | kecamatan | b_konflik | prov_tahun | biner_x100 | promotor | 0.1140 | 0.3882 | 0.8736 | -1.4537 | 1.7616 |  | 28.4353 | 2,879.0000 | 36,518.0000 |
| K0 | snpk | kecamatan | a_komunal | krb80 | biner_x100 | promotor | 0.3862 | 0.3906 | 0.7008 | -1.6135 | 2.7190 |  | 22.8186 | 2,329.0000 | 29,625.0000 |
| K1 | snpk | kecamatan | b_konflik | krb80 | biner_x100 | promotor | -0.2533 | 0.5980 | 0.8122 | -2.8257 | 1.8597 |  | 29.9376 | 2,329.0000 | 29,625.0000 |
| K0 | snpk | kecamatan | a_komunal | snpk9800 | biner_x100 | promotor | 0.7473 | 0.5071 | 0.5226 | -1.4218 | 3.1031 |  | 12.2030 | 1,181.0000 | 20,077.0000 |
| K1 | snpk | kecamatan | b_konflik | snpk9800 | biner_x100 | promotor | -0.3435 | 0.5828 | 0.7220 | -2.5524 | 1.6153 |  | 20.6505 | 1,181.0000 | 20,077.0000 |
| K2 | acled | kecamatan | a_komunal | utama | biner_x100 | promotor | 0.0410 | 0.0957 | 0.8368 | -0.4156 | 0.4729 | 0.8540 | 0.8157 | 5,161.0000 | 51,610.0000 |
| K2 | acled | kecamatan | a_komunal | log1p | log1p | promotor | -0.0001 | 0.0009 | 0.9624 | -0.0046 | 0.0042 | 0.9540 | 0.0063 | 5,161.0000 | 51,610.0000 |
| K3 | acled | kecamatan | a2_kerusuhan | utama | biner_x100 | promotor | 0.1145 | 0.1251 | 0.6142 | -0.4041 | 0.5914 | 0.5660 | 1.4881 | 5,161.0000 | 51,610.0000 |
| K3 | acled | kecamatan | a2_kerusuhan | log1p | log1p | promotor | 0.0009 | 0.0013 | 0.6886 | -0.0044 | 0.0062 | 0.6460 | 0.0124 | 5,161.0000 | 51,610.0000 |
| K4 | acled | kecamatan | b_kekerasan | utama | biner_x100 | promotor | 0.1497 | 0.1329 | 0.5644 | -0.4528 | 0.7467 | 0.5280 | 2.1585 | 5,161.0000 | 51,610.0000 |
| K4 | acled | kecamatan | b_kekerasan | log1p | log1p | promotor | 0.0013 | 0.0015 | 0.6402 | -0.0056 | 0.0083 | 0.5920 | 0.0196 | 5,161.0000 | 51,610.0000 |
| K5 | acled | kecamatan | c_protes | utama | biner_x100 | promotor | 0.4141 | 0.2169 | 0.3260 | -0.5059 | 1.0937 | 0.3240 | 5.1850 | 5,161.0000 | 51,610.0000 |
| K5 | acled | kecamatan | c_protes | log1p | log1p | promotor | 0.0073 | 0.0033 | 0.1426 | -0.0031 | 0.0157 | 0.1860 | 0.0593 | 5,161.0000 | 51,610.0000 |
| K2 | acled | kecamatan | a_komunal | prov_tahun | biner_x100 | promotor | -0.0761 | 0.1199 | 0.7138 | -0.5446 | 0.4720 |  | 0.8157 | 5,161.0000 | 51,610.0000 |
| K3 | acled | kecamatan | a2_kerusuhan | prov_tahun | biner_x100 | promotor | -0.1074 | 0.1366 | 0.6702 | -0.6562 | 0.5291 |  | 1.4881 | 5,161.0000 | 51,610.0000 |
| K4 | acled | kecamatan | b_kekerasan | prov_tahun | biner_x100 | promotor | -0.0835 | 0.1331 | 0.7556 | -0.7206 | 0.5957 |  | 2.1585 | 5,161.0000 | 51,610.0000 |
| K5 | acled | kecamatan | c_protes | prov_tahun | biner_x100 | promotor | 0.0231 | 0.2359 | 0.9564 | -0.9531 | 0.8550 |  | 5.1850 | 5,161.0000 | 51,610.0000 |
| K2 | acled | kecamatan | a_komunal | krb80 | biner_x100 | promotor | 0.0473 | 0.1060 | 0.8268 | -0.4579 | 0.5213 |  | 0.8224 | 4,329.0000 | 43,290.0000 |
| K3 | acled | kecamatan | a2_kerusuhan | krb80 | biner_x100 | promotor | 0.1237 | 0.1389 | 0.6164 | -0.4424 | 0.6447 |  | 1.5038 | 4,329.0000 | 43,290.0000 |
| K4 | acled | kecamatan | b_kekerasan | krb80 | biner_x100 | promotor | 0.1893 | 0.1491 | 0.5070 | -0.4817 | 0.8362 |  | 2.1368 | 4,329.0000 | 43,290.0000 |
| K5 | acled | kecamatan | c_protes | krb80 | biner_x100 | promotor | 0.4649 | 0.2392 | 0.3334 | -0.6004 | 1.2473 |  | 5.2298 | 4,329.0000 | 43,290.0000 |
| K2 | acled | kecamatan | a_komunal | tanpa_2020_2022 | biner_x100 | promotor | -0.0074 | 0.1489 | 0.9786 | -0.6239 | 0.5601 |  | 0.7363 | 5,161.0000 | 36,127.0000 |
| K3 | acled | kecamatan | a2_kerusuhan | tanpa_2020_2022 | biner_x100 | promotor | 0.0835 | 0.1646 | 0.7678 | -0.5540 | 0.6538 |  | 1.2705 | 5,161.0000 | 36,127.0000 |
| K4 | acled | kecamatan | b_kekerasan | tanpa_2020_2022 | biner_x100 | promotor | 0.0796 | 0.2128 | 0.8008 | -0.6748 | 0.8133 |  | 1.8961 | 5,161.0000 | 36,127.0000 |
| K5 | acled | kecamatan | c_protes | tanpa_2020_2022 | biner_x100 | promotor | 0.5346 | 0.2433 | 0.2818 | -0.5923 | 1.2696 |  | 4.4869 | 5,161.0000 | 36,127.0000 |
| K0 | snpk | satuan | a_komunal | satuan_deskriptif | biner_x100 | promotor | -0.0126 | 0.0537 | 0.9342 | -0.3361 | 0.3355 |  | 1.9878 | 28,212.0000 | 363,614.0000 |
| K1 | snpk | satuan | b_konflik | satuan_deskriptif | biner_x100 | promotor | -0.0517 | 0.0883 | 0.8186 | -0.4751 | 0.3545 |  | 2.6677 | 28,212.0000 | 363,614.0000 |
| K2 | acled | satuan | a_komunal | satuan_deskriptif | biner_x100 | promotor | 0.0040 | 0.0110 | 0.8690 | -0.0498 | 0.0525 |  | 0.0788 | 46,829.0000 | 468,290.0000 |
| K3 | acled | satuan | a2_kerusuhan | satuan_deskriptif | biner_x100 | promotor | 0.0208 | 0.0161 | 0.4636 | -0.0421 | 0.0768 |  | 0.1480 | 46,829.0000 | 468,290.0000 |
| K4 | acled | satuan | b_kekerasan | satuan_deskriptif | biner_x100 | promotor | 0.0496 | 0.0222 | 0.1812 | -0.0340 | 0.1323 |  | 0.2091 | 46,829.0000 | 468,290.0000 |
| K5 | acled | satuan | c_protes | satuan_deskriptif | biner_x100 | promotor | 0.0846 | 0.0336 | 0.1540 | -0.0408 | 0.1838 |  | 0.5426 | 46,829.0000 | 468,290.0000 |
| K6 | susenas | satuan | korban_any | utama | nilai | promotor | 0.0004 | 0.0013 | 0.7580 | -0.0024 | 0.0030 | 0.8200 | 0.0273 | 11,915.0000 | 68,493.0000 |
| K6 | susenas | satuan | korban_any | tanpa_C | nilai | promotor | 0.0002 | 0.0005 | 0.7940 | -0.0015 | 0.0020 |  | 0.0275 | 32,413.0000 | 184,095.0000 |
| K6 | susenas | satuan | korban_any | prov_tahun | nilai | promotor | 0.0001 | 0.0011 | 0.9288 | -0.0027 | 0.0028 |  | 0.0273 | 11,915.0000 | 68,493.0000 |
| K6 | susenas | satuan | korban_any | tanpa_2020_2022 | nilai | promotor | 0.0009 | 0.0014 | 0.5572 | -0.0023 | 0.0040 |  | 0.0287 | 11,124.0000 | 49,049.0000 |
| K6 | susenas | satuan | korban_any | bobot | nilai | promotor | 0.0004 | 0.0012 | 0.7740 | -0.0025 | 0.0030 |  | 0.0290 | 11,915.0000 | 68,493.0000 |
| M1 | susenas | satuan | lexp | utama | nilai | promotor | 0.0010 | 0.0059 | 0.9136 | -0.0210 | 0.0236 | 0.8940 | 13.4686 | 9,184.0000 | 35,021.0000 |
| M1 | susenas | satuan | lexp | tanpa_C | nilai | promotor | 0.0013 | 0.0051 | 0.8852 | -0.0192 | 0.0198 |  | 13.4369 | 24,940.0000 | 93,656.0000 |
| M1 | susenas | satuan | lexp | prov_tahun | nilai | promotor | 0.0015 | 0.0058 | 0.8686 | -0.0192 | 0.0239 |  | 13.4686 | 9,184.0000 | 35,021.0000 |
| M1 | susenas | satuan | lexp | tanpa_2020_2022 | nilai | promotor | 0.0010 | 0.0059 | 0.9136 | -0.0210 | 0.0236 | 0.8940 | 13.4686 | 9,184.0000 | 35,021.0000 |
| M1 | susenas | satuan | lexp | bobot | nilai | promotor | 0.0020 | 0.0058 | 0.8456 | -0.0219 | 0.0260 |  | 13.5189 | 9,184.0000 | 35,021.0000 |
| M1 | susenas | satuan | lexp | allen | nilai | allen | 0.0074 | 0.0072 | 0.4952 | -0.0172 | 0.0318 |  | 13.4686 | 9,184.0000 | 35,021.0000 |
| M1 | susenas | satuan | kerja_share | utama | nilai | promotor | -0.0032 | 0.0012 | 0.1412 | -0.0070 | 0.0013 | 0.1420 | 0.6675 | 12,262.0000 | 74,083.0000 |
| M1 | susenas | satuan | kerja_share | tanpa_C | nilai | promotor | 0.0004 | 0.0011 | 0.8004 | -0.0039 | 0.0033 |  | 0.6689 | 33,409.0000 | 199,180.0000 |
| M1 | susenas | satuan | kerja_share | prov_tahun | nilai | promotor | -0.0029 | 0.0017 | 0.2450 | -0.0073 | 0.0025 |  | 0.6675 | 12,262.0000 | 74,083.0000 |
| M1 | susenas | satuan | kerja_share | tanpa_2020_2022 | nilai | promotor | -0.0024 | 0.0017 | 0.3174 | -0.0071 | 0.0031 |  | 0.6725 | 11,556.0000 | 54,666.0000 |
| M1 | susenas | satuan | kerja_share | bobot | nilai | promotor | -0.0024 | 0.0012 | 0.2386 | -0.0064 | 0.0020 |  | 0.6646 | 12,262.0000 | 74,083.0000 |
| M1 | susenas | satuan | tani_share | utama | nilai | promotor | 0.0006 | 0.0028 | 0.8840 | -0.0079 | 0.0076 | 0.8760 | 0.4231 | 12,262.0000 | 74,081.0000 |
| M1 | susenas | satuan | tani_share | tanpa_C | nilai | promotor | 0.0024 | 0.0025 | 0.4974 | -0.0058 | 0.0086 |  | 0.4311 | 33,409.0000 | 199,176.0000 |
| M1 | susenas | satuan | tani_share | prov_tahun | nilai | promotor | 0.0036 | 0.0032 | 0.4028 | -0.0056 | 0.0110 |  | 0.4231 | 12,262.0000 | 74,081.0000 |
| M1 | susenas | satuan | tani_share | tanpa_2020_2022 | nilai | promotor | 0.0008 | 0.0029 | 0.8120 | -0.0072 | 0.0076 |  | 0.4217 | 11,556.0000 | 54,664.0000 |
| M1 | susenas | satuan | tani_share | bobot | nilai | promotor | -0.0006 | 0.0026 | 0.8584 | -0.0085 | 0.0062 |  | 0.3899 | 12,262.0000 | 74,081.0000 |
| M1 | susenas | satuan | food_share | utama | nilai | promotor | -0.0032 | 0.0025 | 0.4120 | -0.0129 | 0.0057 | 0.3680 | 0.5846 | 4,773.0000 | 11,463.0000 |
| M1 | susenas | satuan | food_share | tanpa_C | nilai | promotor | 0.0013 | 0.0039 | 0.7682 | -0.0082 | 0.0089 |  | 0.5835 | 12,624.0000 | 30,229.0000 |
| M1 | susenas | satuan | food_share | prov_tahun | nilai | promotor | -0.0047 | 0.0032 | 0.2044 | -0.0134 | 0.0035 |  | 0.5846 | 4,773.0000 | 11,463.0000 |
| M1 | susenas | satuan | food_share | tanpa_2020_2022 | nilai | promotor | -0.0032 | 0.0025 | 0.4120 | -0.0129 | 0.0057 | 0.3680 | 0.5846 | 4,773.0000 | 11,463.0000 |
| M1 | susenas | satuan | food_share | bobot | nilai | promotor | 0.0002 | 0.0023 | 0.9564 | -0.0093 | 0.0091 |  | 0.5758 | 4,773.0000 | 11,463.0000 |
| M2 | susenas | satuan | bs_any | utama | nilai | promotor | 0.0078 | 0.0074 | 0.5086 | -0.0190 | 0.0367 | 0.5060 | 0.4154 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_any | tanpa_C | nilai | promotor | -0.0033 | 0.0080 | 0.7968 | -0.0228 | 0.0271 |  | 0.4119 | 24,514.0000 | 82,305.0000 |
| M2 | susenas | satuan | bs_any | prov_tahun | nilai | promotor | 0.0031 | 0.0068 | 0.7578 | -0.0193 | 0.0259 |  | 0.4154 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_any | tanpa_2020_2022 | nilai | promotor | 0.0124 | 0.0090 | 0.3380 | -0.0156 | 0.0412 |  | 0.4434 | 7,904.0000 | 24,143.0000 |
| M2 | susenas | satuan | bs_any | bobot | nilai | promotor | 0.0048 | 0.0073 | 0.6844 | -0.0215 | 0.0343 |  | 0.3883 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_any | allen | nilai | allen | -0.0019 | 0.0082 | 0.8780 | -0.0280 | 0.0285 |  | 0.4154 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_pkh | utama | nilai | promotor | 0.0082 | 0.0034 | 0.1770 | -0.0045 | 0.0192 | 0.1640 | 0.1217 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_pkh | tanpa_C | nilai | promotor | 0.0046 | 0.0024 | 0.2916 | -0.0049 | 0.0139 |  | 0.1212 | 24,514.0000 | 82,305.0000 |
| M2 | susenas | satuan | bs_pkh | prov_tahun | nilai | promotor | 0.0011 | 0.0034 | 0.7880 | -0.0089 | 0.0104 |  | 0.1217 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_pkh | tanpa_2020_2022 | nilai | promotor | 0.0105 | 0.0037 | 0.1006 | -0.0024 | 0.0216 |  | 0.1128 | 7,904.0000 | 24,143.0000 |
| M2 | susenas | satuan | bs_pkh | bobot | nilai | promotor | 0.0085 | 0.0031 | 0.1420 | -0.0034 | 0.0188 |  | 0.1154 | 9,041.0000 | 30,715.0000 |
| M2 | susenas | satuan | bs_kks | utama | nilai | promotor | 0.0008 | 0.0038 | 0.9080 | -0.0156 | 0.0160 | 0.9080 | 0.1548 | 8,049.0000 | 24,986.0000 |
| M2 | susenas | satuan | bs_kks | tanpa_C | nilai | promotor | 0.0062 | 0.0030 | 0.4138 | -0.0119 | 0.0171 |  | 0.1580 | 21,738.0000 | 66,695.0000 |
| M2 | susenas | satuan | bs_kks | prov_tahun | nilai | promotor | -0.0028 | 0.0040 | 0.5950 | -0.0165 | 0.0101 |  | 0.1548 | 8,049.0000 | 24,986.0000 |
| M2 | susenas | satuan | bs_kks | tanpa_2020_2022 | nilai | promotor | 0.0006 | 0.0043 | 0.9408 | -0.0179 | 0.0179 |  | 0.1584 | 6,698.0000 | 18,427.0000 |
| M2 | susenas | satuan | bs_kks | bobot | nilai | promotor | 0.0033 | 0.0034 | 0.5916 | -0.0120 | 0.0172 |  | 0.1463 | 8,049.0000 | 24,986.0000 |
| M2 | susenas | satuan | bs_bpnt | utama | nilai | promotor | 0.0021 | 0.0071 | 0.8336 | -0.0234 | 0.0287 | 0.8040 | 0.1164 | 6,903.0000 | 19,085.0000 |
| M2 | susenas | satuan | bs_bpnt | tanpa_C | nilai | promotor | -0.0041 | 0.0104 | 0.7990 | -0.0304 | 0.0357 |  | 0.1218 | 18,544.0000 | 50,802.0000 |
| M2 | susenas | satuan | bs_bpnt | prov_tahun | nilai | promotor | 0.0055 | 0.0061 | 0.5704 | -0.0182 | 0.0302 |  | 0.1164 | 6,903.0000 | 19,085.0000 |
| M2 | susenas | satuan | bs_bpnt | tanpa_2020_2022 | nilai | promotor | 0.0027 | 0.0088 | 0.8196 | -0.0258 | 0.0316 |  | 0.0970 | 5,201.0000 | 12,381.0000 |
| M2 | susenas | satuan | bs_bpnt | bobot | nilai | promotor | 0.0057 | 0.0060 | 0.5850 | -0.0207 | 0.0317 |  | 0.1105 | 6,903.0000 | 19,085.0000 |
| M3 | susenas | satuan | migran_kab_share | utama | nilai | promotor | -0.0009 | 0.0009 | 0.5254 | -0.0043 | 0.0020 | 0.5300 | 0.0446 | 11,436.0000 | 53,711.0000 |
| M3 | susenas | satuan | migran_kab_share | tanpa_C | nilai | promotor | -0.0001 | 0.0006 | 0.9434 | -0.0030 | 0.0021 |  | 0.0420 | 31,171.0000 | 144,154.0000 |
| M3 | susenas | satuan | migran_kab_share | prov_tahun | nilai | promotor | -0.0007 | 0.0008 | 0.6060 | -0.0039 | 0.0022 |  | 0.0446 | 11,436.0000 | 53,711.0000 |
| M3 | susenas | satuan | migran_kab_share | tanpa_2020_2022 | nilai | promotor | -0.0009 | 0.0007 | 0.5496 | -0.0045 | 0.0023 |  | 0.0438 | 9,908.0000 | 40,632.0000 |
| M3 | susenas | satuan | migran_kab_share | bobot | nilai | promotor | -0.0012 | 0.0009 | 0.4876 | -0.0054 | 0.0024 |  | 0.0518 | 11,436.0000 | 53,711.0000 |
| V3 | susenas | satuan | lantai_tanah | utama | nilai | promotor | 0.0001 | 0.0014 | 0.9462 | -0.0052 | 0.0053 | 0.9580 | 0.0331 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | lantai_tanah | tanpa_C | nilai | promotor | 0.0022 | 0.0009 | 0.2914 | -0.0024 | 0.0068 |  | 0.0410 | 24,514.0000 | 82,305.0000 |
| V3 | susenas | satuan | lantai_tanah | prov_tahun | nilai | promotor | 0.0024 | 0.0014 | 0.1832 | -0.0015 | 0.0067 |  | 0.0331 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | lantai_tanah | tanpa_2020_2022 | nilai | promotor | 0.0003 | 0.0015 | 0.9090 | -0.0052 | 0.0058 |  | 0.0343 | 7,904.0000 | 24,143.0000 |
| V3 | susenas | satuan | lantai_tanah | bobot | nilai | promotor | -0.0000 | 0.0011 | 0.9890 | -0.0049 | 0.0046 |  | 0.0294 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | atap_rapuh | utama | nilai | promotor | -0.0025 | 0.0010 | 0.4100 | -0.0098 | 0.0054 | 0.4740 | 0.0217 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | atap_rapuh | tanpa_C | nilai | promotor | 0.0041 | 0.0038 | 0.5020 | -0.0098 | 0.0136 |  | 0.0231 | 24,514.0000 | 82,305.0000 |
| V3 | susenas | satuan | atap_rapuh | prov_tahun | nilai | promotor | -0.0003 | 0.0013 | 0.9054 | -0.0083 | 0.0076 |  | 0.0217 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | atap_rapuh | tanpa_2020_2022 | nilai | promotor | -0.0019 | 0.0010 | 0.5188 | -0.0096 | 0.0062 |  | 0.0225 | 7,904.0000 | 24,143.0000 |
| V3 | susenas | satuan | atap_rapuh | bobot | nilai | promotor | -0.0020 | 0.0009 | 0.4202 | -0.0084 | 0.0047 |  | 0.0199 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | rumah_milik | utama | nilai | promotor | 0.0046 | 0.0019 | 0.1278 | -0.0017 | 0.0102 | 0.1740 | 0.8187 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | rumah_milik | tanpa_C | nilai | promotor | 0.0033 | 0.0014 | 0.1000 | -0.0008 | 0.0082 |  | 0.8323 | 24,514.0000 | 82,305.0000 |
| V3 | susenas | satuan | rumah_milik | prov_tahun | nilai | promotor | 0.0049 | 0.0021 | 0.1220 | -0.0017 | 0.0107 |  | 0.8187 | 9,041.0000 | 30,715.0000 |
| V3 | susenas | satuan | rumah_milik | tanpa_2020_2022 | nilai | promotor | 0.0069 | 0.0017 | 0.0420 | 0.0004 | 0.0126 |  | 0.8171 | 7,904.0000 | 24,143.0000 |
| V3 | susenas | satuan | rumah_milik | bobot | nilai | promotor | 0.0051 | 0.0019 | 0.1432 | -0.0025 | 0.0114 |  | 0.7977 | 9,041.0000 | 30,715.0000 |
| V1 | susenas | satuan | bencana_alami | utama | nilai | promotor | 0.0449 | 0.0080 | 0.3558 | -0.6250 | 0.7149 |  | 0.2312 | 26.0000 | 5,231.0000 |
| V1 | susenas | satuan | bencana_alami | tanpa_C | nilai | promotor | 0.0250 | 0.0114 | 0.5174 | -0.1204 | 0.1052 |  | 0.1791 | 27.0000 | 14,038.0000 |
| V1 | susenas | satuan | bencana_alami | bobot | nilai | promotor | 0.0413 | 0.0080 | 0.3818 | -0.6243 | 0.7070 |  | 0.2328 | 26.0000 | 5,231.0000 |
| V2 | susenas | satuan | bencana_trauma | utama | nilai | promotor | 0.0619 | 0.0056 | 0.1678 | -0.4680 | 0.5917 |  | 0.1214 | 26.0000 | 5,231.0000 |
| V2 | susenas | satuan | bencana_trauma | tanpa_C | nilai | promotor | 0.0395 | 0.0061 | 0.1006 | -0.0175 | 0.0737 |  | 0.0839 | 27.0000 | 14,038.0000 |
| V2 | susenas | satuan | bencana_trauma | bobot | nilai | promotor | 0.0580 | 0.0059 | 0.1826 | -0.4554 | 0.5714 |  | 0.1175 | 26.0000 | 5,231.0000 |
| D83 | podes_D83_rujukan | satuan | konflik_massal_B11 | rujukan_D83 | biner_x100 | promotor | -0.5813 | 0.2761 | 0.1314 | -1.5100 | 0.1950 | 0.1900 | 3.4916 | 17,333.0000 | 86,665.0000 |

## 6. Lag terdistribusi dan plasebo F (semua luaran panel, kolom utama)

| kode | luaran | komponen | b | se_kab | p_ri | n_obs |
|---|---|---|---|---|---|---|
| K0 | a_komunal | F | 0.0796 | 0.1006 | 0.8504 | 33,639.0000 |
| K0 | a_komunal | C0 | 0.1050 | 0.1434 | 0.8248 | 33,639.0000 |
| K0 | a_komunal | L0 | 0.2150 | 0.1844 | 0.6764 | 33,639.0000 |
| K0 | a_komunal | L1 | 0.3321 | 0.1760 | 0.5272 | 33,639.0000 |
| K0 | a_komunal | L2 | 0.2440 | 0.2573 | 0.6870 | 33,639.0000 |
| K0 | a_komunal | S | 0.4121 | 0.4581 | 0.8006 | 33,639.0000 |
| K1 | b_konflik | F | -0.2135 | 0.1184 | 0.5994 | 33,639.0000 |
| K1 | b_konflik | C0 | -0.4427 | 0.2167 | 0.3914 | 33,639.0000 |
| K1 | b_konflik | L0 | -0.3127 | 0.2749 | 0.5770 | 33,639.0000 |
| K1 | b_konflik | L1 | -0.1698 | 0.2486 | 0.7930 | 33,639.0000 |
| K1 | b_konflik | L2 | -0.2624 | 0.3106 | 0.6740 | 33,639.0000 |
| K1 | b_konflik | S | -0.4705 | 0.6510 | 0.7458 | 33,639.0000 |
| K2 | a_komunal | F | -0.0343 | 0.0242 | 0.5840 | 46,449.0000 |
| K2 | a_komunal | C0 | -0.0157 | 0.0313 | 0.8110 | 46,449.0000 |
| K2 | a_komunal | L0 | -0.0075 | 0.0453 | 0.8964 | 46,449.0000 |
| K2 | a_komunal | L1 | -0.0280 | 0.0362 | 0.6512 | 46,449.0000 |
| K2 | a_komunal | L2 | 0.0122 | 0.0377 | 0.8424 | 46,449.0000 |
| K2 | a_komunal | S | 0.0926 | 0.0891 | 0.5374 | 46,449.0000 |
| K3 | a2_kerusuhan | F | -0.0329 | 0.0332 | 0.6636 | 46,449.0000 |
| K3 | a2_kerusuhan | C0 | 0.0167 | 0.0398 | 0.8008 | 46,449.0000 |
| K3 | a2_kerusuhan | L0 | -0.0035 | 0.0567 | 0.9434 | 46,449.0000 |
| K3 | a2_kerusuhan | L1 | -0.0146 | 0.0593 | 0.8322 | 46,449.0000 |
| K3 | a2_kerusuhan | L2 | 0.0023 | 0.0459 | 0.9998 | 46,449.0000 |
| K3 | a2_kerusuhan | S | 0.1895 | 0.1321 | 0.4204 | 46,449.0000 |
| K4 | b_kekerasan | F | -0.0687 | 0.0549 | 0.4842 | 46,449.0000 |
| K4 | b_kekerasan | C0 | -0.1175 | 0.0793 | 0.2530 | 46,449.0000 |
| K4 | b_kekerasan | L0 | -0.0581 | 0.0887 | 0.5176 | 46,449.0000 |
| K4 | b_kekerasan | L1 | 0.0587 | 0.0743 | 0.5744 | 46,449.0000 |
| K4 | b_kekerasan | L2 | 0.1031 | 0.0847 | 0.3262 | 46,449.0000 |
| K4 | b_kekerasan | S | 0.0216 | 0.1498 | 0.9580 | 46,449.0000 |
| K5 | c_protes | F | 0.0476 | 0.0681 | 0.7432 | 46,449.0000 |
| K5 | c_protes | C0 | 0.0733 | 0.0838 | 0.6684 | 46,449.0000 |
| K5 | c_protes | L0 | 0.1342 | 0.0885 | 0.4138 | 46,449.0000 |
| K5 | c_protes | L1 | 0.1015 | 0.0855 | 0.5920 | 46,449.0000 |
| K5 | c_protes | L2 | -0.0097 | 0.0787 | 0.8820 | 46,449.0000 |
| K5 | c_protes | S | 0.4427 | 0.2405 | 0.4840 | 46,449.0000 |
| K6 | korban_any | F | 0.0001 | 0.0003 | 0.8294 | 61,905.0000 |
| K6 | korban_any | L0 | 0.0012 | 0.0008 | 0.0872 | 61,905.0000 |
| K6 | korban_any | L1 | -0.0008 | 0.0005 | 0.2282 | 61,905.0000 |
| K6 | korban_any | L2 | 0.0005 | 0.0007 | 0.4868 | 61,905.0000 |
| K6 | korban_any | S | -0.0006 | 0.0013 | 0.6800 | 61,905.0000 |
| M1 | lexp | F | -0.0001 | 0.0020 | 0.9934 | 35,021.0000 |
| M1 | lexp | L0 | 0.0027 | 0.0031 | 0.5056 | 35,021.0000 |
| M1 | lexp | L1 | -0.0023 | 0.0022 | 0.5464 | 35,021.0000 |
| M1 | lexp | L2 | -0.0040 | 0.0014 | 0.3212 | 35,021.0000 |
| M1 | lexp | S | 0.0016 | 0.0080 | 0.7860 | 35,021.0000 |
| M1 | kerja_share | F | 0.0002 | 0.0007 | 0.8310 | 67,496.0000 |
| M1 | kerja_share | L0 | -0.0002 | 0.0004 | 0.7460 | 67,496.0000 |
| M1 | kerja_share | L1 | -0.0011 | 0.0006 | 0.2292 | 67,496.0000 |
| M1 | kerja_share | L2 | -0.0011 | 0.0005 | 0.2426 | 67,496.0000 |
| M1 | kerja_share | S | -0.0036 | 0.0012 | 0.1124 | 67,496.0000 |
| M1 | tani_share | F | -0.0004 | 0.0009 | 0.8552 | 67,494.0000 |
| M1 | tani_share | L0 | -0.0007 | 0.0008 | 0.6738 | 67,494.0000 |
| M1 | tani_share | L1 | -0.0011 | 0.0008 | 0.5210 | 67,494.0000 |
| M1 | tani_share | L2 | 0.0002 | 0.0012 | 0.9112 | 67,494.0000 |
| M1 | tani_share | S | 0.0060 | 0.0034 | 0.2406 | 67,494.0000 |
| M1 | food_share | F | 0.0002 | 0.0006 | 0.9232 | 11,463.0000 |
| M1 | food_share | L0 | -0.0013 | 0.0010 | 0.3804 | 11,463.0000 |
| M1 | food_share | L1 | 0.0014 | 0.0012 | 0.1848 | 11,463.0000 |
| M1 | food_share | L2 | -0.0017 | 0.0010 | 0.2436 | 11,463.0000 |
| M1 | food_share | S | 0.0052 | 0.0044 | 0.5492 | 11,463.0000 |
| M2 | bs_any | F | -0.0014 | 0.0044 | 0.8532 | 23,915.0000 |
| M2 | bs_any | L0 | 0.0097 | 0.0053 | 0.2938 | 23,915.0000 |
| M2 | bs_any | L1 | -0.0010 | 0.0043 | 0.8926 | 23,915.0000 |
| M2 | bs_any | L2 | 0.0032 | 0.0036 | 0.5938 | 23,915.0000 |
| M2 | bs_any | S | -0.0280 | 0.0106 | 0.1866 | 23,915.0000 |
| M2 | bs_pkh | F | 0.0041 | 0.0015 | 0.2446 | 23,915.0000 |
| M2 | bs_pkh | L0 | -0.0002 | 0.0018 | 0.9120 | 23,915.0000 |
| M2 | bs_pkh | L1 | 0.0057 | 0.0023 | 0.1582 | 23,915.0000 |
| M2 | bs_pkh | L2 | 0.0036 | 0.0019 | 0.1654 | 23,915.0000 |
| M2 | bs_pkh | S | 0.0158 | 0.0068 | 0.0920 | 23,915.0000 |
| M2 | bs_kks | F | 0.0033 | 0.0015 | 0.4922 | 18,306.0000 |
| M2 | bs_kks | L0 | 0.0012 | 0.0017 | 0.8264 | 18,306.0000 |
| M2 | bs_kks | L1 | 0.0049 | 0.0025 | 0.3210 | 18,306.0000 |
| M2 | bs_kks | L2 | 0.0008 | 0.0013 | 0.8098 | 18,306.0000 |
| M2 | bs_kks | S | 0.0081 | 0.0053 | 0.4088 | 18,306.0000 |
| M2 | bs_bpnt | F | 0.0172 | 0.0127 | 0.1432 | 12,389.0000 |
| M2 | bs_bpnt | L0 | 0.0141 | 0.0122 | 0.2796 | 12,389.0000 |
| M2 | bs_bpnt | L1 | 0.0180 | 0.0132 | 0.3046 | 12,389.0000 |
| M2 | bs_bpnt | L2 | 0.0069 | 0.0067 | 0.4464 | 12,389.0000 |
| M2 | bs_bpnt | S | 0.0502 | 0.0208 | 0.0986 | 12,389.0000 |
| M3 | migran_kab_share | F | 0.0003 | 0.0003 | 0.6236 | 53,711.0000 |
| M3 | migran_kab_share | L0 | -0.0003 | 0.0003 | 0.5262 | 53,711.0000 |
| M3 | migran_kab_share | L1 | -0.0002 | 0.0004 | 0.8092 | 53,711.0000 |
| M3 | migran_kab_share | L2 | 0.0001 | 0.0004 | 0.7518 | 53,711.0000 |
| M3 | migran_kab_share | S | -0.0014 | 0.0011 | 0.4776 | 53,711.0000 |
| V3 | lantai_tanah | F | -0.0002 | 0.0008 | 0.9162 | 23,915.0000 |
| V3 | lantai_tanah | L0 | 0.0002 | 0.0007 | 0.7576 | 23,915.0000 |
| V3 | lantai_tanah | L1 | 0.0004 | 0.0007 | 0.7256 | 23,915.0000 |
| V3 | lantai_tanah | L2 | -0.0000 | 0.0007 | 0.9044 | 23,915.0000 |
| V3 | lantai_tanah | S | -0.0026 | 0.0024 | 0.6302 | 23,915.0000 |
| V3 | atap_rapuh | F | -0.0005 | 0.0006 | 0.7882 | 23,915.0000 |
| V3 | atap_rapuh | L0 | -0.0000 | 0.0004 | 0.9954 | 23,915.0000 |
| V3 | atap_rapuh | L1 | -0.0014 | 0.0009 | 0.6226 | 23,915.0000 |
| V3 | atap_rapuh | L2 | -0.0006 | 0.0010 | 0.7156 | 23,915.0000 |
| V3 | atap_rapuh | S | -0.0004 | 0.0027 | 0.8922 | 23,915.0000 |
| V3 | rumah_milik | F | 0.0019 | 0.0013 | 0.4284 | 23,915.0000 |
| V3 | rumah_milik | L0 | 0.0027 | 0.0006 | 0.2286 | 23,915.0000 |
| V3 | rumah_milik | L1 | 0.0006 | 0.0011 | 0.8414 | 23,915.0000 |
| V3 | rumah_milik | L2 | 0.0016 | 0.0019 | 0.2794 | 23,915.0000 |
| V3 | rumah_milik | S | 0.0062 | 0.0022 | 0.1752 | 23,915.0000 |

## 7. Keseimbangan (§4.4)

| desain | n_unit_balance | statistik | p_ri |
|---|---|---|---|
| K0 a_komunal log1p; K0 a_komunal utama; K1 b_konflik log1p; K1 b_konflik utama | 2,827.0000 | 0.0226 | 0.6514 |
| K2 a_komunal log1p; K2 a_komunal utama; K3 a2_kerusuhan log1p; K3 a2_kerusuhan utama; K4 b_kekerasan log1p; K4 b_kekerasan utama; K5 c_protes log1p; K5 c_protes utama | 5,091.0000 | 0.0268 | 0.0442 |
| K6 korban_any utama | 11,915.0000 | 0.0041 | 0.3922 |
| M1 lexp tanpa_2020_2022; M1 lexp utama | 9,184.0000 | 0.0069 | 0.2480 |
| M1 kerja_share utama | 12,262.0000 | 0.0049 | 0.3408 |
| M1 tani_share utama | 12,262.0000 | 0.0049 | 0.3410 |
| M1 food_share tanpa_2020_2022; M1 food_share utama | 4,773.0000 | 0.0054 | 0.4894 |
| M2 bs_any utama; M2 bs_pkh utama; V3 atap_rapuh utama; V3 lantai_tanah utama; V3 rumah_milik utama | 9,041.0000 | 0.0052 | 0.2898 |
| M2 bs_kks utama | 8,049.0000 | 0.0057 | 0.2850 |
| M2 bs_bpnt utama | 6,903.0000 | 0.0046 | 0.5014 |
| M3 migran_kab_share utama | 11,436.0000 | 0.0051 | 0.3980 |
| D83 konflik_massal_B11 rujukan_D83 | 17,333.0000 | 0.0091 | 0.4580 |

## 8. Catatan sesudah run (ditambahkan tangan; angka dari tabel di atas dan dari `p47_*.csv`)

Run penuh pertama (08:43–09:18, kode f92dda19…) berhenti di cek identitas SD sebaran nol = D87 karena toleransinya terlalu ketat (selisih relatif 1,19e-8 lawan toleransi 1e-8, galat pembulatan). Run itu berhenti sebelum keseimbangan dan estimasi, jadi tidak ada β yang dihitung. Perbaikan (toleransi relatif 1e-6, cek FWL diperluas ke 28 desain) dicatat di log deviasi sebelum run ulang. Log run pertama: `2. log/p47_pap5_estimasi_run1_berhenti.log`. Semua angka di berkas ini berasal dari run kedua (kode da530c6f…).

Sampel ACLED kecamatan gagal keseimbangan: R² gabungan 0,027, p RI 0,044. Kemiringan paparan berkorelasi dengan fac_sd_n (p 0,017) dan crime_theft (p 0,006), dan vektor ketimpangan k05/k08/log_pop juga menyimpang (p 0,046; 0,000; 0,003). PAP hanya mengikat aturan 4 pada K0. Walau begitu, K2–K5 sebaiknya tidak dibaca sebagai efek indeks. Sampel K0 dan semua sampel Susenas kolom utama lolos (p 0,25–0,65).

Himpunan RI V1 dan V2 pada kolom utama dan kolom bobot menyentuh tepi grid (b ± 12 SD sebaran nol; kolom `ri_batas_grid`). Inversi uji dengan statistik pasangan D83 (koefisien indeks teramati pada tarikan) tidak memberi himpunan terbatas di potong lintang dengan efek tetap provinsi dan C. Himpunan itu tidak informatif. Nilai p RI pada τ = 0 tidak terpengaruh, dan aturan validasi memakai p tersebut.

Komponen F untuk ACLED 2023 (gempa tahun 2024) hanya mencakup Januari–April 2024, karena katalog berakhir 30 April 2024. Tahun itu tetap dipakai karena PAP §4.2 hanya membuang ACLED 2024. Pilihan ini tidak memengaruhi aturan baca mana pun.

Satu-satunya p RI < 0,05 di antara semua kepekaan adalah rumah_milik tanpa 2020–2022 (β 0,0069, p 0,042). Kepekaan tidak bisa memberi label (§6), dan kolom utamanya p 0,128 (Westfall–Young 0,416).
