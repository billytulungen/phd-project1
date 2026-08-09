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

### Run selesai 06:02 — satu langkah gagal, dua cacat baru ditemukan

- [06:02] Master selesai, 8 jam 48 menit. `STEP FAILURE SUMMARY`: **1 langkah gagal,
  B4.5**. Persis satu `r(601)` di seluruh log 1,8 MB; nol error lain.

#### TEMUAN 5 — `08_sutva_export_nb2005.do` tidak terdaftar di master mana pun

- [06:45] Rantainya: B4.5 butuh `sutva_spatial_nb2005.csv` ← B4.4c butuh
  `sutva_input_nb2005.csv` ← **nol langkah master**. Produsernya ada
  (`08_sutva_export_nb2005.do`) tetapi tidak pernah didaftarkan.
- Selama ini lolos hanya karena file itu tergeletak di disk dari run manual, lalu
  `99_cleanup_temp.py` menghapusnya sebagai "regenerable". **Jebakan yang sama
  persis dengan `exposure_windowed_nb2005.csv`** (session log 6 Agustus):
  produser yang ADA tidak sama dengan produser yang BERJALAN di master.
- Diperbaiki: dijalankan manual (export → python → estimate, semuanya bersih),
  lalu **B4.4b didaftarkan** di master sebelum B4.4c.
- Diagnostik SUTVA dari run tersebut: never-treated terkontaminasi
  10 km = 1.267/30.288 (4,2%), 25 km = 3.586 (11,8%), 50 km = 7.919 (26,1%).

#### TEMUAN 6 — dependensi maju B2.5 ← B2b.1 benar-benar menggigit

- [07:00] `tab_staggered_windowed` Panel C menulis **"22 events"** padahal
  `13_stacked_event` di run yang SAMA melaporkan **19**. Sebabnya urutan master:
  B2.5 di baris 204, B2b.1 di baris 222. B2.5 mengekspor file stacked yang
  kebetulan ada di disk dari run sebelumnya.
- Kolom warga tidak terkena (B2.4c berjalan sebelum B2.5) dan
  `tab_event_inference` juga tidak (B2b.5 setelah B2b.1). Hanya kolom komposit
  Panel C dan baris jumlah event yang stale.
- Diperbaiki: B2.5 di-run ulang (log bersih), lalu **B2b.1 dinaikkan jadi B2.4d**
  di dalam blok [B2], dengan salinan bersyarat `if !\`run_stagg'` di [B2b] agar
  blok itu tetap mandiri.
- **[LEARN:pipeline]** Timestamp tabel BUKAN bukti isinya segar. `tab_staggered_windowed`
  bertanggal run ini namun membawa angka run sebelumnya. Yang mengungkap: dua
  artefak dari run yang sama menyebut jumlah event yang tidak bisa dua-duanya benar.

### Angka terverifikasi (run 2026-08-08/09)

| Spesifikasi | Nilai | Sumber |
|---|---|---|
| TWFE m0 (tanpa kontrol) | −0,0186348 (0,0031610), N=303.457 | `06_analysis_main_windowed:185` |
| **TWFE m0c (primer)** | **−0,0202359 (0,0032841), t=−6,16, N=292.712** | `:215` |
| `mmi_w1` | +0,0000661 (0,0001995), p=0,740 | `:287` |
| `d6_w1` | −0,005499 (0,0025582), p=0,032 | `:359` |
| CS komposit / warga | −0,0150\*\*\* / −0,0060\*, N=227.045 | `tab_staggered_windowed` |
| Pre-trend joint Wald | warga χ²(15)=29,4 (0,014); komposit 42,9 (0,000) | idem |
| Pre-trend average lead | warga −0,0038 (0,56); komposit −0,0077 (0,33) | idem |
| Pre-lead t−2 | warga +0,0077; komposit +0,0138\*\* | idem |
| Baseline pooled | warga 0,016; komposit 0,026 | idem |
| Pre-treatment mean, ever-treated | warga 0,036; komposit 0,061 | idem |

