# Session Log: draf PAP v3 dan kodenya (berhenti sebelum pasangan aktual)
Date: 2026-11-13

## Goal
Menulis PAP v3 sebagai amandemen PAP v2 (crosswalk CAS26-R, inferensi utama CV3, perbaikan bug audit B1–B5) dan kodenya, menghitung angka daya uji §13 dari sel plasebo, lalu berhenti.

## Approach
Skrip baru d00–d04 diturunkan dari c11 (salinan kode beku v2) dan kode audit z_audit; tidak ada berkas beku yang disunting. d02 dihitung per sel (episode, pasangan) sehingga sebaran plasebo bisa dienumerasi penuh.

## Decisions Log
- 06:20 Nomor satuan `crosswalk_cassidy_v3` identik dengan A2 di semua 558.468 rekaman; paparan A3 dipakai ulang dengan cek hash. Cakupan satuan memuat satuan keturunan Nias (baris 2005 hanya ada di lineage terbitan) supaya sama dengan semesta paparan dan dengan konvensi CW2 di PAP v2.
- 06:20 d01 identik dengan `c01_*_CAS26` (panel, baris satuan×episode, tabel episode).
- 06:25 `--mode aktual` menolak (exit 2) karena PAP_v3.md belum ada.
- 06:26 Aturan lead ketat mengikuti `strict_between` audit, termasuk pengecualian gempa sendiri pada gelombang sesudah aktual (hanya relevan di plasebo).
- 06:26 Uji pra-tren: dua himpunan tetap, L1 (lead −2, 6 episode, uji t) dan L3 (lead −4..−2, 5 episode, Hotelling F(3,2)); HonestDiD pada keduanya, kalimat utama memakai yang lebih lebar. Ini keputusan terbuka untuk Billy.
- 06:26 Daya pra-tren dari simulasi terkalibrasi sel plasebo; dasar aktual 3,11 dan 3,62 diambil sebagai konstanta yang sudah terlihat, tidak dihitung ulang di mode plasebo.
- 06:27 MDE L1/L3 dihitung pada episode desainnya (j_act), bukan pada komposisi penugasan plasebo.
- 06:28 d06: 13 dari 13 cek terhadap implementasi audit lolos (sel plasebo saja).
- 06:30 d03/d04 diuji pada keluaran plasebo; L3 dilewati di mode plasebo (3 episode), jadi jalur itu belum teruji dengan data.

## Session End
Status: Done sampai batas yang diminta (belum beku, belum ada run aktual).
Open questions: lihat PAP_v3_draf.md bagian 16.
