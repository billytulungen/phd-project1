# Session Log: Re-run Tier-B Penuh + Sinkronisasi Angka Paper 1
Date: 2026-08-08
Plan: `/Users/billytulungen/.claude/plans/partitioned-meandering-pancake.md`

## Goal

Menjadikan seluruh tabel Paper 1 berasal dari satu vintage pasca-perbaikan bug
dekade ShakeMap, lalu menyinkronkan angka dokumentasi dan angka prosa yang murni
tukar-nilai. Prosa yang argumennya berubah dicatat, tidak ditulis ulang.

## Approach

Rebuild Tier-A tidak diulang; exposure pasca-perbaikan sudah ada di disk sejak
6 Agustus. Yang dijalankan adalah Tier-B penuh lewat master kanonik.

### Alternatif yang ditolak

- **Regenerasi targeted** (hanya do-file yang terbukti memakai jalur kohort).
  Ditolak user demi satu vintage yang bisa dipertanggungjawabkan. Keputusan itu
  terbukti tepat: pemetaan dependensi kemudian menemukan 21 tabel perlu dibangun
  ulang, bukan ~16 yang terlihat dari timestamp saja.

## Key assumptions (dan bagaimana diuji)

- Exposure pasca-perbaikan sudah final di `3. temp/mmi_event_native_b2005.csv`
  (6 Agu 19:02). **Terbukti benar.**
- Jalur jendela tidak terpengaruh perbaikan. **Awalnya hanya asumsi, kini diuji.**

## Decisions Log

- [~21:00] Rencana disetujui: Tier-B penuh dari B0.0; framing pre-trend ditunda;
  pass ini angka + tabel saja.
- [~21:05] **Menyimpang dari rencana: arsip pakai `cp`, bukan `mv`.** Rencana
  membenarkan `mv` atas dasar skip-guard. Pemeriksaan menunjukkan skip-guard
  terkonsentrasi di do-file Tier-A (`02`, `03`, `04b`, `05c`, `06c`), yang tidak
  akan jalan karena `run_tierA=0`; do-file analisis Tier-B hanya punya cek
  dependensi, bukan cek output sendiri. Jadi `mv` tidak diperlukan untuk
  kebenaran, hanya untuk deteksi, dan deteksi bisa dicapai lewat mtime. `cp`
  lebih aman karena build paper tidak ikut rusak kalau ada langkah gagal.
  Arsip: `5. output/_vintage3_20260808_pretierB/` (37 tabel, 25 figur).

### TEMUAN 1 — `event_assignment_nb2005.csv` tidak pernah dibangun ulang

- [~21:10] Rantai perbaikan 6 Agustus menjalankan 19 langkah, tetapi **A.8
  (`gis/10_build_event_assignment.py`) tidak termasuk**. A.8 adalah langkah
  Tier-A, jadi `run_tierA=0` juga tidak akan menjalankannya.
- Bukti mtime: `mmi_event_native_b2005.csv` = 6 Agu **19:02**, sedangkan
  `event_assignment_nb2005.csv` dan `event_summary_nb2005.csv` = 6 Agu **13:45**.
  Keduanya mendahului perbaikan.
- Konsekuensinya B2b.1 berjalan di dalam rantai (19:14-19:17) di atas alam semesta
  event PRA-perbaikan. Artinya `tab_staggered_windowed_nb2005.tex` Panel C **stale
  meskipun tabelnya bertanggal 19:21**, dan ikut menyeret `tab_timing_clean`,
  `tab_composition_shocklevel`, `tab_event_audit`, `tab_local_stacked`,
  `tab_event_inference`.
- [21:12] A.8 dijalankan ulang. Hasil: MMI≥VI **203 event, 15.693 desa**
  (file lama: 168/14.116). Distribusi onset: g2=12.008, g3=958, g4=1.316, g5=44,
  g6=236, g7=782, g8=346, 99=3.
- **Angka baru yang bergerak: event stacked usable (onset 3-8, ≥20 desa) = 24.**
  Sebelumnya 22, dan sebelum itu paper menulis 26. Setiap pernyataan "of 26" dan
  hitungan tanda di main.tex harus dihitung ulang, bukan diskalakan.

### TEMUAN 2 — klaim "jalur jendela identik" itu identik BY CONSTRUCTION

- [~21:15] Session log 6 Agustus menyebut `D_interval`, `d6_w1`, `mmi_w1` identik
  sampai digit terakhir sebagai "pemeriksaan internal yang lolos". Pemeriksaan itu
  ternyata **vacuous**: produsernya,
  `12_reanchor2005/06_build_exposure_windowed_p2005.py`, **tidak terdaftar di
  master mana pun** (grep nol hit), dan `exposure_windowed_p2005.csv` bertanggal
  **1 Agustus**, mendahului rebuild dan perbaikan. `M1_dropin_2005_inputs.do:67-69`
  hanya mengekspor ulang file 1 Agustus itu. Jadi variabel jendela identik karena
  tidak pernah dihitung ulang, bukan karena terbukti tidak bergerak.
- [~21:18] Ditutup dengan uji sungguhan: file 1 Agustus di-backup, skrip
  dijalankan atas event file pasca-perbaikan, hasilnya di-`cmp`.
  **Hasil: byte-identical.** Klaim itu sekarang teruji, bukan diasumsikan, dan
  panel tidak perlu dibangun ulang.
