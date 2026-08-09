# Session Log: Outcome Gate + Residual Non-Komunal
Date: 2026-08-09
Plan: `/Users/billytulungen/.claude/plans/partitioned-meandering-pancake.md`

## Goal

Bangun `conflict_gate` (perkelahian massal apa pun jenisnya) sebagai outcome yang
definition-stable 2005-2024, plus residual non-komunal untuk uji diskriminatif
terhadap cerita mekanisme paper.

## Approach

Rute kanonik lewat `clean_podes_0024.do`, bukan skrip ekstraksi di luar master.

### Alternatif yang ditolak

- **Rute targeted** (skrip ekstraksi berdiri sendiri + crosswalk + collapse).
  Saya sempat merekomendasikan ini dengan asumsi rute kanonik butuh rebuild Tier-A
  penuh. **Asumsi itu keliru**: leg GIS (A.5a 33m, A.6a 9m) tidak tersentuh oleh
  perubahan variabel konflik, jadi biaya kanonik hanya A.1 = 1j58m plus A.9-A.11
  (40 detik) dan B0 (cepat). Rekomendasi direvisi dan user memilih kanonik.
  Menghindari vintage kedua, pola cacat yang sudah empat kali menggigit proyek ini.

## Decisions Log

### Cacat yang memotivasi

- [~13:00] `conflict_any` berlabel *"APAPUN jenisnya (union semua tipe)"* tetapi
  sebenarnya `max(conflict_intergroup, warga, desa, suku)` (`:18296` pra-sunting).
  Di 2008+ `conflict_intergroup` sendiri sudah union sub-tipe komunal, jadi
  `conflict_any` **bukan** gate. Labelnya menyesatkan.
- [~13:05] Konsekuensi sesungguhnya: di 2005 `conflict_intergroup` JUSTRU gate
  telanjang (`r1202a==1`, `:7780`), di 2008+ menyempit. Outcome primer **luas di
  gelombang penjangkar, sempit sesudahnya**. 22,86% outcome 2005 gugur di bawah
  aturan 2008+; sebaliknya 11,3% gate-positive 2008 dikode 0, naik ke 31,1% di 2024.

### Asimetri yang menentukan desain

- [~13:20] Gate definition-stable, residual TIDAK. Gate = ya/tidak murni tanpa
  asumsi pengkodean. Residual bergantung sub-tipe, dan **2005 memakai `r1203a`
  pilihan TUNGGAL** sedangkan 2008+ mencatat HITUNGAN per jenis. Skema kode
  `r1203a` 2005 juga BELUM TERVERIFIKASI. Maka residual dibatasi 2008-2024 dan
  dinyatakan terbuka. Wording gate juga dicek: 2005-2024 konsisten "perkelahian
  massal"; **2002 `v1703` berbunyi "Konflik setahun terakhir"**, konsep lebih luas,
  jadi 2003 sengaja dibuat missing.

### Suntingan

- [~13:30] Sembilan blok wave + tiga daftar collapse + Stage 1. Sub-tipe non-komunal
  sudah bernama eksplisit dan sudah di-audit layout, jadi ini penambahan, bukan
  penafsiran ulang: 2008 `r1201bc_` keamanan / `r1201bd_` pemerintah; 2011+
  `b3k2` keamanan, `b4k2` pemerintah, `b5k2` pelajar, `b7k2` lainnya.
- [~13:35] **Bug di kode saya sendiri, tertangkap sebelum jalan.** Blok 2011 saya
  sisipkan setelah `conflict_suku` tetapi `conflict_gate_only` merujuk
  `conflict_intergroup` yang baru dibuat empat baris kemudian → `r(111)`.
  Dipindahkan ke setelah komposit. Urutan lalu diverifikasi untuk **kesembilan**
  wave, bukan hanya yang diperbaiki.
- [~13:40] **`assert` pertama yang saya tulis adalah tautologi**
  (`assert !mi(x) | mi(x)`) dan tidak menguji apa pun. Diganti dengan
  `count if !mi(conflict_gate)` lalu `assert r(N) > 0`.
- [~13:45] Ditemukan: `destring` di blok 2021 (`:12828`) HANYA mencakup sub-tipe
  komunal (b1, b2, b6). Sub-tipe non-komunal bisa masih string, sehingga `> 0`
  akan type-mismatch di tengah run 2 jam. Semua loop dibuat defensif:
  `capture confirm numeric` lalu `destring ... , force` bila perlu.
- [~13:50] **Choke point**: daftar `keep` Stage 1 dan tiga daftar `(max)` di collapse
  (b2003 `:18495`, robustness `:18840`, dan `12a:88`). Variabel yang tidak
  terdaftar hilang SENYAP. Ketiganya ditambah.
