# Number check for v4 (`main.tex`)

Date: 13 November 2026. Scope: every number in the abstract, the introduction, Section 6 (Results and Discussion, including Limitations) and the conclusion. Single digits 1 to 7 written as numerals, equation and table references, degrees of freedom and figure-note text are excluded.

Method: `cek4.py` (scratchpad, not part of the replication package) extracts each numeric token from those sections, looks it up in a hand-written map from number to source row and column, reads the value from the CSV in `v2_fable/5. output/tables/`, and checks that it rounds to the number printed. Line numbers (L) refer to `v4_craft/main.tex`. No estimation was run and no output file was changed.

Result: 297 distinct numbers (407 occurrences) checked; 297 traced and matching; 0 untraced.

Notes on what the check can and cannot show:

- A number that occurs with two meanings (for example 0.23 as the size of the estimate and as a q-value; 1.65 as three interval ends) is listed with every source that matches; the check passes if each listed source rounds to it.
- Rows marked `derived` are arithmetic on traced numbers (baseline plus upper end; N_T times upper end; SE times root 7; leave-one-out means; upper end over the L1 baseline; 17/538).
- Rows marked `literature` (15 percent, 30 percent) repeat magnitudes that the v3 text attributes to Silverio-Murillo et al. (2024) and Garcia Hombrados (2020). They are not project output and were not re-verified against the papers in this pass.
- Coverage 0.77 is read from `tab_A9_daya_cakupan_v3.tex` (0.768), whose source is `d02_cakupan_v3_PLASEBO.csv`.
- Numbers outside the four sections (Sections 2 to 5 and the appendices) were carried over from v3 unchanged, except 7,501 (N_T + N_C), which is in the table below, and were not re-checked here.

