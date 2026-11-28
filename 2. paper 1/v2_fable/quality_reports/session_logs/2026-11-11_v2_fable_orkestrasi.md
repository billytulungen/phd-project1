# Session Log: Paper 1 v2 dari awal dengan Fable 5.1
Date: 2026-11-11

## Goal
Membangun ulang paper gempa–konflik desa dari awal sampai naskah, dengan crosswalk dipilih menurut atrisi, memakai agen Fable 5.1 (claude-fable-5-1), tanpa menyentuh paper v1 yang beku.

## Approach
Tahap A (atrisi crosswalk) dan B (desain + PAP draf, buta luaran) paralel; C1 sampel + kode + MDE dari pasangan plasebo; pembekuan PAP v2; C2 estimasi aktual; D naskah; E telaah wasit + revisi.

## Decisions Log
- Subfolder `2. paper 1/v2_fable/` dipakai agar tetap satu folder Paper 1 dan v1 beku tidak tersentuh.
- Aturan pilih crosswalk ditetapkan sebelum dihitung: 1−R (satuan teramati di semua gelombang 2008–2024) terendah di antara crosswalk yang lolos pagar uji nama (lolos ≥98%, terpisah ≤1%, tergabung ≤3%).
- Tahap A: CW2 menang (1−R 0,50%; B12 1,64%; IND03 0,48% tapi tergabung 7,19% gagal pagar). CW2+ tidak dibangun (potensi 0,086 pp < 0,2 pp).
- Tahap B: desain utama K1 = DiD bertumpuk dalam episode, T MMI≥VII vs C IV–V provinsi sama, rata-rata anggota, RI level episode dengan inversi Fisher; status "desain berinformasi hasil" diungkap di PAP §0.
- Placeholder crosswalk di PAP diisi Claude (CW2; R7 = B12); salinan draf asli Tahap B di PAP_v2_draf_tahapB_asli.md.
- Pembekuan PAP oleh Claude atas delegasi Billy ("buat dari awal hingga akhir"), seperti PAP v1; unggahan OSF oleh Billy.
- C1: 7 episode utama (Sumut 2023 gugur karena aturan pencemaran, T 7 < 10). MDE τ 4,88 pp (107% dasar); τ^A 2,80 pp; daya pra-tren 0,34 (50% dasar) / 0,92 (100%).
- Keputusan pra-beku (Claude): M-D jadi deskriptif (RI tak layak); keluarga BH = M-A..M-C; aturan kelayakan pasangan plasebo dan larangan lead melintasi gempa ditulis ke §6/§7; kalimat faktual (6 episode berlead, 4 episode tahap pertama, R7 = B12) diperbaiki.
- 09:23 PAP v2 DIBEKUKAN atas delegasi: PAP_v2.md (read-only), PAP_v2.sha256 01ff898e52aa…, PAP_v2_kode.sha256 (6 skrip). BH dihitung di tahap tabel sesuai §10/§14.
- C2 selesai; diverifikasi Claude: hash PAP + 6 skrip OK, HASIL_BEKU_v2 51 berkas OK, c08 cek independen sama. τ −0,47 [−3,79; 2,68] (dasar 3,57); τ^A −1,38 [−2,95; 0,83]; v1 pada CW2 −1,42 (v1 tereplikasi). Selisih v1→v2 terutama pembanding Sumbar (20 C). Aturan 14.2 null berbatas; 14.5 terpicu untuk τ^A.
- Tahap D (naskah, Fable) dimulai.
- Sesi lanjutan (Billy: "lanjut ... gunakan fable terbaru"): manifest HASIL_BEKU_v2 dicek ulang, 51 berkas OK; atrisi CW2 0,50% (IND03 0,48% gagal pagar tergabung 7,19%) dikonfirmasi dari A_atrisi_crosswalk.csv.
- Tahap E1 dimulai: dua wasit Fable 5.1 independen (World Development, JDE), baca saja, laporan ke E1_referee_WD.md dan E1_referee_JDE.md. E2 (revisi, Fable) sesudah keduanya selesai; skrip beku dan hasil beku tidak disentuh, analisis tambahan hanya lewat log_deviasi_v2 sebagai eksploratif.
- D selesai (19:29): naskah 45 hlm, 0 undefined, overfull ≤6 pt; hash beku tetap cocok (dicek Claude).
- E (wasit Fable, konteks baru; sempat putus jaringan, dilanjutkan): WD major revision / JDE reject / Tier C. 54 angka diaudit, 43 cocok, salah tulis kecil tanpa mengubah angka utama. Isu utama: kontribusi, lead per episode (Palu +12,42 di k=−2), plasebo RI (8/30 pasangan sesudah gempa, selang terpusat).
- 12 Nov 00:3x: Tahap F (revisi, Fable) dimulai; analisis baru eksploratif dicatat di log_deviasi_v2 sebelum dijalankan; τ tetap utama.
- F selesai: naskah 48 hlm, 0 undefined; 4 analisis eksploratif (c10) dicatat di log_deviasi_v2 sebelum dijalankan. Diverifikasi Claude: hash PAP + 6 skrip OK; c00_master.sh jalan ujung ke ujung 12 Nov 01:07 exit 0, 60 berkas hasil identik dengan manifest HASIL_BEKU_v2_1 sebelum run.
- sinkron_drive.sh: 2. paper 1 OK; 5. main literature GAGAL karena bundel .epub Acemoglu-Robinson (direktori di Mac, berkas di Drive) — masalah lama, tidak terkait Paper 1.

## Session End
Status: Done (draf penuh v2 + satu putaran wasit dan revisi).
Open questions:
- Deklarasi AI (Billy); unggah PAP v2 ke OSF (Billy); cek panduan penulis World Development + SJR; Ding–Li/McKenzie ke bib setelah verifikasi; HonestDiD per episode/tanpa Palu (perlu entri deviasi); tiga hipotesis plumbing ai-sweep (baris 51, 291, 466) diputuskan Billy; commit.
LEARN tags:
- [LEARN:desain] Aturan pemilihan crosswalk menurut atrisi harus dipasangkan dengan pagar penggabungan; tanpa pagar, crosswalk yang menggabung (IND03) menang palsu.
- [LEARN:inferensi] RI plasebo-waktu: ungkap pasangan plasebo sesudah gempa dan pemusatan selang; cek juga rata-rata estimator pengapit pada plasebo sebelum membaca tandanya sebagai arah.