- [~13:52] Strip suffix tahun di dalam loop Stage 1 ternyata generik
  (`cap ds *_\`yr''`), jadi daftar `order` per wave hanya lapis kedua. Alih-alih
  menyunting delapan daftar `order`, dipasang **satu penjaga** sebelum `keep` yang
  meng-`error 9` kalau `conflict_gate` all-missing di wave 2005-2024. Itu menangkap
  SEMUA penyebab (rename tak ter-strip, merge part-file gagal, blok terlewat),
  bukan hanya satu.

### Eksekusi

- [14:15] Pembanding diarsipkan ke `5. output/_vintage4_20260809_pregate/`
  (`analysis_panel_nb2005.dta`, `podes_full_preaggregate.dta`) dengan checksum
  sha256 di `CHECKSUMS.txt`. Disk 6,7 GB bebas.
- [14:18] **Percobaan pertama gagal dalam 90 detik: `r(4)`.**
  `unicode encoding set "utf-8"` menolak karena sesi MCP persisten masih memegang
  data dari langkah sebelumnya. Artefak sesi, bukan cacat do-file. Sama persis
  dengan kegagalan `08_sutva_estimate_nb2005.do` pagi ini.
- [14:20] Percobaan kedua lewat server stateless `stata-mcp` **ditolak**:
  pemeriksaan keamanannya salah mengenali baris yang diawali makro lokal
  (`\`x'`) sebagai perintah instalasi paket. False positive, enam baris.
- [14:22] Solusi: `clear all` + `macro drop _all` di sesi persisten dulu, lalu
  jalankan. **[LEARN:tooling]** Do-file dengan `unicode encoding set` sebelum
  `clear all` TIDAK aman dijalankan di sesi MCP persisten. Bersihkan memori dulu,
  atau jangan pakai sesi persisten.
- [14:23] Berjalan. Log `2. log/clean_podes_0024.log` bertambah, nol `r(NNN)`.
  Estimasi selesai ±16:20.

### Run pertama selesai 16:14 — gate LULUS semua uji

- [16:14] A.1 tuntas, nol `r(NNN)`. Penjaga gate melaporkan tiap wave punya data.
- [20:45-20:53] A.9 → A.10 → A.11 → B0.0 → B0.0b, semuanya bersih.
  Dua di antaranya sempat gagal `r(4)` / "dataset in memory has changed" karena
  langkah sebelumnya meninggalkan data di sesi MCP persisten; diselesaikan dengan
  `clear all` sebelum tiap langkah.

**Verifikasi gate (semua lulus):**

| Uji | Hasil |
|---|---|
| Panel | 303.457 baris, **43.351 desa** — tidak berubah |
| 2005 gate == komposit | **0 selisih** |
| gate < komposit | **0 pelanggaran** |
| gate missing | **0** |
| Laju mentah vs `zz_fable_cleanraw_diag3.log` | 2014 3,38% / 2018 3,75% / 2021 1,85% / 2024 2,41% — **cocok persis** |

2011 sedikit lebih tinggi dari diag3 (3,26% vs 3,23%) karena diag3 hanya mengukur
cabang desa; selisihnya persis 648 baris nagari pada laju ~6%, yang cocok dengan
assert validasi silang di cleaner. Konsisten secara internal.

**Kuantifikasi wedge (in_sample, panel parent):**

| Wave | gate | conflict_any | wedge |
|---|---|---|---|
| 2005 | 0,0239 | 0,0239 | 0,0% |
| 2008 | 0,0305 | 0,0270 | 11,7% |
| 2011 | 0,0335 | 0,0290 | 13,4% |
| 2014 | 0,0385 | 0,0319 | 17,1% |
| 2018 | 0,0414 | 0,0316 | 23,7% |
| 2021 | 0,0216 | 0,0172 | 20,5% |
| 2024 | 0,0282 | 0,0187 | **33,7%** |

Mereproduksi pola yang diperkirakan (11,3% → 31,1%) hampir persis.

**TEMUAN UTAMA:** `conflict_any` turun 0,0239 → 0,0187 (−22%) sepanjang panel,
sedangkan `conflict_gate` NAIK 0,0239 → 0,0282 (+18%). Arah tren outcome primer
berbalik ketika definisinya dibuat stabil.

### BUG DI IMPLEMENTASI SAYA — residual 2014

- [20:58] Pola `conflict_noncom`/`conflict_gate_only` ganjil: 2014 noncom persis
  0,0000 sementara gate_only 0,0067, terbalik dari wave lain.