| Number | Where in the text | Source file / row |
|---|---|---|
| 2005 | Abstract L36, Introduction L52, Results L495, Results L551, Results L553 | calendar years / COVID-19 label |
| 2024 | Abstract L36, Introduction L52, Results L507, Results L551 | calendar years / COVID-19 label |
| 50 | Abstract L36, Introduction L54, Conclusion L557 | d02_estimasi_v3.csv: row F_T, col estimasi_pp (value 49.99) |
| -0.23 | Abstract L36, Introduction L56, Results L431, Results L515, Results L545, Conclusion L557 | d02_estimasi_v3.csv: row tau, col estimasi_pp (value -0.2307); d02_estimasi_v3.csv: row R9_pencemaran_48, col estimasi_pp (value -0.2307) |
| 95 | Abstract L36, Introduction L56, Results L431 | confidence level |
| -4.87 | Abstract L36, Introduction L56, Results L431, Results L443, Conclusion L557 | d02_estimasi_v3.csv: row tau, col ci95_cv3_lo_pp (value -4.869) |
| 4.41 | Abstract L36, Introduction L56, Results L431, Conclusion L557 | d02_estimasi_v3.csv: row tau, col ci95_cv3_hi_pp (value 4.407) |
| 3.11 | Abstract L36, Introduction L56, Results L431, Results L481, Conclusion L557 | d02_estimasi_v3.csv: row tau, col dasar_pp (value 3.107) |
| -6.9 | Abstract L36, Conclusion L559 | d02_per_episode_v3.csv: Palu 2018, col tau_pp (value -6.912) |
| +9.1 | Abstract L36, Conclusion L559 | d02_per_episode_v3.csv: Sumatera Barat 2009, col tau_pp (value 9.137) |
| 22 | Introduction L50 | derived: max h_e over main episodes, D1_tabel_episode_v3.csv (21.9) (value 21.9) |
| 7,501 | Introduction L52 | d04_boottest_v3.csv: tau, n_obs (value 7501) |
| 20.5 | Introduction L54, Results L423 | d02_estimasi_v3.csv: row F_T, col dasar_pp (value 20.48) |
| 142 | Introduction L56, Results L431, Results L435 | d07_angka_naskah_v3.csv: tau upper CV3 as % baseline (value 141.9) |
| 146 | Introduction L56 | d07_angka_naskah_v3.csv: tau upper WCR Webb as % baseline (value 146.4) |
| 150 | Introduction L56, Results L435 | d07_angka_naskah_v3.csv: tau upper WCR Rademacher as % baseline (value 149.7) |
| 5.45 | Introduction L56, Results L445 | d02_mde_v3.csv: tau, mde_pp (value 5.452) |
| 175 | Introduction L56 | d02_mde_v3.csv: tau, mde_pct_dasar_terlihat (value 175.3) |
| 3.1 | Introduction L58, Results L441 | d02_estimasi_v3.csv: row tau, col dasar_pp (value 3.107) |
| 7.5 | Introduction L58, Results L441, Results L513, Conclusion L557 | derived: baseline + CV3 upper end (d02_estimasi_v3.csv tau) (value 7.515) |
| 62 | Introduction L58, Results L441 | derived: N_T x CV3 upper end (d07_angka_naskah_v3.csv row 'additional unit reports') (value 62.23) |
| 1,412 | Introduction L58, Results L441 | d07_angka_naskah_v3.csv: N_T total (value 1412) |
| 15 | Introduction L58, Results L445 | literature: 15 percent rise in assault, Silverio-Murillo et al. (2024), as in v3 text; not from project output |
| 30 | Introduction L58, Results L445, Results L547 | d07_angka_naskah_v3.csv: placebo cells total (Results); also literature magnitude, see below (value 30); literature: 30 percent fall in burglary, Garcia Hombrados (2020), as in v3 text; not from project output |
| -6.91 | Introduction L60, Results L449 | d02_per_episode_v3.csv: Palu 2018, col tau_pp (value -6.912) |
| +9.14 | Introduction L60, Results L449, Results L495, Results L509 | d02_per_episode_v3.csv: Sumatera Barat 2009, col tau_pp (value 9.137) |
| 0.36 | Introduction L60, Results L481, Results L545 | d02_daya_pratren_v3.csv: iid_level, trend 50%, daya_salah_satu (value 0.3552) |
| 8.80 | Introduction L62, Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col estimasi_pp (value 8.8) |
| -1.32 | Introduction L62, Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col ci95_cv3_lo_pp (value -1.321) |
| 18.92 | Introduction L62, Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col ci95_cv3_hi_pp (value 18.92) |
| 2004 | Introduction L64, Results L481 | calendar years / COVID-19 label |
| 2015 | Introduction L64 | calendar years / COVID-19 label |
| 1990 | Introduction L64 | calendar years / COVID-19 label |
| -2003 | Introduction L64 | calendar years / COVID-19 label |
| 9 | Introduction L68 | Appendix B: interval width about 9.3 (CV3 hi - lo = 9.28) |
| 50.0 | Results L423 | d02_estimasi_v3.csv: row F_T, col estimasi_pp (value 49.99) |
| 10.0 | Results L423 | d02_estimasi_v3.csv: row F_T, col se_cv3_pp (value 9.976) |
| 18.2 | Results L423 | d02_estimasi_v3.csv: row F_T, col ci95_cv3_lo_pp (value 18.24) |
| 81.7 | Results L423 | d02_estimasi_v3.csv: row F_T, col ci95_cv3_hi_pp (value 81.74) |
| 0.008 | Results L423 | d02_estimasi_v3.csv: row F_T, col p_cv3_kanan (value 0.007649) |
| 24.6 | Results L423 | d02_estimasi_v3.csv: row F_korban_T, col estimasi_pp (value 24.58) |
| 1.8 | Results L423 | d02_estimasi_v3.csv: row F_korban_T, col dasar_pp (value 1.802) |
| 14.4 | Results L423 | d02_estimasi_v3.csv: row F_C_vs_R, col estimasi_pp (value 14.44) |
| 10.3 | Results L423 | d02_estimasi_v3.csv: row F_C_vs_R, col se_cv3_pp (value 10.33) |
| 34.0 | Results L425 | d02_estimasi_v3.csv: row F_VI, col estimasi_pp (value 34.02) |
| 47.0 | Results L425 | d02_estimasi_v3.csv: row F_VII, col estimasi_pp (value 47.01) |
| 86.0 | Results L425 | d02_estimasi_v3.csv: row F_VIII, col estimasi_pp (value 85.97) |
| 7.6 | Results L425 | d02_per_episode_v3.csv: Sumatera Barat 2009, col F_VI_pp (value 7.555) |
| 51.3 | Results L425 | d02_per_episode_v3.csv: Sumatera Barat 2009, col F_VII_pp (value 51.29) |
| 95.0 | Results L425 | d02_per_episode_v3.csv: Sumatera Barat 2009, col F_VIII_pp (value 95) |
| 44.4 | Results L425 | d02_per_episode_v3.csv: Pidie Jaya 2016, col F_VI_pp (value 44.38) |
| 62.1 | Results L425 | d02_per_episode_v3.csv: Pidie Jaya 2016, col F_VII_pp (value 62.07) |
| 76.9 | Results L425 | d02_per_episode_v3.csv: Pidie Jaya 2016, col F_VIII_pp (value 76.95) |
| 53.4 | Results L425 | d02_per_episode_v3.csv: Yogyakarta 2006, col F_VI_pp (value 53.4) |
| 53.7 | Results L425 | d02_per_episode_v3.csv: Yogyakarta 2006, col F_VII_pp (value 53.74) |
| 30.7 | Results L425 | d02_per_episode_v3.csv: Maluku 2023, col F_VI_pp (value 30.74) |
| 21.0 | Results L425 | d02_per_episode_v3.csv: Maluku 2023, col F_VII_pp (value 20.96) |
| 21 | Results L425 | d02_per_episode_v3.csv: Maluku 2023, col n_T_bersih (value 21) |
| 1.90 | Results L431, Results L445 | d02_estimasi_v3.csv: row tau, col se_cv3_pp (value 1.896) |
| 0.91 | Results L431 | d02_estimasi_v3.csv: row tau, col p_cv3 (value 0.9071) |
| -4.38 | Results L435 | d04_boottest_v3.csv: tau, ci_wcrc_webb_lo_pp (value -4.382) |
| 4.55 | Results L435 | d04_boottest_v3.csv: tau, ci_wcrc_webb_hi_pp (value 4.549) |
| -4.18 | Results L435 | d04_boottest_v3.csv: tau, ci_wcrc_rad_lo_pp (value -4.182) |
| 4.65 | Results L435 | d04_boottest_v3.csv: tau, ci_wcrc_rad_hi_pp (value 4.65) |
| 0.90 | Results L435 | d04_boottest_v3.csv: tau, p_wcrc_webb (value 0.9027) |
| 0.89 | Results L435 | d04_boottest_v3.csv: tau, p_wcrc_rademacher (value 0.8906) |
| 0.5 | Results L435, Results L497 | Mbar grid values (PAP_v3.md section 7) |
| -6.58 | Results L435, Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar .5, lb (value -6.581) |
| 4.59 | Results L435, Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar .5, ub (value 4.59) |
| -0.20 | Results L435, Results L531 | d02_estimasi_v3.csv: row tau, col acuan_rata_plasebo_pp (value -0.1996); d02_estimasi_v3.csv: row MD_musyawarah, estimasi_pp / 100 (meetings) (value -0.2028) |
| 1.57 | Results L435 | d02_estimasi_v3.csv: row tau, col acuan_sd_plasebo_pp (value 1.572) |
| -2.98 | Results L435 | d02_estimasi_v3.csv: row tau, col acuan_fisher_lo_pp (value -2.984) |
| 2.92 | Results L435 | d02_estimasi_v3.csv: row tau, col acuan_fisher_hi_pp (value 2.921) |
| 77 | Results L435 | tab_A9_daya_cakupan_v3.tex Panel B (reference coverage 0.768; d02_cakupan_v3_PLASEBO.csv) (value 76.8) |
| +1.01 | Results L437, Results L519 | d02_estimasi_v3.csv: row tau_bobot_T, col estimasi_pp (value 1.01) |
| -8.71 | Results L437 | d02_estimasi_v3.csv: row tau_bobot_T, col ci95_cv3_lo_pp (value -8.709) |
| 10.73 | Results L437 | d02_estimasi_v3.csv: row tau_bobot_T, col ci95_cv3_hi_pp (value 10.73) |
| -1.23 | Results L437, Results L509, Results L545 | d02_estimasi_v3.csv: row tau_v1, col estimasi_pp (value -1.225); d02_estimasi_v3.csv: row R8_C_seluruh_jejak, col estimasi_pp (value -1.235) |
| -4.10 | Results L437 | d02_estimasi_v3.csv: row tau_v1, col ci95_cv3_lo_pp (value -4.098) |
| 1.65 | Results L437, Results L517, Results L537 | d02_estimasi_v3.csv: row tau_v1, col ci95_cv3_hi_pp (value 1.648); d02_estimasi_v3.csv: row R7_anggota_tunggal, col ci95_cv3_hi_pp (value 1.65); d02_estimasi_v3.csv: row HET_riwayat_selisih, col ci95_cv3_hi_pp (value 1.652) |
| -1.69 | Results L437, Results L505 | d02_estimasi_v3.csv: row tau_A, col estimasi_pp (value -1.687) |
| -5.12 | Results L437 | d02_estimasi_v3.csv: row tau_A, col ci95_cv3_lo_pp (value -5.119) |
| 1.75 | Results L437 | d02_estimasi_v3.csv: row tau_A, col ci95_cv3_hi_pp (value 1.746) |
| 11.2 | Results L441, Results L483 | d09_level_per_gelombang_v3.csv: Palu 2018, T, wave 2018 (value 11.18) |
| 1.63 | Results L445 | d02_mde_v3.csv: tau, se_cv3_rms_pp (value 1.626) |
| 6.4 | Results L445 | d07_angka_naskah_v3.csv: MDE tau at realised CV3 SE (value 6.355) |
| +0.10 | Results L449 | d02_per_episode_v3.csv: Yogyakarta 2006, col tau_pp (value 0.1021) |
| +0.47 | Results L449 | d02_per_episode_v3.csv: Cianjur 2022, col tau_pp (value 0.4706) |
| +1.07 | Results L449 | d02_per_episode_v3.csv: Maluku 2023, col tau_pp (value 1.066) |
| -1.39 | Results L449 | d02_per_episode_v3.csv: Pidie Jaya 2016, col tau_pp (value -1.388) |
| -4.09 | Results L449, Results L495 | d02_per_episode_v3.csv: Lombok 2018, col tau_pp (value -4.091) |
| 2021 | Results L449, Results L483, Results L507 | calendar years / COVID-19 label |
| 20 | Results L449, Results L495, Results L509, Results L551 | d02_per_episode_v3.csv: Sumatera Barat 2009, col n_C_bersih (value 20); derived: h_e of Palu (20.1), D1_tabel_episode_v3.csv; also N_C West Sumatra (value 20.1) |
| 11.7 | Results L449, Results L483, Results L495 | d02_per_episode_v3.csv: Palu 2018, col lead_m2_pp (value 11.75); d09_level_per_gelombang_v3.csv: Sumatera Barat 2009, C, wave 2008 (value 11.67) |
| 4.2 | Results L449, Results L495 | d09_level_per_gelombang_v3.csv: Sumatera Barat 2009, C, wave 2011 (value 4.167) |
| 443 | Results L449 | d02_per_episode_v3.csv: Sumatera Barat 2009, col n_T_bersih (value 443) |
| 3.3 | Results L449, Results L495 | d09_level_per_gelombang_v3.csv: Sumatera Barat 2009, T, wave 2008 (value 3.348) |
| 5.0 | Results L449, Results L495 | d09_level_per_gelombang_v3.csv: Sumatera Barat 2009, T, wave 2011 (value 4.985); d09_level_per_gelombang_v3.csv: Lombok 2018, T, wave 2018 (value 4.981) |
| -1.79 | Results L461, Results L509 | d02_estimasi_v3.csv: row tau, col loo_min_pp (value -1.792); d02_estimasi_v3.csv: row R1_tanpa_sumbar, col estimasi_pp (value -1.792) |
| -5.06 | Results L461, Results L509 | d02_estimasi_v3.csv: row R1_tanpa_sumbar, col ci95_cv3_lo_pp (value -5.062) |
| 1.48 | Results L461, Results L509 | d02_estimasi_v3.csv: row R1_tanpa_sumbar, col ci95_cv3_hi_pp (value 1.478) |
| +0.88 | Results L461 | d02_estimasi_v3.csv: row tau, col loo_max_pp (value 0.8828) |
| +0.41 | Results L461 | derived: leave-one-out without Lombok from d02_per_episode_v3.csv tau_pp (value 0.4126) |
| -0.45 | Results L461 | derived: min leave-one-out over Yogyakarta, Pidie Jaya, Cianjur, Maluku (d02_per_episode_v3.csv) (value -0.4469) |
| -0.04 | Results L461 | derived: max leave-one-out over the same four episodes (value -0.03785) |
| 0.88 | Results L461 | d02_estimasi_v3.csv: row tau, col loo_max_pp (value 0.8828) |
| +1.84 | Results L467 | d02_estimasi_v3.csv: row lead_m2, col estimasi_pp (value 1.842) |
| -3.69 | Results L467 | d02_estimasi_v3.csv: row lead_m2, col ci95_cv3_lo_pp (value -3.689) |
| 7.37 | Results L467 | d02_estimasi_v3.csv: row lead_m2, col ci95_cv3_hi_pp (value 7.373) |
| +0.85 | Results L467 | d02_estimasi_v3.csv: row lead_m3, col estimasi_pp (value 0.848) |
| -0.60 | Results L467 | d02_estimasi_v3.csv: row lead_m3, col ci95_cv3_lo_pp (value -0.605) |
| 2.30 | Results L467 | d02_estimasi_v3.csv: row lead_m3, col ci95_cv3_hi_pp (value 2.301) |
| -0.72 | Results L467, Results L481 | d02_estimasi_v3.csv: row lead_m4, col estimasi_pp (value -0.7175); d02_estimasi_v3.csv: row R12_seimbang_lead_m4, col estimasi_pp (value -0.717) |
| -2.12 | Results L467 | d02_estimasi_v3.csv: row lead_m4, col ci95_cv3_lo_pp (value -2.121) |
| 0.69 | Results L467 | d02_estimasi_v3.csv: row lead_m4, col ci95_cv3_hi_pp (value 0.6861) |
| -1.00 | Results L467 | d02_estimasi_v3.csv: row lead_m5, col estimasi_pp (value -0.9952) |
| -6.96 | Results L467 | d02_estimasi_v3.csv: row lead_m5, col ci95_cv3_lo_pp (value -6.959) |
| 4.97 | Results L467 | d02_estimasi_v3.csv: row lead_m5, col ci95_cv3_hi_pp (value 4.969) |
| 0.43 | Results L467 | d02_pratren_v3.csv: L1, p_hotelling_F (value 0.4311) |
| 0.49 | Results L467 | d02_pratren_v3.csv: L3, p_hotelling_F (value 0.4922) |
| 0.07 | Results L467 | d02_pratren_v3.csv: L3, p_chi2 (value 0.07176) |
| 0.75 | Results L481 | d02_daya_pratren_v3.csv: iid_level, trend 100%, daya_salah_satu (value 0.7517) |
| 0.52 | Results L481 | d02_daya_pratren_v3.csv: random_walk, trend 100%, daya_salah_satu (value 0.5157) |
| 0.21 | Results L481 | d02_daya_pratren_v3.csv: random_walk, trend 50%, daya_salah_satu (value 0.2069) |
| 1.7 | Results L481, Results L483, Results L503 | d09_level_per_gelombang_v3.csv: Palu 2018, C, wave 2021 (value 1.694); d02_daya_pratren_v3.csv: iid_level, trend 50%, E_tau_bersyarat_lolos_pp (value 1.692) |
| 17 | Results L481 | d02_komposisi_lead_v3.csv: Pidie Jaya, k=-4, nT_lead (value 17) |
| 538 | Results L481 | d02_per_episode_v3.csv: Pidie Jaya 2016, col n_T_bersih (value 538) |
| +0.54 | Results L481 | d02_estimasi_v3.csv: row R12_seimbang_lead_m3, col estimasi_pp (value 0.5412) |
| +2.10 | Results L481 | d02_estimasi_v3.csv: row R12_seimbang_lead_m2, col estimasi_pp (value 2.102) |
| -1.71 | Results L481 | d02_estimasi_v3.csv: row R12_seimbang_tau, col estimasi_pp (value -1.712) |
| -5.15 | Results L481 | d02_estimasi_v3.csv: row R12_seimbang_tau, col ci95_cv3_lo_pp (value -5.152) |
| 1.73 | Results L481 | d02_estimasi_v3.csv: row R12_seimbang_tau, col ci95_cv3_hi_pp (value 1.727) |
| 24.3 | Results L483 | d09_level_per_gelombang_v3.csv: Palu 2018, T, wave 2014 (value 24.26) |
| 2014 | Results L483, Results L547 | calendar years / COVID-19 label |
| 4.8 | Results L483 | d09_level_per_gelombang_v3.csv: Palu 2018, C, wave 2014 (value 4.762) |
| 2018 | Results L483, Results L507, Results L545, Conclusion L561 | calendar years / COVID-19 label |
| 3.4 | Results L483 | d09_level_per_gelombang_v3.csv: Palu 2018, C, wave 2018 (value 3.408) |
| 2.6 | Results L483 | d09_level_per_gelombang_v3.csv: Palu 2018, T, wave 2021 (value 2.558) |
| +11.75 | Results L483 | d02_per_episode_v3.csv: Palu 2018, col lead_m2_pp (value 11.75) |
| 6.9 | Results L483 | d02_per_episode_v3.csv: Palu 2018, col tau_pp (value -6.912) |
| 15.0 | Results L495 | d09_level_per_gelombang_v3.csv: Sumatera Barat 2009, C, wave 2005 (value 15) |
| 2008 | Results L495 | calendar years / COVID-19 label |
| 2011 | Results L495 | calendar years / COVID-19 label |
| -2.56 | Results L495 | d02_per_episode_v3.csv: Sumatera Barat 2009, col lead_m2_pp (value -2.562) |
| 8.4 | Results L495 | d09_level_per_gelombang_v3.csv: Lombok 2018, T, wave 2011 (value 8.429) |
| 7.7 | Results L495 | d09_level_per_gelombang_v3.csv: Lombok 2018, T, wave 2014 (value 7.663) |
| +3.65 | Results L495 | d02_per_episode_v3.csv: Lombok 2018, col lead_m2_pp (value 3.653) |
| -0.29 | Results L497, Results L515 | d02_estimasi_v3.csv: row tau_L1, col estimasi_pp (value -0.2862); d02_estimasi_v3.csv: row R9_pencemaran_24, col estimasi_pp (value -0.285) |
| 3.62 | Results L497 | d02_estimasi_v3.csv: row tau_L1, col dasar_pp (value 3.625) |
| -2.17 | Results L497, Results L513 | d02_estimasi_v3.csv: row tau_L3, col estimasi_pp (value -2.171); d02_estimasi_v3.csv: row R5_alt_shakemap, col loo_max_pp (value -2.165) |
| 3.68 | Results L497 | d02_estimasi_v3.csv: row tau_L3, col dasar_pp (value 3.68) |
| -9.18 | Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar 1, lb (value -9.183) |
| 4.92 | Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar 1, ub (value 4.921) |
| 127 | Results L497 | derived: L1 Mbar 0.5 upper end / L1 baseline (value 126.6) |
| 136 | Results L497 | derived: L1 Mbar 1 upper end / L1 baseline (value 135.8) |
| 8.19 | Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar 2, ub (value 8.185) |
| 0 | Results L497, Results L499 | Mbar grid values (PAP_v3.md section 7) |
| -4.75 | Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar 0, lb (value -4.75) |
| 4.18 | Results L497 | d03_honestdid_v3.csv: L1, rm, Mbar 0, ub (value 4.177) |
| 1.2 | Results L497 | d07_angka_naskah_v3.csv: HonestDiD L3 breakdown Mbar for +100% of the set baseline (value 1.2) |
| -2.21 | Results L499 | d07_angka_naskah_v3.csv: HonestDiD L3 smoothness M=0 (d03_honestdid_v3.csv sd) (value -2.21) |
| -0.50 | Results L499 | d07_angka_naskah_v3.csv: HonestDiD L3 smoothness M=0 (d03_honestdid_v3.csv sd) (value -0.5) |
| -2.45 | Results L499 | d07_angka_naskah_v3.csv: HonestDiD L3 smoothness M=0.005 (d03_honestdid_v3.csv sd) (value -2.45) |
| 0.74 | Results L499 | d07_angka_naskah_v3.csv: HonestDiD L3 smoothness M=0.005 (d03_honestdid_v3.csv sd) (value 0.74) |
| -5.11 | Results L503, Results L513 | d02_estimasi_v3.csv: row R5_pasti, col estimasi_pp (value -5.11) |
| +2.62 | Results L503, Results L507 | d02_estimasi_v3.csv: row R3_bebas_covid, col estimasi_pp (value 2.617) |
| -0.13 | Results L503 | d02_estimasi_v3.csv: row R8_strata_pesisir, col estimasi_pp (value -0.1312) |
| -4.84 | Results L503 | d02_estimasi_v3.csv: row R8_strata_pesisir, col ci95_cv3_lo_pp (value -4.841) |
| 4.58 | Results L503 | d02_estimasi_v3.csv: row R8_strata_pesisir, col ci95_cv3_hi_pp (value 4.578) |
| -1.64 | Results L503 | d02_estimasi_v3.csv: row R8_dicocokkan, col estimasi_pp (value -1.64) |
| -5.93 | Results L503 | d02_estimasi_v3.csv: row R8_dicocokkan, col ci95_cv3_lo_pp (value -5.931) |
| 2.65 | Results L503 | d02_estimasi_v3.csv: row R8_dicocokkan, col ci95_cv3_hi_pp (value 2.65) |
| -0.71 | Results L505, Results L511 | d02_estimasi_v3.csv: row R11_baseline_rata, col estimasi_pp (value -0.7078); d02_estimasi_v3.csv: row R10_isian_kosong, col ci95_cv3_lo_pp (value -0.7141) |
| -6.35 | Results L505 | d02_estimasi_v3.csv: row R11_baseline_rata, col ci95_cv3_lo_pp (value -6.345) |
| 4.93 | Results L505 | d02_estimasi_v3.csv: row R11_baseline_rata, col ci95_cv3_hi_pp (value 4.93) |
| -12.4 | Results L505 | d02_ancova_dekomposisi_v3.csv: Maluku, L0_pp (value -12.44) |
| -11.4 | Results L505 | d02_ancova_dekomposisi_v3.csv: Maluku, L1_pp (value -11.37) |
| -9.4 | Results L505 | d02_per_episode_v3.csv: Maluku 2023, col tau_A_pp (value 9.372) |
| +1.1 | Results L505 | d02_per_episode_v3.csv: Maluku 2023, col tau_pp (value 1.066) |
| -1.28 | Results L505 | d07_angka_naskah_v3.csv: tau^A centred (value -1.283) |
| -19 | Results L507 | calendar years / COVID-19 label |
| -11.53 | Results L507 | d02_estimasi_v3.csv: row R3_bebas_covid, col ci95_cv3_lo_pp (value -11.53) |
| 16.76 | Results L507 | d02_estimasi_v3.csv: row R3_bebas_covid, col ci95_cv3_hi_pp (value 16.76) |
| 1.36 | Results L507 | d02_estimasi_v3.csv: row R3_bebas_covid, col dasar_pp (value 1.364) |
| -0.75 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2018_2021, col estimasi_pp (value -0.7505) |
| 1.87 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2018_2021, col se_cv3_pp (value 1.874) |
| 0.98 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2018_2021, col acuan_p (value 0.975) |
| +2.03 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2021_2024, col estimasi_pp (value 2.033) |
| 1.21 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2021_2024, col se_cv3_pp (value 1.214) |
| 0.38 | Results L507 | d02_estimasi_v3.csv: row R3_uji_langsung_2021_2024, col acuan_p (value 0.375) |
| -4.13 | Results L509 | d02_estimasi_v3.csv: row R8_C_seluruh_jejak, col ci95_cv3_lo_pp (value -4.129) |
| 1.66 | Results L509 | d02_estimasi_v3.csv: row R8_C_seluruh_jejak, col ci95_cv3_hi_pp (value 1.66) |
| +2.07 | Results L509 | d02_per_episode_v3.csv: Sumatera Barat 2009, col R8_C_seluruh_jejak_pp (value 2.075) |
| +0.22 | Results L509 | d02_estimasi_v3.csv: row R2_tanpa_kelurahan, col estimasi_pp (value 0.2173) |
| -3.92 | Results L509 | d02_estimasi_v3.csv: row R2_tanpa_kelurahan, col ci95_cv3_lo_pp (value -3.925) |
| 4.36 | Results L509 | d02_estimasi_v3.csv: row R2_tanpa_kelurahan, col ci95_cv3_hi_pp (value 4.359) |
| -0.25 | Results L511 | d02_estimasi_v3.csv: row R10_isian_kosong, col estimasi_pp (value -0.249) |
| 0.22 | Results L511 | d02_estimasi_v3.csv: row R10_isian_kosong, col ci95_cv3_hi_pp (value 0.2161) |
| 0.19 | Results L511 | d02_estimasi_v3.csv: row R10_isian_kosong, col dasar_pp (value 0.1909) |
| -0.52 | Results L511 | d02_estimasi_v3.csv: row R10_kematian, col estimasi_pp (value -0.518) |
| -1.09 | Results L511 | d02_estimasi_v3.csv: row R10_kematian, col ci95_cv3_lo_pp (value -1.087) |
| 0.05 | Results L511 | d02_estimasi_v3.csv: row R10_kematian, col ci95_cv3_hi_pp (value 0.05068) |
| 0.32 | Results L511 | d02_estimasi_v3.csv: row R10_kematian, col dasar_pp (value 0.3176) |
| +1.21 | Results L513 | d02_estimasi_v3.csv: row R4_T6, col estimasi_pp (value 1.206) |
| -4.37 | Results L513 | d02_estimasi_v3.csv: row R4_T6, col ci95_cv3_lo_pp (value -4.366) |
| 6.78 | Results L513 | d02_estimasi_v3.csv: row R4_T6, col ci95_cv3_hi_pp (value 6.778) |
| -0.70 | Results L513 | d02_estimasi_v3.csv: row R4_T75, col estimasi_pp (value -0.6992) |
| -9.27 | Results L513 | d02_estimasi_v3.csv: row R4_T75, col ci95_cv3_lo_pp (value -9.274) |
| 7.88 | Results L513 | d02_estimasi_v3.csv: row R4_T75, col ci95_cv3_hi_pp (value 7.876) |
| +1.90 | Results L513 | d02_estimasi_v3.csv: row dosis_VI, col estimasi_pp (value 1.897) |
| +0.25 | Results L513, Results L529 | d02_estimasi_v3.csv: row dosis_VII, col estimasi_pp (value 0.2522); d02_estimasi_v3.csv: row MB_sebab_harta_kebijakan, col estimasi_pp (value 0.2505) |
| -3.13 | Results L513 | d02_estimasi_v3.csv: row dosis_VIII, col estimasi_pp (value -3.131) |
| -21.97 | Results L513 | d02_estimasi_v3.csv: row dosis_VIII, col ci95_cv3_lo_pp (value -21.97) |
| 15.71 | Results L513 | d02_estimasi_v3.csv: row dosis_VIII, col ci95_cv3_hi_pp (value 15.71) |
| -19.6 | Results L513 | d02_per_episode_v3.csv: Palu 2018, col dosis_VIII_pp (value -19.56) |
| +8.7 | Results L513 | d02_per_episode_v3.csv: Sumatera Barat 2009, col dosis_VIII_pp (value 8.705) |
| -0.11 | Results L513 | d02_estimasi_v3.csv: row dosis_kemiringan_per_MMI, col estimasi_pp (value -0.1137) |
| -2.42 | Results L513 | d02_estimasi_v3.csv: row dosis_kemiringan_per_MMI, col ci95_cv3_lo_pp (value -2.415) |
| 2.19 | Results L513 | d02_estimasi_v3.csv: row dosis_kemiringan_per_MMI, col ci95_cv3_hi_pp (value 2.188) |
| -0.66 | Results L513 | d02_estimasi_v3.csv: row R5_mmi_titik, col estimasi_pp (value -0.6551) |
| -4.68 | Results L513 | d02_estimasi_v3.csv: row R5_mmi_titik, col ci95_cv3_lo_pp (value -4.68) |
| 3.37 | Results L513 | d02_estimasi_v3.csv: row R5_mmi_titik, col ci95_cv3_hi_pp (value 3.37) |
| -25.67 | Results L513 | d02_estimasi_v3.csv: row R5_pasti, col ci95_cv3_lo_pp (value -25.67) |
| 15.45 | Results L513 | d02_estimasi_v3.csv: row R5_pasti, col ci95_cv3_hi_pp (value 15.45) |
| -7.77 | Results L513 | d02_estimasi_v3.csv: row R5_pasti, col loo_min_pp (value -7.766) |
| 1.32 | Results L513 | d02_estimasi_v3.csv: row R5_pasti, col loo_max_pp (value 1.319) |
| -3.23 | Results L513 | d02_estimasi_v3.csv: row R5_alt_shakemap, col estimasi_pp (value -3.226) |
| -7.92 | Results L513 | d02_estimasi_v3.csv: row R5_alt_shakemap, col ci95_cv3_lo_pp (value -7.919) |
| 1.47 | Results L513 | d02_estimasi_v3.csv: row R5_alt_shakemap, col ci95_cv3_hi_pp (value 1.467) |
| -4.20 | Results L513 | d02_estimasi_v3.csv: row R5_alt_shakemap, col loo_min_pp (value -4.197) |
| -0.96 | Results L515 | d02_estimasi_v3.csv: row CR_konflik, col estimasi_pp (value -0.9618) |
| -3.71 | Results L515 | d02_estimasi_v3.csv: row CR_konflik, col ci95_cv3_lo_pp (value -3.709) |
| 1.79 | Results L515 | d02_estimasi_v3.csv: row CR_konflik, col ci95_cv3_hi_pp (value 1.785) |
| -2.32 | Results L515, Results L531 | d02_estimasi_v3.csv: row MC_C_dekat_vs_jauh, col estimasi_pp (value -2.316) |
| -12.77 | Results L515, Results L531 | d02_estimasi_v3.csv: row MC_C_dekat_vs_jauh, col ci95_cv3_lo_pp (value -12.77) |
| 8.14 | Results L515, Results L531 | d02_estimasi_v3.csv: row MC_C_dekat_vs_jauh, col ci95_cv3_hi_pp (value 8.135) |
| 12.9 | Results L515 | d02_mde_v3.csv: MC_C_dekat_vs_jauh, mde_pp (value 12.89) |
| 24 | Results L515 | contamination windows in months (PAP_v3.md section 12, R9) |
| 48 | Results L515 | contamination windows in months (PAP_v3.md section 12, R9) |
| 36 | Results L515 | contamination windows in months (PAP_v3.md section 12, R9) |
| -0.49 | Results L517 | d02_estimasi_v3.csv: row R7_maks_anggota, col estimasi_pp (value -0.493) |
| -1.78 | Results L517 | d02_estimasi_v3.csv: row R7_anggota_tunggal, col estimasi_pp (value -1.784) |
| -5.22 | Results L517 | d02_estimasi_v3.csv: row R7_anggota_tunggal, col ci95_cv3_lo_pp (value -5.218) |
| -0.47 | Results L517 | d02_estimasi_v3.csv: row R7_crosswalk_cw2, col estimasi_pp (value -0.4736) |
| -5.25 | Results L517 | d02_estimasi_v3.csv: row R7_crosswalk_cw2, col ci95_cv3_lo_pp (value -5.253) |
| 4.31 | Results L517 | d02_estimasi_v3.csv: row R7_crosswalk_cw2, col ci95_cv3_hi_pp (value 4.305) |
| 3.57 | Results L517 | d02_estimasi_v3.csv: row R7_crosswalk_cw2, col dasar_pp (value 3.574) |
| +1.13 | Results L519 | d02_estimasi_v3.csv: row ALT_jendela_seimbang_e0_bobot_T, col estimasi_pp (value 1.131) |
| -1.61 | Results L519 | d02_alternatif_v3.csv: min estimate, staggered-type rows (value -1.608) |
| +2.12 | Results L519 | d02_alternatif_v3.csv: max estimate, staggered-type rows (value 2.124) |
| 1.6 | Results L519 | d02_alternatif_v3.csv: min jackknife SE, staggered-type rows (value 1.623) |
| 4.3 | Results L519 | d02_alternatif_v3.csv: max jackknife SE, staggered-type rows (value 4.305) |
| +0.86 | Results L519 | d02_estimasi_v3.csv: row ALT_jendela_seimbang_em2_bobot_T, col estimasi_pp (value 0.8572) |
| +2.95 | Results L519 | d02_alternatif_v3.csv: max em2_pp (value 2.951) |
| 0.077 | Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col p_cv3 (value 0.07747) |
| 43.6 | Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col dasar_pp (value 43.64) |
| 5.89 | Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col loo_min_pp (value 5.894) |
| 11.68 | Results L527 | d02_estimasi_v3.csv: row MA_pencurian_minus_penganiayaan, col loo_max_pp (value 11.68) |
| 0.23 | Results L527 | d02_bh_v3.csv: M-A q_bh (value 0.2324) |
| 0.10 | Results L527 | pre-specified BH threshold q < 0.10 (PAP_v3.md section 14) |
| 6.36 | Results L527 | d02_estimasi_v3.csv: row MAp_pencurian, col estimasi_pp (value 6.363) |
| -3.83 | Results L527 | d02_estimasi_v3.csv: row MAp_pencurian, col ci95_cv3_lo_pp (value -3.833) |
| 16.56 | Results L527 | d02_estimasi_v3.csv: row MAp_pencurian, col ci95_cv3_hi_pp (value 16.56) |
| 2.44 | Results L527 | d02_estimasi_v3.csv: row MAp_penganiayaan, estimasi_pp (a fall) (value 2.436) |
| -4.59 | Results L527 | d02_estimasi_v3.csv: row MAp_penganiayaan, col ci95_cv3_lo_pp (value -4.591) |
| -0.28 | Results L527 | d02_estimasi_v3.csv: row MAp_penganiayaan, col ci95_cv3_hi_pp (value -0.2817) |
| 7.54 | Results L527 | d02_estimasi_v3.csv: row MAp_penganiayaan, col dasar_pp (value 7.543) |
| -0.61 | Results L529 | d02_estimasi_v3.csv: row MB_sebab_harta_kebijakan, col ci95_cv3_lo_pp (value -0.6112) |
| 1.11 | Results L529 | d02_estimasi_v3.csv: row MB_sebab_harta_kebijakan, col ci95_cv3_hi_pp (value 1.112) |
| 0.11 | Results L529 | d02_estimasi_v3.csv: row MB_sebab_harta_kebijakan, col dasar_pp (value 0.1129) |
| 2.3 | Results L529 | d02_mde_v3.csv: MB_sebab_harta_kebijakan, mde_pp (value 2.275) |
| 61.2 | Results L529 | d02_estimasi_v3.csv: row MBp_bantuan_pusat, col estimasi_pp (value 61.18) |
| 14.8 | Results L529 | d02_estimasi_v3.csv: row MBp_bantuan_pusat, col dasar_pp (value 14.77) |
| 51.6 | Results L529 | d02_estimasi_v3.csv: row MBp_bantuan_kab, col estimasi_pp (value 51.56) |
| +0.01 | Results L529 | d02_estimasi_v3.csv: row MBpp_perkelahian_aparat, col estimasi_pp (value 0.007768) |
| 6.23 | Results L531 | d02_estimasi_v3.csv: row MD_musyawarah, dasar_pp / 100 (meetings) (value 6.232) |
| 0.47 | Results L531 | d02_estimasi_v3.csv: row MD_musyawarah, se_cv3_pp / 100 (meetings) (value 0.4708) |
| +1.88 | Results L533 | d02_estimasi_v3.csv: row H_fase_awal, col estimasi_pp (value 1.878) |
| -3.28 | Results L533 | d02_estimasi_v3.csv: row H_fase_awal, col ci95_cv3_lo_pp (value -3.285) |
| 7.04 | Results L533 | d02_estimasi_v3.csv: row H_fase_awal, col ci95_cv3_hi_pp (value 7.04) |
| 1.12 | Results L533 | d02_estimasi_v3.csv: row H_fase_awal, col dasar_pp (value 1.117) |
| -5.50 | Results L533 | d02_estimasi_v3.csv: row H_fase_akhir, col estimasi_pp (value -5.501) |
| 8.08 | Results L533 | d02_estimasi_v3.csv: row H_fase_akhir, col dasar_pp (value 8.083) |
| -2.28 | Results L537 | d02_estimasi_v3.csv: row HET_riwayat_selisih, col estimasi_pp (value -2.279) |
| -6.21 | Results L537 | d02_estimasi_v3.csv: row HET_riwayat_selisih, col ci95_cv3_lo_pp (value -6.211) |
| +2.98 | Results L537 | d02_estimasi_v3.csv: row HET_multietnis_selisih, col estimasi_pp (value 2.984) |
| -8.64 | Results L537 | d02_estimasi_v3.csv: row HET_multietnis_selisih, col ci95_cv3_lo_pp (value -8.639) |
| 14.61 | Results L537 | d02_estimasi_v3.csv: row HET_multietnis_selisih, col ci95_cv3_hi_pp (value 14.61) |
| 0.54 | Results L537 | d02_bh_v3.csv: multi-ethnic q_bh (also p_cv3 in d02_estimasi_v3.csv) (value 0.5384); d02_estimasi_v3.csv: row HET_multietnis_selisih, col p_cv3 (value 0.5384) |
| 0.41 | Results L537 | d02_bh_v3.csv: prior fight q_bh (value 0.4116) |
| -2.01 | Results L537 | d02_estimasi_v3.csv: row HET_krb_1, col estimasi_pp (value -2.006) |
| +2.25 | Results L537 | d02_estimasi_v3.csv: row HET_krb_0, col estimasi_pp (value 2.247) |
| -4.73 | Results L537 | d02_estimasi_v3.csv: row HET_krb_selisih, col estimasi_pp (value -4.729) |
| -11.31 | Results L537 | d02_estimasi_v3.csv: row HET_krb_selisih, col ci95_cv3_lo_pp (value -11.31) |
| 1.85 | Results L537 | d02_estimasi_v3.csv: row HET_krb_selisih, col ci95_cv3_hi_pp (value 1.85) |
| 11 | Results L551 | derived: h_e, fifth-smallest (10.9), D1_tabel_episode_v3.csv (value 10.9) |
| 2022 | Conclusion L561 | calendar years / COVID-19 label |
