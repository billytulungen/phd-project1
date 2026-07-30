# Session Log: Konsolidasi Pipeline Paper 1
Date: 2026-07-30
Plan: `~/.claude/plans/zippy-sniffing-cosmos.md`

## Goal
Menyisakan satu jalur kanonik di `1. dofiles/` (satu vintage, satu master) tanpa
mengubah satu pun angka di `main.tex`.

## Approach
Arsipkan lewat `git mv` ke `_archive/`, bukan hapus, supaya reversibel dan jejaknya
terbaca referee. Kriteria "live" pakai tiga jalur (master-reachable / penulis exhibit /
transitif), bukan hanya keanggotaan master, karena riwayat proyek mencatat pernah ada
orphan produktif yang mati diam-diam (`error 601` mematikan satu-satunya producer
`tab:badcontrol`).

Alternatif yang ditolak:
- **Hapus permanen (`git rm`)** — reversibel hanya via history, lebih sulit diaudit.
- **Folder baru `1. dofiles_clean/`** — menimbulkan duplikasi dan dua sumber kebenaran.
- **Konsolidasi + re-run penuh dari raw** — di luar pilihan user; angka paper sengaja
  tidak disentuh sesi ini.

## Decisions Log
- [21:2x] Master kanonik = `00_master_paper1_nb2005.do` (2026-07-29, header menyebut
  dirinya CANONICAL), BUKAN `00_master.do` yang ditunjuk `PIPELINE.md:14` (2026-05-08).
- [21:3x] Resolver berbasis ekstensi TIDAK CUKUP: `clean_podes_0024.do` memanggil
  `qui do "\`dodir'/standardize_nm1993"` tanpa `.do`. Pencocokan stem menyelamatkan 9
  helper `auxiliary/` yang nyaris salah diarsipkan. Ini jebakan utama sesi ini.
- [21:4x] Definisi "producer" diperketat: nama exhibit harus muncul di baris yang juga
  memuat `using`/`export`/`write`. Versi longgar (sekadar menyebut) membuat 3 file
  scratch — termasuk `_probe_estcomp.do` dan dua master lawas — palsu-hidup.
- [21:4x] Dua flag REVIEW terbukti positif palsu: `audit_r1101_nagari.do` hanya disebut
  dalam KOMENTAR di `clean_podes_0024.do:11069` (merujuk log-nya), dan `results.do`
  tertangkap karena kata "results" ada di mana-mana.
- [21:5x] `other/` (34 script `stage1`–`stage8`) BUKAN pipeline paper — itu deliverable
  laporan promotor yang menghasilkan `6. paper/sections/*.tex`. Dipindah ke
  `promoter_report/`, tidak diarsipkan.
- [21:5x] `other/kode_wilayah_2025.dta` (213 MB = 98% ukuran folder kode) DIPINDAH ke
  `4. cleandata/`, tidak dihapus: `*.dta` di-gitignore jadi tidak bisa dipulihkan.
- [22:0x] **KESALAHAN SAYA:** memindahkan 24 log nyasar dari root ke `2. log/` dengan
  `mv` tanpa cek tabrakan lebih dulu. `2. log/` 268 → 278, bukan 292, jadi **14 log
  bernama sama tertimpa dan hilang permanen** (log tidak ter-track git). Saya sudah
  melakukan cek tabrakan untuk do-file tetapi lalai untuk log, di langkah yang saya
  sendiri sebut "sekadar merapikan". Pelajaran ada di LEARN tag di bawah.
- [22:1x] Auto-commit proyek menelan pemindahan sebagai commit `9bee777` (365 rename
  terdeteksi git). Tag `pre-consolidation-20260730` (0e1a5e8) masih utuh untuk rollback.
- [22:1x] `tab_earthquake_inference_nb2005.csv` dan `tab_honestdid_sd_nb2005.csv` tercatat
  `D` di git, bukan `R`, karena `*.csv` di-gitignore sehingga path `_unused/` tidak lagi
  ter-track. File fisiknya utuh — diverifikasi dengan `ls`.

## Hasil terverifikasi

| Item | Sebelum | Sesudah |
|---|---|---|
| Script di `1. dofiles/` | 422 | 134 live + 254 arsip + 34 promoter |
| Ukuran `1. dofiles/` | 217 MB | 4,7 MB |
| Master do-file | 4 bersaing | 1 kanonik |
| `6. paper/tables/` | 61 | 25 live + 36 `_unused/` |
| `5. output/tables/` | 204 | 47 live + 157 `_unused/` |
| `5. output/figures/` | 112 | 24 live + 88 `_unused/` |
| `.log` nyasar di root paper | 24 | 0 |

Tiga gerbang verifikasi, semua lolos:

1. Exhibit `main.tex` tanpa producer: **0 dari 33**. Producer yang jatuh ke arsip: **0**.
2. Path yang dirujuk master masih ada setelah pindah: **92 dari 92**. Satu-satunya
   "unresolved" adalah `do "\`file'"` di program `_step` master itu sendiri (dispatcher).
3. `latexmk -pdf main.tex`: exit 0, **127 halaman (identik baseline)**, 0 file hilang,
   0 referensi undefined, 0 error LaTeX.

Rekonsiliasi jumlah file: 134 + 254 + 34 = 422 = inventaris awal. Nol file hilang.

## Session End
Status: **Partial** — langkah 1-5 selesai dan terverifikasi. Langkah 6 (penghapusan
log/output) sengaja DITAHAN.

Open questions:
- User memilih "hapus semua log & output lama", tetapi memilih scope tanpa re-run.
  Kombinasi itu menghapus seluruh bukti angka `main.tex` (termasuk 12 tabel hand-built
  inline yang tidak punya perantara `.tex`) tanpa pengganti. Menunggu keputusan:
  hapus semua / sisakan yang mendukung `main.tex` / hapus setelah re-run penuh.
- 14 log yang tertimpa hanya bisa dipulihkan dengan menjalankan ulang do-file terkait.
- Folder aneh yang belum ditangani karena di luar scope: `2. paper 1/2. paper 1/`
  (nested, hanya berisi `5. output`), `2. paper 1/Other/`.

LEARN tags:
- [LEARN:file-ops] Setiap `mv` massal ke direktori tujuan yang sudah ada WAJIB didahului
  cek tabrakan nama, bukan hanya untuk file yang "penting". Saya melakukannya untuk
  do-file (0 tabrakan, aman) lalu melewatkannya untuk log dan kehilangan 14 file.
  `mv` menimpa tanpa bunyi. Pakai `mv -n` atau bandingkan jumlah sebelum/sesudah.
- [LEARN:reachability] Resolver dependensi do-file harus mencocokkan STEM, bukan
  nama+ekstensi. Konvensi Stata `do "\`dir'/nama"` tanpa `.do` membuat file live
  tampak mati. Di sini nyaris mengarsipkan 9 helper cleaning yang aktif.
- [LEARN:reachability] "Menyebut nama exhibit" ≠ "menghasilkan exhibit". Tanpa syarat
  kata kerja tulis (`using`/`export`/`write`), master lawas dan file `_probe_` ikut
  terhitung hidup karena menyebut nama tabel di komentar.