- Sebabnya **PODES 2014 memakai akhiran `_`** (`r1301b3_`), bukan `k2`. Loop saya
  mencari nama yang salah, tidak menemukan apa pun, dan karena
  `conflict_noncom` diinisialisasi `0`, hasilnya **nol palsu** yang terbaca
  sebagai "tidak ada konflik non-komunal". Diverifikasi ke `podes14.dta`:
  `r1301b3_`–`r1301b7_` ADA, `r1301b3k2` tidak.
- Gate TIDAK terpengaruh; hanya kedua variabel residual, hanya di 2014.
- [21:00] Diperbaiki dua lapis: (a) loop mencoba kedua konvensi penamaan;
  (b) kalau NOL sub-tipe ditemukan, `conflict_noncom` tetap **missing**, bukan 0.
  Lapis (b) yang sebenarnya penting — itulah yang membuat bug (a) senyap.
  `conflict_gate_only` juga hanya dibuat kalau `conflict_noncom` tidak missing.
- **[LEARN:verification]** Inisialisasi ke 0 lalu `replace ... = 1` menjadikan
  "variabel tidak ditemukan" tidak bisa dibedakan dari "tidak ada kejadian".
  Inisialisasi ke missing, naikkan ke 0 hanya setelah sumbernya terbukti ada.
- [21:00] A.1 dijalankan ulang dengan perbaikan. Estimasi selesai ±23:00.

### Run kedua selesai 21:44 — perbaikan residual berhasil

- [21:44] A.1 tuntas, nol `r(NNN)`. Laju gate per wave **identik** dengan run
  pertama, sesuai harapan: perbaikan hanya menyentuh dua variabel residual.
- [22:36-22:37] A.9 → A.10 → A.11 → B0.0 → B0.0b, semuanya bersih.
- Verifikasi ulang di panel baru: 303.457 baris, 43.351 desa, UJI-1 = 0,
  UJI-2 = 0, gate missing = 0. Semua lulus.

**Residual setelah perbaikan:**

| Wave | noncom sebelum | noncom sesudah | gate_only sebelum | sesudah |
|---|---|---|---|---|
| 2014 | 0,0000 (palsu) | **0,0094** | 0,0067 | 0,0000 |

Wave lain tidak berubah. Kolom gate dan wedge juga tidak bergerak sama sekali.

Dekomposisi kini koheren: `gate_only` = 0,0000 di 2011-2024, artinya setiap desa
gate-positif punya minimal satu sub-tipe tercatat, sehingga
`gate = komunal ∪ non-komunal` persis. Hanya 2008 menyisakan 0,0026 karena
gelombang itu cuma punya dua sub-tipe non-komunal bernama (keamanan, pemerintah),
tanpa kategori pelajar/lainnya. `noncom` di 2011 punya 446 missing, yaitu parent
nagari yang kuesionernya tidak memerinci sub-tipe. Keduanya benar secara desain.

## Session End

Status: **Lapisan data SELESAI dan terverifikasi.** Battery diagnostik belum jalan.

Yang tercapai:
- `conflict_gate` dibangun kanonik untuk 2005-2024, lolos empat uji integritas
  dan cocok persis dengan pengukuran mentah independen
- `conflict_noncom` + `conflict_gate_only` untuk 2008-2024
- Wedge terkuantifikasi: 0% (2005) → 33,7% (2024)
- Satu bug implementasi ditemukan lewat pola angka yang ganjil, bukan lewat error

### Battery diagnostik — selesai 23:45, nol error

`1. dofiles/diagnostics/zz_gate_outcome_battery.do`, **didaftarkan ke master
sebagai B6.4 sejak lahir** (empat `zz_*` yang ada tidak terdaftar di mana pun).

**Kontrol validitas lolos:** sel A1 mereproduksi run 9 Agustus SAMA PERSIS
(TWFE −0.020236 (0.003284) N=292.712; CS −0.014988 (0.004288) p=0.0005;
jointWald 42.9267 df=15 p=0.0002), dan W1/W2 mereproduksi
`zz_pretrend_drop_wave2005` 6 Agustus persis. Jadi panel yang dibangun ulang
identik pada variabel lama; hanya kolom baru yang bertambah.

