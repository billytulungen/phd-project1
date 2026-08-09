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

## Session End

(belum)