Jalur kohort desa **identik sampai digit terakhir** dengan run 6 Agustus, sesuai
harapan: perbaikan A.8 mengenai jalur event-level, bukan `g_wave`.

**Yang bergerak: inferensi tingkat-event.**

| | 6 Agustus | Run ini |
|---|---|---|
| Jumlah event stacked | 22 | **19** |
| Treated-wtd ATT komposit | −0,0214, p=0,041 | **−0,0242 (0,0102), p=0,009** |
| Treated-wtd ATT warga | — | −0,0101 (0,0062), p=0,050 |
| Equal-event mean komposit | −0,0012 [0,94] | −0,0148 [0,34] |
| Stacked pooled, event-clustered | — | −0,0237 (0,0100), p=0,0296, 19 klaster |

Event turun 22 → 19 justru KARENA perbaikan: lebih banyak desa kini sudah terpapar
sebelum panel mulai (kohort 2), sehingga bukan lagi *first*-treated, dan beberapa
event jatuh di bawah ambang ≥20 desa in-sample. Arahnya benar. Catatan sesi
6 Agustus yang menyatakan inferensi tingkat-event "tetap nol" **sudah tidak berlaku**:
treated-weighted ATT komposit kini signifikan pada 1%.

### Status tabel

- 27 `tab_*.tex` ter-refresh; **seluruh 25 tabel yang di-`\input` paper segar.**
- 10 yang tidak ter-refresh semuanya vintage b2003/orphan yang tidak dipakai paper.
- 22 tabel berubah isinya vs arsip pra-run; 5 yang tidak berubah persis tabel yang
  memang sudah pasca-perbaikan sejak 6 Agustus (`tab_dcdh`, `tab_estimator_comparison`,
  `tab_main_windowed`, `tab_robust_acled`, `tab_snpk`). Itu pemeriksaan internal yang lolos.
- Catatan `tab_staggered_windowed` masih berbunyi *"the definition-stable warga
  outcome passes cleanly"* padahal barisnya sendiri p=0,014. **Belum disentuh**,
  masuk inventaris prosa.

### Tahap 4-6 — dokumentasi, sinkronisasi tabel, inventaris prosa

- [08:20] **Klaim "hand-polished" untuk `6. paper/tables/` ternyata tidak berdasar.**
  Metode uji: bandingkan versi paper terhadap output PRA-run. Identik = tidak ada
  polish. Hasil: **20 dari 25 identik**. Dari 5 sisanya, 4 murni staleness
  (`tab_estimator_comparison` dan `tab_main_windowed` identik dengan arsip
  vintage2; `tab_robust_acled` dan `tab_snpk` hanya beda angka N).
- [08:22] Satu-satunya yang tampak "polish", `tab_staggered_windowed`, ternyata
  membawa **angka yang lebih tua lagi** (Pre_avg 0,0112 (0,00), label χ²(**10**)).
  Mempertahankannya justru melestarikan df yang sekarang salah. Konvensi
  salin-tangan di `REPLICATION.md:71-79` bisa dipensiunkan.
- [08:31] 25 tabel disalin ke `6. paper/tables/`, checksum diverifikasi cocok.
  Auto-commit hook langsung meng-commit (`ea45072`).
- **`replication_package/paper/tables/` sengaja TIDAK disentuh**: fork ketiga
  (14-27 Juli) dengan `main.tex` sendiri. Menimpa tabelnya saja akan menghasilkan
  paket replikasi yang tidak konsisten dengan dirinya sendiri.

### TEMUAN 7 — paper tidak kompilasi, dan itu sudah terjadi sejak 4 Agustus

- [08:34] `pdflatex` gagal fatal: `! LaTeX Error: Not in outer par mode` di
  `\begin{table}[htbp]`. **Bukan akibat sinkronisasi**: git mengonfirmasi
  `tab_dcdh_nb2005.tex` tidak berubah oleh salinan saya.