| Sel | Outcome | Basis | TWFE | CS ATT | Pre_avg p | jointWald |
|---|---|---|---|---|---|---|
| G1 | gate, penuh | 0.0311 | −0.0166 (0.0035) | **−0.0093 (0.0045) p=0.040** | 0.70 | 39.24 df=15 p=0.0006 |
| G2 | gate, drop 2005 | 0.0323 | −0.0290 (0.0048) | −0.0146 (0.0060) p=0.015 | 0.11 | 24.30 df=10 p=0.0068 |
| N1 | non-komunal | 0.0082 | +0.0025 (0.0020) | **+0.0059 (0.0023) p=0.011** | 0.067 | 31.62 df=10 p=0.0005 |
| O1 | gate_only | 0.0004 | −0.0007 | −0.0010 p=0.61 | 0.38 | 32.40 df=4 p=0.000 |
| A1 | conflict_any, penuh | 0.0256 | −0.0202 (0.0033) | −0.0150 (0.0043) p=0.0005 | 0.33 | 42.93 df=15 p=0.0002 |
| A2 | conflict_any, drop 2005 | 0.0259 | −0.0310 (0.0045) | −0.0195 (0.0056) p=0.0006 | 0.23 | 23.67 df=10 p=0.0085 |
| W1 | conflict_ws, penuh | 0.0166 | −0.0074 (0.0026) | −0.0063 (0.0035) p=0.066 | 0.53 | 27.72 df=15 p=0.0234 |
| W2 | conflict_ws, drop 2005 | 0.0162 | −0.0139 (0.0035) | −0.0089 (0.0044) p=0.043 | 0.22 | 14.55 df=10 **p=0.1492** |

**Tiga kesimpulan.**

1. **Efeknya nyata tetapi lebih kecil dari klaim paper.** Relatif terhadap basis:
   gate −29,8%, `conflict_any` −58,5%. Jadi sekitar separuh besaran relatif yang
   dilaporkan paper berasal dari definisi yang menyempit, bukan dari perilaku.
2. **Komunal turun, non-komunal NAIK.** `conflict_ws` −0.0063/−0.0089;
   `conflict_noncom` **+0.0059**. Arahnya berlawanan, jadi yang terjadi bukan
   penekanan kekacauan sosial secara umum melainkan pergeseran sasaran.
   **TAPI** pre-trend N1 menolak keras (p=0.0005) dan `Pre_avg` +0.0059 (p=0.067)
   besarnya SAMA dengan ATT-nya. Hasil positif ini **tidak kredibel sebagai kausal**
   dalam bentuk sekarang; ia hipotesis, bukan temuan.
3. **Gate TIDAK menyelamatkan pre-trend.** jointWald tetap menolak (p=0.0006 penuh,
   p=0.0068 drop-2005). Satu-satunya sel yang lolos tetap `conflict_ws` gelombang
   3-8 (p=0.1492), sama seperti sebelumnya. Membuat outcome definition-stable
   memperbaiki BESARAN, bukan identifikasi. Paralel dengan temuan 6 Agustus bahwa
   perbaikan gempa juga tidak memperbaiki pre-trend.

**Temuan sampingan terjawab, arah melegakan:** `conflict_suku` terisi penuh di
SEMUA gelombang (N=43.351 tiap wave; 2021 mean 0.00046, 2024 0.00048). Komentar
`clean_podes_0024.do:18068` yang menyatakan ia "stays missing" untuk 2021/2024
**usang**. `conflict_ws` tidak cacat, dan kesimpulan berbasisnya tetap berlaku.

### Konsolidasi dokumentasi

- §8 `2. paper 1/CLAUDE.md`: baris status baru + bagian "Outcome GATE" berisi tabel
  wedge, hasil battery, jebakan penamaan sub-tipe per gelombang, dan koreksi
  komentar `conflict_suku` yang usang.
- `quality_reports/2026-08-09_prose_argument_changes.md`: bagian **C2** baru.
  Ini bukan perubahan angka melainkan perubahan **apa yang diukur**, dan menyentuh
  setiap kalimat di bagian C. Klaim "about 22 percent of the treated counterfactual"
  ternyata bergantung pada pilihan outcome yang selama ini tidak disadari sebagai
  pilihan.
- Memory: `project_gate_outcome_20260809.md` + pointer di MEMORY.md.
- `main.tex` tetap TIDAK disentuh.

LEARN tags:
- [LEARN:verification] Inisialisasi ke 0 lalu `replace ... = 1` membuat "variabel
  tidak ditemukan" tidak bisa dibedakan dari "tidak ada kejadian". Inisialisasi ke
  missing, naikkan ke 0 hanya setelah sumbernya terbukti ada.
- [LEARN:pipeline] Konvensi penamaan sub-tipe konflik BERBEDA antar gelombang
  PODES: 2008 `r1201bc_`, 2011/2018/2021/2024 `r1301b3k2`, **2014 `r1301b3_`**.
  Jangan asumsikan satu pola berlaku untuk semua wave.
- [LEARN:tooling] Do-file dengan `unicode encoding set` sebelum `clear all` tidak
  aman di sesi MCP persisten; server stateless menolak file ini karena false
  positive keamanan (baris berawalan makro lokal). Bersihkan memori dulu.