- Alasan a-priori-nya juga sahih: jendela paling awal adalah (Mei 2001, Mei 2002]
  untuk gelombang 2005, sehingga event 1990-an memang tidak bisa masuk jendela
  mana pun. Yang masuk hanya `g_wave` (paparan pertama seumur hidup), yang
  memindahkan desa ke kohort 2.
- **Konsekuensi untuk rencana:** butir verifikasi "D_interval/d6_w1/mmi_w1 harus
  identik" TIDAK sah sebagai uji validitas run baru, karena akan identik apa pun
  yang terjadi. Diganti dengan uji ini, yang sudah dijalankan sekali di muka.

### TEMUAN 3 — `08_build_thresholds.py` membaca vintage exposure yang salah

- [~21:20] `1. dofiles/gis/08_build_thresholds.py:14` membaca
  `4. cleandata/mmi_event_raw.csv` dengan kunci `id_parent_2003`. File itu
  bertanggal **5 Mei**, ber-anchor 2003, mendahului rebuild DAN perbaikan gempa.
- File itu memberi makan B3.2c → B3.3 → `tab_robust_mmi_nb2005.tex`, yaitu tabel
  gradien intensitas. Jadi tabel itu berada di vintage exposure yang sama sekali
  berbeda dari seluruh paper.
- Skrip saudaranya `gis/08_build_firstexp_loeo_lowint.py:39` SUDAH dimigrasikan ke
  `mmi_event_native_b2005.csv`, sedangkan headernya di `:14` masih menyebut
  `mmi_event_raw.csv`. Jadi migrasi memang pernah dilakukan sebagian.
- Ini **cacat pre-existing, bukan akibat perbaikan gempa**. Perbaikannya bukan satu
  baris: kuncinya harus ikut berubah `id_parent_2003` → `id_parent_2005`.
- Catatan pembanding: `M2b_intensity_gradient_p2005.do` (B3.2) menghitung gradien
  intensitasnya SENDIRI di atas exposure pasca-perbaikan, dan log 6 Agu 20:18
  melaporkan ambang 33.604 / 15.693 / 6.274 parent. Jadi paper punya **dua**
  perhitungan gradien intensitas pada vintage yang berbeda.
- **DIANGKAT KE USER, belum disentuh.**

### TEMUAN 4 — B5.5 akan menyandera run master

- [~21:22] `3. temp/wyoung_fwer_cache.dta` **tidak ada** (terhapus cleanup 6 Agu).
  Komentar `15_common_sample_mechanism_nb2005.do:90-94` menyatakan sendiri bahwa
  `wyoung` 500 replikasi × 5 regresi reghdfe atas ~300rb observasi **tidak selesai
  dalam 3 jam dan menyandera setiap run master**.
- Tidak ada jalan pintas yang sah: exposure berubah, jadi p-value FWER memang
  harus dihitung ulang. Merekonstruksi cache dari log lama justru akan menanam
  angka stale.
- **DIANGKAT KE USER.**

- [21:14] Master Tier-B penuh dilepas di background
  (`00_master_paper1_nb2005.do`, log `00_master_paper1_nb2005__8_Aug_2026_21-13-59.log`).
  Belum ada hasil yang boleh dilaporkan sampai lognya dibaca.

### Keputusan user atas TEMUAN 3 dan 4

- [~21:30] Thresholds: **perbaiki**. wyoung: **biarkan jalan**.
- [~21:32] Karena master baru di B0.2 dan B3.2c masih jauh di depan, skrip
  diperbaiki SEKARANG agar run yang sedang berjalan langsung menghasilkan tabel
  yang benar, tanpa perlu re-run B3.2c/B3.3 sesudahnya.
- [~21:33] **Perbaikannya ternyata lebih bersih dari dugaan.** Dugaan awal:
  kunci harus ikut berubah `id_parent_2003` → `id_parent_2005`, sehingga do-file
  konsumen (`08_doseresponse_nb2005.do:41` merge m:1 id_parent_2003) juga harus
  disunting. Itu keliru. `M1_dropin_2005_inputs.do:39` me-*rename*
  `id_parent_2005` → `id_parent_2003`, jadi **`id_parent_2003` adalah nama
  LEGACY yang membawa nilai native-2005**. Maka skrip cukup membaca
  `id_parent_2005` dari file event dan mengeluarkannya di bawah nama legacy;
  nol perubahan di sisi konsumen. Ditambah `zfill(10)` mengikuti konvensi
  `06_build_exposure_windowed_p2005.py`.
  **[LEARN:pipeline]** Nama kunci di pipeline ini tidak menunjukkan anchor-nya.
  Jangan simpulkan vintage dari nama variabel.
- [~21:34] Diuji langsung. Hasil: 2.485.683 event; desa pernah-terpapar
  **33.603 / 15.690 / 6.274** untuk ambang V / VI / VII.
  Rekonsiliasi dengan A.8 persis: 15.690 = 15.693 − 3, yaitu tiga desa yang
  paparan pertamanya jatuh setelah gelombang terakhir (Mei 2024) sehingga
  `first_expo_gwave` mengembalikan NaN. Pembanding independen `M2b` melaporkan
  33.604 / 15.693 / 6.274 pada exposure pasca-perbaikan, jadi kedua jalur kini
  sepakat. Sebelum perbaikan, tabel ini memakai file 5 Mei ber-anchor 2003.

## Session End

(belum)