- Sebabnya `11_export_dcdh_table_nb2005.do:162-165` mengeluarkan **float lengkap**
  (`\begin{table}`, `\caption`, `\label{tab:dcdh_nb2005}`) padahal 24 tabel lain
  hanya mengeluarkan `tabular`, dan `main.tex:2969-2975` sudah membungkusnya
  dengan `\begin{table}[H]` plus caption dan label yang sama. Jadi float bersarang
  DAN label ganda. `main.pdf` terakhir di-commit **30 Juli**, dan tabel ini masuk
  ke `6. paper/tables/` 4 Agustus, jadi paper memang belum pernah kompilasi sejak itu.
- [08:35] Diperbaiki di pengekspor (bukan di tabel, sesuai aturan proyek), B2.6
  di-run ulang, bersih.
- [08:36] Satu referensi silang rusak tersisa: catatan `tab_robust_cluster`
  merujuk `tab:main_windowed_nb2005`, sedangkan `main.tex:2941` melabelinya
  `tab:main_nb2005`, sehingga tercetak "Table ??". Diperbaiki di
  `08_robust_extra_absorbing_nb2005.do:257`, B3.1 di-run ulang (52 detik, bersih).
- [08:40] **Kompilasi akhir: exit 0, 0 error, 0 undefined reference, 125 halaman.**
  Checksum 25 tabel paper vs `5. output/tables/` cocok seluruhnya.
- Catatan: percobaan kompilasi pertama menghapus `main.pdf` yang ter-commit
  (pdflatex membuka file output lalu gagal fatal). Dipulihkan dengan
  `git checkout --`, lalu digantikan PDF hasil kompilasi bersih.
  **[LEARN:tooling]** `pdflatex -halt-on-error` atas dokumen yang rusak akan
  menghancurkan PDF lama. Kompilasi ke direktori sementara, atau pastikan PDF
  ter-commit sebelum mencoba.

- [08:45] Inventaris prosa ditulis:
  `2. paper 1/quality_reports/2026-08-09_prose_argument_changes.md`.
  **`main.tex` tidak disentuh sama sekali**, masih bertanggal 30 Juli.

## Session End

Status: **Tier-B selesai dan bersih setelah perbaikan.** Tahap 1-6 rencana selesai
kecuali suntingan prosa, yang memang ditahan menunggu keputusan framing.

Yang tercapai:
- Tier-B penuh dijalankan, 8 jam 48 menit, satu kegagalan ditemukan dan diperbaiki
- 3 cacat pipeline pre-existing ditemukan dan diperbaiki di master
  (A.8 tidak terdaftar di rantai perbaikan; B4.4b hilang dari master; urutan B2.5/B2b.1)
- 1 cacat vintage exposure diperbaiki (`08_build_thresholds.py`)
- 1 klaim verifikasi yang vacuous diganti uji sungguhan (jalur jendela)
- Seluruh 25 tabel paper berasal dari satu vintage

Belum dikerjakan (tahap 4-6 rencana):
- §8 CLAUDE.md belum diperbarui
- Tabel belum disalin ke `6. paper/tables/` dan `replication_package/paper/tables/`
- Inventaris prosa yang argumennya berubah belum ditulis
- Framing pre-trend belum diputuskan (ditunda atas keputusan user)

LEARN tags:
- [LEARN:pipeline] Produser yang ADA di repo tidak sama dengan produser yang
  BERJALAN di master. Dua kali cacat ini muncul dengan gejala berbeda
  (`exposure_windowed`, `sutva_input`). Cek keanggotaan master, bukan keberadaan file.
- [LEARN:pipeline] Nama kunci tidak menunjukkan anchor. `id_parent_2003` membawa
  nilai native-2005 sejak `M1_dropin_2005_inputs.do:39`.
- [LEARN:verification] Timestamp output bukan bukti isi segar. Bandingkan dua
  artefak dari run yang sama; kalau keduanya tidak bisa sama-sama benar, itu bug.
- [LEARN:verification] Uji "spesifikasi X tidak bergerak" hanya sah kalau X memang
  dihitung ulang. Klaim jendela-identik 6 Agustus vacuous karena produsernya tidak
  pernah jalan.
